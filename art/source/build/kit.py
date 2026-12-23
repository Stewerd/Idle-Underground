"""Idle Underground modeling kit (Blender bpy).

Everything is authored in GAME space: metres, X right, Y up, Z toward the camera.
Parts are kept as separate named objects in the .blend; export joins them per node.
"""
import json, math, os, random, struct, sys
import bpy, bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(__file__))
from textures import STRIPS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUNTIME = os.path.join(ROOT, "runtime")
BLEND = os.path.join(ROOT, "source", "blend")
TEXDIR = os.path.join(RUNTIME, "textures")
PX_PER_M = 128.0            # texel density of the trim sheet
ROCK_M = 3.0                # metres covered by one rock tile
FPS = 30
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()   # game -> Blender


def hexc(h):
    """sRGB hex to linear RGB."""
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in v)


# The game's palette. Slate world, ochre timber, mint machines, copper light.
PAL = {k: hexc(v) for k, v in dict(
    ochre="cf9a5c", ochre_dark="9c6c42", timber_old="a98258", timber_grey="8f8171",
    slate_hi="a3acb6", slate="848e99", slate_mid="6a7480", slate_lo="525c69", slate_deep="3b4450",
    seam="b98f63", clay="9a6f52", stone="b9b3a6", stone_warm="cdbd9f", stone_dark="8b8a8a",
    mint="7fd6b4", mint_dark="4c9f88", copper="d98455", copper_dark="a65f3d", rust="a35a38",
    steel="c3ccd4", iron="78848f", iron_dark="4b5661", brass="d2a75c",
    roof_teal="3f7f86", roof_red="b4553f", roof_plum="70557c", roof_slate="56687c", roof_moss="7b8a4b",
    plaster="efe0c2", cream="f7ecd3", grass="86b35a", grass_dark="5d8c4c", leaf="4f8a5a", leaf_dark="376b52",
    skin="eeb088", beard="b5522f", red="c4503c", denim="4a6b93", denim_dark="37506f", leather="7d4f33",
    leather_dark="553526", cloth_cream="e8d5ac", ore="e3dccb", ore_hi="fff6e0", glow="d08a4a", white="ffffff",
).items()}

LAMP_EMIT = [1.0, .56, .22]
MATERIALS = {   # shared material contract; both texture sets are external and shared by every GLB
    "Timber": dict(tex="kit", metallicFactor=0.0, roughnessFactor=1.0),
    "Iron": dict(tex="kit", metallicFactor=1.0, roughnessFactor=1.0),
    "Ore": dict(tex="kit", metallicFactor=1.0, roughnessFactor=1.0),
    "Lamp": dict(tex="kit", metallicFactor=0.0, roughnessFactor=1.0, emissive=LAMP_EMIT, strength=1.25),
    "Rock": dict(tex="rock", metallicFactor=0.0, roughnessFactor=1.0),
    # Unlit, colour fully painted into vertices: distant scenery and self-lit crystals. Use strip "plain".
    "Paint": dict(tex="kit", metallicFactor=0.0, roughnessFactor=1.0, unlit=True),
    # Swapped for animated shaders by atmosphere.gd. UV is 0..1 across the part (see Node.sheet).
    "Water": dict(tex="kit", metallicFactor=0.0, roughnessFactor=1.0, unlit=True),
    "Flag": dict(tex="kit", metallicFactor=0.0, roughnessFactor=1.0),
}


