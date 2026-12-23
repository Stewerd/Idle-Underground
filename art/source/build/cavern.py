"""Deep cavern seen through the broken tunnel wall. Shared by build_shaft.py (static scenery) and build_vista.py (moving water).

The game camera is orthographic, pitched .15 and yawed .06 rad. Positions here are given as they appear on
the tunnel back wall: V(xa, ya, z) moves a point back to depth z without shifting it on screen.
"""
from props import *

rc = random.Random(77)
FOCUS = Vector((.72, 1.62))             # brightest mist, centred in the main breach
SIDE = Vector((-1.55, 1.78))
MIST, TEAL, DEEP, NIGHT = hexc("b9f7e6"), hexc("2f9aa0"), hexc("1f4a78"), hexc("1b1c40")
CYAN, VIOLET, WARM = hexc("6ff5e6"), hexc("b48cff"), hexc("ffb066")


def mixc(a, b, t): t = max(0, min(1, t)); return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
def V(xa, ya, z): return Vector((xa + .06 * z, ya + .1511 * z, z))
def seen(p): return Vector((p.x - .06 * p.z, p.y - .1511 * p.z))


def air(q):
    """Painted luminance of the cavern air at a screen point."""
    d = (Vector((q.x, (q.y - FOCUS.y) * 1.15 + FOCUS.y)) - FOCUS).length
    c = mixc(MIST, TEAL, min(1, d / .62)); c = mixc(c, DEEP, (d - .5) / .95); c = mixc(c, NIGHT, (d - 1.15) / 1.7)
    e = (q - SIDE).length; c = mixc(c, mixc(MIST, TEAL, .55), .85 * max(0, 1 - e / 1.0) ** 1.3)      # second pool of light behind the lagging
    return c


def painter(base, haze, glow=(), under=0.0):
    """Unlit shading: cool key from the misty focus, haze by depth, coloured spill from nearby glow points."""
    base = hexc(base) if isinstance(base, str) else base
    def fn(c, n):
        q = seen(c); to = (FOCUS - q); to = to.normalized() if to.length > 1e-3 else Vector((0, 1))
        k = .34 + .30 * max(0, n.y) + .42 * max(0, n.x * to.x + n.y * to.y) + .10 * max(0, n.z) + rc.uniform(-.03, .03) + under * max(0, -n.y)
        col = [b * k for b in base]
        for p, hue, reach in glow:
            f = max(0, 1 - (c - p).length / reach) ** 2 * (.45 + .55 * max(0, n.dot((p - c).normalized())))
            col = [col[i] + hue[i] * f * .9 for i in range(3)]
        return mixc(tuple(min(1, v) for v in col), air(q), haze)
    return fn


P = dict(mat="Paint", strip="plain", smooth=False)


def spike(n, xa, ya, z, h, w, base, haze, down=True, glow=(), sides=6):
    """Stalactite (down) or stalagmite with two waists, leaning a touch."""
    s = -1 if down else 1; prof = [(w, 0), (w * .62, h * .28), (w * .40, h * .55), (w * .16, h * .82), (0, h)]
    n.lathe([(r * rc.uniform(.85, 1.15) if r else 0, y) for r, y in prof], V(xa, ya, z), sides, tint="slate", caps=False, tintfn=painter(base, haze, glow),
            r=((180 if down else 0) + rc.uniform(-4, 4), rc.uniform(0, 60), rc.uniform(-4, 4)), **P)


def crystal(n, xa, ya, z, h, w, hue, lean, tw=0):
    """Self-lit prism: pale tip, saturated root, facets separated by value."""
    hue = Vector(hue); p = V(xa, ya, z)
    def fn(c, nn):
        k = .50 + .28 * nn.x + .30 * nn.y + .18 * nn.z + rc.uniform(-.06, .06); t = max(0, min(1, (c - p).length / h))
        v = hue * (.35 + .75 * max(0, k)) + Vector((1, 1, 1)) * (.42 * t * t * max(0, k + .2)); return tuple(min(1, a) for a in v)
    n.lathe([(w * .75, -h * .06), (w, h * .22), (w * .8, h * .76), (0, h)], p, 5, tint="white", r=(rc.uniform(-8, 14), tw or rc.uniform(0, 72), lean), caps=False, tintfn=fn, **P)


