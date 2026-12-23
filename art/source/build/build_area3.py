"""35 m Iron Veins: a cold steel foundry cut into tilted banded ironstone. Riveted arches, floodlights, a ladle pouring in the hall behind."""
from areakit import *

MATERIALS["Beacon"] = dict(tex="kit", metallicFactor=0.0, roughnessFactor=.5, emissive=list(hexc("ff1a18")), strength=2.0)
begin(335, crystal=("dcecff", 1.7), crystal2=("ff5208", 2.0), ambient=(.80, .88, 1.06), palette=dict(
    rust_r="9a4636", rust_d="66333a", rust_h="c26a48", blk="3a4354", blk_h="65748c", grey="8b98ab", st="6f8298", st_d="465468", st_h="aebfd2", haz="f0b429", char="2b303c", mag="7d8ca3", mag_h="d5e2f2", slag="4a4650"))
MOLT = hexc("ff8a28")
R = Node("Room"); D = Node("IronFace", (3, 0, 0)); J = NOISE.uniform
HX, HZ, CY, CR, CL = 1.32, -1.0, 2.30, .27, .62           # drop hammer: centre line, crank height, throw, rod length
MX, MY = .42, 2.42                                        # magnet pick-up station and rest height
KX = -2.02                                                # crusher
TROL = Node("Trolley", (MX, 2.78, -.66)); MAG = Node("Magnet", (MX, 2.70, -.66), TROL); LUMP = Node("Lump", (MX, MY - .30, -.66), MAG)
CRK = Node("Crank", (HX, CY, -.72)); ROD = Node("Rod", (HX, CY + CR, -.66)); RAM = Node("Ram", (HX, CY + CR - CL, -.86))
ROA = Node("RollA", (KX - .21, .98, -.86)); ROB = Node("RollB", (KX + .21, .98, -.86)); LAD = Node("Ladle", (-.42, 1.98, -3.7)); BELT = Node("Ingots", (0, 0, -3.1)); BEAC = Node("BeaconCap", (2.62, 2.42, .45))
MET = Node("Water")


def bed(x, y): return y + .52 * x + .07 * math.sin(x * 1.9)
def col(x, y, z):
    """Banded ironstone: red jasper and black iron in straight, steeply tilted beds."""
    q = (bed(x, y) + 9) / .23; i = int(q); f = q - i
    if i % 4 == 3: return PAL["blk_h" if f < .3 else "blk"]
    if i % 4 == 1: return PAL["rust_h" if n2(x * 3, y * 3) > .3 else "rust_r"]
    return PAL["rust_d" if i % 2 else "blk"]
def lip(x): return 3.30 - .20 * (((x + 3.1) / 1.55) % 1) + .03 * n2(x * 3, 1)             # saw-tooth roof along the bedding
OX, OW, OH = -.42, 1.86, 2.95
def hole(x, y): return max(abs(x - OX) / OW, y / OH, (abs(x - OX) / OW + y / OH) / 1.62)
def back(x, y): return -1.24 + .16 * (((bed(x, y) + 9) / .46) % 1 - .5) - 4.9 * smooth(1.06, .92, hole(x, y))
shell(R, col, lip, back, nu=48, nv=17, floor="slag", floor2="rust_d", guide=("st_h", "haz", "char"), rough=.035, blocks=0)


def slab(x, y, z, L, h, t="blk", d=.3):                    # hard bed ends standing proud, all on one dip
    R.rock((L, h, d), (x, y, z), C3(t), blocky=True, r=(J(-4, 4), J(-7, 7), -27 + J(-4, 4)), mat="Rock", strip="rock")
for i in range(26):
    x = -2.8 + i * .30; y0 = lip(x); y = min(3.86, y0 + J(.10, .75)); slab(x, y, 1.36, J(.4, .85), J(.12, .22), ("blk", "rust_r", "blk_h", "rust_d", "rust_h")[i % 5])
for x, y, L, h, t in ((2.55, 2.75, 1.1, .26, "blk_h"), (3.35, 2.75, 1.3, .30, "blk"), (4.1, 2.45, .9, .3, "rust_r"), (3.2, 2.15, 1.1, .26, "rust_h"), (4.2, 3.0, .9, .22, "blk_h"), (2.45, 1.8, .7, .24, "blk"), (2.4, 1.0, .7, .3, "rust_r"),
                      (-4.4, 2.9, .9, .24, "blk_h"), (-3.7, 2.0, 1.0, .28, "blk"), (-4.4, 1.5, .8, .24, "rust_h"), (-3.6, .8, 1.0, .3, "blk"), (-4.5, .5, .7, .26, "rust_r")): slab(x, y, back(x, y) + .06, L, h, t)

