"""65 m Golden Cavern: a natural cathedral of white quartz. Gold veins climb the vault, a shaft of sun falls on the
great nugget at the end of the nave, and a brass and red enamel trommel washes the ore over a glittering sluice."""
from areakit import *

begin(565, crystal=("ff8a08", .34), ambient=(1.16, .92, .84), palette=dict(
    quartz="efe6ea", quartz_lo="c4a9ae", quartz_warm="f6dfc0", plum="74435e", plum_lo="4f2e4c", plum_hi="96627c", gold="f7a71c", gold_hi="ffd052", gold_lo="b8690f",
    enamel="c0232f", enamel_lo="861a2c", polish="f0c05a", stream="d98f2c", syrup="d98a26", velvet="5a2350"))
R = Node("Room"); D = Node("GoldFace", (3, 0, 0)); J = NOISE.uniform
WATER = Node("Water")
NX = -.92                                                                    # nave axis
DC = (1.02, 1.42, -1.12); DR = .43                                           # trommel centre and radius
DRUM = Node("Trommel", DC); PIN = Node("Pinion", (.30, .84, -1.12)); PC = (-.42, .80, -.80); PAD = Node("Paddle", PC)
GV = Node("Governor", (.30, 2.02, -1.12)); CH = (1.12, 3.05, .25); CHAN = Node("Chandelier", CH); SB = (-2.02, .78, -.80); SCALE = Node("Scale", SB)


def col(x, y, z):
    """Plum host rock crossed by broad milky quartz reefs that lean toward the ore face."""
    t = n2(x * .75 - y * .55, y * .9 + x * .35, 1) + .22 * n2(x * 2.6, y * 2.2, 5)
    host = mixc(PAL["plum_lo"], PAL["plum"], .5 + .5 * n2(x * 1.3, y * 2.4, 3)); q = mixc(PAL["quartz_lo"], PAL["quartz"], .5 + .6 * n2(x * 2.1, y * 1.7, 8))
    return mixc(host, q, smooth(.02, .26, t) * (1 - .92 * smooth(-1.9, -2.9, z)))
def lip(x):                                                                  # pointed vault over the nave, a lower side chapel over the works
    a = 3.74 - .52 * abs(x - NX) ** 1.15; b = 3.36 - .16 * abs(x - 1.5) ** 1.6; return max(a, b, 2.92) + .05 * n2(x * 2.5, 2, 4)
def inside(x, y):                                                            # tall lancet opening
    h = max(0, (y - 1.2) / 2.35); w = 1.50 * (1 - h ** 1.9 * .82) if h < 1 else .05; return abs(x - NX) / max(w, .05) * .9 + .05 * n2(x * 3, y * 3)
def back(x, y): return -1.34 + .15 * n2(x * 1.4, y * 1.2, 6) - 4.9 * smooth(1.04, .70, inside(x, y)) * smooth(3.75, 3.2, y) - .5 * smooth(.95, .75, abs(x - 1.1)) * smooth(.95, .75, abs(y - 1.45))
shell(R, col, lip, back, nu=52, nv=18, floor="plum", floor2="quartz_lo", guide=("polish", "enamel", "plum_lo"), rough=.09, ceil_back=lambda x: lip(x) + .06, blocks=14)

# --- Nave floor: quartz steps with a glittering stream down the middle ----------------------------------------------
R.grid(lambda u, v: (NX + (2 * u - 1) * 1.75, -.06 + .58 * v, -1.45 - 4.9 * v), 10, 9, lambda c, m: shade(mixc(PAL["plum"], PAL["quartz_lo"], .35 + .4 * n2(c.x * 3, c.z * 2)), m), label="nave_floor")
R.grid(lambda u, v: (NX - 1.9 + 3.8 * u, 1.2 + 2.9 * v, -6.35 + .5 * v), 6, 5, lambda c, m: shade(mixc(PAL["plum"], PAL["plum_lo"], (c.y - 1.2) / 2.4), m), label="nave_backing")   # closes the vault behind the sunburst
ST = [(-1.72 - .56 * i, .055 + .082 * i, 1.18 - .105 * i) for i in range(6)]
for i, (z, y, w) in enumerate(ST):
    for s in (-1, 1): R.box((w - .20, .13, .60), (NX + s * (w / 2 + .10), y - .05, z), "Rock", "rock", "quartz" if i % 2 else "quartz_warm", bevel=.03, jitter=.05)
    R.box((.42, .06, .60), (NX, y - .06, z), "Rock", "rock", "gold_lo", bevel=0)
    if i in (1, 3, 5):
        for s in (-1, 1): NP = (NX + s * (w - .16), y + .02, z); R.lathe([(.05, 0), (.028, .05), (.022, .22), (.06, .27), (.045, .30)], NP, 7, tint="polish", strip="plate"); R.rock((.055, .09, .055), (NP[0], NP[1] + .34, NP[2]), C3("glow"), n=9, mat="Lamp", strip="glow")

