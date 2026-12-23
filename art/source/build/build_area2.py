"""20 m Copper Cavern: a drowned cathedral of oxidised copper. Turquoise falls run down flowstone terraces and drive the works."""
from areakit import *

begin(220, crystal=("18d8c0", 1.1), ambient=(.70, .92, .96), palette=dict(
    host="7d6f70", host_lo="5b5660", host_hi="a3897c", patina="4fb5a2", patina_hi="9be3cc", patina_lo="2f7f7c", cu="f0853f", cu_hi="ffc08a", cu_lo="a8522c", azure="2f74c8", flow="dcefdc", water="2fd0c4", wet="3c5f68"))
R = Node("Room"); D = Node("CopperFace", (3, 0, 0)); J = NOISE.uniform
WC = (1.12, 1.22, -2.15); WR = .98
WHEEL = Node("Wheel", WC); WATER = Node("Water"); G1 = Node("GearSmall", (1.68, .80, -1.12)); BK = Node("Buckets", (2.12, 0, -1.02)); HOOK = Node("Hook", (-1.95, 3.0, -.62))


def col(x, y, z):
    """Brown host rock, copper-stained bands, verdigris running down in tongues."""
    b = y + .22 * math.sin(x * 1.3) + .08 * math.sin(x * 4.1); c = PAL[("host", "host_lo", "host", "host_hi")[int((b + 6) / .38) % 4]]
    run = smooth(.05, .75, n2(x * 2.6, y * .55, 4) + .25 * n2(x * 6, y, 1)); c = mixc(c, PAL["patina" if n2(x * 5, y * 2) > -.2 else "patina_lo"], run * .62)
    return mixc(c, PAL["cu_lo"], .42 * smooth(.45, .8, n2(x * 1.4 + 3, y * 3.4, 9)))
def lip(x): return 3.10 + .52 * math.exp(-((x - .1) / 1.7) ** 2) + .10 * n2(x * 2.2, 3, 2) - .22 * smooth(3, 5, abs(x - .6))      # one great vault
def inside(x, y): a = math.atan2(y - 1.35, x + .15); return math.hypot((x + .15) / 2.35, (y - 1.35) / 1.75) + .07 * math.sin(a * 5 + 1) + .04 * math.sin(a * 11)
def back(x, y): m = inside(x, y); return -1.22 + .16 * n2(x * 1.2, y * 1.1, 2) - 4.9 * smooth(1.08, .62, m)
shell(R, col, lip, back, nu=52, nv=18, floor="host_lo", floor2="patina_lo", guide=("copper", "patina", "timber_grey"), rough=.10, ceil_back=lambda x: lip(x) + .05)

# --- Flowstone terraces: rimmed pools stepping down from the falls -------------------------------------------
R.grid(lambda u, v: (-2.7 + 5.1 * u, -.22 + .95 * v ** 1.2 - (.1 if v == 0 else 0), -1.45 - 4.6 * v), 12, 8, lambda c, m: shade(mixc(PAL["patina_lo"], PAL["wet"], .5), m), label="terrace_bed")
def terrace(x, y, z, rx, rz, h=.26):
    R.lathe([(rx * .86, -h), (rx * .97, -h * .5), (rx * 1.03, -.03), (rx, .025), (rx * .94, .02), (rx * .92, -.03)], (x, y, z), 18, "Rock", "rock", "flow", squash=(1, rz / rx), caps=False, r=(0, J(0, 20), 0), sharp=80,
            tintfn=lambda c, m: shade(mixc(PAL["patina"], PAL["flow"], smooth(y - h, y - .02, c.y) * (.75 + .25 * math.sin(c.x * 23))), m, .85))
    pool(WATER, (x, y - .008, z), rx * .94, rz * .94, "water")