for x, y, L, h, t in ((4.42, 3.02, .9, .30, "blk"), (4.50, 2.66, .7, .34, "rust_r"), (4.62, 2.30, .5, .28, "blk_h")): slab(x, y, 1.28, L, h, t, .42)     # closes the corner of the cut

# --- Steel: riveted plate helpers --------------------------------------------------------------------------------------------
def plate(n, pts, z, d=.05, tint="st", rivet=None):
    n.extrude(pts, d, (0, 0, z), "Iron", "plate", tint, bevel=.008)
    for p in rivet or (): n.cyl(.022, .03, (*p, z + d / 2 + .01), n=5, r=(90, 0, 0), r2=.014, tint="st_h")
def hazard(n, x0, x1, y, z, h=.12, d=.03, k=7):
    n.box((x1 - x0, h, d), ((x0 + x1) / 2, y, z), "Iron", "plate", "haz", bevel=0); w = (x1 - x0) / k
    for i in range(k): a = x0 + (i + .25) * w; plate(n, [(a, y - h / 2), (a + w * .45, y - h / 2), (min(x1, a + w * .75), y + h / 2), (a + w * .3, y + h / 2)], z + d / 2 + .004, .008, "char")

# main portal: chamfered steel frame round the foundry opening
FR_ = [(OX - OW - .02, 0), (OX - OW - .02, 1.95), (OX - OW + .72, 2.86), (OX + OW - .72, 2.86), (OX + OW + .02, 1.95), (OX + OW + .02, 0)]
for a, b in zip(FR_, FR_[1:]): ibeam(R, (*a, -1.10), (*b, -1.10), .24, "st")
for (x, y), s in ((FR_[1], 1), (FR_[2], 1), (FR_[3], -1), (FR_[4], -1)):
    plate(R, [(x - .26, y - .16), (x + .10, y - .26), (x + .26, y + .02), (x + .10, y + .22), (x - .16, y + .20)] if s > 0 else [(x + .26, y - .16), (x + .16, y + .20), (x - .10, y + .22), (x - .26, y + .02), (x - .10, y - .26)], -.96, .05, "st_d", [(x - .10, y - .10), (x + .10, y - .10), (x + .10, y + .10), (x - .08, y + .10)])
# transverse sets carrying the roof
for x in (-2.70, 2.62):
    ibeam(R, (x, 0, -1.0), (x, 3.0, -1.0), .26, "st"); ibeam(R, (x, 3.06, -1.3), (x, 3.06, 1.38), .26, "st")
    R.box((.42, .08, .40), (x, .04, -1.0), "Iron", "plate", "st_d", bevel=.01); R.beam((x, 2.35, -.92), (x, 2.98, -.30), .12, mat="Iron", strip="plate", tint="st_d", bevel=.01)
    R.box((.34, .32, .05), (x, 3.06, 1.42), "Iron", "plate", "haz" if x < 0 else "st_d", bevel=.01); bolts(R, [(x + a, 3.06 + b, 1.455) for a in (-.11, .11) for b in (-.10, .10)], .025, "st_h")
ibeam(R, (-2.92, 0, 1.18), (-2.92, 3.05, 1.18), .17, "st"); hazard(R, -3.02, -2.82, .9, 1.29, .5, .02, 3)
plate(R, [(-2.84, 2.96), (-2.84, 2.5), (-2.36, 2.96)], 1.18, .05, "st_d", [(-2.78, 2.62), (-2.78, 2.86), (-2.54, 2.88)])

# --- Foundry hall, forced perspective --------------------------------------------------------------------------------------------
VX, VY = OX, 1.05
def P(x, y, z): k = 1 - .13 * (-z - 1.3); return (VX + (x - VX) * k, VY + (y - VY) * k + .02, z)
R.grid(lambda u, v: (lambda p: (p[0], p[1] - .05, p[2]))(P(VX + (2 * u - 1) * 2.0, 0, -1.4 - 4.4 * v)), 10, 8, lambda c, m: shade("slag" if int(c.x * 3 + 20) % 2 else "st_d", m), label="hall_floor")
for z in (-2.0, -3.0, -4.1, -5.2):
    Q = [P(VX + a, b, z) for a, b in ((-1.72, 0), (-1.72, 2.1), (-1.0, 2.75), (1.0, 2.75), (1.72, 2.1), (1.72, 0))]; w = .17 * (1 - .13 * (-z - 1.3))
    for a, b in zip(Q, Q[1:]): ibeam(R, a, b, w, "st")
    if z > -5:
        for s in (-1, 1): R.box((.15 * w / .17, .09, .06), P(VX + s * .82, 2.52, z + .06), "Crystal", "glow", "white", bevel=0)