def gilt(c, m):                                                              # polished facets: amber underneath, pale gold on top
    k = .5 + .42 * m.y - .30 * m.x + J(-.16, .16); return mixc(PAL["gold_lo"], PAL["gold"], k * 2) if k < .5 else mixc(PAL["gold"], PAL["gold_hi"], k * 2 - 1)

kit.sheet(WATER, (NX - .21, .055, -1.40), (NX + .21, .055, -1.40), (NX + .15, .50, -4.80), (NX - .15, .50, -4.80), "syrup", nu=3, nv=12)

# --- Columns: stalactites and stalagmites long since joined, collared in gold -------------------------------------------
def column(x, z, y0, h, r0, seed=0, sides=10, k=10):
    prof = []
    for i in range(k + 1): t = i / k; prof.append((r0 * (.46 + .54 * abs(2 * t - .94) ** 2.1) * (1 + .09 * math.sin(i * 2.4 + seed)), h * t))
    def tint(c, m):
        t = (c.y - y0) / h; a = math.atan2(c.x - x, c.z - z); g = smooth(.62, .85, n2(a * 3 + t * 5, t * 6, seed)) if t < .30 or t > .74 else 0
        return shade(mixc(mixc(PAL["quartz"], PAL["quartz_lo"], .5 + .5 * math.sin(a * 6 + seed)), PAL["gold"], g), m, .8)
    R.lathe(prof, (x, y0, z), sides, "Rock", "rock", "quartz", caps=False, r=(0, seed * 40, 0), smooth=False, tintfn=tint)
    for t, q in ((.30, 1.0), (.72, 1.0)):                                    # hammered collars
        i = t * k; rr = r0 * (.46 + .54 * abs(2 * t - .94) ** 2.1); R.lathe([(rr * 1.05, -.05 * r0 / .4), (rr * 1.28, -.02), (rr * 1.28, .02), (rr * 1.05, .05 * r0 / .4)], (x, y0 + h * t, z), sides, "Ore", "ore", "gold", caps=False)
    for i in range(5): a = i * 1.26 + seed; R.lathe([(r0 * .36, 0), (r0 * .22, .10 * h), (0, .24 * h)], (x + math.cos(a) * r0 * .72, y0 - .02, z + abs(math.sin(a)) * r0 * .5), 6, "Rock", "rock", "quartz", caps=False, smooth=False, tintfn=lambda c, m: shade("quartz", m, .8))
column(-2.60, -.98, 0, 3.5, .44, 1); column(2.62, -1.04, 0, 3.4, .42, 4); column(-2.90, 1.12, 0, 3.45, .17, 2, 8)
for i, (z, s) in enumerate(((-2.35, .86), (-3.25, .70), (-4.15, .58))):
    for sx in (-1, 1): column(NX + sx * (1.22 * s + .12), z, .06 + .11 * i, 3.3 - .1 * i, .34 * s, i * 2 + sx, 8, 8)
# organ pipes: clustered stalactites along the vault
for x, y, z, L, q in ((-1.75, 3.25, -1.6, .95, .13), (-1.50, 3.4, -2.0, .65, .10), (-.05, 3.25, -1.7, .85, .12), (-.32, 3.4, -2.1, .55, .10), (-1.42, 3.2, -3.0, .62, .10), (-.40, 3.2, -3.1, .7, .10), (-1.3, 3.0, -4.6, .5, .09), (-.55, 3.0, -4.7, .42, .09), (-2.1, 3.0, -1.35, .55, .11), (.35, 3.1, -1.25, .5, .10)): spike(R, (x, y, z), L, q, "quartz_lo", "gold_hi")
for x, L, q in ((-2.35, .50, .12), (-2.05, .30, .09), (.42, .34, .10), (.68, .52, .12), (2.02, .30, .10), (2.35, .50, .13), (2.62, .28, .09), (3.55, .42, .12), (3.85, .6, .14), (4.15, .32, .10)): spike(R, (x, lip(x) + .08, 1.18), L, q, "quartz_lo" if L < .4 else "quartz", "gold")

