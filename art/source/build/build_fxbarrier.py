"""Rock barrier for the shaft_unlock effect: interlocking slabs that close the 10 x 4 m shaft opening. One node per slab, pivot at its centre.

Vertex colour is data, not paint: r = value of the stone, g = joint mask (1 deep in the joint, 0 on the face), b = random per slab.
shaft_unlock.gd merges the slabs into one draw. python3 build_fxbarrier.py
"""
from areakit import *

begin(91)
X0, X1, Y0, Y1, BACK, DEEP = -5.03, 5.03, -.03, 4.0, 1.24, 1.46
SEEDS = [(.25, 1.75), (-1.25, 3.25), (.95, 3.35), (1.75, 2.05), (2.05, .45), (-.35, .45), (-1.45, 1.75), (-2.75, 2.85), (-2.45, .55), (-3.75, 3.55), (-3.95, 1.55), (-4.75, .45), (2.65, 3.55), (3.25, 1.25), (4.55, 2.65), (4.25, .35)]
SKEW = Matrix(((1, .42), (-.12, 1.25)))      # cells are cut in a sheared space, so the joints run aslant like split bedrock instead of a honeycomb


def cut(poly, p, n):
    """Keep the part of a convex polygon where (v - p) . n <= 0."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = (a - p).dot(n), (b - p).dot(n)
        if da <= 0: out.append(a)
        if da * db < 0: out.append(a.lerp(b, da / (da - db)))
    return out


def cell(i):
    s = SKEW @ Vector(SEEDS[i]); poly = [SKEW @ Vector(v) for v in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))]
    for j, o in enumerate(SEEDS):
        if j != i: o = SKEW @ Vector(o); poly = cut(poly, (s + o) / 2, o - s)
    return [SKEW.inverted() @ v for v in poly]


wob = []
def shared(v, amount):
    """Joint corners and kinks move the same way for every slab that shares them, so the joints stay closed."""
    for k, w in wob:
        if (k - v).length < .02: return w.copy()
    w = v + Vector((NOISE.uniform(-1, 1), NOISE.uniform(-1, 1))) * amount
    if v.x < X0 + .01 or v.x > X1 - .01: w.x = v.x
    if v.y < Y0 + .01 or v.y > Y1 - .01: w.y = v.y
    wob.append((v.copy(), w)); return w.copy()
def border(a, b): return any(abs(a[k] - e) < .01 and abs(b[k] - e) < .01 for k, e in ((0, X0), (0, X1), (1, Y0), (1, Y1)))
def outline(i):
    """Slab outline with a kink in every long joint: neighbours lock into each other."""
    c = cell(i); out = []
    for a, b in zip(c, c[1:] + c[:1]):
        out.append(shared(a, .06))
        if (a - b).length > .75 and not border(a, b): out.append(shared((a + b) / 2, .15))
    return out


for i in range(len(SEEDS)):
    P = outline(i); m = len(P); c = sum(P, Vector((0, 0))) / m; rmin = min((p - c).length for p in P)
    tone = NOISE.uniform(.80, 1.12); tag = NOISE.random(); bulge = NOISE.uniform(.02, .10); lean = Vector((NOISE.uniform(-.10, .10), NOISE.uniform(-.12, .06)))
    def inset(d):
        out = []
        for p in P:
            q = p.lerp(c, d / rmin)
            if p.x < X0 + .01 or p.x > X1 - .01: q.x = p.x
            if p.y < Y0 + .01 or p.y > Y1 - .01: q.y = p.y
            out.append(q)
        return out
    def face_z(p, z):
        if z > 1.50: z = max(1.485, z + lean.dot(p - c))
        return min(z, 1.495) if p.y > 3.62 else z      # stays behind the turf that hangs over the opening
    bm = bmesh.new(); rings = []
    for pts, z, g in ((P, lambda: BACK, 1.0), (P, lambda: DEEP, 1.0), (inset(.028), lambda: 1.56 + bulge * .5, .30), (inset(.20), lambda: 1.63 + bulge + NOISE.uniform(-.06, .07), 0.0)):
        rings.append([(bm.verts.new((p.x, p.y, face_z(p, z()))), g) for p in pts])
    mask = {v: g for r in rings for v, g in r}
    for a, b in zip(rings, rings[1:]):
        for k in range(m): bm.faces.new((a[k][0], a[(k + 1) % m][0], b[(k + 1) % m][0], b[k][0]))
    off = c + Vector((NOISE.uniform(-.3, .3), NOISE.uniform(-.2, .2))) * rmin; top = bm.verts.new((off.x, off.y, face_z(off, 1.66 + bulge + NOISE.uniform(.03, .14)))); mask[top] = 0.0
    for k in range(m): bm.faces.new((rings[3][k][0], rings[3][(k + 1) % m][0], top))
    bm.faces.new([v for v, _ in rings[0]][::-1])
    bm.verts.index_update(); glow = {tuple(round(x, 4) for x in v.co): g for v, g in mask.items()}
    n = Node(f"Slab{i:02d}", (c.x, c.y, 1.5)); n.mesh(bm, "Rock", "rock", (1, 1, 1), smooth=False, jitter=0, label="slab")
    me = n.parts[-1].data; col = me.color_attributes["Col"].data; back = C.inverted()
    for f in me.polygons:
        q = tone * NOISE.uniform(.86, 1.10)
        for li in f.loop_indices:
            p = (back @ me.vertices[me.loops[li].vertex_index].co) + n.pivot; col[li].color = (min(1, q * .8), glow[tuple(round(x, 4) for x in p)], tag, 1)
finalize("fx_barrier", ao=False)