for s in (-1, 1):
    for y in (1.35, 2.1): R.beam(P(VX + s * 1.72, y, -1.5), P(VX + s * 1.72, y, -5.4), .07, mat="Iron", strip="plate", tint="st_d", bevel=0)
    R.beam(P(VX + s * 1.5, 1.38, -1.6), P(VX + s * 1.5, 1.38, -5.2), .28, .03, mat="Iron", strip="plate", tint="st_d", bevel=0)        # catwalks
# blast furnace at the end of the hall
with at_base(R, T(-1.38, .45, -5.1, s=.95)):
    R.lathe([(.42, 0), (.46, .5), (.40, .62), (.52, 1.1), (.34, 1.75), (.20, 1.95), (.20, 2.4)], (0, 0, 0), 12, tint="st_d", strip="plate", sharp=30)
    for y, q in ((.12, .46), (.62, .44), (1.1, .55), (1.5, .44)): R.ring(q, .06, .06, (0, y, 0), 12, tint="st_h")
    R.box((.24, .20, .08), (.12, .26, .43), "Crystal2", "glow", MOLT, bevel=0)
    for q in (.03, .09, .15, .21): R.box((.02, .24, .03), (q, .26, .48), "Iron", "steel", "char", bevel=0)
    R.box((.32, .05, .08), (.12, .40, .46), "Iron", "plate", "st_h", bevel=0); pipe(R, [(-.5, 1.3, .2), (.62, 1.3, .3), (.62, .3, .3)], .07, "st", sides=6)
with at_base(R, T(.72, .45, -5.1, s=.9)):
    for x, h in ((-.2, 1.7), (.22, 1.95), (.62, 1.5)): R.lathe([(.18, 0), (.18, h), (.10, h + .15)], (x, 0, 0), 10, tint="st_d", strip="plate"); R.ring(.20, .05, .04, (x, h * .6, 0), 10, tint="rust_h")
    R.box((.5, .10, .04), (.1, .4, .2), "Crystal2", "glow", MOLT, bevel=0)
# ladle with molten lip, hanging from the hall crane
LX, LY, LZ = -.42, 1.62, -3.7
for a in (20, 70, 110, 160): LAD.box((.05, .62, .05), (LX + .43 * math.cos(math.radians(a)), LY - .02, LZ + .43 * math.sin(math.radians(a))), "Iron", "plate", "st_h", bevel=0, axis=1)
LAD.lathe([(.30, -.42), (.38, -.36), (.46, .30), (.50, .34), (.50, .40), (.42, .40), (.38, .30)], (LX, LY, LZ), 14, tint="grey", strip="plate", sharp=35, caps=False)
LAD.cyl(.41, .04, (LX, LY + .34, LZ), n=14, mat="Crystal2", strip="glow", tint=MOLT); LAD.cyl(.30, .05, (LX, LY - .41, LZ), n=12, tint="char")
for y, q in ((-.16, .425), (.12, .46)): LAD.ring(q, .07, .04, (LX, LY + y, LZ), 14, tint="st_h")
for s in (-1, 1): LAD.cyl(.08, .16, (LX + s * .52, LY + .08, LZ), n=10, r=(0, 0, 90), tint="haz"); LAD.box((.07, .74, .10), (LX + s * .58, LY + .40, LZ), "Iron", "plate", "st_h", bevel=.01, axis=1)
LAD.box((1.32, .10, .16), (LX, LY + .78, LZ), "Iron", "plate", "haz", bevel=.02); LAD.rod((LX, LY + .8, LZ), (LX, LY + 1.5, LZ), .035, 6, tint="char")
LAD.extrude([(-.12, .0), (.12, .0), (.08, -.14), (-.08, -.14)], .16, (LX + .06, LY + .34, LZ + .47), "Iron", "plate", "st_h")
LAD.box((.17, .05, .16), (LX + .06, LY + .345, LZ + .49), "Crystal2", "glow", MOLT, bevel=0)
# pour (animated water shader on an amber sheet) into the runner, ingots on the casting line
SX, SY, SZ = LX + .06, LY + .36, LZ + .56
for w, dz in ((.17, 0), ): kit.sheet(MET, (SX - w * .36, .42, SZ + .16), (SX + w * .36, .42, SZ + .16), (SX + w / 2, SY - .25, SZ + .12), (SX - w / 2, SY - .25, SZ + .12), hexc("ff9a35"), nu=2, nv=7); kit.sheet(MET, (SX - w / 2, SY - .25, SZ + .12), (SX + w / 2, SY - .25, SZ + .12), (SX + w / 2, SY, SZ), (SX - w / 2, SY, SZ), hexc("ffb050"), nu=2, nv=2)
R.box((.62, .20, .40), (SX, .40, -2.98), "Iron", "plate", "char", bevel=.03, taper=(1.25, 1.2)); R.box((.56, .03, .32), (SX, .505, -2.98), "Crystal2", "glow", MOLT, bevel=0)
PT = .46
for i in range(11):
    x = -2.65 + i * PT; BELT.box((.36, .11, .30), (x, .30, -2.62), "Iron", "plate", "char", bevel=.015, taper=(1.12, 1.1)); BELT.box((.27, .05, .20), (x, .365, -2.62), "Crystal2", "glow", MOLT, bevel=0, taper=(.8, .8))
