"""10 m Coal Deposit: a steam-ventilated colliery. Brick fan house, glossy seams with fire inside, a gallery running into the dark."""
from areakit import *

begin(110, crystal=("ff4408", 1.7), ambient=(.86, .88, 1.02), palette=dict(
    coal="2c2f3b", coal_hi="596077", coal_edge="a3aecb", shale="7d8294", shale_lo="5c6175", shale_hi="a9abb8", brick="b0553d", brick_hi="d07a52", brick_dark="7a3a30", ash="8d8791", soot="5a5560"))
R = Node("Room"); D = Node("CoalFace", (3, 0, 0)); J = NOISE.uniform
FC = (1.72, 1.98); FR = .74                               # ventilation fan centre and radius
FAN = Node("Fan", (*FC, -1.02)); FLY = Node("Flywheel", (.34, .62, -.86)); ROD = Node("Crank", (.34, .62, -.74)); PIS = Node("Piston", (-.02, .62, -.74)); CAN = Node("Canary", (-2.02, 2.72, -.35))
TX, TY = -1.42, 1.02                                      # gallery mouth centre


def seam(y, x):                                           # tilted coal measures: two thick seams, one thin
    t = y - .13 * x - .10 * math.sin(x * 1.1 + .5); return (1.02 < t < 1.66) or (2.62 < t < 2.86) or (3.5 < t < 3.78) or (.12 < t < .24)
def col(x, y, z):
    t = y - .13 * x - .10 * math.sin(x * 1.1 + .5)
    if seam(y, x): return PAL["coal"] if n2(x * 3, y * 4) < .35 else PAL["coal_hi"]
    if 1.66 <= t < 1.82 or 2.86 <= t < 2.98: return PAL["shale_hi"]
    return PAL["shale"] if int((t + 5) / .42) % 2 else PAL["shale_lo"]
def lip(x): return 3.34 - .06 * abs(((x + 3) * 1.25) % 2 - 1) * 3 + .06 * n2(x * 2, 1)       # square-cut roof, stepped along bedding
def mouth(x, y): return max(abs(x - TX) / 1.02, 0 if y < 1.2 else math.hypot((x - TX) / 1.02, (y - 1.2) / .92))
def back(x, y):
    z = -1.26 + .10 * n2(x, y) + (.10 if seam(y, x) else 0)
    m = mouth(x, y); return z - 4.6 * smooth(1.12, .80, m) if m < 1.12 else z
shell(R, col, lip, back, nu=46, nv=17, floor="soot", floor2="shale_lo", guide=("iron", "brick", "leather"))

# --- Gallery: forced perspective, five brick-and-timber sets shrinking to a fire-lit bend -------------------
R.grid(lambda u, v: (TX + (2 * u - 1) * 1.05 * (1 - .62 * v), .02 + .42 * v, -1.4 - 4.4 * v), 6, 10, lambda c, m: shade("soot", m), label="gallery_floor")
def ring_arch(cx, y0, s, z, w=1.0, h=1.25, t=.17, d=.3, tint="brick", k=13):
    """Brick arch: legs plus voussoirs."""
    for sx in (-1, 1):
        for i in range(4): R.box((t * s, h * s / 4 - .012, d), (cx + sx * (w + t / 2) * s, y0 + (i + .5) * h * s / 4, z), "Rock", "rock", tint if i % 2 else "brick_hi", bevel=.02 * s, jitter=.12)
    for i in range(k):
        a = math.pi * (i + .5) / k; q = (w + t / 2) * s
        R.box((math.pi * q / k * .93, t * s * 1.05, d + .03 * (i % 2)), (cx + q * math.cos(a), y0 + h * s + q * .92 * math.sin(a), z), "Rock", "rock", tint if i % 2 else "brick_hi", r=(0, 0, math.degrees(a) - 90), bevel=.02 * s, jitter=.14)