# --- The great nugget on its altar, crowned by a natural sunburst of crystals ------------------------------------------------
AY = .50; AZ = -5.1
for r, y, h, t in ((1.02, AY, .13, "quartz_lo"), (.78, AY + .13, .13, "quartz"), (.54, AY + .26, .14, "quartz_warm")):
    R.lathe([(r, 0), (r * 1.02, h * .7), (r * .95, h), (0, h)], (NX, y, AZ), 14, "Rock", "rock", t, squash=(1, .55), caps=False, smooth=False)
    R.lathe([(r * 1.035, h * .55), (r * 1.05, h * .68), (r * 1.035, h * .8)], (NX, y, AZ), 14, "Ore", "ore", "gold", squash=(1, .55), caps=False)
NY = AY + .40
for i in range(13):
    a = math.radians(-12 + 204 * i / 12); L = (1.18 if i % 2 == 0 else .82) * (1 + .14 * math.sin(a)); d = Vector((math.cos(a), math.sin(a), -.05)); c = Vector((NX, NY + .30, AZ - .22)); crystal(R, c + d * .22, c + d * L, .075 if i % 2 == 0 else .055, "gold_lo", "gold_hi", 5, "Crystal", "ore")
for sz, at, r in (((.66, .62, .5), (0, .28, 0), (0, 20, 8)), ((.42, .40, .40), (-.24, .16, .12), (10, 50, -12)), ((.40, .44, .38), (.23, .20, .10), (0, 10, 18)), ((.36, .34, .34), (.06, .58, .02), (12, 70, 20)), ((.24, .22, .22), (-.16, .50, .14), (0, 30, 40)), ((.22, .18, .2), (.05, .10, .28), (0, 0, 0))):
    R.rock(sz, (NX + at[0], NY + at[1], AZ + at[2]), C3("gold"), n=22, r=r, mat="Ore", strip="ore", tintfn=gilt)
for i in range(9): a = TAU * i / 9; boulder(R, (NX + math.cos(a) * J(.5, .9), AY + .14 + .10 * (abs(math.cos(a)) < .7), AZ + .12 + abs(math.sin(a)) * .32), J(.07, .13), "gold" if i % 3 else "gold_hi", True, "Ore", "ore")

# --- Veins: quartz reefs with gold climbing through them --------------------------------------------------------------------------
SF = Surface(R)
def gild(pts, w, br=.45): crack(R, SF, pts, w, "gold", "Crystal", "ore", .02, .11, .035, -.55, br * .6); crack(R, SF, pts, w * .34, "gold_hi", "Crystal", "ore", .034, .11, .02, -.55, 0)
gild([(4.45, 1.1), (4.05, 1.75), (3.45, 2.15), (3.0, 2.75), (2.3, 3.2)], .22); gild([(3.45, 2.15), (3.75, 2.7), (4.2, 3.15)], .15); gild([(3.0, 2.6), (2.45, 2.35), (1.95, 2.45), (1.35, 2.2), (.85, 2.35)], .15)
gild([(1.95, 2.45), (1.55, 2.85), (.95, 3.0)], .12); gild([(.62, .25), (.72, .9), (.60, 1.5), (.78, 2.3), (.62, 3.0)], .15)
gild([(-4.75, .2), (-4.35, .9), (-4.45, 1.6), (-3.85, 2.3), (-3.6, 3.3)], .20); gild([(-4.42, 1.5), (-4.8, 2.2), (-4.65, 3.0)], .12); gild([(-3.9, 2.25), (-3.2, 2.0), (-2.75, 2.4)], .12); gild([(-4.3, .9), (-3.7, .8), (-3.2, 1.15)], .12)
for x, y, s in ((3.45, 2.15, .24), (3.0, 2.68, .20), (1.95, 2.45, .18), (4.05, 1.75, .22), (-4.42, 1.55, .22), (-3.85, 2.3, .20), (.72, .9, .16)): boulder(R, (x, y, SF.z(x, y, -.55) + .03), s, "gold", mat="Ore", strip="ore", n_=16)
for pts, w in (([(-2.9, 3.86), (-2.0, 3.62)], .12), ([(.6, 3.84), (1.5, 3.62), (2.4, 3.80), (3.4, 3.45), (4.7, 3.65)], .15), ([(3.4, 3.45), (4.0, 3.2), (4.8, 3.1)], .11), ([(4.75, .5), (4.82, 1.3), (4.72, 2.1), (4.85, 2.9)], .12)): crack(R, SF, pts, w, "gold", "Crystal", "ore", .02, .13, .045, 3, .25)

