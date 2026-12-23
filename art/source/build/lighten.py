"""Cut draw calls: turn a machine made of many moving meshes into one skinned mesh with a rigid joint per moving node.

python3 lighten.py machine_crusher1 ...   (default: every crusher, refinery, vent, excavator and upgraded cart)
Works on the exported GLB. Node names, markers, clips and looks stay the same; surfaces drop to one per material.
Run it after the build script, which writes the many-mesh version again. Already merged files are skipped.
"""
import json, struct, sys
from pathlib import Path
import numpy as np

RT = Path(__file__).resolve().parents[2] / "runtime"
TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
KEEP = {"LoadPile"}          # gameplay scales or swaps these


def local(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    x, y, z, w = n.get("rotation", (0, 0, 0, 1)); m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1)))
    m[:3, 3] = n.get("translation", (0, 0, 0)); return m


def lighten(path):
    b = path.read_bytes(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); blob = b[20 + n + 8:]
    if g.get("skins"): print("skip", path.name); return
    views, acc = g["bufferViews"], g["accessors"]

    def read(i):
        a = acc[i]; v = views[a["bufferView"]]; t = np.dtype(TYPES[a["componentType"]]); w = WIDTH[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        assert v.get("byteStride", t.itemsize * w) == t.itemsize * w
        return np.frombuffer(blob, t, a["count"] * w, o).reshape(a["count"], w)
    glob, parent = {}, {c: i for i, x in enumerate(g["nodes"]) for c in x.get("children", [])}
    def world(i):
        if i not in glob: glob[i] = (world(parent[i]) if i in parent else np.eye(4)) @ local(g["nodes"][i])
        return glob[i]
    joints = [i for i, x in enumerate(g["nodes"]) if "mesh" in x and x["name"] not in KEEP]
    keep = [i for i, x in enumerate(g["nodes"]) if "mesh" in x and x["name"] in KEEP]
    before = sum(len(m["primitives"]) for m in g["meshes"]); groups = {}
    def bind(i):
        """Rest placement without scale. Parts parked at a tiny scale bind at the origin: baking that scale in would crush them when vertices are compressed on import."""
        M = world(i).copy(); k = np.linalg.norm(M[:3, :3], axis=0)
        if k.min() < .05: return np.eye(4)
        M[:3, :3] /= k; return M
    for j, i in enumerate(joints):
        M = bind(i); R = np.linalg.inv(M[:3, :3]).T
        for p in g["meshes"][g["nodes"][i]["mesh"]]["primitives"]:
            at = {k: read(v) for k, v in p["attributes"].items()}; k = len(at["POSITION"])
            at["POSITION"] = (at["POSITION"] @ M[:3, :3].T + M[:3, 3]).astype("<f4")
            nn = at["NORMAL"] @ R.T; at["NORMAL"] = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype("<f4")
            if "TANGENT" in at: tt = at["TANGENT"][:, :3] @ M[:3, :3].T; at["TANGENT"] = np.hstack([tt / np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-9), at["TANGENT"][:, 3:]]).astype("<f4")
            at["JOINTS_0"] = np.tile(np.array([j, 0, 0, 0], "u1"), (k, 1)); at["WEIGHTS_0"] = np.tile(np.array([1, 0, 0, 0], "<f4"), (k, 1))
            groups.setdefault(p["material"], []).append((at, read(p["indices"]).ravel(), {a: acc[v].get("normalized", False) for a, v in p["attributes"].items()}))
    out, nv, na = bytearray(), [], []

    def add(arr, kind, target=None, norm=False, bounds=False):
        out.extend(b"\0" * (-len(out) % 4)); v = dict(buffer=0, byteOffset=len(out), byteLength=arr.nbytes); out.extend(arr.tobytes())
        if target: v["target"] = target
        nv.append(v); a = dict(bufferView=len(nv) - 1, componentType=next(k for k, t in TYPES.items() if np.dtype(t) == arr.dtype), count=len(arr), type=kind)
        if norm: a["normalized"] = True
        if bounds: r = arr.reshape(len(arr), -1); a["min"], a["max"] = r.min(0).tolist(), r.max(0).tolist()
        na.append(a); return len(na) - 1
    def copy(i, bounds=False): a = acc[i]; return add(read(i), a["type"], views[a["bufferView"]].get("target"), a.get("normalized", False), bounds)
    prims = []
    for mat, rows in groups.items():
        names = set.intersection(*[set(r[0]) for r in rows]); base, idx = 0, []
        for at, ix, _ in rows: idx.append(ix.astype("<u4") + base); base += len(at["POSITION"])
        idx = np.concatenate(idx); idx = idx.astype("<u2") if base < 65535 else idx
        kinds = {2: "VEC2", 3: "VEC3", 4: "VEC4"}; attrs = {}
        for a in sorted(names):
            v = np.concatenate([r[0][a] for r in rows]); attrs[a] = add(v, kinds[v.shape[1]], 34962, rows[0][2].get(a, False), a == "POSITION")
        prims.append(dict(attributes=attrs, indices=add(idx, "SCALAR", 34963), material=mat))
    meshes = [dict(name="Body", primitives=prims)]
    for i in keep:
        m = g["meshes"][g["nodes"][i]["mesh"]]
        meshes.append(dict(name=m["name"], primitives=[dict(p, attributes={a: copy(v, a == "POSITION") for a, v in p["attributes"].items()}, indices=copy(p["indices"])) for p in m["primitives"]])); g["nodes"][i]["mesh"] = len(meshes) - 1
    for a in g.get("animations", []):
        seen = {}
        for s in a["samplers"]:
            if s["input"] not in seen: seen[s["input"]] = copy(s["input"], True)
            s["input"] = seen[s["input"]]; s["output"] = copy(s["output"])
    ibm = np.stack([np.linalg.inv(bind(i)).T for i in joints]).astype("<f4").reshape(len(joints), 16)
    for i in joints: del g["nodes"][i]["mesh"]
    root = g["scenes"][g.get("scene", 0)]["nodes"][0]
    g["nodes"].append(dict(name="Body", mesh=0, skin=0)); g["nodes"][root].setdefault("children", []).append(len(g["nodes"]) - 1)
    g["skins"] = [dict(name="Joints", joints=joints, inverseBindMatrices=add(ibm, "MAT4"))]
    g["meshes"], g["bufferViews"], g["accessors"] = meshes, nv, na; out.extend(b"\0" * (-len(out) % 4)); g["buffers"] = [dict(byteLength=len(out))]
    j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(out)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out))
    print(f"{path.name}: {len(joints)} meshes, {before} surfaces -> {sum(len(m['primitives']) for m in meshes)}")


names = sys.argv[1:] or [p.stem for f in ("machine_crusher*", "machine_refinery*", "machine_vent*", "machine_excavator*", "cart[23]") for p in sorted(RT.glob(f"{f}.glb"))]
for x in names: lighten(RT / f"{x}.glb")
