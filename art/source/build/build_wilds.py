"""Widescreen country on both sides of the headquarters, x +-5 to +-20, ground y 0. Left: mill, lake and dock.
Right: windmill, camp, ancient tree, standing stones, old mine trestle. Falls sits far back between the peaks.
Animated nodes share the clip Life. Water surfaces use the Water material and are animated by atmosphere.gd.
"""
from props import *

reset(31)
rnd = random.Random(5); W = Node("Wilds")


def mix(a, b, t): t = max(0, min(1, t)); return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
def sm(a, b, x): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def shade(c, n, k=.05): q = .84 + .16 * n.y + rnd.uniform(-k, k); return tuple(min(1, max(0, v * q)) for v in c)
def wob(x, z): return math.sin(x * 1.3 + z) * .5 + math.sin(x * .57 - z * 1.7 + 2) * .5
GOLD, CORAL, MEADOW, MOSS = hexc("c9a24e"), hexc("d9704a"), hexc("8fae55"), hexc("4f7a4c")


# --- Terrain ---------------------------------------------------------------------------------------------
LAKE = (-11.6, -1.5, 3.7, 1.55)          # centre x, z, radii
def lake(x, z): return ((x - LAKE[0]) / LAKE[2]) ** 2 + ((z - LAKE[1]) / LAKE[3]) ** 2
def height(x, z):
    back = sm(.1, -5.5, z); a = abs(x)
    if x < 0:
        h = .06 + back * (1.0 + .55 * wob(x * .8, z)) + 1.0 * sm(15.2, 18.5, a) * sm(1.2, -2, z)
        h *= sm(4.9, 6.2, a) * .85 + .15; return h * sm(.98, 1.75, lake(x, z)) + .015
    step = sum(.42 * sm(q - .28, q + .02, -z + .30 * wob(x * .7, 3)) for q in (1.2, 2.4, 3.6))      # terraced meadow
    h = .05 + step * sm(5.0, 7.0, a) + .25 * back * wob(x, z) + .8 * sm(12.6, 15.5, a) * sm(.6, -1.6, z)
    return max(.015, h)
def path(x, z): return abs(z - (.62 + .28 * math.sin(x * .9))) < .24
for x0, x1, nu, z0 in ((-20.5, -5.0, 46, 1.5), (5.0, 20.5, 46, 1.5), (-5.0, 5.0, 18, -1.56)):     # the last strip closes the view behind the town
    def f(u, v, x0=x0, x1=x1, z0=z0):
        x = x0 + (x1 - x0) * u; z = z0 - (z0 + 5.9) * v; e = 0 < u < 1 and 0 < v < 1
        return (x + (rnd.uniform(-.07, .07) if e else 0), .012 if v == 0 and z0 > 0 else height(x, z) + (rnd.uniform(-.02, .03) if e else 0), z + (rnd.uniform(-.06, .06) if e else 0))
    def t(c, n):
        g = mix(MOSS, MEADOW, .5 + .5 * wob(c.x * 1.7, c.z * 2)); g = mix(g, GOLD, .75 * sm(.15, .9, wob(c.x * .9 + 4, c.z * 1.4)))
        if path(c.x, c.z): g = hexc("c49a6a")
        if c.x < 0 and lake(c.x, c.z) < 1.30: g = hexc("a98a68")
        if n.y < .74 and c.x > 0: g = mix(g, hexc("8a6f52"), .6)
        return shade(g, n)
    W.grid(f, nu, 15 if z0 > 0 else 6, t, label="land")