for a in ((-1.15, .78, -5.0, .95, .55), (.35, .70, -4.9, .7, .42), (-.35, .54, -4.25, .95, .5), (-1.75, .46, -3.95, .62, .36), (.65, .42, -3.85, .62, .34), (-1.0, .30, -3.35, .85, .42), (.05, .20, -3.0, .6, .32), (-1.95, .16, -2.75, .62, .34), (-.75, .08, -2.35, .78, .36), (-1.8, -.02, -1.95, .6, .3), (.05, -.02, -1.95, .55, .28)): terrace(*a)
# falls: main curtain, two threads, short spills between pools
F = lambda x, y0, y1, z, w, t="water", b=.12: kit.sheet(WATER, (x - w / 2 * 1.15, y0, z + b), (x + w / 2 * 1.15, y0, z + b), (x + w / 2, y1, z), (x - w / 2, y1, z), t, nu=5, nv=6)
F(-1.12, .74, 3.0, -5.55, .78); F(-.42, .72, 2.7, -5.62, .22, "patina_hi"); F(.42, .66, 2.55, -5.5, .30)
for x, y0, y1, z, w in ((-.55, .54, .76, -4.42, .5), (.45, .42, .68, -4.45, .34), (-1.6, .46, .76, -4.42, .32), (-.85, .30, .53, -3.72, .5), (-1.85, .16, .45, -3.55, .34), (.4, .20, .41, -3.48, .3), (-.75, .08, .29, -2.9, .5), (.0, -.02, .19, -2.64, .34), (-1.85, -.02, .15, -2.38, .34)): F(x, y0 - .02, y1, z, w, "patina_hi", .06)
for x, y, z, L, q in ((-2.05, 2.55, -4.6, .8, .16), (-1.75, 2.7, -4.0, .6, .13), (.95, 2.6, -4.7, .95, .17), (.2, 2.95, -3.4, .62, .12), (-.65, 3.05, -2.9, .55, .11), (1.5, 2.75, -4.0, .55, .12), (-1.45, 2.95, -2.6, .7, .15), (-.1, 2.8, -5.0, .7, .13)): spike(R, (x, y, z), L, q, "patina_lo", "patina_hi")
for x, y, z, L, q in ((1.35, .5, -4.9, 1.0, .2), (-2.35, .3, -4.3, .95, .2), (1.6, .3, -4.2, .6, .15)): spike(R, (x, y, z), L, q, "host_lo", "flow", up=True)

# --- Living columns: banded copper and verdigris pillars instead of timber sets --------------------------------------
def column(x, z, h, r0, seed=0, k=15, waist=.52):
    prof = []
    for i in range(k + 1):
        t = i / k; q = r0 * (waist + (1 - waist) * abs(2 * t - 1) ** 1.7) * (1 + .13 * math.sin(i * 2.4 + seed)); prof.append((q, h * t))
    bands = ("host_hi", "cu_lo", "host", "patina", "host_hi", "cu", "patina_lo")
    R.lathe(prof, (x, 0, z), 12, "Rock", "rock", "host", caps=False, r=(0, seed * 40, 0), smooth=False, tintfn=lambda c, m: shade(mixc(mixc(PAL["host"], PAL[bands[int((c.y + .10 * math.sin(c.x * 11 + seed) + J(-.1, .1)) / h * k * .8 + seed) % 7]], .8), PAL["patina"], .7 * smooth(.2, .8, n2(c.x * 7, c.y * .8, seed))), m, .78))
column(-2.52, -.98, 3.6, .46, 1); column(2.58, -1.05, 3.5, .44, 4); column(-2.88, 1.10, 3.5, .20, 2, 13, .6)
for x, z, s in ((-2.5, -.95, 1), (2.6, -1.0, 1)):
    for i in range(7): a = i * .9; boulder(R, (x + .42 * math.cos(a), .10, z + .34 * abs(math.sin(a))), J(.16, .3), J(0, 1) > .5 and "patina" or "cu_lo", n_=16)

# --- Verdigris domes and native copper trees --------------------------------------------------------------------------
def dome(n, at, r, tint="patina", tip="patina_hi", nn=10):
    prof = [(r * math.cos(a), r * math.sin(a)) for a in (-.35, .1, .5, .95, 1.3)] + [(0, r)]; y0 = at[1]
    n.lathe(prof, at, nn, "Ore", "ore", tint, caps=False, sharp=80, tintfn=lambda c, m: tuple(v * J(.92, 1.06) for v in mixc(PAL[tint], PAL[tip], .5 + .5 * m.y if int(c.y * 30) % 2 else .15 + .5 * m.y)))