# --- Trommel: brass bars, red enamel ends, tumbling nuggets ----------------------------------------------------------------------------
X0, X1 = DC[0] - .72, DC[0] + .66
def around(a, r=DR): return DC[1] + math.cos(a) * r, DC[2] + math.sin(a) * r
for i in range(16):
    a = TAU * i / 16; y, z = around(a); DRUM.box((1.16, .045, .035), (DC[0], y, z), "Iron", "steel", "polish" if i % 2 else "gold_hi", r=(-math.degrees(a) + 90, 0, 0) if False else (math.degrees(a), 0, 0), bevel=0, axis=0)
for x, w, q, t in ((X0 + .09, .17, .07, "enamel"), (X1 - .09, .17, .07, "enamel"), (DC[0] - .22, .045, .03, "polish"), (DC[0] + .18, .045, .03, "polish")):
    DRUM.ring(DR + q, w, .09, (x, *DC[1:]), 18, tint=t, r=(0, 0, 90), strip="plate")
    if t == "enamel":
        for s in (-1,): DRUM.ring(DR + q + .018, .028, .03, (x + s * .075, *DC[1:]), 18, tint="polish", r=(0, 0, 90))
        for i in range(8): y, z = around(TAU * i / 8, DR + q + .012); DRUM.rock((.075, .06, .06), (x, y, z), C3("gold_hi"), n=8, mat="Ore", strip="ore")
with at_base(DRUM, T(X0 - .045, *DC[1:], r=(0, 0, 90))): DRUM.gear(DR + .11, .06, (0, 0, 0), teeth=24, tint="polish", r=(0, 0, 0), tooth=.12)
for i in range(9): a = TAU * i / 9; y, z = around(a, DR * .72); boulder(DRUM, (DC[0] + J(-.45, .45), y, z), J(.13, .2), "gold" if i % 3 else "quartz", True, "Ore", "ore")
PIN.rod((X0 - .10, .84, -1.12), (X0 + .12, .84, -1.12), .035, 8, tint="iron")
with at_base(PIN, T(X0 - .045, .84, -1.12, r=(0, 0, 90))): PIN.gear(.115, .08, (0, 0, 0), teeth=6, tint="enamel", r=(0, 0, 0))
# cradle: scrolled enamel frames, rollers, brass finials
for x in (X0 + .09, X1 - .09):
    for s in (-1, 1):
        R.beam((x, .0, DC[2] + s * .52), (x, 1.02, DC[2] + s * .34), .11, tint="enamel", mat="Iron", strip="plate", bevel=.02); R.cyl(.075, .16, (x, 1.03, DC[2] + s * .33), n=10, r=(0, 0, 90), tint="polish", bevel=.01)
        R.box((.17, .07, .17), (x, .035, DC[2] + s * .52), "Iron", "plate", "polish", bevel=.02)
    R.box((.09, .12, .9), (x, .60, DC[2]), "Iron", "plate", "enamel_lo", bevel=.02, axis=2); R.cyl(.055, .035, (x, .60, DC[2] + .47), n=8, r=(90, 0, 0), tint="polish")
R.box((1.36, .10, .08), (DC[0] - .03, .93, DC[2] + .40), "Iron", "plate", "enamel", bevel=.02); R.box((1.36, .025, .09), (DC[0] - .03, .99, DC[2] + .40), "Iron", "steel", "polish", bevel=0)
for i in range(5): R.gear(.055, .03, (DC[0] - .5 + i * .23, .93, DC[2] + .455), teeth=6, tint="gold_hi")
# engine post and governor
gx, gy, gz = GV.pivot; R.lathe([(.12, 0), (.12, .05), (.07, .10), (.055, .55), (.05, 1.0), (.08, 1.05), (.10, 1.12), (.04, 1.16)], (gx - .16, .84, gz), 10, tint="enamel", strip="plate"); R.box((.26, .84, .30), (gx - .16, .42, gz), "Rock", "rock", "quartz", bevel=.03); R.box((.32, .05, .36), (gx - .16, .85, gz), "Iron", "plate", "polish", bevel=.012)
with at_base(GV, T(-.16, 0, 0)):
    GV.rod((gx, gy - .06, gz), (gx, gy + .46, gz), .02, 6, tint="polish"); GV.rock((.09, .09, .09), (gx, gy + .48, gz), C3("gold_hi"), n=12, mat="Ore", strip="ore"); GV.cyl(.05, .05, (gx, gy + .08, gz), n=8, tint="enamel")
    for s in (-1, 1): GV.rod((gx, gy + .42, gz), (gx + s * .20, gy + .22, gz), .012, 5, tint="polish"); GV.rod((gx, gy + .08, gz), (gx + s * .20, gy + .22, gz), .010, 5, tint="iron"); GV.lathe([(0, -.065), (.046, -.046), (.065, 0), (.046, .046), (0, .065)], (gx + s * .21, gy + .21, gz), 9, "Ore", "ore", "gold_hi", caps=False)