# --- Plants ------------------------------------------------------------------------------------------------
def conifer(x, z, h, tint=None, y=None):
    y = height(x, z) if y is None else y; tint = tint or rnd.choice(("leaf", "leaf_dark", "grass_dark")); base = PAL[tint]
    W.cyl(h * .035, h * .24, (x, y + h * .10, z), n=5, mat="Timber", strip="beam", tint="leather", r2=h * .025, caps=False)
    T = 4 if h > 1.1 else 3
    for i in range(T):
        q = h * (.225 * (1 - i / T) + .05); y0 = y + h * (.13 + .62 * i / T); S = 8; a0 = rnd.uniform(0, 6)
        vs = [(0, h * (.62 / T + .20), 0)] + [(math.cos(a0 + math.tau * k / S) * q * (1.12 if k % 2 else .74), -h * .035 * (k % 2), math.sin(a0 + math.tau * k / S) * q * (1.12 if k % 2 else .74)) for k in range(S)]
        W.poly(vs, [(0, 1 + (k + 1) % S, 1 + k) for k in range(S)], "Timber", "plain", mix(base, hexc("ffcf8a"), .05 + .10 * i / T), at=(x, y0, z), smooth=False)


def broadleaf(x, z, h, cols, y=None, lean=0, blobs=9, girth=1.0):
    y = height(x, z) if y is None else y; w = h * .055 * girth
    top = Vector((x + lean, y + h * .55, z)); W.rod((x, y - .05, z), top, w, 7, r2=w * .62, mat="Timber", strip="beam", tint="leather")
    for k in range(blobs):
        a = math.tau * k / blobs + rnd.uniform(-.3, .3); q = h * .25 * (1 if k % 3 else .45); c = top + Vector((math.cos(a) * q, h * rnd.uniform(.0, .34), math.sin(a) * q * .7))
        if k % 2 == 0: W.rod(top - Vector((0, h * .10, 0)), c, w * .42, 5, r2=w * .2, mat="Timber", strip="beam", tint="leather", caps=False)
        s = h * rnd.uniform(.25, .36); col = PAL[cols[k % len(cols)]] if isinstance(cols[0], str) else cols[k % len(cols)]
        W.rock((s * 1.25, s * .86, s), c, col, n=17, mat="Timber", strip="plain")


def reeds(x, z, n=5):
    for i in range(n):
        a = x + rnd.uniform(-.16, .16); h = rnd.uniform(.22, .42); W.rod((a, .02, z), (a + rnd.uniform(-.06, .06), h, z), .010, 3, r2=.004, mat="Timber", strip="plain", tint="grass", caps=False)
        if i % 2: W.cyl(.018, .09, (a, h, z), n=5, mat="Timber", strip="plain", tint="leather", caps=False)
def boulder(x, z, s, t="stone_dark", y=None): W.rock((s * 1.3, s, s), (x, (height(x, z) if y is None else y) + s * .25, z), t, blocky=rnd.random() < .5, n=15, r=(0, rnd.uniform(0, 90), 0))
def post(x, z):
    y = height(x, z); W.box((.05, .95, .05), (x, y + .47, z), tint="ochre_dark", axis=1, bevel=0); W.box((.22, .04, .04), (x + .08, y + .92, z), tint="ochre_dark", bevel=0); lantern(W, (x + .16, y + .74, z), .95, .04); GLOWS.append((x + .16, y + .74, z + .1, 1.2, "LAMP", .55, .18))
GLOWS = []


