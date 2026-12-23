"""Finishing passes on exported miner GLBs: clean Pickaxe rest pose, removal of triangles nobody can ever see, triangle budget."""
import json, math, struct
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

DT = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5122: "<i2", 5121: "u1", 5120: "i1"}; WD = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); d = b[28 + n:]; data = []
    for a in g["accessors"]:
        v = g["bufferViews"][a["bufferView"]]; k = WD[a["type"]]; assert not v.get("byteStride")
        data.append(np.frombuffer(d, DT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k))
    return g, data


def write(path, g, data):
    blob = b""; views = []
    for a, x in zip(g["accessors"], data):
        old = g["bufferViews"][a["bufferView"]]; x = np.ascontiguousarray(x, DT[a["componentType"]]); raw = x.tobytes(); a["count"] = len(x); a["bufferView"] = len(views); a.pop("byteOffset", None)
        if "min" in a: a["min"], a["max"] = [v.item() for v in x.min(0)], [v.item() for v in x.max(0)]
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(raw), **({"target": old["target"]} if "target" in old else {}))); blob += raw + b"\0" * (-len(raw) % 4)
    g["bufferViews"] = views; g["buffers"] = [dict(byteLength=len(blob))]; j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    out = struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob; open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + len(out)) + out)


def rest_pickaxe(path, shift=(0, 0, 0)):
    """The exporter leaves the pick wherever the last evaluated frame had it. Store its true rest pose in the fist instead."""
    g, data = read(path); N = g["nodes"]; up = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
    def local(n): q = n.get("rotation", [0, 0, 0, 1]); return Matrix.LocRotScale(Vector(n.get("translation", (0, 0, 0))), Quaternion((q[3], *q[:3])), Vector(n.get("scale", (1, 1, 1))))
    i = next(i for i, n in enumerate(N) if n.get("name") == "Pickaxe"); M = Matrix(); k = i
    while k in up: k = up[k]; M = local(N[k]) @ M
    L, q, _ = (M.inverted() @ Matrix.Translation(shift)).decompose(); N[i].update(translation=list(L), rotation=[q.x, q.y, q.z, q.w]); N[i].pop("scale", None); write(path, g, data)


def visible(tri, poses, rays=72, far=3.0):
    """Mask of triangles that can be seen from outside in at least one pose. Back faces are culled in game, so they never block a view."""
    dirs = [Vector((math.cos(i * 2.39996) * math.sqrt(1 - z * z), z, math.sin(i * 2.39996) * math.sqrt(1 - z * z))) for i in range(rays) for z in [1 - 2 * (i + .5) / rays]]
    bary = np.array([(1, 1, 1), (8, 1, 1), (1, 8, 1), (1, 1, 8), (5, 5, 1), (5, 1, 5), (1, 5, 5)], float); bary /= bary.sum(1, keepdims=True); seen = np.zeros(len(tri), bool)
    for V in poses:
        tree = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(map(int, t)) for t in tri]); P = V[tri]; nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        for i in np.flatnonzero(~seen):
            n = Vector(nrm[i]); ok = [d for d in dirs if d.dot(n) > .05]
            for w in bary:
                o = Vector(w @ P[i]) + n * 2e-4
                for d in ok:
                    p = o; left = far; free = False
                    while True:
                        hit, hn, _, dist = tree.ray_cast(p, d, left)
                        if hit is None: free = True; break
                        if hn.dot(d) > 0: break
                        p = hit + d * 1e-4; left -= dist + 1e-4
                    if free: seen[i] = True; break
                if seen[i]: break
    return seen


