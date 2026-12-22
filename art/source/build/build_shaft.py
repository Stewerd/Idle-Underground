"""5 m Abandoned Tunnel. 10 x 4 x 3 m module, floor-centre pivot, left 2 m open for the lift."""
from props import *

reset(5)
S = Node("Shaft"); D = Node("StoneDeposit", (3.0, 0, 0))
rnd = random.Random(11)


def n2(x, y, s=0):   # cheap smooth noise -1..1
    return (math.sin(x * 1.7 + s) + math.sin(y * 2.3 + s * 1.7 + x * .6) + math.sin(x * 3.9 - y * 1.3 + s * 3)) / 3


def mixc(a, b, t):
    t = max(0, min(1, t)); return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def shade(c, n, lo=.8):
    k = lo + (1 - lo) * (.5 + .5 * n.y) + random.uniform(-.045, .045); return tuple(min(1, max(0, v * k)) for v in c)


# --- Back wall: slate courses stepping in and out, split by thin compressed seams ------
# (height, z offset, tint)
COURSES = [(0, -1.12, "slate_mid"), (.50, -1.10, "slate_mid"), (.56, -1.30, "slate"), (1.02, -1.28, "slate"), (1.10, -1.18, "slate_lo"),
           (1.55, -1.20, "slate_mid"), (1.62, -1.40, "seam"), (1.80, -1.38, "seam"), (1.87, -1.18, "slate"), (2.40, -1.22, "slate"),
           (2.47, -1.36, "slate_mid"), (2.95, -1.30, "slate_lo"), (4.0, -1.24, "slate_lo")]
def sag(x): return .12 * math.sin(x * .75 + .6) + .05 * math.sin(x * 2.1)
def back(u, v):
    x = -5 + 10 * u; j = round(v * 12); y, z, _ = COURSES[j]
    if 0 < j < 12: y += sag(x)
    k = .35 if x < -2.8 else 1
    if 0 < u < 1: x += rnd.uniform(-.08, .08)
    return (x, y, max(-1.49, min(-.98, z + k * (.13 * n2(x, y) + rnd.uniform(-.06, .06)))))
def back_t(c, n, u, v): return shade(PAL[COURSES[min(11, int(v * 12))][2]], n, .72)
S.grid(back, 26, 12, back_t, label="back_wall")

# --- Floor: packed earth, slightly rutted ------------------------------------------
def floor(u, v):
    x = -3 + 7.7 * u; z = 1.5 - 3.0 * v
    return (x, (0 if v in (0, 1) else rnd.uniform(-.012, .03)) - .012, z)
S.grid(floor, 20, 7, lambda c, n: shade(mixc(PAL["clay"], PAL["slate_mid"], .40 + .45 * n2(c.x * 2, c.z * 3)), n), label="floor")

# --- Ceiling and cutaway face ---------------------------------------------------------
def lip(x, z=1.5):   # underside height: low shoulder by the lift and ore face, high over the work area
    return 3.22 - .30 * max(0, abs(x - .75) - 2.2) ** 1.5 * .55 + .09 * n2(x * 1.6, 1, 5) - .10 * (1.5 - z) * .3
def ceil(u, v):
    x = -3 + 7.7 * u; z = -1.4 + 2.9 * v
    return (x, lip(x, z) + (rnd.uniform(-.09, .06) if 0 < v < 1 else 0), z)
S.grid(ceil, 18, 6, lambda c, n: shade(PAL["slate_lo"], n, .7), label="ceiling")
SOFT = dict(PAL, seam=mixc(PAL['seam'], PAL['slate_mid'], .38), slate_hi=mixc(PAL['slate_hi'], PAL['slate'], .45))
LAY = [("slate_mid", 0), ("slate", .20), ("seam", .40), ("slate_mid", .50), ("slate_hi", .72), ("slate", .86)]
def face(u, v):
    x = -3 + 8 * u; y0 = lip(x); y = y0 + (4 - y0) * v
    step = .07 * (int(v * 6 + .01) % 2) if 0 < v < 1 else 0
    return (x, y + (0.04 * n2(x * 2, v * 5) if 0 < v < 1 else 0), 1.5 - .02 - step - (rnd.uniform(0, .06) if 0 < v < 1 else 0))
def face_t(c, n, u, v):
    name = [a for a, q in LAY if v >= q - 1e-3 or q == 0][-1]; return shade(SOFT[name], n, .8)