ring_arch(TX, 0, 1.0, -1.12, d=.42)
R.box((.34, .42, .5), (TX, 2.32, -1.08), "Rock", "rock", "shale_hi", bevel=.05, taper=(1.25, 1))              # keystone
R.gear(.13, .05, (TX, 2.34, -.80), teeth=8, tint="brass")
for i, z in enumerate((-2.1, -3.0, -3.9, -4.8)):
    s = (.80, .62, .47, .35)[i]; y = .07 + .10 * i; cx = TX + (.02, .06, .13, .23)[i]
    for sx in (-1, 1): R.box((.17 * s, 1.95 * s, .15), (cx + sx * .92 * s, y + .97 * s, z), tint="ochre", bevel=.02 * s, axis=1, r=(0, 0, -sx * 5))
    R.box((2.2 * s, .2 * s, .18), (cx, y + 2.0 * s, z), tint="ochre", bevel=.02 * s)
    lantern(R, (cx + (.34 if i % 2 else -.34) * s, y + 1.55 * s, z + .12), 1.3 * s, .14 * s)
for sx in (-1, 1):                                        # rails converge on the bend
    P = [(TX + sx * .30 * k + dx, .05 + .10 * i, z) for i, (k, z, dx) in enumerate(((1, -1.35, 0), (.80, -2.1, .02), (.62, -3.0, .06), (.47, -3.9, .13), (.35, -4.8, .23), (.24, -5.6, .4)))]
    for a, b in zip(P, P[1:]): R.beam(a, b, .035, mat="Iron", strip="steel", tint="steel", bevel=0)
for i in range(13):
    t = i / 13; k = 1 - .7 * t; R.box((.9 * k, .04, .12 * k), (TX + .3 * t * t, .035 + .47 * t, -1.45 - 3.9 * t), tint="timber_old", bevel=0)
with at_base(R, T(TX + .15, .37, -4.1, s=.5)):              # a loaded tub far down the gallery
    R.box((.8, .5, .6), (0, .5, 0), "Iron", "plate", "rust", bevel=.03, taper=(1.2, 1.2))
    for x in (-.3, 0, .3): boulder(R, (x, .8, 0), .3, "coal", True, "Ore", "ore")
    for x in (-.25, .25): R.cyl(.15, .7, (x, .16, 0), n=10, r=(90, 0, 0), tint="iron_dark")

# --- Fan house: brick ring, guard, moving blades, trunk duct out along the roof ----------------------------
for i in range(22):
    a = TAU * i / 22; q = FR + .13
    R.box((TAU * q / 22 * .92, .22, .34 + .05 * (i % 2)), (FC[0] + q * math.cos(a), FC[1] + q * math.sin(a), -1.08), "Rock", "rock", "brick" if i % 2 else "brick_hi", r=(0, 0, math.degrees(a) - 90), bevel=.02, jitter=.14)
R.cyl(FR + .06, .05, (*FC, -1.30), n=22, r=(90, 0, 0), tint="soot", strip="plain", mat="Timber")
R.ring(FR + .02, .10, .05, (*FC, -.88), 22, tint="copper", r=(90, 0, 0), strip="plate")
for i in range(6):
    a = 60 * i + 15; FAN.box((FR * .80, .30, .025), (FC[0] + math.cos(math.radians(a)) * FR * .5, FC[1] + math.sin(math.radians(a)) * FR * .5, -1.02), "Iron", "plate", "mint", r=(30, 0, a), bevel=.01)