def domes(n, at, s, count, tint="patina", tip="patina_hi"):
    for i in range(count):
        a = i * 2.4; k = math.sqrt(i / count) * s; dome(n, (at[0] + math.cos(a) * k, at[1] + (s - k) * .28, at[2] + math.sin(a) * k * .6), s * J(.28, .46) * (1 - .4 * i / count), tint, tip)
def tree(n, a, d, L, r, depth, tint="cu_lo", tip="cu"):
    a = Vector(a); d = Vector(d).normalized(); b = a + d * L; crystal(n, a, b, r, tint, tip, 4, point=.12)
    if depth:
        for i in range(4 if depth > 1 else 3):
            t = .35 + .2 * i; s = 1 if i % 2 else -1; side = Vector((d.y * s, -d.x * s, J(-.3, .5))); tree(n, a + d * L * min(t, .97), d * .75 + side * .8, L * .55 * (1.15 - t * .5), r * .62, depth - 1, tint, tip)
for at, s, c in (((-2.05, .0, -1.0), .34, 9), ((.72, 0, -1.22), .28, 7), ((4.3, 0, 1.1), .40, 9), ((-3.35, 3.0, -1.05), .3, 6)): domes(R, at, s, c)
tree(R, (.35, 0, -1.12), (-.15, 1, .1), .78, .055, 2); tree(R, (-1.45, 0, -1.02), (.12, 1, .15), .62, .05, 2); tree(R, (3.55, 3.3, -1.0), (-.1, -1, .2), .62, .05, 2); tree(R, (-4.55, .0, -1.05), (.25, 1, .1), .7, .05, 2)
for pts in ([(-4.8, 1.3), (-3.9, 1.7), (-2.8, 1.6)], [(2.6, 2.1), (3.3, 2.35), (4.3, 2.0)], [(2.4, 2.9), (3.4, 2.75), (4.4, 3.0)], [(-4.7, 2.7), (-3.7, 2.4), (-2.7, 2.7)]): vein(R, pts, back, .17, "cu", out=.05, alt="cu_hi", step=.2)

# --- Water wheel, flume and gear train -----------------------------------------------------------------------------------
wx, wy, wz = WC
for z in (-.17, .17): WHEEL.ring(WR, .045, .13, (wx, wy, wz + z), 24, tint="ochre", mat="Timber", strip="beam", r=(90, 0, 0)); WHEEL.ring(WR * 1.01, .05, .02, (wx, wy, wz + z), 24, tint="copper", r=(90, 0, 0))
for i in range(12):
    a = 30 * i; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); WHEEL.box((.20, .03, .34), (wx + c * WR * .93, wy + s * WR * .93, wz), strip="planks", tint="timber_old", r=(0, 0, a + 28), bevel=0, axis=2)
for i in range(6):
    a = 60 * i + 10; WHEEL.box((WR * .9, .075, .06), (wx + math.cos(math.radians(a)) * WR * .46, wy + math.sin(math.radians(a)) * WR * .46, wz + .19), tint="ochre_dark", r=(0, 0, a), bevel=.01)