def cluster(n, xa, ya, z, s, hue, count=5):
    for i in range(count):
        a = (i - (count - 1) / 2) / max(1, count / 2); crystal(n, xa + a * s * .34, ya, z + rc.uniform(-.06, .06), s * (1.05 - .6 * abs(a)) * rc.uniform(.85, 1.1), s * rc.uniform(.10, .15), hue, -a * 38 + rc.uniform(-5, 5))


def shroom(n, xa, ya, z, h, w, hue, haze=0.0, sides=9, **place):
    """Luminous mushroom: dark dome with bright rim and gills."""
    p = V(xa, ya, z) if not place.get("raw") else Vector((xa, ya, z)); hue = tuple(hue); mist = air(seen(p)) if not place.get("raw") else NIGHT; lean = rc.uniform(-7, 7)
    def stem(c, nn): t = max(0, min(1, (c.y - p.y) / h)); return mixc(tuple(v * (.10 + .55 * t * t) * (1 + .3 * nn.x) for v in hue), mist, haze)
    def cap(c, nn):
        if nn.y < -.1: return mixc(tuple(min(1, v * 1.15 + .08) for v in hue), mist, haze * .6)
        k = .18 + .30 * max(0, nn.x) + .26 * max(0, nn.y) + rc.uniform(-.02, .05) + .32 * max(0, 1 - nn.y * 1.25); return mixc(tuple(min(1, v * k + .02) for v in hue), mist, haze)
    n.lathe([(w * .16, 0), (w * .09, h * .45), (w * .12, h * .86)], p, 5, tint="white", r=(0, rc.uniform(0, 60), lean), caps=False, tintfn=stem, **P)
    n.lathe([(w * .10, h * .84), (w * .47, h * .80), (w * .5, h * .85), (w * .40, h * 1.02), (w * .22, h * 1.13), (0, h * 1.17)], p, sides, tint="white", r=(0, rc.uniform(0, 40), lean), caps=False, tintfn=cap, **P)


def paint_sheet(n, fn, nu, nv, col):
    """Smooth painted surface with per-corner colour."""
    bm = bmesh.new(); W = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    uv = bm.loops.layers.uv.new("UVMap"); cl = bm.loops.layers.float_color.new("Col"); y0, h = STRIPS["plain"][0], STRIPS["plain"][1]
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((W[i][j], W[i + 1][j], W[i + 1][j + 1], W[i][j + 1])); f.smooth = True
            for l in f.loops: l[uv].uv = (l.vert.co.x * .125, 1 - (y0 + h * .5) / 1024); l[cl] = (*col(l.vert.co), 1)
    n._commit(bm, "Paint", "painted")


def terrace(n, xa0, xa1, ya, z, drop, base, haze, glow=(), steps=8, lip=.05):
    """Broken shelf with a lit top edge, running from xa0 to xa1 at screen height ya."""
    top = [ya + rc.uniform(-lip, lip) for _ in range(steps + 1)]
    pts = [(xa0 + (xa1 - xa0) * i / steps, top[i]) for i in range(steps + 1)]
    fn = painter(base, haze, glow)
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        for y0, y1, z0, z1 in ((0, -.10, .22, .30), (-.10, -drop * .5, .30, .16), (-drop * .5, -drop, .16, .24)):
            n.poly([V(a, ha + y0, z + z0), V(b, hb + y0, z + z0), V(b, hb + y1, z + z1), V(a, ha + y1, z + z1)], [(3, 2, 1, 0)], tint="slate", tintfn=fn, **P)
        n.poly([V(a, ha, z + .22), V(b, hb, z + .22), V(b, hb + .06, z - .2), V(a, ha + .06, z - .2)], [(0, 1, 2, 3)], tint="slate", tintfn=lambda c, nn: mixc(fn(c, Vector((0, 1, 0))), MIST, .18), **P)


BRIDGE = [(-.40 + 2.25 * t, 1.22 + .10 * t - .30 * (1 - (2 * t - 1) ** 2) * .62) for t in [i / 20 for i in range(21)]]
LAKE = (-1.9, 3.4, .30, .86)            # xa0, xa1, near ya, far ya
FALL = (.98, .80, 2.52)                 # xa, foot, lip
BRIDGE_LAMPS = [3, 8, 13, 18]