def cull(path, posed):
    """Drop the never-visible triangles of the body. posed(rest positions, joint names, weights) -> list of posed vertex arrays."""
    g, data = read(path); node = next(n for n in g["nodes"] if n.get("name") == "Miner"); prims = g["meshes"][node["mesh"]]["primitives"]; names = [g["nodes"][j]["name"] for j in g["skins"][node["skin"]]["joints"]]
    at = lambda k: np.concatenate([data[p["attributes"][k]] for p in prims]); off = np.cumsum([0] + [len(data[p["attributes"]["POSITION"]]) for p in prims]); tri = np.concatenate([data[p["indices"]].reshape(-1, 3).astype(int) + o for p, o in zip(prims, off)])
    W = at("WEIGHTS_0").astype(float); W = W / W.sum(1, keepdims=True); J = at("JOINTS_0").astype(int); X = at("POSITION").astype(float); full = np.zeros((len(X), len(names)))
    for c in range(4): np.add.at(full, (np.arange(len(X)), J[:, c]), W[:, c])
    seen = visible(tri, posed(X, names, full)); area = np.linalg.norm(np.cross(X[tri[:, 1]] - X[tri[:, 0]], X[tri[:, 2]] - X[tri[:, 0]]), axis=1); seen &= area > 1e-9; start = 0
    for p in prims:
        t = data[p["indices"]].reshape(-1, 3).astype(int); t = t[seen[start:start + len(t)]]; start += len(data[p["indices"]]) // 3; used, inv = np.unique(t, return_inverse=True)
        for a in p["attributes"].values(): data[a] = data[a][used]
        data[p["indices"]] = inv.reshape(-1, 1)
    write(path, g, data); print(f"CULL {len(tri)} -> {int(seen.sum())} body triangles, {int((~seen).sum())} could never be seen"); return int(seen.sum())