S.grid(face, 26, 6, face_t, label="cut_face")
for i in range(15):                             # quarried blocks interrupt the ribbon of strata
    x = min(4.62, -2.7 + i * .55) + rnd.uniform(-.15, .15); y0 = lip(x); q = (.12, .62, .30, .92)[i % 4]; s = rnd.uniform(.12, .24)
    S.rock((s * 2.6, s, .26), (x, y0 + (3.86 - y0) * q, 1.36), SOFT[[a for a, k in LAY if q >= k][-1]], blocky=True, r=(0, 0, rnd.uniform(-5, 5)))
for x, s in ((-2.5, .3), (-1.7, .22), (-.35, .26), (1.2, .2), (2.1, .34), (3.4, .4), (4.2, .45)):    # broken lower lip
    S.rock((s * 1.5, s, .34), (x, lip(x) + .03, 1.34), "slate_mid", blocky=True, r=(0, 0, rnd.uniform(-15, 15)))
# side of the ceiling block facing the lift
S.grid(lambda u, v: (-3 + .03 * rnd.random(), lip(-3, -1.4 + 2.9 * u) + (4 - lip(-3, -1.4 + 2.9 * u)) * v, -1.4 + 2.88 * u), 6, 3,
       lambda c, n, u, v: shade(PAL["slate_mid"] if v < .3 or v > .6 else PAL["seam"], n), label="shaft_side")

# --- Right rock wall: closes the tunnel, curved in at the front ------------------------
def right(u, v):
    z = -1.4 + 2.88 * u; y = 3.4 * v
    x = 4.50 + .10 * n2(y * 2, z * 2, 2) - .35 * max(0, (y - 1.9) / 1.4) ** 2 - .14 * max(0, 1 - y / .7) + (rnd.uniform(-.05, .05) if 0 < u < 1 else 0)
    return (min(x, 4.95), y, z)
# u x v must face -X
S.grid(right, 8, 9, lambda c, n, u, v: shade(PAL[("slate_mid", "slate", "slate_mid", "slate_lo", "seam", "slate", "slate_mid", "slate_lo", "slate_lo")[int(v * 9)]], n), label="right_wall")
def rface(u, v):
    y = 3.4 * v; xl = right(1, v)[0]; return (xl + (5 - xl) * u, y, 1.48 - (rnd.uniform(0, .05) if 0 < v < 1 else 0))
S.grid(rface, 1, 9, lambda c, n, u, v: shade(PAL[("slate", "slate_mid", "slate", "slate_hi", "seam", "slate", "slate_mid", "slate", "slate_mid")[int(v * 9)]], n), label="right_face")

for x, y, z, s in ((-2.2, 2.1, -1.2, .5), (-.1, 2.25, -1.2, .6), (.9, 1.25, -1.22, .7), (1.25, 2.3, -1.2, .45), (2.5, 1.0, -1.2, .8), (2.9, 2.3, -1.2, .7), (3.4, 1.7, -1.2, .6), (-4.0, 1.3, -1.25, .5), (-4.2, 3.0, -1.25, .55), (.4, .45, -1.2, .5)):
    S.rock((s * 1.6, s * .7, .52), (x, y, z + .03), rnd.choice(("slate_mid", "slate_lo")), n=15, r=(rnd.uniform(-20, 20), rnd.uniform(-25, 25), rnd.uniform(-12, 12)))
for y, s in ((.35, .7), (1.3, .5), (2.4, .55), (2.75, .7)): S.rock((.3, s * .8, s * 1.3), (4.62 - .12 * (y > 2.5), y, rnd.uniform(-.2, .9)), "slate_mid", blocky=True, r=(0, 0, rnd.uniform(-10, 10)))

# --- Lift well --------------------------------------------------------------------------
def left(u, v):
    z = 1.48 - 2.95 * u; y = 4 * v; return (-4.84 + .05 * n2(y * 2, z * 3) if 0 < u < 1 else -4.86, y, z)
S.grid(left, 5, 9, lambda c, n, u, v: shade(PAL["seam" if int(v * 9) in (3, 7) else "slate_mid"], n), label="lift_left")
S.grid(lambda u, v: (-5 + (left(0, v)[0] + 5) * u, 4 * v, 1.48), 1, 9, lambda c, n, u, v: shade(PAL["seam" if int(v * 9) in (3, 7) else "slate"], n), label="lift_face")
for x in (-4.62, -3.38):                       # guide rails
    S.box((.07, 4, .07), (x, 2, -.86), "Iron", "steel", "iron", bevel=.01, axis=1)
    for y in (.5, 1.5, 2.5, 3.5): S.box((.16, .1, .22), (x, y, -.96), "Iron", "plate", "copper_dark", bevel=.01)