def build(n):
    # luminous air, then silhouettes from far to near
    paint_sheet(n, lambda u, v: V(-3.0 + 6.6 * u, -.1 + 3.6 * v, -4.95), 30, 18, lambda c: air(seen(c)))
    for xa, w, haze in ((-1.35, .30, .52), (-.12, .20, .62), (1.72, .26, .58), (2.52, .30, .46)):              # far columns
        n.lathe([(w * 1.5, 0), (w * .8, .5), (w * .52, 1.2), (w * .62, 1.9), (w * 1.5, 2.7)], V(xa, .5, -4.75), 7, tint="slate", caps=False, tintfn=painter("2d5676", haze - .10), r=(0, rc.uniform(0, 50), rc.uniform(-3, 3)), **P)
    for i in range(16): spike(n, -2.7 + i * .38 + rc.uniform(-.1, .1), 2.95, -4.6, rc.uniform(.5, 1.05) * (.7 if abs(i * .38 - 3.4) < .5 else 1), rc.uniform(.07, .14), "274e6e", .36)
    # ruins on the far shore: steps, columns and a broken arch
    f = painter("2f6f80", .26)
    for i in range(3): n.box((.62 - .12 * i, .05, .1), V(.25, .92 + .05 * i, -4.6 + .02 * i), tint="stone", bevel=0, tintfn=f, **P)
    for x, h in ((.05, .46), (.18, .46), (.33, .30), (.45, .40)): n.box((.055, h, .06), V(x, 1.05 + h / 2, -4.55), tint="stone", bevel=0, tintfn=f, **P)
    n.box((.24, .06, .08), V(.115, 1.53, -4.55), tint="stone", bevel=0, tintfn=f, **P); n.box((.16, .05, .08), V(.40, 1.27, -4.53), tint="stone", bevel=0, tintfn=f, r=(0, 0, -21), **P)
    # lake: painted reflection of the mist and the falls
    def lake(c):
        q = seen(c); d = abs(q.x - FOCUS.x); r = math.exp(-d * 2.6); w = .5 + .5 * math.sin(q.y * 70 + math.sin(q.x * 9) * 1.6)
        return mixc(mixc(NIGHT, TEAL, .42 - .10 * d), MIST, min(1, r * (.40 + .45 * w)))
    paint_sheet(n, lambda u, v: V(LAKE[0] + (LAKE[1] - LAKE[0]) * u, LAKE[2] + (LAKE[3] - LAKE[2]) * v, -3.7 - .9 * v), 36, 9, lake)
    # cliffs framing the falls
    fall = (V(FALL[0], 1.3, -4.3), CYAN, 1.0)
    for xa, ya, sx, sy, h in ((1.42, 2.05, .62, 1.5, .30), (1.36, 1.05, .55, .8, .28), (.60, 2.62, .5, .55, .36), (1.95, 1.5, .8, 1.5, .24), (1.02, 2.80, .7, .40, .34)):
        n.rock((sx, sy, .4), V(xa, ya, -4.35), mat="Paint", strip="plain", blocky=True, r=(0, 0, rc.uniform(-7, 7)), tintfn=painter("2b5470", h, [fall]))
    paint_sheet(n, lambda u, v: V(FALL[0] + (u - .5) * (.20 - .06 * v), FALL[1] + (FALL[2] - FALL[1]) * v, -4.30 + .04 * math.sin(v * 9)), 3, 8, lambda c: mixc(hexc("8ff0e4"), MIST, .5))
    # stranded steam digger on the left shore, one window still lit
    d = painter("35506a", .06); lamp = V(-1.66, 1.48, -3.55); dg = painter("4a5a68", .05, [(lamp, WARM, .5)])
    n.box((.62, .13, .2), V(-1.72, 1.09, -3.7), tint="iron", bevel=0, tintfn=d, **P)
    for x in (-1.96, -1.72, -1.48): n.cyl(.085, .1, V(x, 1.03, -3.6), n=8, mat="Paint", strip="plain", tint="iron", r=(90, 0, 0), smooth=False, tintfn=d)
    n.box((.40, .34, .2), V(-1.80, 1.32, -3.7), tint="iron", bevel=0, tintfn=dg, **P); n.box((.46, .04, .24), V(-1.80, 1.51, -3.7), tint="iron", bevel=0, tintfn=dg, r=(0, 0, 4), **P)
    n.box((.12, .12, .02), V(-1.70, 1.35, -3.58), tint="glow", bevel=0, tintfn=lambda c, nn: hexc("ffcf8a"), **P)
    n.cyl(.045, .30, V(-1.95, 1.65, -3.7), n=6, mat="Paint", strip="plain", tint="iron", smooth=False, tintfn=d, r2=.06)
    for a, b, w in (((-1.58, 1.21), (-1.20, 1.93), .06), ((-1.20, 1.93), (-.98, 1.51), .05), ((-1.62, 1.47), (-1.20, 1.93), .018)): n.beam(V(*a, -3.65), V(*b, -3.65), w, tint="iron", bevel=0, tintfn=d, mat="Paint", strip="plain", smooth=False)
    n.extrude([(-.10, .06), (.08, .10), (.10, -.06), (.02, -.03), (-.02, -.13), (-.06, -.03), (-.12, -.09)], .12, V(-.97, 1.45, -3.65), "Paint", "plain", "iron", smooth=False, tintfn=d)
    # shores
    g1 = [(V(-1.0, 1.25, -3.4), CYAN, .8)]; g2 = [(V(1.75, .85, -3.3), VIOLET, .8), fall]
    terrace(n, -2.9, -.62, .97, -3.75, 1.2, "2a4a63", .10, g1, 9); terrace(n, 1.30, 3.7, .80, -3.75, 1.1, "2b4866", .10, g2, 9)
    for xa, ya, s in ((-.72, .52, .26), (-.42, .40, .16), (1.28, .58, .22), (1.05, .40, .12), (.02, .38, .10)): n.rock((s * 1.5, s, s), V(xa, ya, -3.5), mat="Paint", strip="plain", n=11, tintfn=painter("2a4a63", .08, g1 + g2))
    # rope bridge with warm lanterns between two spurs
    z = -3.15; wood = painter("7a5c4a", .10, [(V(*(Vector(BRIDGE[i]) + Vector((0, .13))), z), WARM, .32) for i in BRIDGE_LAMPS])
    for (x0, y0), (x1, y1) in zip(BRIDGE, BRIDGE[1:]):
        n.box((.085, .022, .16), V((x0 + x1) / 2, (y0 + y1) / 2, z), tint="ochre", bevel=0, r=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0)) + rc.uniform(-5, 5)), tintfn=wood, **P)
    for i in range(0, 20, 2):
        a, b = BRIDGE[i], BRIDGE[i + 2]; n.rod(V(a[0], a[1] + .17, z), V(b[0], b[1] + .17, z), .008, 3, mat="Paint", strip="plain", tint="ochre", smooth=False, caps=False, tintfn=wood)
        n.rod(V(a[0], a[1], z), V(a[0], a[1] + .17, z), .006, 3, mat="Paint", strip="plain", tint="ochre", smooth=False, caps=False, tintfn=wood)
    for i in BRIDGE_LAMPS: x, y = BRIDGE[i]; n.lathe([(0, -.045), (.026, -.02), (.026, .025), (0, .05)], V(x, y + .13, z + .06), 5, tint="glow", tintfn=lambda c, nn: hexc("ffd592"), **P)
    for xa, ya, sx, sy in ((-.62, .82, .55, .95), (2.08, 1.02, .55, .85)): n.rock((sx, sy, .4), V(xa, ya, z - .05), mat="Paint", strip="plain", blocky=True, tintfn=painter("263f5a", .05, g1 + g2))
    # glow gardens
    cluster(n, 1.62, .98, -2.95, .52, VIOLET, 5); cluster(n, 1.20, .50, -2.9, .30, CYAN, 4); cluster(n, -.28, .42, -2.9, .26, CYAN, 3); cluster(n, 2.75, 1.60, -3.2, .42, VIOLET, 4); cluster(n, -2.40, 1.0, -3.0, .5, VIOLET, 5)
    for xa, ya, h, w in ((-1.06, .82, .62, .50), (-1.34, .80, .40, .32), (-.74, .60, .46, .34), (-2.22, .90, .62, .44), (2.42, 1.62, .50, .36)): shroom(n, xa, ya, -3.0, h, w, CYAN if xa != -1.34 else VIOLET, .06)
    # near silhouettes frame every breach
    for xa, h, w in ((-2.55, .8, .16), (-2.12, .5, .12), (-1.72, .95, .17), (-1.30, .55, .11), (-.92, .8, .15), (-.35, .62, .14), (-.05, 1.0, .17), (.28, .5, .10), (.66, .34, .08), (1.02, .46, .09), (1.32, .92, .16), (1.62, .7, .15), (2.15, .62, .12), (2.45, .4, .08), (2.72, .72, .12), (3.05, .6, .14)):
        spike(n, xa, 2.92, -2.35, h, w, "1d2a47", .05)
    for xa, h, w in ((-2.5, .7, .2), (-.45, .55, .16), (1.52, .55, .17), (3.0, .9, .2)): spike(n, xa, .25, -2.4, h, w, "1d2a47", .03, down=False)