# --- Left: the water mill -------------------------------------------------------------------------------------
mx, mz = -6.55, -1.35; my = .10
W.base = Matrix.Translation((mx, my, mz)) @ rot((0, 8, 0))
W.box((1.36, .62, 1.0), (0, .25, 0), strip="masonry", tint="stone", bevel=.03); W.box((1.26, .72, .92), (0, .90, 0), strip="planks", tint="ochre", bevel=0)
for x in (-.62, 0, .62): W.box((.08, .74, .07), (x, .90, .47), tint="ochre_dark", bevel=0, axis=1)
W.box((1.36, .09, 1.0), (0, .56, 0), tint="ochre_dark", bevel=.015); window(W, (-.32, .92, .48), .26, .30); window(W, (.32, .92, .48), .26, .30); door(W, (.30, .0, .50), .26, .50, tint="roof_teal")
gable(W, 1.36, .98, .80, (0, 1.26, 0), "roof_red", over=.12, t=.06, wall=("planks", "timber_old")); window(W, (0, 1.52, .50), .20, .22)
W.box((.22, .70, .22), (.36, 1.95, -.2), strip="masonry", tint="stone_dark", bevel=.015)
W.beam((-.6, 1.02, .30), (-1.35, .98, .30), .09, tint="ochre_dark")
for i, (a, b) in enumerate(((0, .10), (.10, .34), (.02, .58))): W.rod((.62 + b * .1, .10 + i * .13, .75 + a), (1.12, .10 + i * .13, .75 + a), .07, 7, mat="Timber", strip="beam", tint="timber_old")
W.base = Matrix.Identity(4)
GLOWS += [(mx - .32, 1.02, mz + .6, .8, "WINDOW", .36, .04), (mx + .32, 1.02, mz + .5, .8, "WINDOW", .36, .04), (mx, 1.62, mz + .55, .6, "WINDOW", .3, .04)]
wc = Vector((-7.75, .72, -1.05)); WH = Node("MillWheel", wc, W); R = .66
for zz in (-.13, .13): WH.ring(R, .05, .06, wc + Vector((0, 0, zz)), 16, mat="Timber", strip="beam", tint="ochre_dark", r=(90, 0, 0))
for i in range(8):
    a = math.tau * i / 8; d = Vector((math.cos(a), math.sin(a), 0)); WH.box((.05, .26, .30), wc + d * (R - .02), strip="planks", tint="timber_old", r=(0, 0, math.degrees(a) + 90), bevel=0)
    if i < 4: WH.box((R * 1.9, .05, .05), wc, tint="ochre", r=(0, 0, i * 45), bevel=0)
WH.cyl(.09, .42, wc, n=8, tint="iron_dark", r=(90, 0, 0))
W.box((.12, .82, .12), (-7.75, .40, -1.42), tint="ochre_dark", axis=1)
W.box((1.2, .05, .34), (-8.05, 1.46, -1.05), strip="planks", tint="timber_old", bevel=0)                         # flume over the wheel
for zz in (-1.23, -.87): W.box((1.2, .13, .04), (-8.05, 1.50, zz), strip="planks", tint="ochre_dark", bevel=0)
for x in (-8.55, -7.6): W.box((.07, 1.4, .07), (x, .74, -1.27), tint="ochre_dark", axis=1, bevel=0)
WA = Node("LakeWater", (0, 0, 0), W)
sheet(WA, (-7.38, .20, -.90), (-7.38, .20, -1.20), (-7.38, 1.47, -1.20), (-7.38, 1.47, -.90), hexc("a9d4e6"), nu=1, nv=3)
sheet(WA, (-7.44, .16, -.88), (-7.16, .16, -.88), (-7.22, 1.47, -.88), (-7.44, 1.47, -.88), hexc("bfe3ee"), nu=1, nv=3)
# lake with a warm sky path painted near the shore
bm_pts = [(LAKE[0] + math.cos(math.tau * i / 28) * LAKE[2] * 1.07, .055, LAKE[1] + math.sin(math.tau * i / 28) * LAKE[3] * 1.07) for i in range(28)]
LK = Node("Lake", (0, 0, 0), W)
LK.poly([(LAKE[0], .055, LAKE[1])] + bm_pts, [(0, 1 + (i + 1) % 28, 1 + i) for i in range(28)], "Paint", "plain", hexc("8a78b8"), smooth=False, tintfn=lambda c, n: mix(hexc("6d6fb4"), hexc("ffae92"), sm(-.4, -2.6, c.z) * .9 + rnd.uniform(-.05, .05)))
for i in range(11): z = rnd.uniform(-2.5, -.5); x = LAKE[0] + rnd.uniform(-2.7, 2.7); w = rnd.uniform(.2, .7); LK.poly([(x - w, .062, z), (x + w, .062, z), (x + w * .6, .062, z - .035), (x - w * .6, .062, z - .035)], [(0, 1, 2, 3)], "Paint", "plain", hexc("ffd9b8"))
# creek from wheel to lake
LK.poly([(-7.35, .05, -.55), (-7.35, .05, -1.5), (-8.7, .05, -1.9), (-8.7, .05, -.8)], [(0, 1, 2, 3)], "Paint", "plain", hexc("9b86bf"))
# dock and rowing boat
for i in range(7): W.box((.62, .04, .20), (-10.2, .20, .10 - i * .24), strip="planks", tint=rnd.choice(("timber_old", "timber_grey")), bevel=0, r=(0, rnd.uniform(-3, 3), 0))
for z in (.0, -.75, -1.45):
    for x in (-10.52, -9.88): W.cyl(.045, .52, (x, .16, z), n=6, mat="Timber", strip="beam", tint="ochre_dark")