GV.pivot.x -= .16
# feed hopper
R.box((.46, .36, .46), (X1 + .16, 2.04, DC[2] + .02), "Iron", "plate", "enamel", bevel=.025, taper=(1.45, 1.35)); R.box((.72, .05, .68), (X1 + .16, 2.23, DC[2] + .02), "Iron", "plate", "polish", bevel=.012); R.beam((X1 + .20, 1.90, DC[2]), (X1 - .04, 1.52, DC[2]), .24, mat="Iron", strip="plate", tint="enamel_lo", bevel=.02)
for i in range(7): boulder(R, (X1 + .16 + J(-.24, .24), 2.29 + J(0, .06), DC[2] + J(-.1, .24)), J(.13, .22), "gold" if i % 2 else "quartz", True, "Ore", "ore")
for s in (-1, 1): R.beam((X1 + .16 + s * .20, 0, DC[2] + .02), (X1 + .16 + s * .20, 1.9, DC[2] + .02), .08, tint="enamel_lo", mat="Iron", strip="plate", bevel=.01)

# --- Sluice: enamel trough, gold-catching riffles, paddle wheel, brimming pan ------------------------------------------------------------------
A, B = Vector((1.74, .60, -.80)), Vector((-1.22, .34, -.80)); ang = math.degrees(math.atan2(A.y - B.y, A.x - B.x)); L = (A - B).length; M = (A + B) / 2
with at_base(R, T(*M, r=(0, 0, ang))):
    R.box((L, .04, .40), (0, 0, 0), strip="planks", tint="velvet", bevel=0, axis=0)
    for s in (-1, 1): R.box((L, .15, .035), (0, .06, s * .20), "Iron", "plate", "enamel", bevel=.008, axis=0); R.box((L + .03, .028, .06), (0, .142, s * .20), "Iron", "steel", "polish", bevel=.006, axis=0)
    for i in range(11): R.box((.03, .055, .37), (-L / 2 + .18 + i * .27, .045, 0), "Iron", "steel", "polish", bevel=0); boulder(R, (-L / 2 + .24 + i * .27, .055, J(-.1, .1)), J(.06, .1), "gold", True, "Ore", "ore")
    for i in range(5): x = -L / 2 + .3 + i * .58; R.cyl(.032, .025, (x, .06, .225), n=7, r=(90, 0, 0), tint="gold_hi")
    kit.sheet(WATER, (-L / 2, .078, .18), (-L / 2, .078, -.18), (L / 2, .078, -.18), (L / 2, .078, .18), "stream", nu=2, nv=10)
for t in (.10, .48, .88):
    p = B.lerp(A, t)
    for s in (-1, 1): R.beam((p.x + s * .10, 0, p.z + .15), (p.x, p.y - .02, p.z + .15), .05, tint="polish", mat="Iron", strip="steel", bevel=0)
for z in (-.64, -.80, -.95): kit.sheet(WATER, (B.x - .20, .19, z + .05), (B.x - .09, .19, z + .06), (B.x + .02, B.y + .08, z + .05), (B.x - .03, B.y + .085, z + .04), "syrup", nu=2, nv=3)
R.lathe([(.20, 0), (.34, .17), (.37, .20), (.34, .21), (.31, .17)], (-1.42, 0, -.80), 16, tint="polish", strip="plate"); pool(WATER, (-1.42, .185, -.80), .32, .32, "stream", 14)
for i in range(8): a = i * 2.4; boulder(R, (-1.42 + math.cos(a) * .17, .18, -.80 + math.sin(a) * .17), J(.09, .15), "gold" if i % 3 else "gold_hi", mat="Ore", strip="ore", n_=9)
px, py, pz = PC
for z in (-.13, .13): PAD.ring(.27, .025, .04, (px, py, pz + z), 14, tint="enamel", r=(90, 0, 0), strip="plate")
for i in range(8): a = 45 * i; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); PAD.box((.12, .018, .24), (px + c * .235, py + s * .235, pz), "Iron", "steel", "polish", r=(0, 0, a), bevel=0); (i % 2 == 0) and PAD.box((.24, .028, .02), (px + c * .125, py + s * .125, pz + .14), "Iron", "steel", "polish", r=(0, 0, a), bevel=0)
PAD.cyl(.055, .36, (px, py, pz), n=10, r=(90, 0, 0), tint="gold_hi", bevel=.012)
for s in (-1, 1): R.beam((px + s * .13, .0, pz + .235), (px, py, pz + .235), .045, tint="enamel_lo", mat="Iron", strip="plate", bevel=0)