def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    random.seed(seed); np.random.seed(seed)
    for name, spec in MATERIALS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        img = nt.nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(f"{TEXDIR}/{spec['tex']}_albedo.png", check_existing=True)
        img.image.filepath = bpy.path.relpath(f"{TEXDIR}/{spec['tex']}_albedo.png", start=BLEND)
        col = nt.nodes.new("ShaderNodeVertexColor"); col.layer_name = "Col"
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        nt.links.new(img.outputs["Color"], mix.inputs[6]); nt.links.new(col.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = .8
        if "emissive" in spec:
            bsdf.inputs["Emission Color"].default_value = (*spec["emissive"], 1)
            bsdf.inputs["Emission Strength"].default_value = spec["strength"]


def rot(r):
    return Euler([math.radians(a) for a in r], "XYZ").to_matrix().to_4x4()


class Node:
    """One exported glTF node. Parts are added in game space relative to the asset origin."""
    all = []

    def __init__(self, name, pivot=(0, 0, 0), parent=None, base=None):
        self.name, self.pivot, self.parent, self.parts = name, Vector(pivot), parent, []
        self.base = base or Matrix.Identity(4)   # transform applied to every part added (group placement)
        self.obj = None; Node.all.append(self)

    # ---- low-level -------------------------------------------------------
    def mesh(self, bm, mat, strip, tint, r=(0, 0, 0), at=(0, 0, 0), smooth=True, axis=None, jitter=.06, label="part", sharp=50, tintfn=None, dens=1.0):
        """Finish a local-space bmesh: UVs from local box projection, tints, then place it."""
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.new("UVMap"); col = bm.loops.layers.float_color.new("Col")
        co = [v.co for v in bm.verts]
        lo = Vector([min(c[i] for c in co) for i in range(3)]); hi = Vector([max(c[i] for c in co) for i in range(3)])
        dim = hi - lo
        tint = PAL[tint] if isinstance(tint, str) else tint
        k = 1 + random.uniform(-jitter, jitter); tint = tuple(min(1, c * k) for c in tint)
        u0 = random.random()
        if strip != "rock":
            y0, h = STRIPS[strip][0] + 3, STRIPS[strip][1] - 6
        place = self.base @ Matrix.Translation(at) @ rot(r)
        for f in bm.faces:
            f.smooth = smooth
            n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); ax = [i for i in range(3) if i != a]
            if strip == "rock":
                for l in f.loops:
                    p = place @ l.vert.co   # world mapping keeps strata continuous
                    q = (p.z, p.y) if a == 0 else ((p.x, p.z) if a == 1 else (p.x, p.y))
                    l[uv].uv = (q[0] / ROCK_M, q[1] / ROCK_M)
            else:
                U = axis if axis in ax else max(ax, key=lambda i: dim[i]); V = ax[0] if ax[1] == U else ax[1]
                ext = max(dim[V] * PX_PER_M * dens, 1e-4); s = min(1, h / ext); span = ext * s
                v0 = y0 + (h - span) * ((u0 * 7.3 + a * .31) % 1)
                for l in f.loops:
                    p = l.vert.co
                    l[uv].uv = (u0 + (p[U] - lo[U]) * PX_PER_M * dens / 1024,
                                1 - (v0 + (1 - (p[V] - lo[V]) / max(dim[V], 1e-6)) * span) / 1024)
            for l in f.loops:
                t = tintfn(place @ f.calc_center_median(), place.to_3x3() @ f.normal) if tintfn else tint
                l[col] = (*t, 1)
        if smooth:
            ca = math.radians(sharp)
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > ca: e.smooth = False
        bm.transform(place); self._commit(bm, mat, label)

    def _commit(self, bm, mat, label):
        bm.transform(Matrix.Translation(-self.pivot)); bm.transform(C)
        me = bpy.data.meshes.new(label); bm.to_mesh(me); bm.free()
        me.materials.append(bpy.data.materials[mat]); me.color_attributes.active_color_name = "Col"
        self.parts.append(bpy.data.objects.new(f"{self.name}.{label}", me))

    def poly(self, verts, faces, mat, strip, tint, **k):
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
        for f in faces: bm.faces.new([vs[i] for i in f])
        self.mesh(bm, mat, strip, tint, **k)

    # ---- primitives --------------------------------------------------------
    def box(self, size, at, mat="Timber", strip="beam", tint="ochre", r=(0, 0, 0), bevel=.015, taper=None, **k):
        """Box centred on `at`. taper=(sx, sz) scales the top face."""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
            if taper and v.co.y > 0: v.co.x *= taper[0]; v.co.z *= taper[1]
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .3), segments=1, affect="EDGES", profile=.5)
        self.mesh(bm, mat, strip, tint, r, at, label=k.pop("label", strip), **k)

    def beam(self, a, b, w=.12, d=None, **k):
        """Square timber between two points."""
        a, b = Vector(a), Vector(b); v = b - a; L = v.length; d = d or w
        q = Vector((0, 1, 0)).rotation_difference(v)
        self._oriented(q, (a + b) / 2, lambda n: n.box((w, L, d), (0, 0, 0), **{"axis": 1, **k}))

    def rod(self, a, b, rad=.03, n=8, r2=None, **k):
        a, b = Vector(a), Vector(b); v = b - a
        q = Vector((0, 1, 0)).rotation_difference(v)
        self._oriented(q, (a + b) / 2, lambda m: m.cyl(rad, v.length, (0, 0, 0), n=n, r2=r2, **k))

    def _oriented(self, q, at, fn):
        old = self.base; self.base = old @ Matrix.Translation(at) @ q.to_matrix().to_4x4()
        fn(self); self.base = old

    def cyl(self, rad, h, at, n=12, r2=None, mat="Iron", strip="steel", tint="iron", r=(0, 0, 0), bevel=0, caps=True, **k):
        """Cylinder along local Y."""
        r2 = rad if r2 is None else r2; prof = []
        if bevel: prof = [(rad - bevel, 0), (rad, bevel), (r2, h - bevel), (r2 - bevel, h)]
        else: prof = [(rad, 0), (r2, h)]
        self.lathe([(a, b - h / 2) for a, b in prof], at, n, mat, strip, tint, r=r, caps=caps, **k)

    def lathe(self, prof, at, n=12, mat="Iron", strip="steel", tint="iron", r=(0, 0, 0), caps=True, squash=(1, 1), **k):
        bm = bmesh.new(); rings = []
        for rad, y in prof:
            if rad < 1e-4: rings.append([bm.verts.new((0, y, 0))])
            else: rings.append([bm.verts.new((math.cos(2 * math.pi * i / n) * rad * squash[0], y, math.sin(2 * math.pi * i / n) * rad * squash[1])) for i in range(n)])
        for A, B in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                f = [A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]
                f = list(dict.fromkeys(f))
                if len(f) > 2: bm.faces.new(f)
        if caps:
            for R in (rings[0], rings[-1]):
                if len(R) > 2: bm.faces.new(R)
        self.mesh(bm, mat, strip, tint, r, at, label=k.pop("label", "lathe"), **{"axis": 0, **k})

    def ring(self, rad, w, t, at, n=16, mat="Iron", strip="steel", tint="iron", r=(0, 0, 0), **k):
        """Rectangular-section hoop around local Y: outer radius rad, wall t, height w."""
        self.lathe([(rad - t, -w / 2), (rad, -w / 2), (rad, w / 2), (rad - t, w / 2), (rad - t, -w / 2)], at, n, mat, strip, tint, r, caps=False, **k)

    def extrude(self, pts, depth, at, mat="Timber", strip="planks", tint="ochre", r=(0, 0, 0), bevel=0, **k):
        """Polygon in local XY, extruded along Z and centred."""
        bm = bmesh.new()
        F = [bm.verts.new((x, y, depth / 2)) for x, y in pts]; B = [bm.verts.new((x, y, -depth / 2)) for x, y in pts]
        f = bm.faces.new(F); g = bm.faces.new(B[::-1]); n = len(pts)
        for i in range(n): bm.faces.new((F[i], B[i], B[(i + 1) % n], F[(i + 1) % n]))
        if bevel:
            es = [e for e in f.edges]; bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, affect="EDGES")
        self.mesh(bm, mat, strip, tint, r, at, label=k.pop("label", "panel"), **k)

    def gear(self, rad, w, at, teeth=10, tint="copper", r=(90, 0, 0), hub="iron_dark", spokes=0, tooth=.18):
        """Gear facing local Y (default faces the camera)."""
        pts = []
        for i in range(teeth):
            for f, q in ((0, 1 - tooth), (.22, 1), (.5, 1), (.72, 1 - tooth)):
                a = 2 * math.pi * (i + f) / teeth; pts.append((math.cos(a) * rad * q, math.sin(a) * rad * q))
        old = self.base; self.base = old @ Matrix.Translation(at) @ rot(r) @ rot((-90, 0, 0))
        self.extrude(pts, w, (0, 0, 0), "Iron", "plate", tint, bevel=min(.012, w * .2), label="gear", sharp=35)
        self.cyl(rad * .62, w * .3, (0, 0, w * .5), n=14, tint=tint, strip="plate", r=(90, 0, 0), r2=rad * .56)
        self.cyl(rad * .24, w * 1.9, (0, 0, w * .2), n=8, tint=hub, r=(90, 0, 0))
        for i in range(spokes):
            a = 2 * math.pi * i / spokes
            self.cyl(rad * .09, w * .5, (math.cos(a) * rad * .42, math.sin(a) * rad * .42, w * .68), n=6, tint=hub, r=(90, 0, 0))
        self.base = old

    def rock(self, size, at, tint="slate", n=16, r=(0, 0, 0), mat="Rock", strip="rock", flat=0.0, chamfer=0, tintfn=None, blocky=False, **k):
        """Faceted boulder: hull of points on a jittered ellipsoid. flat>0 cuts the base."""
        bm = bmesh.new()
        for p in (block_points(size) if blocky else ()): bm.verts.new(p)
        for i in range(0 if blocky else n):
            z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + random.uniform(-.3, .3); q = math.sqrt(1 - z * z) * random.uniform(.82, 1.1)
            p = Vector((math.cos(a) * q * size[0] / 2, z * size[1] / 2, math.sin(a) * q * size[2] / 2))
            if flat and p.y < -size[1] / 2 * (1 - flat): p.y = -size[1] / 2 * (1 - flat)
            bm.verts.new(p)
        res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        junk = [g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)]
        if junk: bmesh.ops.delete(bm, geom=list(set(junk)), context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(9), verts=bm.verts[:], edges=bm.edges[:])
        if chamfer: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=chamfer, segments=1, affect="EDGES", clamp_overlap=True)
        base = PAL[tint] if isinstance(tint, str) else tint
        def fn(c, nn):   # sunlit tops, darker undersides, small per-face shift
            q = .86 + .2 * nn.y + random.uniform(-.05, .05); return tuple(min(1, x * q) for x in base)
        self.mesh(bm, mat, strip, tint, r, at, smooth=bool(chamfer), tintfn=tintfn or fn, label="rock", sharp=28, **k)

    def grid(self, fn, nu, nv, tintfn, mat="Rock", strip="rock", smooth=False, label="terrain", skip=None, tile=ROCK_M):
        """Surface from fn(u, v) -> game-space point."""
        bm = bmesh.new(); V = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        quad = {}
        for i in range(nu):
            for j in range(nv):
                if skip and skip((i + .5) / nu, (j + .5) / nv): continue
                a, b, c, d = V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]
                if (i + j) % 2: tris = ((a, b, c), (a, c, d))
                else: tris = ((a, b, d), (b, c, d))
                for t in tris: quad[bm.faces.new(t)] = ((i + .5) / nu, (j + .5) / nv)
        bm.normal_update()
        # Keep winding as authored: fn must be right-handed so u x v faces outward.
        uv = bm.loops.layers.uv.new("UVMap"); col = bm.loops.layers.float_color.new("Col")
        for f in bm.faces:
            f.smooth = smooth; n = f.normal; a = max(range(3), key=lambda i: abs(n[i]) + (.15 if i == 2 else 0)); t = tintfn(f.calc_center_median(), n, *(quad[f] if tintfn.__code__.co_argcount == 4 else ()))
            for l in f.loops:
                p = l.vert.co; q = (p.z, p.y) if a == 0 else ((p.x, p.z) if a == 1 else (p.x, p.y))
                l[uv].uv = (q[0] / tile, q[1] / tile + (.156 if strip == 'plain' else 0)); l[col] = (*t, 1)
        lone = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=lone, context="VERTS")
        self._commit(bm, mat, label)