WHEEL.cyl(.15, .5, (wx, wy, wz + .05), n=12, r=(90, 0, 0), tint="copper", bevel=.03, strip="plate"); WHEEL.cyl(.055, 1.15, (wx, wy, wz + .5), n=8, r=(90, 0, 0), tint="iron")
WHEEL.gear(.50, .09, (wx, wy, -1.16), teeth=20, tint="copper", spokes=5)
G1.gear(.27, .09, (1.68, .80, -1.16), teeth=10, tint="patina", spokes=0); G1.cyl(.05, .4, (1.68, .80, -1.1), n=8, r=(90, 0, 0), tint="brass")
for s in (-1, 1): R.beam((1.68, .80 + .12 * s, -.98), (2.12, .42 + .10 * s, -.98), .035, .02, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
for x in (wx - .42, wx + .42): R.beam((x * 1.0, -.1, -1.55), (wx + (x - wx) * .12, wy + .05, -1.55), .13, tint="ochre", bevel=.02)
R.box((.34, .2, .22), (wx, wy, -1.52), "Iron", "plate", "copper_dark", bevel=.03); R.box((1.0, .09, .1), (wx, .42, -1.5), tint="ochre_dark", bevel=.01)
fy = wy + WR + .13                                         # flume carries water from the falls to the wheel crown
for z in (-.17, .17): R.box((1.9, .2, .04), (.02, fy + .08, wz + z), strip="planks", tint="timber_old", r=(0, 0, -3), bevel=0)
R.box((1.9, .04, .36), (.02, fy, wz), strip="planks", tint="ochre_dark", r=(0, 0, -3), bevel=0)
for x in (-.75, .1): R.box((.05, .3, .46), (x, fy + .07 - .05 * x, wz), "Iron", "plate", "copper", bevel=.01); R.beam((x - .12, .0, wz + .1), (x, fy, wz + .1), .085, tint="ochre_dark"); R.beam((x + .12, .0, wz - .1), (x, fy, wz - .1), .085, tint="ochre_dark")
kit.sheet(WATER, (.98, fy + .03, wz + .15), (.98, fy + .03, wz - .15), (-.93, fy + .13, wz - .15), (-.93, fy + .13, wz + .15), "water", nu=2, nv=8)
for a, b, c, d in (((.98, .03), (1.14, .03), (1.10, -.08), (1.24, -.05)), ((1.10, -.08), (1.24, -.05), (1.22, -.30), (1.38, -.27)), ((1.22, -.30), (1.38, -.27), (1.42, -.62), (1.54, -.60))): kit.sheet(WATER, (c[0], fy + c[1], wz + .21), (d[0], fy + d[1], wz + .21), (b[0], fy + b[1], wz + .21), (a[0], fy + a[1], wz + .21), "patina_hi", nu=2, nv=2)

# --- Bucket hoist: endless chain, one pitch per loop ----------------------------------------------------------------------------
P = .52
for i in range(8):
    y = -.35 + i * P; x = 2.12
    BK.lathe([(.075, 0), (.13, .20), (.115, .20)], (x, y, -.96), 8, "Iron", "plate", "copper", squash=(1, .8)); boulder(BK, (x, y + .20, -.96), .17, "cu_hi", True, "Ore", "ore")
    BK.box((.03, P, .03), (x, y + P / 2, -1.06), "Iron", "steel", "iron_dark", bevel=0, axis=1); BK.box((.09, .05, .05), (x, y + .02, -1.06), "Iron", "steel", "iron", bevel=0)
for x in (1.93, 2.31): R.box((.05, 3.5, .06), (x, 1.75, -1.10), "Iron", "steel", "copper_dark", bevel=0, axis=1)
R.box((.56, .34, .44), (2.12, .15, -.98), strip="planks", tint="timber_grey", bevel=.02, taper=(1.25, 1.2)); R.box((.62, .05, .48), (2.12, .33, -.97), "Iron", "plate", "copper", bevel=.01)

# --- Rope bridge over the pools ------------------------------------------------------------------------------------------------------
A, B = (-2.35, 1.72, -3.25), (.6, 1.98, -3.6)
for dz in (-.16, .16):
    a, b = (A[0], A[1], A[2] + dz), (B[0], B[1], B[2] + dz); lo = rope(R, a, b, .30, .016, 10); hi = rope(R, (a[0], a[1] + .34, a[2]), (b[0], b[1] + .34, b[2]), .26, .013, 10)
    if dz > 0:
        for p, q in zip(lo[1:-1], hi[1:-1]): R.rod(p, q, .008, 3, mat="Timber", strip="cloth", tint="cloth_cream", caps=False)
        low = lo
for i in range(10):
    p, q = low[i], low[i + 1]
    for t in (.25, .75): R.box((.12, .025, .40), (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + .02, p[2] - .16 + (q[2] - p[2]) * t), strip="planks", tint="ochre" if i % 3 else "timber_grey", r=(0, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))), bevel=0, axis=2)
LB = (low[4][0], low[4][1] + .23, low[4][2] + .06); lantern(R, LB, .8, .05)