# --- Assay corner and chandelier -------------------------------------------------------------------------------------------------------------------------
sx, sy, sz = SB
R.box((.46, .34, .34), (sx, .17, sz), strip="planks", tint="velvet", bevel=.02)
for x in (-.21, .21): R.box((.05, .36, .36), (sx + x, .17, sz), "Iron", "steel", "polish", bevel=.008, axis=1)
R.box((.12, .12, .03), (sx, .20, sz + .18), "Iron", "plate", "polish", bevel=.01); R.lathe([(.11, 0), (.11, .025), (.025, .05), (.02, .42), (.035, .44)], (sx, .34, sz), 9, tint="polish", strip="plate")
SCALE.beam((sx - .21, sy, sz), (sx + .21, sy, sz), .022, mat="Iron", strip="steel", tint="gold_hi", bevel=0); SCALE.rock((.05,) * 3, (sx, sy + .02, sz), C3("enamel"), n=9, mat="Iron", strip="plate")
for s in (-1, 1):
    for q in (-.07, .07): SCALE.rod((sx + s * .20, sy, sz), (sx + s * .20 + q, sy - .22, sz), .006, 3, tint="polish", caps=False)
    SCALE.lathe([(.03, -.03), (.09, 0), (.085, .005)], (sx + s * .20, sy - .22, sz), 10, tint="polish", strip="plate"); boulder(SCALE, (sx + s * .20, sy - .19, sz), .085, "gold" if s > 0 else "iron", True, "Ore", "ore")
cx, cy, cz = CH
CHAN.rod((cx, cy + .45, cz), (cx, cy - .34, cz), .014, 5, tint="polish"); CHAN.lathe([(0, -.56), (.05, -.50), (.03, -.44), (.09, -.38), (.03, -.30), (.02, -.22)], (cx, cy, cz), 9, tint="gold_hi", strip="plate", caps=False); CHAN.ring(.40, .045, .03, (cx, cy - .40, cz), 18, tint="polish", strip="plate"); CHAN.ring(.41, .02, .02, (cx, cy - .40, cz), 18, tint="enamel")
for i in range(6):
    a = TAU * i / 6 + .26; x, z = cx + math.cos(a) * .40, cz + math.sin(a) * .40; CHAN.rod((x, cy - .38, z), (cx, cy - .10, cz), .008, 3, tint="polish", caps=False); CHAN.rod((x, cy - .40, z), (cx, cy - .42, cz), .012, 4, tint="polish", caps=False)
    CHAN.lathe([(.02, -.04), (.05, .0), (.045, .015)], (x, cy - .37, z), 7, tint="gold_hi", strip="plate"); CHAN.rock((.055, .11, .055), (x, cy - .30, z), C3("glow"), n=9, mat="Lamp", strip="glow"); CHAN.rock((.03, .06, .03), (x, cy - .47, z), C3("quartz"), n=7, mat="Ore", strip="ore")

# --- Quartz blossoms, nugget scatter -------------------------------------------------------------------------------------------------------------------------------
for at, s, up in (((-2.28, .02, -1.12), .46, (.3, 1, .4)), ((.62, 0, -1.34), .42, (-.2, 1, .3)), ((4.45, .05, 1.12), .42, (-.3, 1, .2)), ((-4.6, 0, -1.0), .55, (.4, 1, .3)), ((2.62, 3.1, -1.0), .42, (.1, -1, .4)), ((3.9, 3.25, -1.0), .46, (-.2, -1, .4)), ((-2.62, .0, -.55), .22, (.1, 1, .3))): cluster(R, at, s, "quartz_lo", "quartz", 5, up)
for x, z, s, t in ((-2.45, 1.36, .15, "gold"), (1.42, 1.36, .17, "quartz"), (1.62, 1.32, .10, "gold"), (-.55, 1.40, .09, "gold_hi"), (4.05, 1.30, .22, "gold"), (3.45, 1.38, .13, "quartz")): boulder(R, (x, s * .3, z), s, t, mat="Ore", strip="ore")
rubble(R, ("gold", "gold_hi", "quartz", "plum_hi"), 7, mat="Ore", strip="ore"); fringe(R, col, "gold", count=17, depth=1.5); fringe(R, col, "quartz", count=6)

