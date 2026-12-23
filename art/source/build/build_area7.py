"""100 m Sealed Cavern: a hall of black basalt columns around a colossal ringed door. It stays shut; light leaks through every seam."""
from areakit import *

begin(770, crystal=("7a2aff", 1.7), crystal2=("18d4ff", 1.25), ambient=(.62, .60, .98), palette=dict(
    basalt="5a5676", basalt_lo="423e5c", basalt_hi="827ea2", door="8a86a0", door_hi="b4b0c4", door_lo="5d5a76", vio="b98cff", vio_hi="ecdcff", cy="9af0ff", old_iron="6a6070"))
R = Node("Room"); D = Node("CrystalFace", (3, 0, 0)); J = NOISE.uniform
DC = (-.48, 1.22, -3.2)                                    # door centre
CC = (-.48, 1.36, -2.05)                                   # floating crystal
RA = Node("RingOuter", DC); RB = Node("RingInner", DC); CORE = Node("Core", DC); CR = Node("Crystal", CC); SH = Node("Shards", CC); LAN = Node("OldLantern", (-1.98, 2.42, -.55))


def col(x, y, z):                                          # columnar joints: value steps in x, violet mineral bloom low down
    c = PAL[("basalt", "basalt_lo", "basalt", "basalt_hi", "basalt_lo")[int((x + 8 + .12 * math.sin(y * 3)) / .34) % 5]]
    return mixc(c, lin("5a3d8f"), .45 * smooth(1.5, 0, y) * (.5 + .5 * n2(x * 2, y * 2)))
def lip(x):                                                # broken hexagonal column ends make a jagged organ-pipe roof
    k = math.floor((x + 8) / .31); return 3.18 + .30 * math.exp(-((x + .5) / 1.7) ** 2) + .16 * math.sin(k * 2.7) + .05 * math.sin(k * 7.1) - .16 * smooth(3, 5, abs(x - .6))
def inside(x, y): return max(abs(x - DC[0]) / 2.12, (y - 1.1) / 2.3)
def back(x, y): return -1.24 + .10 * n2(x * 2, y) - 2.35 * smooth(1.10, .88, inside(x, y))
shell(R, col, lip, back, nu=52, nv=15, floor="basalt_lo", floor2="basalt", guide=("old_iron", "copper_dark", "leather_dark"), rough=.06, ceil_back=lambda x: lip(x) + .1)

# --- Basalt organ pipes: standing and hanging hexagonal columns ---------------------------------------------------
def hexcol(n, x, z, y0, y1, r, tint=None, down=False):
    c = PAL[tint or NOISE.choice(("basalt", "basalt_lo", "basalt_hi", "basalt"))]; cap = mixc(c, PAL["door_hi"], .35); h = y1 - y0
    n.lathe([(r, -h / 2), (r, h / 2 - .02), (r * .93, h / 2)] if not down else [(r * .93, -h / 2), (r, -h / 2 + .02), (r, h / 2)], (x, (y0 + y1) / 2, z), 6, "Rock", "rock", c, r=(J(-1.5, 1.5), 30 + J(-6, 6), J(-1.5, 1.5)), smooth=False, tintfn=lambda p, m: shade(cap if abs(m.y) > .5 else c, m, .8))