R.box((4.1, .05, .34), (OX, .20, -2.62), "Iron", "plate", "st_d", bevel=0)
for i in range(9): R.cyl(.05, .38, (-2.2 + i * .46, .15, -2.62), n=6, r=(90, 0, 0), tint="st_h")
hazard(R, -2.25, 1.35, .15, -2.40, .10, .02, 16)

# --- Overhead rail and electromagnet: ore goes from the heap to the crusher ------------------------------------------------------------
ibeam(R, (-2.62, 2.92, -.66), (1.0, 2.92, -.66), .18, "haz")
for x in (-2.55, .92): R.box((.10, .34, .5), (x, 2.98, -.86), "Iron", "plate", "st_d", bevel=.01)
TROL.box((.46, .15, .26), (MX, 2.76, -.66), "Iron", "plate", "st_d", bevel=.02)
for x in (-.14, .14): TROL.cyl(.075, .30, (MX + x, 2.83, -.66), n=10, r=(90, 0, 0), tint="st_h")
for x in (-.10, .10): MAG.rod((MX + x, 2.72, -.66), (MX + x * .7, MY + .08, -.66), .012, 4, tint="char")
MAG.cyl(.09, .12, (MX, MY + .10, -.66), n=8, tint="haz", bevel=.02); MAG.lathe([(.15, .06), (.30, .02), (.33, -.03), (.33, -.13), (.27, -.15)], (MX, MY, -.66), 14, tint="rust_r", strip="plate", sharp=35); MAG.ring(.345, .035, .03, (MX, MY - .08, -.66), 14, tint="st_h"); MAG.cyl(.27, .02, (MX, MY - .15, -.66), n=14, tint="char")


def octa(n, at, s, tint="mag", r=None, sq=1.0, hi="mag_h"):
    r = r or (J(-40, 40), J(0, 90), J(-40, 40)); a, b = C3(tint), C3(hi)
    n.poly([(s, 0, 0), (0, 0, s), (-s, 0, 0), (0, 0, -s), (0, s * sq, 0), (0, -s * sq, 0)], [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3), (5, 0, 1), (5, 1, 2), (5, 2, 3), (5, 3, 0)], "Ore", "ore", a, r=r, at=at, smooth=False,
           tintfn=lambda c, m: mixc(a, b, max(0, m.y * .6 - m.x * .35 + m.z * .15 + J(-.08, .08))))
def cube(n, at, s, tint="mag", r=None, bevel=.03, hi="mag_h", sq=(1, 1, 1)):
    a, b = C3(tint), C3(hi); r = r or (J(-25, 25), J(0, 90), J(-25, 25))
    n.box((s * sq[0], s * sq[1], s * sq[2]), at, "Ore", "ore", a, r=r, bevel=bevel, smooth=False, label="cube", tintfn=lambda c, m: mixc(a, b, max(0, m.y * .55 - m.x * .35 + m.z * .12 + J(-.05, .05))))
for x, y, z, s in ((-.12, -.29, .05, .24), (.13, -.27, .08, .20), (.02, -.44, .06, .20), (.0, -.27, -.12, .24)): cube(LUMP, (MX + x, MY + y, -.66 + z), s, bevel=.015)
octa(LUMP, (MX + .16, MY - .40, -.62), .11); octa(LUMP, (MX - .20, MY - .42, -.58), .09)
for x, z, s in ((.18, -1.0, .34), (.55, -.96, .32), (.38, -.72, .24), (.36, -1.05, .3), (.66, -.70, .16), (.10, -.70, .17)): cube(R, (x, s * .42 + (.26 if (x, z) == (.36, -1.05) else 0), z), s, bevel=.015)
octa(R, (.36, .56, -.86), .17); octa(R, (-.06, .10, -.86), .13)

# --- Roll crusher: open front, two toothed drums turning inward ----------------------------------------------------------------------------
Kz = -.86
R.box((1.16, .60, .52), (KX, .30, Kz - .06), "Iron", "plate", "st_d", bevel=.03); R.box((.60, .34, .06), (KX, .27, Kz + .21), "Iron", "steel", "char", bevel=.01); hazard(R, KX - .56, KX + .56, .55, Kz + .215, .10, .025, 8)
for x in (-.55, .55): R.box((.10, .84, .56), (KX + x, .98, Kz - .04), "Iron", "plate", "st", bevel=.015)
R.box((1.1, .8, .05), (KX, .98, Kz - .30), "Iron", "steel", "char", bevel=0)
for s in (-1, 1):                                          # feed hopper
    R.extrude([(s * .12, 0), (s * .18, 0), (s * .66, .46), (s * .60, .46)][::s], .56, (KX, 1.36, Kz - .02), "Iron", "plate", "haz")