# --- Ore face: gold bursting out of split quartz ---------------------------------------------------------------------------------------------------------------------------
def qz(sz, at, r, t="quartz"): D.rock(sz, at, t, r=r, blocky=True, chamfer=.022 if max(sz) > .7 else 0, tintfn=lambda c, m: tuple(min(1, v * (.80 + .22 * m.y + J(-.04, .04))) for v in C3(t)))
for a in (((1.15, 1.25, .95), (4.0, .60, -.45), (0, 14, 6)), ((.86, 1.05, .8), (3.36, .48, -.15), (0, 32, -7), "quartz_warm"), ((.85, .62, .7), (3.98, .28, .48), (0, -14, 4)), ((.80, .85, .7), (3.98, 1.52, -.55), (0, 26, -12), "quartz_warm"), ((.5, .34, .46), (3.12, .16, .58), (0, 20, 0)), ((.40, .28, .34), (3.62, .13, .94), (0, 45, 0), "quartz_warm"), ((.40, .46, .4), (3.42, 1.24, -.40), (0, 50, 18))): qz(*a)
def nuggets(at, s, count=6):
    for i in range(count):
        a = i * 2.4; k = math.sqrt(i / count) * s * .8; q = s * J(.5, .85) * (1 - .35 * i / count)
        D.rock((q * 1.15, q, q), (at[0] + math.cos(a) * k, at[1] + math.sin(a) * k * .85, at[2] + (s - k) * .22), C3("gold" if i % 3 else "gold_hi"), n=16, r=(J(-20, 20), J(0, 90), J(-20, 20)), mat="Crystal" if i % 2 else "Ore", strip="ore", tintfn=gilt)
for at, s, c in (((3.20, .74, .20), .40, 6), ((3.80, 1.00, .10), .52, 8), ((3.70, .40, .62), .32, 5), ((4.22, .60, .60), .30, 4), ((3.90, 1.74, -.14), .40, 6), ((3.02, .28, .70), .20, 3), ((3.42, 1.38, -.16), .24, 4)): nuggets(at, s, c)
DF = Surface(D)
for pts, w in (([(3.6, .2), (3.72, .6), (3.78, .95), (3.98, 1.35), (3.9, 1.75)], .13), ([(3.22, .72), (3.42, .98), (3.46, 1.3)], .10), ([(4.18, .6), (4.35, .95), (4.22, 1.2)], .10), ([(3.05, .1), (3.2, .4), (3.22, .72)], .09)): crack(D, DF, pts, w * 1.3, "gold", "Crystal", "ore", .016, .13, .035, 3, .15)
def leaf(a, d, L, w):                                                        # curled sheet of leaf gold
    a, d = Vector(a), Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); n = 4; vs, fs = [], []
    for i in range(n + 1): t = i / n; c = a + d * L * t + Vector((0, 0, .5 * L * t * t)); q = w * (1 - t) ** .6 * (.7 + .5 * (i % 2)); vs += [tuple(c + s * q), tuple(c - s * q)]
    for i in range(n): fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); fs.append((2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i))
    bm = bmesh.new(); V = [bm.verts.new(v) for v in vs]; W = [bm.verts.new((v[0], v[1], v[2] - .012)) for v in vs]
    for i in range(n): q = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2); bm.faces.new([V[j] for j in q]); bm.faces.new([W[j] for j in q[::-1]])
    for q in ((0, 2, 4, 6, 8), (1, 3, 5, 7, 9)):
        for i, j in zip(q, q[1:]): bm.faces.new((V[i], V[j], W[j], W[i]))
    bm.faces.new((V[0], V[1], W[1], W[0])); bm.faces.new((V[-2], V[-1], W[-1], W[-2]))
    D.mesh(bm, "Crystal", "ore", "gold_hi", smooth=False, label="leaf")
for a, d, L, w in (((3.20, .90, .20), (-.8, .8, 0), .34, .07), ((3.55, 1.12, .10), (-.35, 1, 0), .36, .08), ((3.98, 1.15, .15), (.5, 1, 0), .34, .07), ((3.80, 1.95, -.25), (-.4, 1, 0), .34, .08), ((4.08, 1.92, -.25), (.5, .9, 0), .32, .07), ((4.32, .80, .55), (.7, .7, 0), .24, .06), ((3.0, .42, .70), (-.8, .5, 0), .20, .05)): leaf(a, d, L, w)
Marker("Ore", (2.85, .75, .15), D)