lantern(W, (-9.88, .60, -1.45), 1.0, 0); W.rod((-9.88, .40, -1.45), (-9.88, .52, -1.45), .012, 4, tint="iron_dark"); GLOWS.append((-9.88, .60, -1.35, 1.2, "LAMP", .6, .2))
BT = Node("Boat", (-11.35, .06, -1.0), W); c = (-11.35, .10, -1.0)
BT.extrude([(-.62, .22), (-.42, -.02), (.42, -.02), (.62, .22), (.50, .20), (.36, .06), (-.36, .06), (-.50, .20)], .36, (c[0], c[1], c[2]), strip="planks", tint="roof_red"); BT.box((.72, .03, .30), (c[0], c[1] + .10, c[2]), strip="planks", tint="ochre", bevel=0)
BT.rod((c[0] - .30, c[1] + .16, c[2] + .1), (c[0] + .55, c[1] + .42, c[2] + .24), .014, 5, mat="Timber", strip="beam", tint="ochre")
for x, z in ((-8.4, -.35), (-8.75, .0), (-12.9, .12), (-13.6, .05), (-14.8, -.4), (-15.2, -1.2), (-9.2, .1), (-14.2, .1)): reeds(x, z)
for x, z, s in ((-8.15, -.25, .24), (-8.95, .16, .18), (-14.5, .15, .3), (-15.3, -.8, .34), (-12.1, .22, .16), (-5.75, .3, .16), (-13.2, .25, .2), (-16.4, .5, .4), (-18.2, .8, .3)): boulder(x, z, s)
# lakeside cabin on the far hill, path lamps and autumn trees
cx, cz = -17.2, -2.2; cy = height(cx, cz) - .06; W.base = Matrix.Translation((cx, cy, cz)) @ rot((0, 10, 0))
W.box((1.1, .66, .8), (0, .33, 0), strip="planks", tint="ochre_dark", bevel=0); door(W, (-.22, 0, .40), .22, .46, tint="roof_plum"); window(W, (.24, .36, .40), .24, .24); gable(W, 1.1, .8, .52, (0, .66, 0), "roof_slate", over=.12, wall=("planks", "timber_old")); W.box((.18, .6, .18), (.32, 1.05, -.1), strip="masonry", tint="stone_dark"); W.base = Matrix.Identity(4)
GLOWS.append((cx + .3, cy + .4, cz + .6, .9, "WINDOW", .4, .05))
for x, z in ((-5.7, 1.05), (-9.2, 1.0), (-13.0, 1.02), (-16.6, 1.0)): post(x, z)
AUT = [hexc("e07a48"), hexc("d95f45"), hexc("e8a04e")]; AUT2 = [hexc("e8b04e"), hexc("d98a40"), hexc("eec46a")]; GRN = [hexc("7fa552"), hexc("5f8f4e"), hexc("98b65a")]
for x, z, h, k in ((-5.65, -2.6, 1.9, AUT2), (-8.7, -3.6, 2.2, AUT), (-15.6, -2.2, 2.0, AUT2), (-19.2, -1.2, 2.3, AUT), (-12.6, -4.2, 1.7, AUT), (6.05, -3.5, 1.7, AUT), (9.6, -3.6, 1.9, AUT2), (18.7, -.9, 2.2, AUT)): broadleaf(x, z, h, k, lean=rnd.uniform(-.15, .15))
for x, z, h in ((-4.75, -3.0, 1.35), (-4.3, -4.2, 1.7), (-3.55, -3.4, 1.45), (-3.1, -2.6, 1.0), (4.75, -3.2, 1.3), (5.15, -2.4, 1.0), (-7.5, -3.4, 1.5), (-9.6, -4.4, 1.9), (-10.4, -4.7, 1.4), (-11.3, -4.5, 2.1), (-13.6, -3.9, 1.7), (-14.4, -3.4, 2.2), (-16.2, -3.9, 1.9), (-18.4, -3.4, 2.4), (-19.4, -3.9, 1.8), (-6.7, -4.6, 1.5),
                (5.55, -4.3, 1.5), (7.6, -4.6, 1.9), (8.4, -4.2, 1.4), (10.8, -4.5, 2.1), (12.6, -4.4, 1.6), (14.2, -4.0, 2.2), (16.6, -4.2, 1.8), (18.2, -3.6, 2.4), (19.6, -2.6, 1.9)): conifer(x, z, h)