def lighten(path, budget):
    """Collapse the least noticeable body edges until the whole file fits `budget` triangles. Vertices are only merged onto a
    neighbour that already exists, so normals, UVs, tints and weights stay exact, and seams and hard edges stay closed."""
    g, data = read(path); node = next(n for n in g["nodes"] if n.get("name") == "Miner"); prims = g["meshes"][node["mesh"]]["primitives"]
    total = sum(len(data[p["indices"]]) // 3 for m in g["meshes"] for p in m["primitives"]); off = np.cumsum([0] + [len(data[p["attributes"]["POSITION"]]) for p in prims]); at = lambda k: np.concatenate([data[p["attributes"][k]] for p in prims])
    T = [list(map(int, t)) for p, o in zip(prims, off) for t in data[p["indices"]].reshape(-1, 3).astype(int) + o]; owner = [i for i, p in enumerate(prims) for _ in range(len(data[p["indices"]]) // 3)]; X = at("POSITION").astype(float)
    col = at("COLOR_0").astype(float)[:, :3]; col = col / (65535 if col.max() > 300 else (255 if col.max() > 2 else 1)); W = at("WEIGHTS_0").astype(float); W /= W.sum(1, keepdims=True); J = at("JOINTS_0").astype(int); full = np.zeros((len(X), J.max() + 1))
    for c in range(4): np.add.at(full, (np.arange(len(X)), J[:, c]), W[:, c])
    ids = {}; cls = [ids.setdefault(tuple(np.round(x, 5)), len(ids)) for x in X]; pos = np.zeros((len(ids), 3)); pos[cls] = X; alive = set(range(len(T))); fan = [set() for _ in ids]
    for i, t in enumerate(T):
        for v in t: fan[cls[v]].add(i)
    def normal(a, b, c): return np.cross(b - a, c - a)
    Q = np.zeros((len(ids), 4, 4))
    for t in T:
        a, b, c = (pos[cls[v]] for v in t); n = normal(a, b, c); A = np.linalg.norm(n)
        if A < 1e-12: continue
        n /= A; q = np.r_[n, -n @ a]; K = np.outer(q, q) * A / 2
        for v in t: Q[cls[v]] += K
    # Open rims (discs, sheets, cut-off sleeves) get walls, so flat details keep their outline. Glowing parts are never touched.
    count = {}
    for t in T:
        for k in range(3): e = frozenset((cls[t[k]], cls[t[k - 1]])); count[e] = count.get(e, 0) + 1
    for t in T:
        a, b, c = (pos[cls[v]] for v in t); n = normal(a, b, c); n = n / max(np.linalg.norm(n), 1e-12)
        for k in range(3):
            i, j = cls[t[k]], cls[t[k - 1]]
            if count[frozenset((i, j))] == 1:
                d = pos[j] - pos[i]; w = np.cross(d, n); w /= max(np.linalg.norm(w), 1e-12); q = np.r_[w, -w @ pos[i]]; K = np.outer(q, q) * (d @ d) * 3; Q[i] += K; Q[j] += K
    glow = {cls[v] for t, o in zip(T, owner) if g["materials"][prims[o]["material"]]["name"] in ("Crystal", "Lamp") for v in t}
    copies = {}; prim = np.searchsorted(off, np.arange(len(X)), side="right") - 1; NR = at("NORMAL").astype(float); UV = at("TEXCOORD_0").astype(float)
    for i, k in enumerate(cls): copies.setdefault((k, prim[i]), []).append(i)
    def plan(u, v):
        """Cost and vertex mapping for moving corner u onto corner v, or None where it would tear, flip or bend something."""
        if u in glow: return None
        near = lambda k: {cls[x] for i in fan[k] for x in T[i]} - {k}
        both = fan[u] & fan[v]
        if not both or len(near(u) & near(v)) > 2: return None
        edges = {}
        for i in fan[u]:
            for k in range(3):
                e = frozenset((cls[T[i][k]], cls[T[i][k - 1]]))
                if u in e: edges[e] = edges.get(e, 0) + 1
        rim = [e for e, k in edges.items() if k != 2]
        if rim and frozenset((u, v)) not in rim: return None
        to = {}
        for i in both:
            for x in T[i]:
                if cls[x] == u:
                    for y in T[i]:
                        if cls[y] == v: to[x] = y
        cost = 0.
        for i in fan[u]:
            for x in T[i]:
                if cls[x] == u and x not in to:      # across a seam: borrow the closest matching corner of the same material
                    opts = [(2 * (1 - NR[x] @ NR[y]) + 8 * np.abs(UV[x] - UV[y]).max() + 6 * np.abs(col[x] - col[y]).max(), y) for y in copies.get((v, prim[x]), [])]
                    if not opts or min(opts)[0] > .9: return None
                    k, to[x] = min(opts); cost += k * 2e-6
        for x, y in to.items():
            if np.abs(full[x] - full[y]).sum() > .5: return None
            dc = np.abs(col[x] - col[y]).max()
            if dc > .12: return None        # never smear one paint colour into another
            cost += dc * 4e-6
        for i in fan[u] - both:
            p = [pos[cls[x]] for x in T[i]]; q = [pos[v] if cls[x] == u else pos[cls[x]] for x in T[i]]; n0, n1 = normal(*p), normal(*q); a0, a1 = np.linalg.norm(n0), np.linalg.norm(n1)
            if a1 < 1e-9 or (a0 > 1e-12 and n0 @ n1 < .6 * a0 * a1): return None
        h = np.r_[pos[v], 1]; return cost + h @ (Q[u] + Q[v]) @ h, to
    import heapq
    stamp = [0] * len(ids); heap = []
    def offer(u):
        for v in {cls[x] for i in fan[u] for x in T[i]} - {u}:
            r = plan(u, v)
            if r: heapq.heappush(heap, (r[0], u, v, stamp[u], stamp[v]))
    for u in range(len(ids)): offer(u)
    worst = 0
    while total > budget and heap:
        c, u, v, a, b = heapq.heappop(heap)
        if stamp[u] != a or stamp[v] != b: continue
        r = plan(u, v)
        if not r: continue
        worst = max(worst, c); ring = {cls[x] for i in fan[u] | fan[v] for x in T[i]}
        for i in list(fan[u]):
            if i in fan[v]:
                for x in T[i]: fan[cls[x]].discard(i)
                alive.discard(i); total -= 1
            else: T[i] = [r[1].get(x, x) for x in T[i]]; fan[v].add(i)
        fan[u] = set(); Q[v] += Q[u]
        for k in ring: stamp[k] += 1
        for k in ring - {u}: offer(k)
    for i, p in enumerate(prims):
        t = np.array([T[k] for k in sorted(alive) if owner[k] == i]) - off[i]; used, inv = np.unique(t, return_inverse=True)
        for a in p["attributes"].values(): data[a] = data[a][used]
        data[p["indices"]] = inv.reshape(-1, 1)
    write(path, g, data); print(f"LIGHT whole file {total} triangles, worst collapse {worst:.2e}"); return total