# --- Painted light -------------------------------------------------------------------------------------------------------------------------------------------------------------------
light((NX, 1.7, -4.2), "ffc060", 2.3, 1.7); light((NX, 3.0, -4.6), "ffe6b0", 1.8, 1.3); light((NX, 1.0, -2.6), "ffc060", 1.4, 1.2)
light((cx, cy - .35, cz), "ffc070", 2.4, 1.6); light((3.3, 1.1, 1.3), "ffc85a", 1.6, 1.2); light((3.7, 2.5, .2), "ffb85a", 1.2, 1.2); light((-1.6, .7, .2), "ffb450", 1.0, 1.1)
light((-4, 3.8, .6), "ffd9a0", 1.6, 1.7); light((-4.1, 1.4, .4), "ffb860", .8, 1.2); light((.3, .9, -.2), "ffb450", .8, 1.0); light((2.9, 1.5, 1.7), "fff0dc", .9, 1.3)
haze("ff9a5a", -2.4, -6.2, .10)

def anim(o):
    W, n = "Work", 120
    spin(o["Trommel"], W, n, 0, 1); spin(o["Pinion"], W, n, 0, -4); spin(o["Paddle"], W, n, 2, 1); spin(o["Governor"], W, n, 1, 3)
    key_loop(o["Chandelier"], W, n, lambda t: dict(rot=(1.1 * math.cos(TAU * t), 0, 1.7 * math.sin(TAU * t)))); key_loop(o["Scale"], W, n, lambda t: dict(rot=(0, 0, -3 + 5 * math.sin(TAU * t))))

if "deposit" not in sys.argv:
    S = Scene(5, "GoldenCavern", "Work")
    S.override("Water", S.fx("WaterMat", "water", speed=.24))
    S.light("Chandelier", (cx, 2.45, 1.2), "ffc27a", 1.7, 3.8, (.05, 3.0, "flicker")); S.light("FaceLight", (3.0, 1.5, 1.5), "ffd27a", 1.7, 2.7, (.10, 3.0)); S.light("Nave", (NX, 1.5, -2.2), "ffcf70", 2.4, 4.0, (.06, 4.0)); S.light("LeftBounce", (-2.3, 1.4, 1.4), "ffb868", 1.0, 3.0)
    S.halo((cx, cy - .32, cz + .35), "ffb050", 2.7, .42, .05); S.halo((cx, cy - .32, cz + .4), "ffe0a0", 1.1, .5, .05)
    S.halo((NX, NY + .34, AZ + .5), "ff9a20", 3.4, .26, .03); S.halo((NX, NY + .34, AZ + .6), "ffd070", 1.2, .14, .04)
    for i in (1, 3, 5):
        z, y, w = ST[i]
        for s in (-1, 1): S.halo((NX + s * (w - .16), y + .36, z), "ffb050", .8, .6, .15)
    S.halo((3.6, .85, .8), "ffb020", 2.2, .22, .06); S.halo((3.9, 1.7, .1), "ffc040", 1.2, .25, .08)
    S.beam("SunShaft", (NX + .12, 1.98, -4.5), 1.5, 3.3, "ffb45e", .46, 5); S.beam("SunShaftB", (NX - .42, 1.98, -3.6), .7, 3.2, "ffb45e", .30, -5); S.beam("SunShaftC", (NX + .62, 2.0, -3.4), .55, 3.1, "ffb45e", .28, 12); S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "ffbe80", .40, 3)
    S.mist("NaveMist", (NX, .62, -4.0), 2.6, .7, "ff9a60", .14, .008)
    S.motes("GoldDust", (.3, 1.7, .3), (3.8, 1.4, 1.0), "ffd060", 56, .06, 7, (.03, -.05, 0), 80, (0, .08), color2="ffb020", a=1, turb=.5)
    S.motes("ShaftGlitter", (NX + .1, 1.8, -3.9), (.6, 1.2, .5), "fff0b0", 34, .07, 5, (0, -.10, 0), 25, (0, .08), color2="ffc840", a=1, turb=.4)
    S.motes("SluiceGlints", (.25, .58, -.72), (1.45, .10, .12), "fff0b0", 22, .085, .9, (-.35, .10, 0), 30, (0, .15), color2="ffc030", a=1)
    S.motes("HitChips", (2.86, .92, .3), (.06, .10, .05), "ffc030", 26, .06, .9, (-1.4, 2.1, .6), 42, (0, 1.6), (0, -6.5, 0), once=True, chunk="f2a01c")
    S.motes("HitSparks", (2.86, .92, .4), (.04, .06, .03), "fff0a8", 52, .11, .95, (-1.0, 1.5, .5), 75, (0, 2.6), (0, -2.6, 0), once=True, a=1, color2="ffa818"); S.write()
split(5, [R, WATER, DRUM, PIN, PAD, GV, CHAN, SCALE], D, anim)