FAN.cyl(.13, .16, (*FC, -1.0), n=12, r=(90, 0, 0), tint="brass", bevel=.03); FAN.cyl(.05, .3, (*FC, -.9), n=8, r=(90, 0, 0), tint="iron")
for a in (0, 90): R.box((FR * 2.02, .045, .03), (*FC, -.82), "Iron", "steel", "iron_dark", r=(0, 0, a + 45), bevel=0)
R.ring(FR * .55, .03, .03, (*FC, -.81), 18, tint="iron_dark", r=(90, 0, 0)); R.cyl(.10, .06, (*FC, -.79), n=10, r=(90, 0, 0), tint="copper")
FAN.ring(.20, .06, .05, (*FC, -.70), 14, tint="iron_dark", r=(90, 0, 0))
D_ = [(1.05, 2.70, -.72), (-.45, 2.70, -.72), (-2.35, 2.70, -.72)]
for a, b in zip(D_, D_[1:]): R.rod(a, b, .17, 12, tint="mint_dark", strip="plate")
for x in (.9, .15, -.45, -1.1, -1.75, -2.3): R.cyl(.195, .06, (x, 2.70, -.72), n=12, r=(0, 0, 90), tint="copper_dark")
for x in (.5, -.8, -2.05): R.ring(.215, .05, .02, (x, 2.70, -.72), 12, tint="iron_dark", r=(0, 0, 90)); R.rod((x, 2.90, -.72), (x, 3.4, -.72), .015, 4, tint="iron_dark")
R.rod((1.05, 2.70, -.72), (1.62, 2.60, -.98), .17, 12, tint="mint_dark", strip="plate")
R.lathe([(.15, .14), (.17, 0), (.26, -.16)], (-2.35, 2.58, -.72), 12, tint="copper", strip="plate", r=(0, 0, -30))
R.lathe([(.12, .1), (.13, 0), (.21, -.12)], (-.45, 2.48, -.70), 12, tint="copper", strip="plate")

# --- Steam engine: firebox under a riveted boiler, cylinder, flywheel, belt to the fan ----------------------
B = (1.42, .60, -.86)
R.cyl(.34, 1.02, B, n=16, r=(0, 0, 90), tint="mint", strip="plate", bevel=.06)
for x in (1.02, 1.42, 1.82): R.ring(.355, .06, .025, (x, *B[1:]), 16, tint="copper", r=(0, 0, 90))
R.box((.72, .30, .52), (1.42, .17, -.86), "Rock", "rock", "brick", bevel=.03)
R.box((.34, .20, .03), (1.42, .19, -.585), "Crystal", "glow", "white", bevel=0)                               # fire
for x in (1.28, 1.36, 1.44, 1.52, 1.57): R.box((.022, .22, .02), (x, .19, -.565), "Iron", "steel", "iron_dark", bevel=0)
R.box((.42, .045, .06), (1.42, .315, -.57), "Iron", "steel", "iron_dark", bevel=.01)
R.lathe([(.09, 0), (.09, .5), (.13, .56), (.13, .62), (.10, .62)], (1.72, .90, -.90), 10, tint="iron_dark", strip="plate"); R.rod((1.72, 1.4, -.9), (1.72, 1.62, -1.1), .09, 10, tint="iron_dark", strip="plate")
R.lathe([(.11, 0), (.11, .06), (.07, .14), (0, .17)], (1.28, .92, -.86), 10, tint="brass", strip="plate"); gauge(R, (1.60, .74, -.52), .085); valve(R, (1.12, .86, -.56), .08)
pipe(R, [(1.28, 1.04, -.86), (1.28, 1.16, -.80), (.80, 1.16, -.80), (.80, .80, -.80)], .035, "copper")
R.cyl(.13, .34, (-.34, .62, -.74), n=12, r=(0, 0, 90), tint="copper", strip="plate", bevel=.02)                 # cylinder on its bed
R.box((1.0, .34, .34), (-.02, .17, -.86), "Rock", "rock", "brick_dark", bevel=.03); R.box((1.06, .06, .38), (-.02, .36, -.86), "Iron", "steel", "iron_dark", bevel=.01)
R.box((.10, .26, .26), (-.34, .46, -.78), "Iron", "plate", "iron", bevel=.02); R.box((.10, .28, .14), (.34, .48, -.98), "Iron", "plate", "iron", bevel=.02)
FLY.ring(.44, .09, .07, (.34, .62, -.90), 24, tint="red", r=(90, 0, 0), strip="plate"); FLY.cyl(.08, .3, (.34, .62, -.86), n=8, r=(90, 0, 0), tint="brass")
for i in range(5): a = 72 * i; FLY.box((.36, .05, .04), (.34 + .2 * math.cos(math.radians(a)), .62 + .2 * math.sin(math.radians(a)), -.90), "Iron", "steel", "red", r=(0, 0, a), bevel=.008)
CR = .15
FLY.cyl(.18, .04, (.34, .62, -.79), n=12, r=(90, 0, 0), tint="iron")
ROD.box((.42, .05, .035), (.34 - .21 + CR, .62, -.735), "Iron", "steel", "steel", bevel=.01); ROD.cyl(.045, .08, (.34 + CR, .62, -.735), n=8, r=(90, 0, 0), tint="brass")
PIS.rod((-.30, .62, -.74), (.34 - .42 + CR, .62, -.74), .028, 8, tint="steel"); PIS.box((.09, .11, .09), (.34 - .42 + CR, .62, -.74), "Iron", "plate", "iron_dark", bevel=.015)
for s in (-1, 1): R.beam((.34 + .15 * s, .62 + .42 * (1 if s < 0 else -.0) + (.20 if s < 0 else -.42), -.93), (FC[0] + (-.05 if s < 0 else .10), FC[1] + (.19 if s < 0 else -.17), -.72), .05, .02, mat="Timber", strip="cloth", tint="leather_dark", bevel=0)