def block_points(size, cut=.28, wob=.10):
    """Corner-cut box cloud: hulls into an angular quarried block."""
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = [random.uniform(.5, 1.5) * cut for _ in range(3)]; j = [random.uniform(1 - wob * 2, 1) for _ in range(3)]
                for k in range(3):
                    p = [sx * j[0], sy * j[1], sz * j[2]]; p[k] *= 1 - q[k]
                    out.append(Vector((p[0] * size[0] / 2, p[1] * size[1] / 2, p[2] * size[2] / 2)))
    return out


def sheet(node, a, b, c, d, tint, mat="Water", nu=6, nv=6):
    """Subdivided quad a(0,0) b(1,0) c(1,1) d(0,1) with plain 0..1 UVs for shader-driven cloth and water."""
    bm = bmesh.new(); a, b, c, d = map(Vector, (a, b, c, d)); uv = bm.loops.layers.uv.new("UVMap"); col = bm.loops.layers.float_color.new("Col")
    P = lambda u, v: node.base @ (a * (1 - u) * (1 - v) + b * u * (1 - v) + c * u * v + d * (1 - u) * v)
    V = [[bm.verts.new(P(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; tint = PAL[tint] if isinstance(tint, str) else tint
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])); f.smooth = True
            for l, q in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uv].uv = (q[0] / nu, q[1] / nv); l[col] = (*tint, 1)
    node._commit(bm, mat, "sheet")