R.box((1.24, .48, .05), (KX, 1.60, Kz - .28), "Iron", "plate", "st_d", bevel=0)
plate(R, [(KX - .16, 1.34), (KX + .16, 1.34), (KX + .44, 1.60), (KX - .44, 1.60)], Kz + .25, .05, "haz", [(KX - .30, 1.55), (KX, 1.55), (KX + .30, 1.55)]); R.box((1.34, .07, .07), (KX, 1.83, Kz + .26), "Iron", "plate", "st_h", bevel=.01)
for x in (-.5, .5): R.beam((KX + x, 1.38, Kz + .25), (KX + x * 1.24, 1.83, Kz + .25), .07, mat="Iron", strip="plate", tint="st", bevel=0)
for n, s in ((ROA, -1), (ROB, 1)):
    c = (KX + s * .21, .98, Kz); n.cyl(.165, .44, c, n=10, r=(90, 0, 0), tint="st_h", strip="plate")
    for i in range(8):
        a = math.radians(45 * i + (22 if s > 0 else 0))
        for z in (-.13, .10): n.box((.07, .09, .13), (c[0] + math.cos(a) * .19, c[1] + math.sin(a) * .19, Kz + z), "Iron", "steel", "blk_h", r=(0, 0, math.degrees(a)), bevel=0, taper=(.5, 1))
    n.cyl(.07, .52, c, n=8, r=(90, 0, 0), tint="haz"); n.box((.24, .03, .02), (c[0], c[1], Kz + .235), "Iron", "steel", "char", bevel=0)
for i in range(6): cube(R, (KX - .22 + i * .09, .07 + .05 * (i % 2), Kz + .30 + .04 * (i % 3)), J(.09, .14), bevel=0)

# --- Drop hammer: crank, rod and ram over a glowing billet ---------------------------------------------------------------------------------------
for x in (-.42, .42):
    ibeam(R, (HX + x, 0, HZ), (HX + x, 2.78, HZ), .17, "st"); R.box((.045, 1.75, .06), (HX + x * .74, 1.35, HZ + .12), "Iron", "steel", "st_h", bevel=0, axis=1)
    bolts(R, [(HX + x, y, HZ + .10) for y in (.35, .8, 1.25, 1.7, 2.15)], .025, "st_h")
R.box((1.16, .22, .34), (HX, 2.74, HZ), "Iron", "plate", "st_d", bevel=.03); hazard(R, HX - .52, HX + .52, 2.74, HZ + .18, .13, .02, 8)
R.box((.98, .34, .62), (HX, .17, HZ + .06), "Iron", "plate", "st_d", bevel=.04); R.box((.60, .20, .44), (HX, .43, HZ + .08), "Iron", "steel", "st_h", bevel=.025, taper=(.9, .9))
R.box((.34, .09, .16), (HX, .575, HZ + .10), "Crystal2", "glow", MOLT, bevel=0)
R.box((1.0, .16, .10), (HX, CY, HZ + .04), "Iron", "plate", "st_d", bevel=.015)
CRK.cyl(.38, .09, (HX, CY, -.80), n=18, r=(90, 0, 0), tint="rust_r", strip="plate", bevel=.02); CRK.cyl(.10, .12, (HX, CY, -.76), n=8, r=(90, 0, 0), tint="st_h"); CRK.box((.20, .20, .05), (HX, CY - .25, -.745), "Iron", "plate", "char", bevel=.02); CRK.cyl(.05, .12, (HX, CY + CR, -.70), n=8, r=(90, 0, 0), tint="haz")
ROD.box((.085, CL, .05), (HX, CY + CR - CL / 2, -.665), "Iron", "plate", "st_h", bevel=.012, axis=1)
for y in (CY + CR, CY + CR - CL): ROD.cyl(.075, .07, (HX, y, -.665), n=10, r=(90, 0, 0), tint="haz")
ry = CY + CR - CL                                          # wrist pin at top of stroke
REACH = ry - 2 * CR - .63                                  # ram meets the billet at the bottom of the stroke
RAM.box((.56, .30, .30), (HX, ry - .08, HZ + .13), "Iron", "plate", "st", bevel=.03); RAM.box((.24, REACH - .30, .24), (HX, ry - .15 - (REACH - .30) / 2, HZ + .12), "Iron", "steel", "st_h", bevel=.015, axis=1); RAM.box((.44, .22, .32), (HX, ry - REACH + .11, HZ + .12), "Iron", "plate", "blk_h", bevel=.03)
hazard(RAM, HX - .27, HX + .27, ry - .18, HZ + .29, .09, .015, 6)