# --- Seams: black glass facets, with fire creeping through one of them -------------------------------------
for pts in ([(-.2, 1.30), (.5, 1.36), (.98, 1.42)], [(2.45, 1.6), (3.4, 1.75), (4.4, 1.85)], [(-4.8, .72), (-3.9, .84), (-2.65, .98)], [(-.3, 2.70), (.8, 2.84)], [(2.5, 3.05), (4.3, 3.25)], [(-4.7, 2.1), (-3.2, 2.35), (-2.5, 2.45)]):
    for dy, w in ((.13, .30), (-.13, .27)): vein(R, [(x, y + dy) for x, y in pts], back, w, "coal", step=.26, out=.03, alt="coal_hi")
FIRE = hexc("ff7a1c"); SF = Surface(R)
for pts in ([(2.45, 1.50), (2.95, 1.70), (3.5, 1.62), (4.35, 1.95)], [(-.2, 1.42), (.3, 1.30), (.95, 1.50)], [(-4.75, .74), (-4.0, .82), (-3.45, 1.0)], [(3.0, 3.02), (3.7, 2.72), (4.3, 2.5)]): crack(R, SF, pts, .07, start=-.6, tint=FIRE)
for x in (-1.95, -.15, 1.05, 2.05, 3.1, 4.3):                # sagging coal lumps in the cut roof
    boulder(R, (x, lip(x) + .02, 1.32), J(.2, .36), "coal", True, "Ore", "ore")
for i in range(18):
    x = -2.8 + i * .43; R.rock((.40, .15, .22), (x, 3.62 + .13 * x + .10 * math.sin(x * 1.1 + .5) if 3.62 + .13 * x < 3.9 else 3.52, 1.40), C3("coal" if i % 3 else "coal_hi"), blocky=True, mat="Ore", strip="ore", r=(0, 0, 7))

# --- Pit supports: stacked timber chocks and steel-shod posts, no lantern-post copies of the first tunnel -----
def chock(x, z, h, s=.52, k=.14):
    y = k / 2; i = 0
    while y < h:
        for d in (-1, 1):
            if i % 2: R.box((s, k, k), (x, y, z + d * s * .34), tint="timber_old" if i % 4 == 1 else "ochre_dark", bevel=.015 if d > 0 else 0, jitter=.14)
            else: R.box((k, k, s), (x + d * s * .34, y, z), tint="ochre", bevel=.015 if d > 0 else 0, axis=2, jitter=.14)
        y += k; i += 1