for side, cx in ((-1, -2.62), (1, 1.62)):
    for i in range(11):
        x = cx + side * (.02 + .17 * (i % 4)) - side * .18 * (i // 4); z = -1.25 - .42 * (i // 4) - .12 * (i % 2); hexcol(R, x, z, -.05, (3.7, 2.9, 3.5, 2.4, 2.2, 1.65, 2.7, 1.9, 1.3, 1.0, 1.7)[i], .17)
for i in range(12):
    a = i / 11; x = -2.45 + 4.0 * a; hexcol(R, x, -1.9 - .5 * math.sin(a * math.pi) - .1 * (i % 2), 2.95 + .28 * math.sin(a * math.pi) + J(-.18, .1), 4.0 if i in (0, 11) else 3.75, .19, down=True)
for x, z, h in ((-2.32, -.92, .50), (-2.05, -1.10, .78), (2.42, -1.02, 3.6), (2.72, -1.08, 2.6), (2.98, -1.15, 3.3), (3.28, -1.2, 2.2), (2.2, -1.15, 1.2), (2.55, -.80, .7), (4.35, 1.15, .55), (4.12, 1.32, .3), (-3.02, 1.12, 3.4), (-2.93, 1.34, .42)): hexcol(R, x, z, -.03, h, .17 if h > .6 else .15)
for i in range(17):                                        # broken ends hanging in the cut face
    x = -2.85 + i * .46; hexcol(R, x, 1.30, lip(x) - J(.04, .30), 3.72, J(.15, .20), down=True)

# --- The door --------------------------------------------------------------------------------------------------------
def sector(n, r0, r1, a0, a1, depth, z, tint, gap=.018, k=3, bevel=.02):
    """One curved stone of a ring, centred on the door axis."""
    P = []
    for r, seq in ((r1, range(k + 1)), (r0, range(k, -1, -1))):
        g = math.degrees(gap / r)
        for i in seq: a = math.radians(a0 + g + (a1 - a0 - 2 * g) * i / k); P.append((math.cos(a) * r, math.sin(a) * r))
    n.extrude(P, depth, (DC[0], DC[1], z), "Rock", "rock", tint, bevel=bevel, jitter=.10, sharp=30)
RUNES = [[(0, -1, 0, 1), (0, 1, .7, .4), (0, 0, -.6, .5)], [(-.6, -.9, .6, -.9), (-.6, -.9, 0, 0), (.6, -.9, 0, 0), (0, 0, 0, .9), (-.4, .55, .4, .55)], [(0, -1, 0, -.2), (-.6, .3, 0, 1), (0, 1, .6, .3), (.6, .3, 0, -.2), (0, -.2, -.6, .3)], [(-.5, -1, -.5, .5), (-.5, .5, .5, 1), (.5, 1, .5, -.4), (-.1, -1, .5, -.4)], [(-.6, .9, .6, .9), (0, .9, 0, -.9), (-.5, -.1, 0, -.5), (.5, -.1, 0, -.5)]]
def rune(n, i, at, s, ang=0, mat="Crystal2", tint="cy", w=.17):
    """Unexplained marking, inlaid and glowing. An invented script with no real-world source."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for x0, y0, x1, y1 in RUNES[i % 5]:
        mx, my = (x0 + x1) / 2 * s, (y0 + y1) / 2 * s; L = math.hypot(x1 - x0, y1 - y0) * s
        n.box((L + w * s * .8, w * s, .02), (at[0] + mx * ca - my * sa, at[1] + mx * sa + my * ca, at[2]), mat, "glow", tint, r=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0)) + ang), bevel=0)
def on_ring(r, a): return DC[0] + r * math.cos(math.radians(a)), DC[1] + r * math.sin(math.radians(a))
R.cyl(1.50, .04, (DC[0], DC[1], DC[2] - .16), n=40, mat="Crystal2", strip="glow", tint=lin("1c5fb0"), r=(90, 0, 0))                # light behind the seams
for i in range(16):
    a = i * 22.5; big = i % 4 == 2; sector(R, 1.32, 1.70 if big else 1.60, a, a + 22.5, .46 if big else .36, DC[2], "door_hi" if big else ("door_lo", "door")[i % 2])
    if i % 2: rune(R, i // 2, (*on_ring(1.46, a + 11.25), DC[2] + .195), .085, a + 11.25 - 90)
for i in range(12):
    a = i * 30; sector(RA, .94, 1.28, a, a + 30, .28 if i % 3 else .36, DC[2] + .02, ("door", "door_lo", "door_hi")[i % 3])
    if i % 3 == 0: rune(RA, 2, (*on_ring(1.11, a + 15), DC[2] + .212), .105, a + 15 - 90)
    else: RA.cyl(.045, .06, (*on_ring(1.11, a + 15), DC[2] + .17), n=6, tint="copper_dark", r=(90, 0, 0), strip="plate")
for i in range(8):
    a = i * 45 + 22.5; sector(RB, .56, .90, a, a + 45, .30 if i % 2 else .24, DC[2] + .04, ("door_lo", "door")[i % 2])
    if i % 2: rune(RB, 1, (*on_ring(.73, a + 22.5), DC[2] + .202), .10, a + 22.5 - 90, "Crystal", "vio")
for i in range(6): a = i * 60; sector(CORE, .17, .52, a, a + 60, .26, DC[2] + .06, "door_hi" if i % 2 else "door", k=2)
CORE.lathe([(.16, 0), (.13, .08), (0, .13)], (DC[0], DC[1], DC[2] + .12), 8, "Crystal", "glow", "vio", r=(90, 0, 0), smooth=False, caps=False)
for a in (45, 135, 225, 315):                              # four great clamps hold it shut
    x, y = on_ring(1.32, a); R.box((.50, .24, .20), (x, y, DC[2] + .26), "Iron", "plate", "old_iron", r=(0, 0, a), bevel=.03); R.box((.12, .34, .24), (*on_ring(1.12, a), DC[2] + .28), "Iron", "plate", "copper_dark", r=(0, 0, a), bevel=.02)
    R.cyl(.05, .07, (x, y, DC[2] + .39), n=6, tint="brass", r=(90, 0, 0))
def chain(a, b, sag, k, s=.085):
    P = rope(Node("tmp"), a, b, sag, .01, k); Node.all.pop()
    for i, (p, q) in enumerate(zip(P, P[1:])):
        p, q = Vector(p), Vector(q); d = q - p; m = (p + q) / 2; ang = math.degrees(math.atan2(d.y, d.x)); w = .2 if i % 2 else 1
        R.lathe([(s * .62, -.018), (s, -.018), (s, .018), (s * .62, .018), (s * .62, -.018)], m, 8, "Iron", "steel", "old_iron", r=(90 if i % 2 else 25, 0, ang), caps=False, squash=(d.length / s * .66, 1))
for a, b, sg in (((-2.30, 2.62, -2.1), (*on_ring(1.5, 135), DC[2] + .36), .10), ((1.32, 2.62, -2.1), (*on_ring(1.5, 45), DC[2] + .36), .10), ((-2.35, .55, -2.0), (*on_ring(1.5, 225), DC[2] + .36), .05), ((1.38, .55, -2.0), (*on_ring(1.5, 315), DC[2] + .36), .05)): chain(a, b, sg, 8)

# --- Approach: steps, broken pedestal, the crystal nobody can explain --------------------------------------------------
R.grid(lambda u, v: (-2.6 + 4.2 * u, -.02 + .05 * v, -1.45 - 2.1 * v), 14, 7, lambda c, m: shade(mixc(PAL["basalt_lo"], PAL["door_lo"], .5 + .5 * n2(c.x * 3, c.z * 3)), m), label="hall_floor")
for i, (w, z) in enumerate(((2.5, -2.65), (2.1, -2.85))): R.box((w, .13, .7), (DC[0], .06 + .12 * i, z), "Rock", "rock", "door" if i else "door_lo", bevel=.025)
for i, (r, h) in enumerate(((.52, .12), (.40, .12), (.26, .26))): R.cyl(r, h, (CC[0], (.06, .18, .37)[i], CC[2]), n=6, mat="Rock", strip="rock", tint=("door_lo", "door", "door_hi")[i], r=(0, 30, 0), bevel=.02, sharp=30)
for i in range(5): a = -90 + (i - 2) * 24; rune(R, i, (CC[0] + .40 * math.sin(math.radians((i - 2) * 24)) * .9, .185, CC[2] + .355), .04, 0, "Crystal", "vio", .22)
CR.lathe([(0, -.44), (.10, -.24), (.205, .02), (.16, .20), (0, .46)], CC, 6, "Crystal", "glow", "vio", smooth=False, caps=False, tintfn=lambda c, m: mixc(PAL["vio"], PAL["vio_hi"], .5 + .5 * m.y + J(-.35, .35)))
for i in range(7):
    a = TAU * i / 7; q = .40 + .07 * (i % 2); p = (CC[0] + q * math.cos(a), CC[1] + .30 * math.sin(i * 2.3), CC[2] + q * math.sin(a)); s = J(.05, .10)
    if i % 3: SH.rock((s, s * 1.5, s), p, "door", n=8, r=(J(0, 90),) * 3)
    else: crystal(SH, (p[0], p[1] - s, p[2]), (p[0] + s * .3, p[1] + s, p[2]), s * .45, "cy", "vio_hi", mat="Crystal2", strip="glow")

# --- Light in the rock: cracks spreading from the hall into the cut face and down below the floor ---------------------------
SF = Surface(R)
for pts in ([(-2.6, 3.62), (-1.7, 3.74)], [(1.5, 3.76), (2.4, 3.62)], [(3.5, 3.60), (4.3, 3.72)]): crack(R, SF, pts, .04, "cy", "Crystal2", branch=.35)
for pts in ([(-4.75, .5), (-4.3, 1.3), (-4.5, 2.2), (-3.9, 3.0)], [(2.5, 2.9), (3.3, 2.6), (3.9, 2.95), (4.4, 2.7)]): crack(R, SF, pts, .06, "vio", "Crystal", start=-.7, branch=.35)
class Flat:                                                # bedrock front plane belongs to surround.glb
    @staticmethod
    def z(x, y, start=0): return 1.50
for pts, m, t in (([(-1.2, -.06), (-.95, -.5), (-1.25, -.95), (-1.05, -1.6)], "Crystal2", "cy"), ([(.4, -.05), (.15, -.45), (.45, -.9), (.3, -1.35)], "Crystal", "vio"), ([(3.1, -.05), (3.35, -.45), (3.0, -.9), (3.2, -1.65)], "Crystal", "vio"), ([(-3.6, -.10), (-3.3, -.5), (-3.5, -.85)], "Crystal2", "cy")): crack(R, Flat, pts, .08, t, m, branch=.45, wob=.07)
for i, (x, y) in enumerate(((-3.62, 2.75), (-4.25, 1.75), (-3.75, .85))): rune(R, i + 1, (x, y, SF.z(x, y, -.9) + .05), .17, J(-6, 6), "Crystal2", "cy", .15)
for i, (x, y) in enumerate(((3.35, 2.1), (3.8, 2.45), (4.2, 2.15))): R.box((.36, .44, .10), (x, y, -1.12), "Rock", "rock", "door_lo", bevel=.03, r=(0, 0, J(-6, 6))); rune(R, i, (x, y, -1.055), .11, 0, "Crystal2", "cy", .17)

# --- The last expedition: camp left in a hurry -------------------------------------------------------------------------------
lx, ly, lz = LAN.pivot; R.rod((lx, ly + .02, lz), (lx, 3.45, lz), .012, 4, tint="iron_dark"); LAN.rod((lx, ly, lz), (lx, ly - .12, lz), .01, 4, tint="iron_dark"); lantern(LAN, (lx, ly - .34, lz), 1.5, .02)
crate(R, (.98, 0, -.92), .40, 12); crate(R, (1.38, 0, -1.0), .32, -14, "ochre_dark")
R.box((.24, .035, .18), (.98, .43, -.86), "Timber", "cloth", "roof_red", r=(0, 14, 0), bevel=0); R.box((.22, .02, .165), (.98, .455, -.86), "Timber", "cloth", "cream", r=(0, 14, 0), bevel=0)     # field journal
for a in (0, 120, 240): R.rod((-1.72, .92, -.95), (-1.72 + .30 * math.cos(math.radians(a + 20)), 0, -.95 + .22 * math.sin(math.radians(a + 20))), .018, 5, mat="Timber", strip="beam", tint="ochre")
R.cyl(.05, .30, (-1.70, 1.02, -.93), n=10, r=(0, 25, 82), tint="brass", bevel=.01); R.cyl(.065, .05, (-1.555, 1.045, -.865), n=10, r=(0, 25, 82), tint="copper"); R.cyl(.07, .05, (-1.72, .93, -.95), n=8, tint="brass")
R.lathe([(.14, 0), (.16, .05), (.15, .10)], (.42, .10, -.95), 10, "Timber", "cloth", "roof_moss", r=(0, 0, 90)); R.box((.42, .20, .22), (.42, .10, -.95), "Timber", "cloth", "roof_moss", bevel=.07)       # bedroll
R.rock((.24, .15, .22), (.10, .075, -.86), "copper", n=18, mat="Iron", strip="plate", flat=.4); R.cyl(.15, .02, (.10, .02, -.86), n=12, tint="copper_dark", strip="plate")                                      # dropped helmet
for x, z, s, m in ((-.95, -1.0, .24, "Crystal"), (1.92, -1.05, .34, "Crystal2"), (-2.62, -.70, .30, "Crystal2"), (4.4, .85, .42, "Crystal")): cluster(R, (x, 0, z), s, "vio" if m == "Crystal" else "cy", "vio_hi", 6, mat=m, strip="glow")
for x in (-1.6, .5, 2.3, 3.7): cluster(R, (x, lip(x) - .05, 1.22), .22, "vio", "vio_hi", 5, (0, -1, 0), mat="Crystal", strip="glow")
rubble(R, ("basalt", "basalt_hi", "door"), 18); fringe(R, col, "basalt_hi", mat="Rock", strip="rock", count=22)

# --- Ore face: violet crystal breaking through basalt, tips burning cyan ------------------------------------------------------------
for x, z, h, r in ((4.32, -.62, 2.0, .27), (3.92, -.78, 1.55, .26), (3.62, -.50, 1.05, .25), (4.22, -.12, 1.25, .26), (3.84, -.02, .78, .25), (3.42, .02, .58, .24), (4.12, .42, .62, .25), (3.62, .52, .36, .24), (3.18, .30, .30, .20), (4.38, .85, .34, .22), (3.12, -.40, .72, .2)): hexcol(D, x, z, -.03, h, r)
def big(b, t, r, c="vio", m="Crystal"): crystal(D, b, t, r, c, "vio_hi", mat=m, strip="glow", point=.2)
big((3.85, .5, -.10), (3.42, 2.10, .10), .20); big((3.70, .4, .15), (3.02, 1.38, .32), .155); big((4.0, .7, -.1), (4.12, 2.42, .05), .17); big((4.05, .4, .35), (4.48, 1.55, .45), .14); big((3.62, .2, .45), (3.25, .82, .80), .11, "cy", "Crystal2"); big((3.95, .3, .5), (4.02, 1.12, .80), .12, "cy", "Crystal2"); big((3.42, .3, .2), (2.90, .90, .30), .10)
cluster(D, (3.35, .10, .80), .30, "vio", "vio_hi", 6, (-.3, 1, .4), mat="Crystal", strip="glow"); cluster(D, (4.28, .30, .92), .28, "cy", "vio_hi", 6, (.2, 1, .4), mat="Crystal2", strip="glow")
for x, y, z in ((2.98, .06, .75), (3.72, .06, 1.08)): boulder(D, (x, y, z), .18, "basalt_hi", True)
Marker("Ore", (2.85, .75, .15), D)

light((CC[0], CC[1], CC[2] + .3), "a060ff", 3.0, 1.3); light((DC[0], DC[1], DC[2] + 1.0), "58c8ff", 2.0, 1.6); light((DC[0], 3.0, -2.2), "6a50ff", 1.6, 1.4)
light((3.5, 1.2, 1.1), "a868ff", 2.4, 1.3); light((3.2, .5, 1.4), "50d8ff", 1.0, .9); light((lx, ly - .4, lz + .2), "ffb060", 2.6, 1.1); light((-4, 3.8, .6), "8090ff", 1.3, 1.6); light((-4.0, 1.8, -.5), "50c8ff", .9, 1.0); light((.9, .7, .3), "b080ff", .8, 1.3)
light((1.6, 2.6, 1.8), "9098ff", .9, 1.6)

def anim(o):
    W, n = "Work", 360                                     # 12 s; rings advance one symmetry step, so the loop is seamless
    def ease(t): return t * t * (3 - 2 * t)
    key_loop(o["RingOuter"], W, n, lambda t: dict(rot=(0, 0, 90 * t))); key_loop(o["RingInner"], W, n, lambda t: dict(rot=(0, 0, -90 * t))); key_loop(o["Core"], W, n, lambda t: dict(rot=(0, 0, 120 * t)))
    key_loop(o["Crystal"], W, n, lambda t: dict(loc=(0, .06 * math.sin(TAU * 3 * t), 0), rot=(0, 360 * t, 0), scale=(1, 1, 1))); key_loop(o["Shards"], W, n, lambda t: dict(loc=(0, .04 * math.sin(TAU * 2 * t), 0), rot=(0, -360 * t, 0)))
    key_loop(o["OldLantern"], W, n, lambda t: dict(rot=(1.2 * math.cos(TAU * 3 * t), 0, 3 * math.sin(TAU * 3 * t))))
    # Discovery, 6 s, played once: rings race and lock in turn, the crystal flares, everything settles into the rest pose. The door never opens.
    D_, m = "Discover", 180
    key_loop(o["RingOuter"], D_, m, lambda t: dict(rot=(0, 0, 360 * ease(min(1, t / .72))))); key_loop(o["RingInner"], D_, m, lambda t: dict(rot=(0, 0, -540 * ease(min(1, t / .58)) - 180 * ease(max(0, min(1, (t - .6) / .2)))))); key_loop(o["Core"], D_, m, lambda t: dict(rot=(0, 0, 360 * ease(max(0, min(1, (t - .3) / .5))))))
    key_loop(o["Crystal"], D_, m, lambda t: dict(loc=(0, .34 * math.sin(math.pi * t) ** 2, 0), rot=(0, 1080 * ease(t), 0), scale=(1 + .45 * math.sin(math.pi * ease(t)) ** 4,) * 3)); key_loop(o["Shards"], D_, m, lambda t: dict(loc=(0, .20 * math.sin(math.pi * t) ** 2, 0), rot=(0, -1080 * ease(t), 0)))
    key_loop(o["OldLantern"], D_, m, lambda t: dict(rot=(0, 0, 9 * math.sin(TAU * 4 * t) * math.sin(math.pi * t))))

if "deposit" not in sys.argv:
    S = Scene(7, "SealedCavern", "Work")
    S.light("CrystalLight", (CC[0], CC[1] + .1, -1.2), "9a5cff", 2.6, 3.8, (.22, 4.0)); S.light("FaceLight", (3.0, 1.5, 1.4), "a878ff", 1.9, 2.8, (.15, 3.0)); S.light("CampLantern", (lx + .1, ly - .3, .5), "ffb060", 1.6, 2.8, (.1, 2.0, "flicker")); S.light("SeamLight", (.9, .9, 1.6), "60ccff", .8, 3.0, (.3, 6.0))
    S.halo((lx, ly - .34, lz), "ffa050", 2.2, .40, .12); S.halo((lx, ly - .34, lz), "ffd090", .7, .7, .12)
    S.halo(CC, "9a50ff", 3.0, .50, .05); S.halo(CC, "e0c8ff", 1.0, .55, .05); S.halo((DC[0], DC[1], DC[2] + .5), "30b8ff", 4.4, .30, .04); S.halo((3.6, 1.2, .4), "8a40ff", 2.6, .34, .05); S.halo((3.3, .6, .9), "30d0ff", 1.3, .35, .06)
    S.beam("CrystalShaft", (CC[0], 2.25, CC[2] + .25), 1.0, 2.4, "b890ff", .55); S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "a0b0ff", .30, 3)
    for i, (x, y, r, w) in enumerate(((-1.35, 2.2, 28, .5), (.40, 2.2, -28, .5), (-1.75, 1.35, 72, .36), (.80, 1.35, -72, .36))): S.beam(f"SeamRay{i}", (x, y, DC[2] + .7), w, 1.7, "48c8ff", .30, 180 + r)
    S.mist("HallMist", (-.5, .30, -1.75), 4.4, .75, "7a60d8", .50, .010); S.mist("DeepMist", (-.5, .45, -2.45), 3.8, .8, "4a90e0", .38, -.008)
    S.motes("Wisps", (CC[0], .5, CC[2]), (.7, .1, .4), "a070ff", 26, .075, 4.5, (0, .35, 0), 18, (0, .15), color2="40d8ff", a=1, turb=1.4)
    S.motes("SeamSparks", (DC[0], DC[1], DC[2] + .35), (1.3, 1.1, .05), "70e4ff", 26, .055, 3.0, (0, .10, .1), 60, (0, .1), a=1, turb=.8)
    S.motes("VoidDust", (.6, 1.6, .4), (3.6, 1.4, .9), "b8a0ff", 40, .045, 8, (0, .05, 0), 90, (0, .05), a=.7, turb=.5)
    S.burst("6a48b8", "c090ff", "50e0ff", count=18); S.write()
split(7, [R, RA, RB, CORE, CR, SH, LAN], D, anim)