# --- Floodlights, beacon, cables ------------------------------------------------------------------------------------------------------------------------
def flood(x, y, z, tilt=0, s=1.0):
    with at_base(R, T(x, y, z, (22, 0, tilt), s)):
        R.box((.34, .22, .16), (0, 0, -.03), "Iron", "plate", "st_d", bevel=.025); R.box((.28, .16, .02), (0, 0, .055), "Crystal", "glow", "white", bevel=0)
        R.box((.38, .03, .20), (0, .125, .0), "Iron", "plate", "haz", bevel=0)
        for q in (-.05, .05): R.box((.012, .17, .02), (q, 0, .07), "Iron", "steel", "char", bevel=0)
FL = [(-2.70, 2.58, -.62), (.16, 3.02, .55), (2.62, 2.80, -.20)]
flood(*FL[0], 6); flood(-.22, 2.86, .50, 0); FL[1] = (-.22, 2.86, .50); flood(2.95, 2.74, .30, -8); FL[2] = (2.95, 2.74, .30)
for x, z in ((-.22, .48), (2.95, .28)): R.rod((x, 2.95, z), (x, 3.42, z), .022, 5, tint="char")
R.box((.10, .10, .22), (-2.70, 2.66, -.78), "Iron", "steel", "char", bevel=0)
bx, by, bz = BEAC.pivot
R.cyl(.12, .06, (bx, 2.88, bz), n=10, tint="char"); R.rod((bx, 2.9, bz), (bx, 2.96, bz), .05, 6, tint="char")
R.rock((.17, .26, .17), (bx, 2.74, bz), "white", n=16, mat="Beacon", strip="glow")
BEAC.box((.03, .24, .16), (bx + .11, 2.74, bz), "Iron", "steel", "char", bevel=0); BEAC.cyl(.125, .03, (bx, 2.60, bz), n=10, tint="char")
for a, b, s in (((-2.5, 2.98, .9), (-.3, 3.0, .75), .16), ((-.2, 3.0, .75), (2.5, 3.02, .8), .2), ((3.0, 2.8, .2), (4.3, 2.9, -.6), .2)): rope(R, a, b, s, .018, 7, "char", "Timber", "plain")
# tool wall story: welding cylinders, chalk tally, warning sign
for x, t in ((2.24, "st_h"), (2.42, "rust_r")): R.lathe([(.07, 0), (.075, .5), (.05, .60), (.03, .62), (.03, .68)], (x, 0, -1.02), 9, tint=t, strip="plate")
R.ring(.08, .02, .02, (2.33, .62, -.93), 8, tint="char", r=(90, 0, 0))
plate(R, [(3.62, 2.98), (3.94, 2.98), (3.78, 3.24)], -.98, .03, "haz"); plate(R, [(3.765, 3.05), (3.795, 3.05), (3.805, 3.15), (3.755, 3.15)], -.96, .02, "char")

# --- Veins and loose crystals ----------------------------------------------------------------------------------------------------------------------------------
for a, b in (((-4.75, 3.0), (-3.2, 2.2)), ((-4.7, 1.55), (-3.1, .72)), ((2.45, 2.35), (4.4, 1.35)), ((2.5, 3.2), (3.4, 2.75))):
    k = int(math.hypot(b[0] - a[0], b[1] - a[1]) / .24)
    for i in range(k): t = (i + .5) / k; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; cube(R, (x, y + J(-.04, .04), back(x, y) + .06), J(.14, .24), r=(J(-20, 20), J(-30, 30), -27 + J(-15, 15)), bevel=0)
for x, z, s in ((-2.42, 1.34, .15), (1.55, 1.38, .12), (.95, 1.40, .08), (4.35, 1.2, .30), (4.1, 1.38, .16), (-1.2, 1.40, .07)): cube(R, (x, s * .4, z), s, bevel=.012)
rubble(R, ("blk_h", "rust_h", "mag"), 18, mat="Ore", strip="ore"); fringe(R, col, "blk_h", count=20); fringe(R, col, "rust_h", "Rock", "rock", count=16)