chock(-2.62, -.98, 3.1); chock(2.68, -1.0, 3.05, .48)
for x in (-2.62, -.05, 2.68):
    R.box((.26, .24, 2.75), (x, 3.18, .02), tint="ochre", bevel=.03, axis=2)
    for z in (-1.0, .4, 1.28): R.box((.29, .27, .08), (x, 3.18, z), "Iron", "steel", "iron_dark", bevel=.01)
    R.cyl(.05, .04, (x, 3.18, 1.41), n=6, r=(90, 0, 0), tint="brass")
R.box((.16, 3.05, .16), (-2.86, 1.52, 1.18), tint="ochre", bevel=.025, axis=1); R.beam((-2.86, 2.4, 1.18), (-2.3, 3.1, 1.18), .12, tint="ochre_dark")
for y in (.2, 2.6): R.box((.19, .07, .19), (-2.86, y, 1.18), "Iron", "steel", "iron_dark", bevel=.01)

# --- Stories: canary, tea break, fossil fern, coal sacks, pick rack -------------------------------------------
cx, cy, cz = CAN.pivot
CAN.rod((cx, cy, cz), (cx, cy - .22, cz), .008, 4, tint="brass")
for i in range(9): a = TAU * i / 9; CAN.rod((cx + .13 * math.cos(a), cy - .56, cz + .13 * math.sin(a)), (cx + .05 * math.cos(a), cy - .23, cz + .05 * math.sin(a)), .007, 3, tint="brass", caps=False)
CAN.cyl(.145, .035, (cx, cy - .57, cz), n=12, tint="brass"); CAN.ring(.115, .014, .014, (cx, cy - .42, cz), 12, tint="brass")
CAN.rock((.09, .08, .07), (cx, cy - .47, cz), hexc("ffd93d"), n=12, mat="Timber", strip="plain"); CAN.rock((.055,) * 3, (cx + .04, cy - .42, cz), hexc("ffe36b"), n=10, mat="Timber", strip="plain"); CAN.rock((.03, .014, .014), (cx + .075, cy - .42, cz), C3("copper"), n=7, mat="Timber", strip="plain"); CAN.box((.07, .015, .03), (cx - .06, cy - .47, cz), "Timber", "plain", hexc("e0a92a"), r=(0, 0, 25), bevel=0)
crate(R, (2.28, 0, -.70), .34, 12); R.lathe([(.05, 0), (.055, .08), (.05, .08)], (2.24, .345, -.62), 8, tint="cream", mat="Timber", strip="plain"); R.lathe([(.07, 0), (.08, .07), (.05, .13), (0, .15)], (2.38, .345, -.72), 9, tint="roof_red", mat="Iron", strip="plate")
for x, z, a in ((-.62, -1.0, 8), (-2.18, -.70, -14)):
    R.lathe([(.12, 0), (.17, .10), (.15, .28), (.07, .36), (.10, .42)], (x, 0, z), 9, "Timber", "cloth", "cloth_cream", squash=(1, .8), r=(0, 0, a * .4), smooth=True)
    for k in range(3): boulder(R, (x + J(-.05, .05), .42, z + J(-.04, .04)), .09, "coal_hi", True, "Ore", "ore")
fx, fy, fz = 2.42, 2.52, -1.10                              # fern pressed into shale above the ore face
R.rock((1.0, .78, .14), (fx + .9, fy + .12, fz), "shale_hi", blocky=True, r=(0, 0, 8))
for i in range(9):
    t = i / 9; x = fx + .52 + t * .72; y = fy - .10 + .42 * t + .06 * math.sin(t * 3); L = .20 * (1 - t * .75)
    for s in (-1, 1): R.beam((x, y, fz + .085), (x + L * .5, y + s * L, fz + .085), .028 * (1.2 - t), .012, mat="Timber", strip="plain", tint="cloth_cream", bevel=0)