for y in (.05, 2.0): S.beam((-4.8, y, -1.0), (-3.05, y, -1.0), .11, tint="ochre_dark")
S.box((.1, .10, 2.4), (-2.99, .0, 0), tint="ochre_dark", axis=2, bevel=.015)        # landing sill
for z in (-.8, -.4, 0, .4, .8): S.box((.5, .03, .36), (-2.7, .012, z), strip="planks", tint="timber_old", bevel=0, axis=2)

# --- Timber sets: legs at the back, angled caps, one leaning failed prop -----------------
def timber_set(x, front=False, lean=0):
    zb = -.92; top = 2.72
    S.box((.21, top, .21), (x, top / 2, zb), tint="ochre", r=(0, 0, lean), bevel=.03, axis=1)
    S.box((.34, .09, .34), (x, .045, zb), "Rock", "rock", "stone_dark", bevel=.02)
    S.box((.24, .24, 2.35), (x, top + .11, .12), tint="ochre", bevel=.035, axis=2)
    S.beam((x, top - .72, zb + .05), (x, top + .02, zb + .72), .13, tint="ochre_dark")
    for z, y in ((zb, top + .1), (.95, top + .1)):    # iron straps and bolts
        S.box((.265, .27, .07), (x, y, z + .02), "Iron", "steel", "iron_dark", bevel=.008)
    S.box((.235, .06, .235), (x, top - .12, zb), "Iron", "steel", "iron_dark", bevel=.008)
    S.cyl(.026, .03, (x, top + .1, 1.31), n=6, tint="brass", r=(90, 0, 0))
    if front:
        S.box((.21, top, .21), (x, top / 2, 1.12), tint="ochre", bevel=.03, axis=1)
        S.box((.32, .09, .32), (x, .045, 1.12), "Rock", "rock", "stone", bevel=.02)
        S.beam((x + .02, top - .62, 1.12), (x + .62, top + .06, 1.12), .12, tint="ochre_dark")
        S.box((.235, .06, .235), (x, top - .12, 1.12), "Iron", "steel", "iron_dark", bevel=.008)
        S.box((.235, .06, .235), (x, .22, 1.12), "Iron", "steel", "iron_dark", bevel=.008)
timber_set(-2.72, True); timber_set(-.55, lean=1.5); timber_set(1.62, lean=-1); timber_set(3.85, lean=2)
for z, xs in ((-.75, (-2.9, .6, 4.3)), (.55, (-2.9, 1.1, 4.3))):      # roof lagging runs
    for a, b in zip(xs, xs[1:]): S.beam((a, 2.99, z), (b, 2.99 + rnd.uniform(-.03, .03), z), .10, .13, tint="timber_old")
for x in (-1.9, -1.2, .3, .95, 2.5, 3.1): S.box((.17, .035, 1.7), (x, 3.06, -.1), strip="planks", tint="timber_grey", r=(0, rnd.uniform(-5, 5), 0), bevel=0, axis=2)
# back lagging boards, one slipped
for i, (y, a) in enumerate(((.62, 1), (1.02, -1.5), (1.42, .8))):
    S.box((2.0, .19, .045), (-1.63, y, -.80), strip="planks", tint=("timber_old", "timber_grey", "ochre_dark")[i], r=(0, 0, a), bevel=.008)
S.box((1.5, .18, .045), (.35, .52, -.76), strip="planks", tint="timber_grey", r=(0, 0, 17), bevel=.008)

# --- Track --------------------------------------------------------------------------------
rails(S, -3.12, 2.0)

# --- Boulders grounding the walls ------------------------------------------------------------
for x, z, s, t in ((-1.75, -1.0, .5, "slate_mid"), (-.05, -.98, .55, "slate"), (1.0, -1.0, .75, "slate_mid"), (.65, -.82, .3, "slate_hi"),
                   (2.3, -1.0, .6, "slate_mid"), (4.45, 1.05, .62, "slate_mid"), (4.2, 1.3, .3, "slate"), (-2.45, 1.32, .2, "slate"), (-.9, 1.32, .16, "slate_hi"), (1.35, 1.3, .2, "slate_mid"), (-.65, 1.38, .11, "stone")):
    S.rock((s * 1.25, s, s), (x, s * .3, z), t, n=15, r=(0, rnd.uniform(0, 360), 0), flat=.25)
for i in range(16):
    x = rnd.uniform(-2.3, 3.0); s = rnd.uniform(.035, .08); S.rock((s, s * .7, s), (x, s * .2, rnd.choice((rnd.uniform(.55, 1.4), rnd.uniform(-.75, -.5)))), rnd.choice(("slate", "stone_dark", "stone")), n=7)
for x, y, s in ((-1.6, 3.1, .3), (.15, 3.18, .34), (2.75, 3.12, .4)): S.rock((s, s * .9, s), (x, y, 1.18), "slate_mid", n=12)