for x, z in ((-6.0, 1.2), (-7.4, 1.25), (-10.9, 1.2), (-14.6, 1.2), (-18.6, 1.1), (5.7, 1.2), (8.1, 1.25), (11.9, 1.2), (15.2, 1.2), (17.9, 1.2)): bush(W, (x, .02, z), rnd.uniform(.14, .24), rnd.choice(("grass_dark", "leaf", "roof_moss")))
for i in range(46):
    s = rnd.choice((-1, 1)); x = s * rnd.uniform(5.2, 19.8); z = rnd.uniform(-1.2, 1.42)
    if lake(x, z) > 1.45 and not path(x, z): tuft(W, (x, height(x, z), z), rnd.uniform(.10, .20), rnd.choice(("grass", "ochre", "roof_moss")))
for i in range(20):
    x = rnd.uniform(5.3, 12.5); z = rnd.uniform(-1.5, .1); W.rock((.07, .06, .07), (x, height(x, z) + .09, z), rnd.choice(("red", "cream", "roof_plum")), n=6, mat="Timber", strip="plain")

# --- Right: windmill on the first terrace ---------------------------------------------------------------------------
wx, wz = 6.55, -1.75; wy = height(wx, wz) - .05; W.base = Matrix.Translation((wx, wy, wz))
W.cyl(.62, .34, (0, .17, 0), n=8, mat="Timber", strip="masonry", tint="stone", r=(0, 22.5, 0), r2=.58); W.cyl(.52, 1.55, (0, 1.10, 0), n=8, mat="Timber", strip="plain", tint="cream", r=(0, 22.5, 0), r2=.36)
for i in range(8): a = math.radians(22.5 + 45 * i); W.beam((math.cos(a) * .53, .34, math.sin(a) * .53), (math.cos(a) * .365, 1.88, math.sin(a) * .365), .05, tint="ochre_dark", bevel=0)
W.ring(.68, .06, .30, (0, .98, 0), 12, mat="Timber", strip="planks", tint="ochre_dark"); W.lathe([(.46, 0), (.40, .10), (.22, .36), (0, .52)], (0, 1.86, 0), 8, "Timber", "shingle", "roof_teal", r=(0, 22.5, 0), smooth=False)
door(W, (0, .02, .56), .26, .52, tint="roof_red"); window(W, (0, 1.36, .43), .18, .26); W.rod((0, 1.98, .1), (0, 1.98, .66), .05, 8, tint="iron_dark"); W.base = Matrix.Identity(4)
GLOWS.append((wx, wy + 1.36, wz + .6, .75, "WINDOW", .4, .05))
hub = Vector((wx, wy + 1.98, wz + .66)); SA = Node("MillSails", hub, W); SA.cyl(.10, .12, hub, n=8, tint="copper", strip="plate", r=(90, 0, 0))
for i in range(4):
    a = math.radians(90 * i + 20); d = Vector((math.cos(a), math.sin(a), 0)); e = Vector((-d.y, d.x, 0)); SA.beam(hub, hub + d * 1.32, .045, tint="ochre_dark", bevel=0)
    for k in range(5): p = hub + d * (.36 + .22 * k); SA.beam(p, p + e * .30, .022, tint="ochre", bevel=0)
    SA.beam(hub + d * .36 + e * .30, hub + d * 1.24 + e * .30, .022, tint="ochre", bevel=0)
    SA.box((.86, .26, .012), hub + d * .80 + e * .155, strip="cloth", tint="cream" if i % 2 else "red", r=(0, 0, 90 * i + 20), bevel=0)