# --- Ore face: interlocked magnetite cubes and octahedra breaking out of jasper ------------------------------------------------------------------------------------
def host(sz, at, t, r, tilt): D.rock(sz, at, C3(t), r=(J(-6, 6), r, tilt), blocky=True)
host((1.2, 1.5, .9), (4.05, .72, -.62), "rust_r", 8, -20); host((.95, .7, .8), (3.75, .30, .10), "rust_d", -15, -16); host((.8, .8, .7), (4.15, 1.75, -.7), "blk", 10, -24); host((.7, .4, .6), (4.15, .20, .75), "rust_h", 30, -10)
for at, s, r in (((3.42, .62, .02), .72, (12, 24, 14)), ((3.95, 1.18, -.05), .66, (-10, 38, -16)), ((3.62, 1.42, -.38), .50, (20, 12, 30)), ((4.10, .62, .48), .54, (8, -20, 10)), ((3.12, .24, .48), .40, (4, 40, 6)), ((3.62, .22, .78), .38, (6, 15, -12)),
                 ((4.22, 1.88, -.25), .42, (15, 30, 22)), ((3.18, 1.10, -.05), .34, (30, 20, 40)), ((4.28, .18, 1.02), .28, (0, 30, 5)), ((2.98, .10, .86), .19, (0, 50, 0)), ((3.60, 1.88, -.45), .26, (25, 40, 15)), ((3.72, .98, .42), .26, (35, 10, 20))): cube(D, at, s, "mag" if s < .6 else "grey", r, .035 if s > .3 else .015)
for at, s in (((3.30, 1.52, .02), .22), ((3.82, .62, .82), .20), ((4.32, 1.15, .42), .24), ((3.38, .20, 1.02), .13), ((3.92, 1.72, .05), .17), ((3.02, .60, .36), .13), ((4.32, .48, .92), .15)): octa(D, at, s)
DF = Surface(D)
for p in ([(3.10, .45), (3.45, .78), (3.60, 1.12)], [(3.75, 1.02), (4.10, 1.36), (4.22, 1.70)], [(3.95, .42), (4.25, .80)]): crack(D, DF, p, .05, MOLT, "Crystal2", branch=.15)
Marker("Ore", (2.85, .75, .15), D)

# --- Painted light: cold from above, forge from the hall ------------------------------------------------------------------------------------------------------------------
for p in FL: light((p[0], p[1] - .15, p[2] + .25), "cfe4ff", 2.3, 1.7)
light((SX, 1.0, -2.6), "ff7a2a", 3.2, 1.5); light((-.42, 2.3, -3.6), "ff9a50", 1.6, .9); light((-1.3, .8, -4.5), "ff6a20", 2.2, 1.1); light((.6, .8, -4.6), "ff6a20", 1.8, 1.0); light((HX, .72, -.5), "ff6a20", 2.0, .6)
light((3.0, 1.9, 1.5), "dcebff", 2.2, 1.5); light((bx + .2, 2.6, bz), "ff2a28", 1.6, .8); light((-4, 3.8, .6), "b8d4ff", 1.7, 1.7); light((-1.2, 2.2, -2.6), "b8d4ff", 1.6, 1.0); light((.45, 2.2, -2.6), "b8d4ff", 1.6, 1.0); light((SX, .9, -4.6), "ff8a3a", 2.4, 1.3); light((HX, 1.9, .3), "cfe4ff", 1.0, .9); light((KX, 1.9, -.2), "cfe4ff", 1.0, .9)
haze("6a86b8", -3.6, -6.2, .14)


def ram_pose(t):                                             # slow lift, fast blow
    a = TAU * t + .55 * math.sin(TAU * t); px, py = CR * math.sin(a), CR * math.cos(a); return px, py, py - math.sqrt(CL ** 2 - px ** 2)
def anim(o):
    W, n = "Work", 240
    for k in ("Crank", "Rod", "Ram"):
        def f(t, k=k):
            u = (t * 4) % 1; px, py, y = ram_pose(u)
            if k == "Crank": return dict(rot=(0, 0, -math.degrees(math.atan2(px, py))))
            if k == "Rod": return dict(loc=(px, py - CR, 0), rot=(0, 0, -math.degrees(math.asin(px / CL))))
            return dict(loc=(0, y - (CR - CL), 0))
        key_loop(o[k], W, n, f)
    def pos(t): return smooth(.10, .42, t) - smooth(.60, .92, t)        # 0 at the heap, 1 over the hopper
    def swing(t):                                                        # pendulum lag follows trolley acceleration
        return 9 * (math.sin(TAU * (t - .10) / .32) if .10 < t < .42 else 0) - 9 * (math.sin(TAU * (t - .60) / .32) if .60 < t < .92 else 0)
    key_loop(o["Trolley"], W, n, lambda t: dict(loc=((KX - MX) * pos(t), 0, 0)))
    key_loop(o["Magnet"], W, n, lambda t: dict(rot=(0, 0, -swing(t))))
    def lump(t):
        if t < .45: return dict(loc=(0, 0, 0), scale=(1, 1, 1))
        if t < .55: q = (t - .45) / .10; return dict(loc=(0, -.75 * q * q, 0), scale=(1 - .5 * q,) * 3)
        if t < .93: return dict(loc=(0, -.75, 0), scale=(.001,) * 3)
        q = min(1, (t - .93) / .05); return dict(loc=(0, -.12 * (1 - q), 0), scale=(max(.001, q),) * 3)
    key_loop(o["Lump"], W, n, lump)
    spin(o["RollA"], W, n, 2, -2); spin(o["RollB"], W, n, 2, 2); spin(o["BeaconCap"], W, n, 1, 5)
    key_loop(o["Ladle"], W, n, lambda t: dict(rot=(1.6 * math.sin(TAU * t), 0, .8 * math.sin(TAU * 2 * t)))); key_loop(o["Ingots"], W, n, lambda t: dict(loc=(PT * t, 0, 0)))