R.beam((fx + .45, fy - .14, fz + .085), (fx + 1.28, fy + .36, fz + .085), .02, .012, mat="Timber", strip="plain", tint="cloth_cream", bevel=0)
for x, z, s in ((-2.35, -1.02, .3), (.92, -1.1, .3), (2.15, -1.12, .36), (4.4, 1.12, .55), (4.12, 1.34, .26), (1.5, 1.38, .12), (-1.2, 1.38, .1)): boulder(R, (x, s * .3, z), s, "coal" if s > .3 else "coal_hi", True, "Ore", "ore")
rubble(R, ("coal", "coal_hi", "shale_hi"), 26, mat="Ore", strip="ore"); fringe(R, col, "coal", count=36)

# --- Lamps ----------------------------------------------------------------------------------------------------------
LAMPS = [(-.05, 2.52, .72), (2.68, 2.50, .55), (-2.62, 2.35, .55)]
for p in LAMPS: cage_lamp(R, p, 1.05, "roof_red", .42)

# --- Ore face: tall leaning slabs of black glass split by fire ---------------------------------------------------
def slab(sz, at, r, t="coal"): D.rock(sz, at, t, r=r, blocky=True, mat="Ore", strip="ore", chamfer=.02 if max(sz) > .8 else 0, tintfn=lambda c, m: tuple(min(1, v * (.75 + .75 * max(0, m.y) + .5 * max(0, -m.x) + J(-.06, .06))) for v in C3(t)))
for sz, at, r, t in (((.78, 1.95, .8), (4.05, .95, -.50), (0, 14, 13), "coal"), ((.62, 1.55, .7), (3.58, .74, -.30), (0, -10, 11), "coal_hi"), ((.60, 1.15, .6), (3.22, .55, .02), (0, 18, 14), "coal"), ((.7, .85, .6), (3.92, .42, .42), (0, -22, 8), "coal_hi"),
                     ((.52, .62, .5), (3.46, .30, .55), (0, 30, 12), "coal"), ((.42, .36, .4), (3.02, .17, .56), (0, 10, -8), "coal_hi"), ((.36, .3, .34), (4.25, .14, .92), (0, 40, 5), "coal"), ((.3, .24, .26), (3.62, .11, .98), (0, 15, 0), "coal_hi"), ((.24, .18, .2), (2.86, .08, .82), (0, 60, 0), "coal"), ((.5, .7, .5), (4.35, 1.75, -.55), (0, 5, 20), "coal_hi")): slab(sz, at, r, t)
DF = Surface(D)
for pts in ([(3.36, .06), (3.42, .55), (3.28, .95), (3.46, 1.45)], [(3.75, .30), (3.86, .80), (3.78, 1.15), (4.05, 1.85)], [(4.22, .05), (4.28, .6), (4.12, 1.1)], [(3.0, .10), (3.12, .5), (3.02, .85)]): crack(D, DF, pts, .10, branch=.4, wob=.06, tint=FIRE)
for at, s in (((3.12, 1.10, .16), .13), ((3.62, 1.52, .06), .15), ((4.06, .86, .66), .14), ((3.55, .62, .74), .10)): D.rock((s * 1.4, s, s), at, C3("coal_edge"), blocky=True, mat="Ore", strip="ore", r=(20, 20, 30))
Marker("Ore", (2.85, .75, .15), D)