# terraced fence, hay, camp with fire
for x in [5.5 + .42 * i for i in range(12)]:
    y = height(x, -.72); W.box((.045, .34, .045), (x, y + .15, -.72), tint="ochre", bevel=0, axis=1)
    if x < 10: W.beam((x, y + .24, -.72), (x + .42, height(x + .42, -.72) + .24, -.72), .03, tint="ochre_dark", bevel=0)
fx, fz = 8.75, .22; fy = height(fx, fz)
for i in range(8): a = math.tau * i / 8; W.rock((.12, .10, .12), (fx + math.cos(a) * .22, fy + .03, fz + math.sin(a) * .22), "stone_dark", n=8)
for a in (0, 60, 120): W.rod((fx - .17 * math.cos(math.radians(a)), fy + .04, fz - .17 * math.sin(math.radians(a))), (fx + .05, fy + .22, fz), .03, 5, mat="Timber", strip="beam", tint="leather_dark")
FI = Node("Campfire", (fx, fy + .06, fz), W)
for dx, h, w, c in ((0, .56, .15, "ffb04a"), (-.12, .36, .10, "ff7a35"), (.12, .40, .10, "ff8f3a"), (.01, .32, .08, "fff0b0")): FI.lathe([(w * .7, 0), (w, h * .3), (0, h)], (fx + dx, fy + .06, fz + (.10 if w < .09 else 0)), 5, "Paint", "plain", hexc(c), smooth=False, caps=False)
GLOWS += [(fx, fy + .22, fz + .2, 2.4, "FIRE", .75, .45), (fx, fy + .20, fz + .2, .8, "FIRE", .6, .45)]
W.base = Matrix.Translation((9.65, height(9.65, -.25), -.25)) @ rot((0, -18, 0))                             # canvas tent
W.extrude([(-.56, 0), (.56, 0), (0, .84)], .95, (0, 0, 0), strip="cloth", tint="cloth_cream"); W.extrude([(-.13, 0), (.13, 0), (0, .62)], .02, (0, 0, .48), strip="plain", tint="leather_dark")
for s in (-1, 1): W.extrude([(s * .13, 0), (s * .24, 0), (0, .66), (0, .62)], .05, (0, 0, .49), strip="cloth", tint="roof_red"); W.beam((s * .60, -.04, .49), (s * -.05, .92, .49), .035, tint="ochre_dark", bevel=0)
W.base = Matrix.Identity(4)
W.rod((8.15, fy + .10, .35), (8.45, fy + .10, .62), .08, 7, mat="Timber", strip="beam", tint="timber_old"); crate(W, (9.05, height(9.05, .75), .75), .26, 12); barrel(W, (7.7, height(7.7, .1), .1), .36)
# the ancient tree, older than the mine, lanterns in its branches
tx, tz = 12.0, -1.35; ty = height(tx, tz) - .1
tr = [Vector((tx, ty, tz)), Vector((tx - .12, ty + .8, tz)), Vector((tx + .10, ty + 1.55, tz))]
W.rod(tr[0], tr[1], .42, 9, r2=.27, mat="Timber", strip="beam", tint="leather"); W.rod(tr[1], tr[2], .27, 8, r2=.20, mat="Timber", strip="beam", tint="leather")
for a in range(0, 360, 60): q = math.radians(a + 12); W.rod(tr[0] + Vector((math.cos(q) * .30, .22, math.sin(q) * .3)), tr[0] + Vector((math.cos(q) * .85, -.05, math.sin(q) * .7)), .13, 6, r2=.04, mat="Timber", strip="beam", tint="leather")
for a, L, up in ((165, 1.25, .75), (200, .8, .35), (20, 1.25, .65), (-15, .9, .3), (95, .3, 1.2), (60, .8, 1.0), (128, .9, 1.05)):
    q = math.radians(a); e = tr[2] + Vector((math.cos(q) * L, up, math.sin(q * 3) * .4)); W.rod(tr[2] - Vector((0, .1, 0)), e, .12, 6, r2=.045, mat="Timber", strip="beam", tint="leather")
    s = rnd.uniform(.85, 1.15); W.rock((s * 1.35, s * .82, s), e + Vector((0, .14, 0)), rnd.choice((hexc("d9704a"), hexc("e39a4c"), hexc("c9584c"), hexc("e8b458"))), n=22, mat="Timber", strip="plain")
    if up < .8: lantern(W, e + Vector((0, -.62, .30)), .85, .24); GLOWS.append((e.x, e.y - .62, e.z + .4, 1.0, "LAMP", .6, .2))