# --- Copper pipework, hanging hook, survey bench -----------------------------------------------------------------------------------------
pipe(R, [(-2.55, 2.62, -.62), (-.6, 2.78, -.70), (-.6, 3.3, -.70)], .075, "copper"); pipe(R, [(-1.55, 2.68, -.66), (-1.55, .95, -.86), (-1.55, .95, -1.4)], .05, "copper"); valve(R, (-1.55, 1.75, -.66), .13, "patina"); gauge(R, (-1.55, 2.12, -.62), .10)
hx, hy, hz = HOOK.pivot; HOOK.rod((hx, hy + .3, hz), (hx, hy - .62, hz), .016, 5, tint="iron_dark"); HOOK.cyl(.10, .07, (hx, hy - .66, hz), n=12, r=(90, 0, 0), tint="copper", bevel=.01)
for a, b in (((0, -.74), (0, -.88)), ((0, -.88), (.09, -.95)), ((.09, -.95), (.13, -.87))): HOOK.rod((hx + a[0], hy + a[1], hz), (hx + b[0], hy + b[1], hz), .022, 6, tint="iron")
boulder(HOOK, (hx, hy - 1.16, hz), .36, "cu", True, "Ore", "ore"); HOOK.rod((hx - .12, hy - 1.0, hz), (hx, hy - .9, hz), .012, 4, tint="iron_dark"); HOOK.rod((hx + .12, hy - 1.0, hz), (hx, hy - .9, hz), .012, 4, tint="iron_dark")
crate(R, (-.42, 0, -.86), .34, -9, "timber_grey")
for i, t in enumerate(("cu", "patina_hi", "azure")): boulder(R, (-.52 + .11 * i, .38, -.80), .12, t, True, "Ore", "ore")
for x, L, q in ((-2.2, .42, .13), (-1.35, .3, .1), (-.75, .5, .13), (.65, .36, .11), (1.35, .52, .14), (2.0, .3, .1), (3.1, .5, .15), (3.9, .4, .14)): spike(R, (x, lip(x) + .06, 1.2), L, q, "host", "patina_hi" if L > .4 else "cu_hi")
for x, z, s, t in ((-2.35, 1.3, .2, "patina"), (1.45, 1.36, .15, "cu"), (-.6, 1.38, .1, "patina_hi"), (4.1, 1.32, .3, "cu_lo")): boulder(R, (x, s * .3, z), s, t, mat="Ore", strip="ore")
rubble(R, ("cu", "patina", "host_hi", "azure"), 22, mat="Ore", strip="ore"); fringe(R, col, "cu", count=18); fringe(R, col, "patina", count=16)
LAMPS = [(-.95, 2.52, .62), (2.58, 2.35, -.30)]
R.rod((2.58, 2.5, -.75), (2.58, 2.55, -.28), .02, 5, tint="copper"); lantern(R, LAMPS[0], 1.5, .5); lantern(R, LAMPS[1], 1.4, .06)

# --- Ore face: a cracked verdigris geode bleeding native copper ---------------------------------------------------------------------------------
def rk(sz, at, t, r=0, tilt=0, mat="Ore", strip="ore"): D.rock(sz, at, C3(t), r=(J(-8, 8), r, tilt), n=22, mat=mat, strip=strip)
rk((1.25, 1.55, 1.1), (3.95, .72, -.45), "patina_lo", 10, 8); rk((.95, 1.0, .9), (3.42, .46, .05), "cu", 30, -6); rk((.8, .7, .7), (4.05, .34, .55), "cu_lo", 60); rk((.75, .7, .7), (3.95, 1.55, -.55), "cu", 20, 15)
for at, s, c in (((3.50, .85, .10), .42, 11), ((4.05, .62, .60), .30, 8), ((3.12, .10, .62), .24, 7)): domes(D, at, s, c)
for a, d, L, r in (((3.25, .85, .25), (-.55, .75, .5), .40, .05), ((3.65, 1.25, .05), (-.25, 1, .35), .62, .06), ((4.0, 1.6, -.25), (.25, 1, .25), .52, .055), ((3.9, .85, .55), (.2, .8, .6), .42, .045), ((3.05, .45, .45), (-.6, .5, .5), .26, .04)): tree(D, a, d, L, r, 2 if L > .45 else 1)
cluster(D, (3.42, .42, .55), .36, "azure", hexc("8fd0ff"), 8, (-.2, .6, 1)); cluster(D, (4.2, 1.15, .1), .30, "azure", hexc("8fd0ff"), 7, (.1, .7, .8))
Marker("Ore", (2.85, .75, .15), D)

