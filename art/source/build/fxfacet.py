"""Hero meshes for the discovery effects (build_fxgems.py, build_fxartifacts.py). One surface each, drawn by rare_find_hero.gdshader.

Every loop stores its distance in metres to the hard edges of its face (UV and UV2, 1.0 = no hard edge), so the shader can draw
crisp bright facet edges at any size without extra triangles. Vertex colour is the base colour; its alpha picks the surface:
0 stone, 1/3 metal, 2/3 glowing, 1 gem. Kit primitives work as usual: Rock/Timber = stone, Iron = metal, Crystal = glowing, Ore = gem.
"""
import areakit
from areakit import *

KIND = {"Rock": 0.0, "Timber": 0.0, "Iron": 1 / 3, "Crystal": 2 / 3, "Ore": 1.0}


class F(Node):
    hard = 24.0

    def mesh(self, bm, mat, strip, tint, r=(0, 0, 0), at=(0, 0, 0), smooth=True, axis=None, jitter=.05, label="part", sharp=50, tintfn=None, vfn=None, dens=1, wind=True, hard=None, **_):
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        if wind: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        edge = {e: len(e.link_faces) != 2 or math.degrees(e.calc_face_angle(0)) > (hard or self.hard) for e in bm.edges}
        pairs = {frozenset(v.index for v in e.verts) for e in edge if edge[e]} if not bm.verts.index_update() else 0
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        uv = bm.loops.layers.uv.new("UVMap"); uv2 = bm.loops.layers.uv.new("UV2"); col = bm.loops.layers.float_color.new("Col")
        tint = C3(tint); k = 1 + NOISE.uniform(-jitter, jitter); tint = tuple(min(1, c * k) for c in tint); place = self.base @ Matrix.Translation(at) @ rot(r); scale = place.to_scale().x
        for f in bm.faces:
            f.smooth = smooth; L = list(f.loops)
            t = tintfn(place @ f.calc_center_median(), (place.to_3x3() @ f.normal).normalized()) if tintfn else tint
            for l in L:
                d = [1.0] * 4
                for i, q in enumerate(L):
                    a, b = q.vert, q.link_loop_next.vert
                    if frozenset((a.index, b.index)) not in pairs: continue
                    e = b.co - a.co; d[i] = min(1, (l.vert.co - a.co).cross(e).length / max(e.length, 1e-6) * scale)
                l[uv].uv = (d[0], 1 - d[1]); l[uv2].uv = (d[2], 1 - d[3])
                c = vfn(place @ l.vert.co, t) if vfn else t; l[col] = (*[max(0, min(1, x)) for x in c], KIND[mat])
        if smooth:
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp): e.smooth = False
        bm.transform(place); self._commit(bm, "Paint", label)

    def rock(self, size, at, tint="slate", **k): super().rock(size, at, C3(tint), **k)

    def dome(self, outline, levels, at, mat="Ore", tint="white", r=(0, 0, 0), back=.0, smooth=False, **k):
        """Raised shape facing +Z. levels = [(scale, z), ...] from the rim inwards; the last one is closed with a face, or an apex when its scale is 0."""
        bm = bmesh.new(); c = Vector((sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline), 0)); rings = []; n = len(outline); levels = ([(1, levels[0][1] - back)] if back else []) + list(levels)
        for s, z in levels:
            if s < 1e-4: rings.append([bm.verts.new((c.x, c.y, z))]); continue
            rings.append([bm.verts.new((c.x + (x - c.x) * s, c.y + (y - c.y) * s, z)) for x, y in outline])
        bm.faces.new(rings[0][::-1])
        for A, B in zip(rings, rings[1:]):
            for i in range(n):
                f = list(dict.fromkeys([A[i], A[(i + 1) % n], B[(i + 1) % n if len(B) > 1 else 0], B[i % len(B)]])); bm.faces.new(f)
        if len(rings[-1]) > 2: bm.faces.new(rings[-1])
        self.mesh(bm, mat, "plain", tint, r, at, smooth=smooth, label="dome", **k)

    def gem(self, base, tip, rad, c0, c1, sides=6, mat="Ore", point=.3, foot=.8, turn=0, j=.10, r2=None):
        """Pointed prism running from colour c0 to c1."""
        a, b = Vector(base), Vector(tip); v = b - a; L = v.length; q = Vector((0, 1, 0)).rotation_difference(v); u = v.normalized(); c0, c1 = C3(c0), C3(c1)
        self._oriented(q, (a + b) / 2, lambda m: m.lathe([(rad * foot, -L / 2), (rad if r2 is None else r2, L * (.5 - point)), (0, L / 2)], (0, 0, 0), sides, mat, tint=c0, r=(0, turn, 0), caps=False, smooth=False, jitter=0,
            vfn=lambda p, t: mixc(c0, c1, (p - a).dot(u) / L), tintfn=lambda c, n: c0))


def bake(objs, strength=.8, dist=.16):
    """Kit corner AO, keeping the surface kind in alpha and leaving glowing faces alone."""
    keep = [[tuple(c.color) for c in o.data.color_attributes["Col"].data] for o in objs]
    areakit._ao(objs, dist=dist, strength=strength)
    for o, old in zip(objs, keep):
        for c, k in zip(o.data.color_attributes["Col"].data, old): c.color = k if .5 < k[3] < .8 else (*c.color[:3], k[3])


def write(asset, ao=0.0):
    kit.bake_ao = lambda objs: bake(objs, ao)
    for n in Node.all: n.tris = sum(sum(len(f.vertices) - 2 for f in p.data.polygons) for p in n.parts); print(n.name, n.tris)
    finalize(asset, ao=ao > 0)