W.extrude([(-.09, 0), (.09, 0), (.09, .22), (0, .32), (-.09, .22)], .04, (tx + .0, ty + .32, tz + .40), strip="planks", tint="leather_dark"); W.rock((.10, .10, .04), (tx, ty + .44, tz + .43), "glow", n=8, mat="Lamp", strip="glow")
# standing stones around a sleeping glyph: the first hint of what is buried below
sx, sz = 15.2, -.9
for i in range(7):
    a = math.pi * (.02 + .96 * i / 6); x = sx + math.cos(a) * 1.15; z = sz - math.sin(a) * .95; h = (.75, 1.1, .9, 1.35, .95, 1.05, .6)[i]; y = height(x, z); W.box((.30, h, .20), (x, y + h / 2 - .06, z), "Rock", "rock", "stone", r=(rnd.uniform(-5, 5), math.degrees(-a) + 90, rnd.uniform(-7, 7)), bevel=.05, taper=(.78, .8))
    if i in (1, 3, 5): [W.box((.045, .13, .02), (x + s_ * .035, y + h * (.50 + .13 * k_), z + .13), "Paint", "plain", hexc("9af0e0"), r=(0, 0, s_ * 42), bevel=0) for s_ in (-1, 1) for k_ in (0, 1)]; GLOWS.append((x, y + h * .57, z + .2, .8, "RUNE", .45, .25))
W.cyl(.42, .12, (sx, height(sx, sz) + .03, sz), n=9, mat="Rock", strip="rock", tint="stone_warm", smooth=False); W.ring(.26, .03, .05, (sx, height(sx, sz) + .10, sz), 12, mat="Paint", strip="plain", tint=hexc("9af0e0")); GLOWS.append((sx, height(sx, sz) + .15, sz + .2, 1.5, "RUNE", .5, .25))
# old mine: sealed adit and a broken rail trestle with a stranded cart
ax_, az = 18.2, -2.0; ay = height(ax_, az) - .1
for s in (-1, 1): W.box((.18, 1.0, .18), (ax_ + s * .48, ay + .5, az + .5), tint="ochre_dark", axis=1, r=(0, 0, s * 4))
W.box((1.3, .20, .22), (ax_, ay + 1.06, az + .5), tint="ochre_dark", r=(0, 0, 3)); W.box((.86, .95, .1), (ax_, ay + .47, az + .42), "Rock", "rock", "slate_deep", bevel=0)
for y, r in ((.35, 8), (.68, -6)): W.box((1.1, .13, .05), (ax_, ay + y, az + .56), strip="planks", tint="timber_grey", r=(0, 0, r), bevel=0)
for x, y, z, s in ((-.8, .3, .2, .7), (.85, .35, .2, .8), (0, 1.35, .1, .9), (-.55, 1.0, .1, .6), (.6, 1.05, .1, .6)): W.rock((s * 1.2, s, s * .9), (ax_ + x, ay + y, az + z), "stone_dark", blocky=True)
for i in range(4):
    x = 16.4 - .0 + i * .62; y = height(x, .35); top = 1.02
    for s in (-1, 1): W.beam((x, y, .35 + s * .30), (x, top, .35 + s * .14), .07, tint="timber_old", bevel=0)
    W.box((.09, .08, .52), (x, top, .35), tint="ochre_dark", bevel=0)
    if i < 3: W.beam((x, y + .1, .62), (x + .62, top - .1, .50), .05, tint="timber_old", bevel=0)