if "deposit" not in sys.argv:
    S = Scene(3, "IronVeins", "Work")
    S.override("Water", S.fx("MoltenMat", "water", speed=.55))
    S.light("FloodLeft", (-1.7, 2.4, 1.4), "d4e6ff", 1.9, 3.8); S.light("FloodFace", (2.9, 2.1, 1.5), "d8e8ff", 2.0, 3.2); S.light("ForgeLight", (SX + .3, 1.0, -1.7), "ff7428", 2.6, 3.8, (.14, 2.0, "flicker")); S.light("BeaconLight", (2.75, 2.3, .8), "ff2222", 1.3, 2.6, (.85, 1.6))
    for p in FL: S.halo((p[0], p[1] - .02, p[2] + .12), "a8ccff", 2.2, .42, .02); S.halo((p[0], p[1] - .02, p[2] + .12), "f0f8ff", .7, .8, .02)
    S.halo((bx, 2.74, bz), "ff2020", 1.5, .8, .6); S.halo((SX, 1.0, -2.9), "ff6a18", 2.6, .42, .1); S.halo((SX, .50, -2.8), "ffa040", 1.4, .8, .2); S.halo((LX, LY + .42, LZ + .3), "ff8a30", 1.6, .55, .1); S.halo((HX, .60, -.75), "ff6a18", 1.1, .75, .25); S.halo((-1.25, .75, -4.6), "ff6a18", 1.3, .7, .15)
    S.beam("FloodBeamA", (-1.95, 1.70, -.3), 1.0, 2.2, "a8ccff", .42, 16); S.beam("FloodBeamB", (3.10, 1.72, .5), 1.4, 2.1, "b8d6ff", .40, 6); S.beam("HallBeam", (-1.0, 1.55, -3.0), .9, 1.9, "a8ccff", .45, 6); S.beam("HallBeamB", (.35, 1.55, -3.0), .9, 1.9, "a8ccff", .45, -6)
    S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "b8d4ff", .34, 3)
    S.mist("HallSmoke", (-.4, 1.55, -4.3), 3.0, 1.2, "8a7f98", .20, .012); S.mist("FloorSmoke", (-.4, .42, -2.2), 3.4, .6, "b86a48", .28, .01)
    S.motes("IronDust", (.5, 1.7, .4), (3.4, 1.3, .8), "bcd6ff", 34, .045, 8, (.10, -.04, 0), 60, (0, .07), a=.55, turb=.5)
    S.motes("PourSparks", (SX, .52, -2.75), (.12, .02, .05), "ffc060", 26, .05, 1.1, (0, 1.2, .2), 42, (0, .9), (0, -3.6, 0), color2="ff4a10", a=1)
    S.motes("CrusherDust", (KX, .30, -.55), (.35, .05, .05), "a8968e", 10, .42, 2.6, (0, .22, .08), 40, (0, .12), add=False, a=.10, grow=.4)
    S.motes("HammerSparks", (HX, .62, -.66), (.12, .01, .03), "ffd080", 18, .055, 2.0, (0, 1.3, .7), 70, (.2, 1.5), (0, -5.5, 0), color2="ff5a10", a=1)
    # blows land halfway through each 2 s cycle: start the emitter half a cycle in, all at once
    S.nodes[-1] = S.nodes[-1].replace("preprocess = 2.0", "preprocess = 1.0\nexplosiveness = 0.97")
    S.sub = [s.replace("PackedFloat32Array(0, 0.2, 0.7, 1)", "PackedFloat32Array(0, 0.02, 0.22, 0.34)") if 'id="GHammerSparks"' in s else s for s in S.sub]
    S.burst("8d9cb2", "ffe0b0", "ff6a20"); S.write()
split(3, [R, TROL, MAG, LUMP, CRK, ROD, RAM, ROA, ROB, LAD, BELT, BEAC, MET], D, anim)