light((-.9, 1.3, -4.6), "8ffff0", 2.6, 1.7); light((-.4, .4, -3.0), "35ffe0", 1.8, 1.5); light((2.3, 1.7, -.4), "ffc890", 1.6, 1.2); light((.3, .5, -.7), "ffa060", 1.6, .8); light(LB, "ffb56a", 1.5, .9); light((.2, 2.9, -5.2), "d8fff4", 2.4, 1.3)
for p in LAMPS: light(p, "ffb56a", 2.0, 1.4)
light((2.6, 1.6, 1.5), "ffd8b0", 1.5, 1.4); light((3.4, .6, 1.2), "ff9a5a", 1.0, .9); light((-4, 3.8, .6), "a0e8ff", 1.2, 1.6); light((-1.8, 1.2, 1.2), "ffc890", .9, 1.5)
haze("5fd8d0", -2.6, -6.0, .38)

def anim(o):
    W, n = "Work", 120
    spin(o["Wheel"], W, n, 2, -1); key_loop(o["GearSmall"], W, n, lambda t: dict(rot=(0, 0, 720 * t)))
    key_loop(o["Buckets"], W, n, lambda t: dict(loc=(0, P * t, 0))); key_loop(o["Hook"], W, n, lambda t: dict(rot=(1.2 * math.cos(TAU * t), 0, 2.6 * math.sin(TAU * t))))

if "deposit" not in sys.argv:
    S = Scene(2, "CopperCavern", "Work")
    S.override("Water", S.fx("WaterMat", "water", speed=.28))
    S.light("Lantern", (-.9, 2.3, 1.2), "ffb870", 1.7, 3.6); S.light("FaceLight", (2.7, 1.9, 1.3), "ffb27a", 1.7, 2.8); S.light("PoolLight", (-.6, 1.1, -2.6), "4affe2", 2.6, 4.2, (.12, 4.0)); S.light("RimLight", (3.6, .8, 1.6), "58e8d8", .7, 2.0)
    for p in LAMPS: S.halo(p, "ffa050", 2.4, .36, .15); S.halo(p, "ffd090", .7, .7, .15)
    S.halo(LB, "ffa050", 1.3, .6, .15); S.halo((-1.0, .85, -4.9), "5affec", 2.6, .22, .03); S.halo((-.7, .35, -2.6), "3affe0", 2.6, .20, .04)
    S.beam("SkyShaft", (-.75, 1.75, -4.3), 2.0, 3.0, "bafff2", .42, 8); S.beam("SkyShaftB", (.55, 1.8, -4.1), .9, 2.8, "bafff2", .40, 12); S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "b8f0ff", .35, 3)
    S.mist("FallsMist", (-.7, .95, -4.55), 3.2, .9, "9ff0e6", .5, .014); S.mist("PoolMist", (-.5, .28, -2.2), 4.2, .6, "7fe8dc", .40, .01)
    S.motes("Spray", (-1.0, .9, -4.8), (.5, .06, .1), "d8fff8", 26, .16, 1.5, (0, .35, .1), 60, (0, .3), a=.35, grow=.4)
    S.motes("Drips", (-.3, 2.9, .3), (2.6, .1, .7), "c8fff4", 10, .045, 1.5, (0, -.1, 0), 2, (0, .1), (0, -3.6, 0), a=.9)
    S.motes("Glints", (.3, 1.5, -.6), (3.8, 1.2, 1.3), "ffcf9a", 40, .05, 6, (.03, .05, 0), 90, (0, .06), a=.8, turb=.4)
    S.burst("c8683a", "ffc080", "58f0dc"); S.write()
split(2, [R, WHEEL, WATER, G1, BK, HOOK], D, anim)