for s in (-1, 1): W.box((2.2, .05, .05), (17.35, 1.08, .35 + s * .15), "Iron", "steel", "rust", bevel=0, r=(0, 0, -1.5))
W.box((.50, .30, .36), (17.6, 1.30, .35), "Iron", "plate", "rust", taper=(1.25, 1.2), bevel=.015, r=(0, 0, 6)); [W.cyl(.08, .42, (17.6 + s * .16, 1.13, .35), n=9, tint="iron_dark", r=(90, 0, 0)) for s in (-1, 1)]
for x, z in ((7.35, 1.0), (10.8, 1.0), (13.7, 1.02)): post(x, z)
for x, z, s in ((5.6, .35, .18), (7.6, -.45, .3), (10.7, .3, .24), (13.2, .5, .3), (14.0, -2.4, .5), (16.5, -1.6, .45), (19.3, .4, .4), (11.0, -2.9, .5)): boulder(x, z, s, "stone")

# --- Far falls: placed in screen space like the backdrop, dropping between the peaks into mist --------------------------
def V(sx_, sy, z): return (sx_ + .06 * z, (sy + .1494 * z) / .9888, z)
FA = Node("Falls", (0, 0, 0), W)
for x, w, top_, bot in ((-2.10, .035, 3.36, 2.95), (-2.02, .060, 2.97, 2.25), (-9.42, .05, 3.30, 2.72), (-9.33, .09, 2.75, 1.7), (9.0, .07, 2.95, 1.6)):
    sheet(FA, V(x - w * 1.35, bot, -15.0), V(x + w * 1.35, bot, -15.0), V(x + w * .8, top_, -15.0), V(x - w * .8, top_, -15.0), hexc("e0a6b4"), nu=2, nv=6)
    FA.poly([V(x - w * 2.6, bot, -15.05), V(x + w * 2.4, bot, -15.05), V(x + w * 1.6, top_ - .02, -15.05), V(x + w * .2, top_ + .10, -15.05), V(x - w * 1.9, top_ - .05, -15.05)], [(0, 1, 2, 3, 4)], "Paint", "plain", hexc("a078ae"))


def anim(o):
    N = 240
    key_loop(o["MillWheel"], "Life", N, lambda t: dict(rot=(0, 0, 360 * t)))
    key_loop(o["MillSails"], "Life", N, lambda t: dict(rot=(0, 0, -360 * t)))
    key_loop(o["Boat"], "Life", N, lambda t: dict(rot=(0, 3 * math.sin(math.tau * t), 2.2 * math.sin(math.tau * 2 * t)), loc=(0, .015 * math.sin(math.tau * 2 * t + 1), 0)))
    def fl(t): a = .92 + .16 * math.sin(math.tau * 16 * t) + .08 * math.sin(math.tau * 27 * t); return dict(scale=(1.06 - .06 * a, a, 1))
    key_loop(o["Campfire"], "Life", N, fl)


finalize("wilds", anim)
print("SPOTS"); [print(f"\t\t[Vector3({a:.2f}, {b:.2f}, {c:.2f}), {d}, {k}, {s}, {f}],") for a, b, c, d, k, s, f in GLOWS]