# --- Abandoned equipment ------------------------------------------------------------------------
barrel(S, (-2.12, 0, -.55), .56); barrel(S, (-1.62, .19, -.42), .5, r=(90, 0, 78), tint="timber_grey")
crate(S, (.05, 0, -.62), .44, 14); crate(S, (.10, .45, -.66), .3, -12, "ochre_dark")
S.ring(.27, .05, .045, (1.02, .27, -.54), 14, tint="rust", r=(74, 14, 0))             # broken cart wheel
S.cyl(.055, .09, (1.02, .27, -.54), n=8, tint="iron_dark", r=(74, 14, 0))
for a in (0, 60, 120): S.box((.44, .03, .035), (1.02, .27, -.54), "Iron", "steel", "rust", r=(-16, 0, a), bevel=0)
S.rod((-.72, .03, -.62), (-.60, 1.15, -.74), .022, 6, mat="Timber", strip="beam", tint="timber_old")   # shovel
S.extrude([(-.1, .13), (.1, .13), (.11, -.05), (0, -.17), (-.11, -.05)], .02, (-.735, .10, -.605), "Iron", "steel", "iron", r=(-6, 0, -6))
for i, q in enumerate((.17, .15, .16)): S.lathe([(q, -.022), (q + .03, 0), (q, .022), (q - .03, 0), (q, -.022)], (-1.05, .03 + .045 * i, -.52), 12, "Timber", "cloth", "cloth_cream", caps=False)
# roots breaking through
for x, L in ((-1.35, .34), (-.95, .2), (2.2, .26)):
    S.rod((x, 3.3, 1.3), (x + .06, 3.3 - L, 1.34), .024, 5, r2=.014, mat="Timber", strip="beam", tint="leather"); S.rod((x + .06, 3.3 - L, 1.34), (x + .02, 3.12 - L, 1.3), .014, 4, r2=.004, mat="Timber", strip="beam", tint="leather")

# --- Lanterns: warm copper work lights ----------------------------------------------------------------
L = [(-1.55, 2.42, .62), (.62, 2.36, .55), (2.62, 2.40, .30)]
for i, p in enumerate(L):
    lantern(S, p, 1.45, .32); Marker(f"Lamp{i + 1}" if i else "Lamp", p)
lantern(S, (-2.72, 1.78, -.68), 1.1, 0); S.rod((-2.72, 1.95, -.85), (-2.72, 1.95, -.66), .014, 4, tint="iron_dark"); Marker("Lamp4", (-2.72, 1.78, -.6))

# --- Stone deposit: pale fractured blocks with bright flecked cores; separate node for hit feedback --------
def stone(sz, at, t="stone", r=0, tilt=0):
    D.rock(sz, at, t, r=(rnd.uniform(-7, 7), r, tilt + rnd.uniform(-5, 5)), blocky=True, chamfer=.022 if max(sz) > .5 else 0)
stone((1.15, 1.25, .95), (3.78, .58, -.42), "stone_warm", 14, 6); stone((.85, .92, .85), (3.24, .42, -.02), "stone", 38, -8)
stone((.95, .72, .72), (3.95, .32, .42), "stone", -12, 5); stone((.72, .62, .66), (3.98, 1.36, -.52), "stone_warm", 30, -14); stone((.44, .40, .4), (3.42, 1.22, -.42), "stone", 50, 22)
stone((.46, .38, .42), (3.06, .17, .56), "stone_warm", 20); stone((.34, .28, .3), (3.50, .12, .86), "stone", 40); stone((.22, .18, .2), (2.82, .08, .84), "stone_warm")
# bright fractured cores: chunky, never gem-like, so stone reads differently from later crystal layers
for at, s, r in (((3.36, .62, .36), .30, 20), ((3.16, .82, .20), .20, 60), ((3.70, .98, .02), .34, 35), ((3.90, .80, .06), .20, 0), ((4.02, .42, .76), .28, 10), ((3.78, .30, .76), .17, 50), ((3.06, .26, .74), .15, 15), ((3.90, 1.48, -.20), .20, 30)):
    D.rock((s * 1.25, s, s * .7), at, "ore_hi", r=(20, r, r), mat="Ore", strip="ore", blocky=True)
Marker("Ore", (2.85, .75, .15), D)

# One script, two files: the deposit swaps per depth, the tunnel stays.
if "deposit" in sys.argv:
    Node.all[:] = [D]; Marker.all[:] = [m for m in Marker.all if m.parent is D]; finalize("deposit0")
else:
    Node.all[:] = [S]; Marker.all[:] = [m for m in Marker.all if m.parent is not D]; finalize("shaft")