class Marker:
    all = []
    def __init__(self, name, at, parent=None): self.name, self.at, self.parent = name, Vector(at), parent; Marker.all.append(self)


def bake_ao(objs, rays=28, dist=.9, strength=.85):
    """Corner AO into vertex colours, tinted cool so shadows stay in the slate family."""
    verts, polys = [], []
    for o in objs:
        M = o.matrix_world; b = len(verts); verts += [M @ v.co for v in o.data.vertices]
        polys += [[b + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    dirs = []
    for i in range(rays):
        z = (i + .5) / rays; a = i * 2.39996; q = math.sqrt(1 - z); dirs.append(Vector((math.cos(a) * q, math.sin(a) * q, math.sqrt(z))))
    shade = Vector((.20, .22, .34)); Z = Vector((0, 0, 1))
    for o in objs:
        me = o.data; M = o.matrix_world; N = M.to_3x3(); col = me.color_attributes["Col"].data; cache = {}
        for p in me.polygons:
            n = (N @ p.normal).normalized(); q = Z.rotation_difference(n); c = M @ p.center
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index; key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in cache:
                    w = M @ me.vertices[vi].co; o0 = w + (c - w) * .12 + n * .006; hit = 0.
                    for d in dirs:
                        loc, _, _, dd = tree.ray_cast(o0, q @ d, dist)
                        if loc: hit += 1 - (dd / dist) ** 1.0 * .7
                    cache[key] = max(0, 1 - strength * hit / rays * 1.15)
                a = cache[key]; k = col[li].color
                col[li].color = (*[k[i] * (shade[i] * (1 - a) + a) for i in range(3)], 1)


def finalize(asset, animate=None, ao=True, save_blend=True, armature=None):
    """Save the editable .blend, then join, bake AO, export the GLB and patch shared textures."""
    sc = bpy.context.scene; coll = {}
    root = bpy.data.objects.new(asset.upper() if asset == "hq" else asset.capitalize(), None); sc.collection.objects.link(root)
    for nd in Node.all:
        c = bpy.data.collections.new(nd.name); sc.collection.children.link(c); coll[nd.name] = c
        for p in nd.parts:
            c.objects.link(p); p.matrix_world = C @ Matrix.Translation(nd.pivot) @ C.inverted()
    if save_blend:
        os.makedirs(BLEND, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    # Joined export copies
    exp = bpy.data.collections.new("EXPORT"); sc.collection.children.link(exp)
    for nd in Node.all:
        bm = bmesh.new(); mats = []
        me = bpy.data.meshes.new(nd.name)
        for p in nd.parts:
            m = p.data.materials[0]
            if m not in mats: mats.append(m)
            t = p.data.copy()
            for f in t.polygons: f.material_index = mats.index(m)
            bm.from_mesh(t); bpy.data.meshes.remove(t)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(nd.name, me); exp.objects.link(o); nd.obj = o
        me.color_attributes.active_color_name = "Col"; me.color_attributes.render_color_index = 0
    for nd in Node.all:
        nd.obj.parent = nd.parent.obj if nd.parent else root
        rel = nd.pivot - (nd.parent.pivot if nd.parent else Vector())
        nd.obj.location = (C @ rel.to_4d()).to_3d()
    for mk in Marker.all:
        e = bpy.data.objects.new(mk.name, None); e.empty_display_size = .1; exp.objects.link(e)
        e.parent = mk.parent.obj if mk.parent else root
        e.location = (C @ (mk.at - (mk.parent.pivot if mk.parent else Vector())).to_4d()).to_3d()
    bpy.context.view_layer.update()
    if ao: bake_ao([n.obj for n in Node.all])
    for nd in Node.all:
        w = nd.obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 60
    if animate: animate({n.name: n.obj for n in Node.all})
    if save_blend: bpy.ops.wm.save_as_mainfile(filepath=f"{BLEND}/{asset}.blend", compress=True)
    export(asset, [root] + list(exp.objects))


def key_loop(obj, clip, frames, fn):
    """Bake fn(t in 0..1) -> dict(loc=game offset, rot=game euler deg, scale) onto an NLA strip. Last frame equals the first."""
    base = obj.location.copy(); obj.rotation_mode = "QUATERNION"; prev = None
    ad = obj.animation_data_create(); act = bpy.data.actions.new(f"{clip}_{obj.name}"); ad.action = act
    for f in range(frames + 1):
        d = fn(f / frames); path = d.keys()
        if "loc" in d: obj.location = base + (C @ Vector(d["loc"]).to_4d()).to_3d(); obj.keyframe_insert("location", frame=f)
        if "rot" in d:
            q = (C @ rot(d["rot"]) @ C.inverted()).to_quaternion()
            if prev and prev.dot(q) < 0: q.negate()
            prev = q.copy(); obj.rotation_quaternion = q; obj.keyframe_insert("rotation_quaternion", frame=f)
        if "scale" in d: s = d["scale"]; obj.scale = (s[0], s[2], s[1]); obj.keyframe_insert("scale", frame=f)
    push(obj, clip, act)
    obj.location = base; obj.rotation_quaternion = (1, 0, 0, 0); obj.scale = (1, 1, 1)


def push(obj, clip, act):
    ad = obj.animation_data; tr = ad.nla_tracks.new(); tr.name = clip; st = tr.strips.new(clip, 0, act); st.name = clip
    ad.action = None


def export(asset, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    path = f"{RUNTIME}/{asset}.glb"; os.makedirs(RUNTIME, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
        export_normals=True, export_tangents=True, export_texcoords=True, export_vertex_color="ACTIVE",
        export_image_format="NONE", export_cameras=False, export_lights=False,
        export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
        export_optimize_animation_size=True, export_skins=True, export_def_bones=False)
    patch(path)


def patch(path):
    """Point every GLB at the shared texture files so nothing is embedded twice."""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + n]); rest = b[20 + n:]
    used = {MATERIALS[m["name"]]["tex"] for m in g.get("materials", [])}
    g["images"], g["textures"], idx = [], [], {}
    g["samplers"] = [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]
    for s in sorted(used):
        for m in ("albedo", "orm", "normal"):
            idx[s, m] = len(g["textures"]); g["textures"].append(dict(sampler=0, source=len(g["images"])))
            g["images"].append(dict(uri=f"textures/{s}_{m}.png", name=f"{s}_{m}"))
    ext = set(g.get("extensionsUsed", []))
    for i, m in enumerate(g["materials"]):
        s = MATERIALS[m["name"]]; t = s["tex"]
        nm = dict(name=m["name"], pbrMetallicRoughness=dict(
            baseColorTexture=dict(index=idx[t, "albedo"]), metallicRoughnessTexture=dict(index=idx[t, "orm"]),
            metallicFactor=s["metallicFactor"], roughnessFactor=s["roughnessFactor"]),
            normalTexture=dict(index=idx[t, "normal"], scale=.8), occlusionTexture=dict(index=idx[t, "orm"]))
        if "emissive" in s:
            nm["emissiveFactor"] = s["emissive"]; nm["extensions"] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=s["strength"]))
            ext.add("KHR_materials_emissive_strength")
        if s.get("unlit"): nm.setdefault("extensions", {})["KHR_materials_unlit"] = {}; ext.add("KHR_materials_unlit")
        g["materials"][i] = nm
    if ext: g["extensionsUsed"] = sorted(ext)
    j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    out = struct.pack("<I4s", len(j), b"JSON") + j + rest
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + len(out)) + out)
    report(path, g)


def report(path, g):
    acc = g["accessors"]; tris = 0; prims = 0; lo = [1e9] * 3; hi = [-1e9] * 3
    for m in g["meshes"]:
        for p in m["primitives"]:
            tris += acc[p["indices"]]["count"] // 3; prims += 1
    print(f"REPORT {os.path.basename(path)} tris={tris} surfaces={prims} meshes={len(g['meshes'])} anims={[a['name'] for a in g.get('animations', [])]} bytes={os.path.getsize(path)}")