# --- Painted light ------------------------------------------------------------------------------------------------
for p in LAMPS: light((p[0], p[1] - .1, p[2]), "ffb56a", 1.9, 1.5)
light((TX, 1.0, -2.4), "ff9a4a", 2.2, 1.3); light((TX + .1, 1.0, -4.2), "ff7a30", 2.6, 1.3); light((1.42, .2, -.2), "ff5a1e", 2.6, .75)
light((3.7, 1.0, .9), "ff5a1e", .7, .8); light((.45, 1.35, -.7), "ff5a1e", 1.2, .6); light((-4.0, .85, -.8), "ff5a1e", 1.2, .7); light((-4, 3.8, .6), "8fa0ff", 1.3, 1.6)
light((2.0, 2.4, .6), "7f93ff", .7, 2.2); light((2.7, 1.5, 1.6), "b8c6ff", 2.4, 1.3)

def anim(o):
    W = "Work"; n = 60
    spin(o["Fan"], W, n, 2, -2); spin(o["Flywheel"], W, n, 2, -1)
    key_loop(o["Crank"], W, n, lambda t: (lambda a: dict(loc=(CR * math.cos(a) - CR, CR * math.sin(a), 0), rot=(0, 0, 0)))(-TAU * t))
    key_loop(o["Piston"], W, n, lambda t: dict(loc=(CR * math.cos(TAU * t) - CR, 0, 0)))
    key_loop(o["Canary"], W, n, lambda t: dict(rot=(2 * math.cos(TAU * t), 0, 4 * math.sin(TAU * t))))

if "deposit" not in sys.argv:
    S = Scene(1, "CoalDeposit", "Work")
    S.light("WorkLight", (1.4, 2.35, 1.3), "ffb870", 1.7, 3.6); S.light("LeftLight", (-2.0, 2.2, 1.2), "ffb870", 1.4, 3.4); S.light("Embers", (3.1, 1.2, 1.0), "ff6a2a", 1.0, 2.2, (.3, 2.4, "flicker")); S.light("Firebox", (1.42, .35, -.1), "ff6a2a", 1.8, 1.6, (.25, 1.7, "flicker"))
    for p in LAMPS: S.halo((p[0], p[1] - .06, p[2] + .1), "ffa050", 2.4, .34, .05); S.halo((p[0], p[1] - .06, p[2] + .1), "ffd090", .7, .7, .05)
    S.halo((1.42, .2, -.45), "ff5a1e", 1.5, .7, .35); S.halo((TX + .25, .95, -4.9), "ff7a30", 1.7, .6, .12); S.halo((3.45, 1.0, .5), "ff4a12", 2.2, .45, .3); S.halo((3.95, 1.6, .1), "ff4a12", 1.3, .4, .3)
    for i, z in enumerate((-2.1, -3.0, -3.9)): s = (.8, .62, .47)[i]; S.halo((TX + (.34 if i % 2 else -.34) * s + (.02, .06, .13)[i], .07 + .1 * i + 1.53 * s, z + .15), "ffa050", 1.5 * s, .7, .15)
    S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "ffc08a", .4, 3)
    S.mist("GalleryMist", (TX, .85, -2.5), 2.0, 1.3, "c86a4a", .30, .012)
    S.motes("CoalDust", (.6, 1.8, .4), (3.4, 1.4, .8), "ffb98a", 44, .05, 8, (.12, -.03, 0), 60, (0, .08), a=.6, turb=.6)
    S.motes("Cinders", (3.6, .7, .3), (.5, .5, .3), "ff7a30", 22, .05, 2.8, (0, .4, 0), 25, (0, .3), color2="ff3a10", a=1, turb=1.2)
    S.motes("FireSparks", (1.72, 1.52, -.6), (.05, .02, .05), "ffa040", 8, .045, 1.6, (-.05, .55, .1), 20, (0, .3), color2="ff4010", a=1)
    S.motes("VentPuffs", (-2.42, 2.38, -.6), (.06, .03, .06), "9a93a8", 14, .5, 3.5, (.15, -.35, .05), 14, (0, .15), add=False, a=.20, grow=.35)
    S.burst("2a2d3a", "ffb050", "ff4a12"); S.write()
split(1, [R, FAN, FLY, ROD, PIS, CAN], D, anim)
