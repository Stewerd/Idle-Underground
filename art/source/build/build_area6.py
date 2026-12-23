"""80 m Ancient Excavation: a buried hall being dug out. Square masonry, a processional stair, and a colossus whose jade eyes are still lit."""
from areakit import *

begin(680, crystal=("14d890", 1.25), ambient=(.70, .84, .98), palette=dict(
    sand="d8ae7e", sand_hi="f0d3a2", sand_lo="a67f61", dust="c9a57c", dusk="93897b", dusk_lo="74706c", dusk_hi="a0aca2", clay6="b4714e", jade="57e6ae", jade_lo="2f9a78", jade_hi="b8ffe0", bone="ffe9b8", bone_lo="cdb68c", canvas="ecdcb6", urn="c06a45", gold6="ffcf6a"))
J = NOISE.uniform
HC = (-.22, 1.10, -5.35)                                   # the ring that turns behind the colossus
AP = (-1.62, 2.50, -.98)                                   # tripod apex
R = Node("Room"); D = Node("RelicFace", (3, 0, 0)); RING = Node("SunRing", HC); LINE = Node("Line", AP); ART = Node("Idol", (AP[0], 1.32, AP[2] + .04)); DRUM = Node("Drum", (AP[0], .74, -.80)); SW = Node("Swing", (.92, 3.05, .62))
FL = [Node("FlameA", (-1.22, .98, -1.80)), Node("FlameB", (.74, .98, -1.80))]


def col(x, y, z):
    """Dusk-coloured silt above, wind-laid sand bands where the hall was buried."""
    t = y + .06 * math.sin(x * 1.1) + .03 * math.sin(x * 3.7); k = int((t + 6) / .33) % 5
    c = PAL[("dusk", "dusk_lo", "dusk", "dusk_hi", "dusk_lo")[k]]
    if 3.52 < t < 3.72 or 2.62 < t < 2.78: c = mixc(PAL["sand_lo"], PAL["sand"], .4 + .4 * n2(x * 3, y))
    if y < 2.62 and x > -3: c = mixc(c, PAL["sand_lo"], .55)
    return c
def lip(x): return 3.36 - .13 * int(abs(x - .2) / .95) + .02 * n2(x * 3, 1)          # corbelled roof, stepped not rounded
def back(x, y):
    w = 1.95 if y < 1.95 else 1.72 if y < 2.4 else 1.40 if y < 2.80 else 0
    return -6.05 if abs(x + .2) < w else -1.38 + .05 * n2(x * 2, y * 2)
shell(R, col, lip, back, nu=48, nv=17, floor="sand", floor2="sand_lo", guide=("iron", "brass", "timber_old"), rough=.05, ceil_back=lambda x: lip(x) + .06)

# --- Carving helpers ----------------------------------------------------------------------------------------------
def block(n, size, at, tint="sand", r=(0, 0, 0), bevel=.022, **k):
    n.box(size, at, "Rock", "rock", tint, r=r, bevel=bevel, jitter=.13, **k)


def glyph(n, at, s, tint="sand_lo", mat="Rock", strip="rock", d=.03, kind=None, r=(0, 0, 0)):
    """One sign of an invented script: a stepped or ringed body with counting bars. About 5 strokes."""
    k = NOISE.randrange(6) if kind is None else kind; B = lambda w, h, x, y, a=0: n.box((w * s, h * s, d), (x * s, y * s, 0), mat, strip, tint, r=(0, 0, a), bevel=0)
    with at_base(n, T(*at, r=r)):
        if k == 0:   # stair and eye
            for i in range(3): B(.24, .13, -.26 + .24 * i, -.26 + .2 * i)
            B(.2, .2, -.22, .24, 45)
        elif k == 1:   # square spiral
            B(.72, .11, 0, .32); B(.11, .72, .32, 0); B(.60, .11, .02, -.32); B(.11, .42, -.24, -.12); B(.32, .11, -.08, .06)
        elif k == 2:   # three bars, two pips
            for i in range(3): B(.66 - .16 * i, .11, 0, -.3 + .2 * i)
            for x in (-.17, .17): B(.15, .15, x, .3)
        elif k == 3:   # comb over a bowl
            for i in range(3): B(.10, .42, -.24 + .24 * i, .16)
            B(.7, .11, 0, -.12); B(.42, .11, 0, -.3)
        elif k == 4:   # fork
            B(.11, .7, 0, 0); B(.11, .42, -.2, .16, 32); B(.11, .42, .2, .16, -32); B(.6, .10, 0, -.34)
        else:   # nested corner
            B(.66, .11, 0, .3); B(.11, .66, -.3, 0); B(.36, .11, .08, .06); B(.11, .36, -.08, -.1); B(.14, .14, .2, -.24)


def pillar(n, x, z, h, w, y=0.0, broken=False, glow=None, tint="sand", bands=3):
    """Square pier with stepped foot and corbelled head."""
    block(n, (w * 1.45, .13 * h / 2.6, w * 1.45), (x, y + .065 * h / 2.6, z), "sand_lo"); block(n, (w * 1.2, .12 * h / 2.6, w * 1.2), (x, y + .19 * h / 2.6, z), tint)
    top = h * (.84 if not broken else 1); y0 = .25 * h / 2.6; k = bands; q = (top - y0) / k
    for i in range(k): block(n, (w * (1 - .035 * i), q - .012, w * (1 - .035 * i)), (x, y + y0 + q * (i + .5), z), tint if i % 2 else "sand_hi")
    if not broken:
        for i, ww in enumerate((1.12, 1.4, 1.7)): block(n, (w * ww, h * .05, w * ww), (x, y + top + h * .053 * (i + .5), z), "sand_lo" if i == 1 else tint)
    for i in range(k):
        g = glow and i == k // 2; glyph(n, (x, y + y0 + q * (i + .5), z + w * .5 + (.0)), w * .72, "jade" if g else "sand_lo", "Crystal" if g else "Rock", "glow" if g else "rock", d=.03 if g else .035)


# --- The buried hall: stair, two colonnades shrinking with distance --------------------------------------------------------
R.grid(lambda u, v: (-2.3 + 4.2 * u, -.04 + .50 * v + (.10 * abs(2 * u - 1) ** 2 + J(0, .04)) * (1 if 0 < v else 0), -1.40 - 4.6 * v), 12, 8, lambda c, m: shade(mixc(PAL["sand"], PAL["dusk"], .1 + .08 * abs(c.z)), m), label="hall_floor")
for i in range(9):
    t = i / 9; w = 2.55 - .95 * t; block(R, (w, .13, .36), (-.2, .03 + .054 * i, -1.72 - .32 * i), "sand_hi" if i % 2 else "sand", bevel=.015)
for i in range(4): t = (2.2 + 2.0 * i) / 9; block(R, (.5 - .06 * i, .035, .30), (-.2, .115 + .054 * (1 + 2 * i), -1.72 - .32 * (1 + 2 * i)), "jade_lo", bevel=0)      # jade runner, mostly robbed
for i, z in enumerate((-2.35, -3.25, -4.15)):
    s = (.86, .70, .56)[i]; y = .08 + .13 * i; dx = (1.62, 1.42, 1.24)[i]
    pillar(R, -.2 - dx, z, 2.55 * s, .42 * s, y, glow=True); pillar(R, -.2 + dx, z, (2.55 if i != 1 else 1.35) * s, .42 * s, y, broken=i == 1, glow=i != 1)
block(R, (.30, .5, .28), (.78, .42, -3.0), "sand", r=(12, 20, 74))                                                              # fallen drum of the broken pier

# --- The colossus, buried to the lip ------------------------------------------------------------------------------------------------
with at_base(R, T(-.22, .44, -5.0, r=(-3, 0, 3), s=.80)):
    H = lambda sz, at, t="sand", r=(0, 0, 0), b=.05, **k: block(R, sz, at, t, r, b, **k)
    H((1.12, 1.18, .7), (0, .62, -.1), taper=(1.10, 1)); H((.92, .34, .74), (0, .08, 0), "sand", taper=(1.12, 1))
    H((1.30, .17, .84), (0, 1.02, 0), "sand_hi"); H((.24, .62, .24), (0, .74, .32), "sand_hi", (-9, 0, 0), .05, taper=(.55, .5)); H((.36, .13, .22), (0, .44, .36), "sand_hi")
    for s in (-1, 1):
        H((.30, .40, .2), (s * .40, .46, .22), "sand", (0, 0, s * -9)); H((.40, .055, .16), (s * .31, .885, .34), "sand_lo", (0, 0, s * 5), .015); H((.38, .05, .15), (s * .31, .70, .30), "sand_lo", (0, 0, s * -4), .012)
        R.box((.32, .115, .04), (s * .31, .79, .275), "Crystal", "glow", "jade", bevel=.012); R.box((.08, .115, .03), (s * .29, .79, .30), "Crystal", "glow", "jade_hi", bevel=0)
        H((.20, .86, .52), (s * .74, .62, -.12), "sand_lo", (0, 0, s * -3)); H((.17, .30, .30), (s * .77, .18, .10), "jade_lo", (0, 0, 0), .03)
        for j in range(3): H((.15, .52 - .13 * j, .3), (s * (.18 + .24 * j), 1.335 - .065 * j, -.05), "sand_hi" if j % 2 else "sand", (0, 0, s * -5 * j), .02)
    H((.56, .075, .2), (0, .245, .36), "sand_lo", b=.02); H((.48, .07, .2), (0, .155, .36), "sand_hi", b=.02)
    for x in (-.42, -.14, .14, .42): glyph(R, (x, 1.02, .43), .15, "sand_lo", d=.04)
    H((.17, .20, .12), (0, 1.22, .34), "jade_lo", (0, 0, 45), .02)
for x, y, z, w, h in ((-1.0, .42, -4.55, 1.0, .40), (.72, .40, -4.6, .9, .32), (-.2, .44, -4.55, .9, .15)): R.rock((w, h, .7), (x, y, z), C3("dust"), n=22)      # drifted sand
for i in range(16):                                         # turning ring
    a = TAU * i / 16; q = .99; m = T(HC[0] + q * math.cos(a), HC[1] + q * math.sin(a), HC[2], (0, 0, math.degrees(a) - 90))
    with at_base(RING, m):
        block(RING, (.36, .24, .16), (0, 0, 0), "sand" if i % 2 else "clay6", bevel=.025)
        if i % 2: glyph(RING, (0, 0, .09), .19, "jade", "Crystal", "glow", d=.03)
        else: block(RING, (.13, .20, .14), (0, .17, 0), "sand_hi", bevel=.02)

# --- Temple front: coursed walls, piers, lintel with the long inscription ----------------------------------------------------------------
def wall(x0, x1, y0, y1, miss=.10):
    y = y0; row = 0
    while y < y1 - .05:
        h = (.34, .28, .38)[row % 3]; h = min(h, y1 - y); x = x0 - (.27 if row % 2 else 0)
        while x < x1:
            a, b = max(x, x0), min(x + .56, x1); x += .56
            if b - a < .1 or J(0, 1) < miss * (.4 + y): continue
            block(R, (b - a - .014, h - .014, .26), ((a + b) / 2, y + h / 2, -1.22 + J(-.035, .03)), ("sand", "sand_hi", "sand_lo", "dust")[NOISE.randrange(4)], r=(0, J(-1.2, 1.2), J(-.8, .8)))
        y += h; row += 1
wall(-2.95, -2.35, 0, 2.55); wall(2.0, 4.55, 0, 1.76)
for x in (-2.18, 1.78):
    pillar(R, x, -1.12, 2.76, .44, bands=4, glow=False)
for i, x in enumerate((-1.72, -.95, -.2, .55, 1.32)): block(R, (.74, .36, .42), (x, 2.76 + (.0 if i != 3 else -.035), -1.10), "sand_hi" if i % 2 else "sand", r=(0, 0, 0 if i != 3 else -2.5), bevel=.03)
for i in range(11):
    x = -1.94 + i * .348; lit = i in (3, 5, 7); glyph(R, (x, 2.76, -.875), .27, "jade" if lit else "sand_lo", "Crystal" if lit else "Rock", "glow" if lit else "rock", kind=(0, 2, 5, 1, 3, 4, 3, 1, 5, 2, 0)[i])
block(R, (3.9, .09, .5), (-.2, 2.98, -1.10), "sand_lo")
for x in (-1.55, 1.12):                                     # stepped inner jambs
    for i in range(3): block(R, (.16, .20, .3), (x + (.10 * i if x > 0 else -.10 * i) * -1, 2.46 - .20 * (2 - i) + .20, -1.18), "sand", bevel=.015)

# --- Braziers with jade fire ------------------------------------------------------------------------------------------------------------------
for n, x in zip(FL, (-1.22, .74)):
    block(R, (.34, .10, .34), (x, .05, -1.80), "sand_lo"); block(R, (.22, .56, .22), (x, .38, -1.80), "sand", taper=(.8, .8)); glyph(R, (x, .42, -1.695), .16)
    R.lathe([(.08, 0), (.13, .04), (.25, .20), (.27, .25), (.22, .25), (.18, .17)], (x, .66, -1.80), 10, "Iron", "plate", "brass")
    for dx, h, q, l in ((0, .48, .085, 0), (-.09, .30, .065, .05), (.09, .34, .065, -.04), (.02, .24, .06, .0)):
        n.lathe([(q * .5, 0), (q, h * .22), (q * .72, h * .5), (q * .3, h * .78), (0, h)], (x + dx, .86, -1.80 + (.05 if h < .3 else 0)), 6, "Crystal", "glow", "jade_hi" if h > .4 else "jade", r=(0, 0, l * 200), smooth=False, caps=False)

# --- Long-necked fossil in the strata over the ore face -----------------------------------------------------------------------------------------------
R.rock((2.9, 1.0, .26), (3.4, 2.32, -1.26), "sand_lo", blocky=True); 
BZ = -1.07
def sp(t): return (2.78 + 1.62 * t, 2.36 + .16 * math.sin(t * 3.6 + .4) - .22 * t * t, BZ)
for i in range(15):
    t = i / 14; x, y, z = sp(t); a = math.degrees(math.atan2(sp(t + .02)[1] - sp(t - .02)[1], .065)); q = .10 * (1 - .55 * abs(t - .45) * 1.6)
    R.box((.11, q * 1.15, .10), (x, y, z), "Timber", "plain", "bone", r=(0, 0, a), bevel=.02); R.box((.04, q * 1.3, .05), (x, y + q * .95, z), "Timber", "plain", "bone_lo", r=(0, 0, a + 12), bevel=0)
    if 2 <= i <= 10:
        L = .46 * math.sin(math.pi * (i - .6) / 11.2); P = [(x, y - .04), (x + .07, y - L * .4), (x + .05, y - L * .78), (x - .05, y - L)]
        for j, (p, r_) in enumerate(zip(zip(P, P[1:]), (.026, .022, .016))): R.rod((*p[0], BZ + .02), (*p[1], BZ + .02 - .02 * j), r_, 5, mat="Timber", strip="plain", tint="bone", r2=r_ * .8)
with at_base(R, T(2.50, 2.38, BZ + .02, r=(0, 0, 10), s=1.12)):       # skull, looking left at the miner's lamp
    R.extrude([(.20, -.06), (.24, .08), (.12, .19), (-.04, .17), (-.20, .07), (-.36, .04), (-.38, -.03), (-.16, -.07)], .11, (0, 0, 0), strip="plain", tint="bone", bevel=.02)
    R.extrude([(.18, -.09), (.12, -.17), (-.12, -.17), (-.33, -.10), (-.33, -.075), (-.08, -.115)], .08, (0, 0, 0), strip="plain", tint="bone_lo", bevel=.01)
    R.cyl(.052, .02, (.045, .07, .060), n=8, r=(90, 0, 0), mat="Timber", strip="plain", tint="slate_deep"); R.cyl(.02, .02, (-.27, .02, .058), n=6, r=(90, 0, 0), mat="Timber", strip="plain", tint="slate_deep")
    for i in range(5): R.extrude([(-.33 + .055 * i, -.04), (-.285 + .055 * i, -.04), (-.305 + .055 * i, -.11)], .03, (0, 0, .03), strip="plain", tint="cream")
for a, b in (((3.0, 2.08), (2.86, 1.94)), ((3.95, 2.10), (4.12, 1.92)), ((4.12, 1.92), (4.28, 1.95))): R.rod((*a, BZ), (*b, BZ), .035, 6, mat="Timber", strip="plain", tint="bone", r2=.028)
for x, y in ((2.40, 2.66), (4.30, 2.62)): R.box((.10, .13, .015), (x, y, -1.02), "Timber", "cloth", "cream", bevel=0); R.cyl(.012, .03, (x, y + .05, -1.0), n=5, r=(90, 0, 0), tint="red")

# --- Forgotten guardian: broken at the shoulders, its head beside it -----------------------------------------------------------------------------------------
with at_base(R, T(1.20, 0, -.76, r=(0, 8, -2))):
    block(R, (.56, .20, .44), (0, .10, 0), "sand_lo", bevel=.03); 
    for x in (-.24, 0, .24): glyph(R, (x * .8, .10, .225), .12, "sand_hi")
    for s in (-1, 1): block(R, (.17, .56, .22), (s * .11, .48, 0), "dusk_hi", bevel=.03, taper=(1.1, 1)); block(R, (.18, .08, .30), (s * .11, .24, .04), "dusk_hi")
    block(R, (.46, .14, .26), (0, .80, 0), "sand", bevel=.02); block(R, (.42, .46, .24), (0, 1.09, 0), "dusk_hi", bevel=.04, taper=(1.22, 1)); block(R, (.22, .20, .05), (0, 1.12, .13), "jade_lo", r=(0, 0, 45), bevel=.015)
    block(R, (.15, .42, .2), (-.31, 1.10, .02), "dusk_hi", r=(0, 0, -7)); block(R, (.15, .30, .15), (-.27, .90, .16), "dusk_hi", r=(-78, 0, 0)); block(R, (.15, .20, .2), (.32, 1.22, 0), "dusk_hi", r=(0, 0, 10))
    R.rock((.34, .14, .2), (.03, 1.34, 0), C3("dusk_lo"), blocky=True, r=(0, 0, 12))
with at_base(R, T(.62, .19, -.72, r=(0, 14, 62), s=.9)):
    block(R, (.34, .40, .32), (0, 0, 0), "dusk_hi", bevel=.04); block(R, (.40, .07, .36), (0, .13, .01), "dusk"); block(R, (.07, .18, .08), (0, .02, .18), "dusk_hi", bevel=.015); block(R, (.16, .035, .05), (0, -.12, .17), "dusk_lo", bevel=0)
    for s in (-1, 1): R.box((.085, .035, .03), (s * .09, .065, .165), "Crystal", "glow", "jade", bevel=0); block(R, (.09, .22, .2), (s * .08, .28, 0), "dusk")

# --- Camp: awning, finds table, tripod winch, string grid -----------------------------------------------------------------------------------------------------------
for z, h in ((-1.0, 2.18), (-.62, 1.86)):
    for x in (-2.82, -2.02 if z > -.9 else -2.40): R.rod((x, 0, z), (x, h, z), .028, 6, mat="Timber", strip="beam", tint="timber_old")
for i in range(6):                                          # striped canvas, sagging between the poles
    x0, x1 = -2.92 + i * .165, -2.92 + (i + 1) * .165; sg = lambda x: -.07 * math.sin(math.pi * (x + 2.92) / .99)
    c = "canvas" if i % 2 else "clay6"; xm = (x0 + x1) / 2; R.box((.163, .616, .014), (xm, 2.06 + sg(xm), -.79), "Timber", "cloth", c, r=(-54.2, 0, 0), bevel=0)
    R.extrude([(-.081, 0), (.081, 0), (.081, -.07), (0, -.16), (-.081, -.07)], .012, (xm, 1.885 + sg(xm), -.535), strip="cloth", tint=c)
R.box((.80, .045, .34), (-2.42, .72, -.74), strip="planks", tint="ochre", bevel=.01)
for x in (-2.76, -2.08): R.beam((x, 0, -.86), (x + .05, .70, -.64), .04, tint="ochre_dark", bevel=0); R.beam((x + .05, 0, -.62), (x, .70, -.86), .04, tint="ochre_dark", bevel=0)
R.box((.26, .012, .22), (-2.60, .748, -.70), "Timber", "cloth", "cream", r=(0, 12, 0), bevel=0); R.lathe([(.05, 0), (.085, .08), (.05, .15), (.06, .19), (.04, .19)], (-2.30, .742, -.78), 9, "Timber", "plain", "urn"); glyph(R, (-2.16, .83, -.70), .15, "jade_lo", "Ore", "ore", d=.04, kind=1)
R.cyl(.04, .10, (-2.42, .79, -.66), n=8, tint="copper", strip="plate")
for i in range(3): R.rod((-2.43 + .012 * i, .80, -.66), (-2.47 + .045 * i, .98, -.66 + .02 * i), .009, 4, mat="Timber", strip="beam", tint="ochre"); R.box((.032, .06, .018), (-2.475 + .047 * i, 1.0, -.655 + .02 * i), "Timber", "cloth", "leather_dark", r=(0, 0, 14 - 14 * i), bevel=0)
for dx, dz in ((-.46, .20), (.46, .22), (.02, -.26)): R.rod((AP[0] + dx, 0, AP[2] + dz), (AP[0] - dx * .06, AP[1] + .10, AP[2] - dz * .06), .036, 6, mat="Timber", strip="beam", tint="ochre")
R.cyl(.085, .05, (AP[0], AP[1] + .01, AP[2] + .06), n=12, r=(90, 0, 0), tint="iron_dark"); R.ring(.07, .10, .02, (AP[0], AP[1] + .02, AP[2]), 8, tint="iron", mat="Iron")
R.beam((AP[0] - .30, .74, -.82), (AP[0] + .30, .74, -.82), .05, tint="ochre_dark", bevel=0)
DRUM.cyl(.085, .30, DRUM.pivot, n=10, r=(0, 0, 90), mat="Timber", strip="cloth", tint="cloth_cream")
for s in (-1, 1): DRUM.cyl(.13, .025, (AP[0] + .16 * s, .74, -.80), n=10, r=(0, 0, 90), tint="iron_dark")
DRUM.rod((AP[0] + .17, .74, -.80), (AP[0] + .36, .74, -.80), .016, 5, tint="iron"); DRUM.rod((AP[0] + .36, .74, -.80), (AP[0] + .36, .92, -.80), .016, 5, tint="iron"); DRUM.rod((AP[0] + .35, .92, -.80), (AP[0] + .47, .92, -.80), .022, 6, mat="Timber", strip="beam", tint="red")
R.rod((AP[0] + .05, .82, -.80), (AP[0] + .04, AP[1] - .02, -.92), .008, 4, mat="Timber", strip="cloth", tint="cloth_cream")
RL = AP[1] - 1.60; LINE.rod((AP[0], AP[1], AP[2]), (AP[0], 1.60, AP[2]), .010, 4, mat="Timber", strip="cloth", tint="cloth_cream")
ax, ay, az = ART.pivot                                       # the idol: a jade mask in a rope sling
with at_base(ART, T(ax, ay, az, s=1.4) @ Matrix.Translation((-ax, -ay, -az))):
    ART.box((.30, .36, .13), (ax, ay - .02, az), "Timber", "plain", "sand", bevel=.04, taper=(1.2, 1)); ART.box((.38, .07, .16), (ax, ay + .10, az), "Timber", "plain", "gold6", bevel=.015); ART.box((.06, .15, .07), (ax, ay, az + .08), "Timber", "plain", "gold6", bevel=.012); ART.box((.14, .03, .03), (ax, ay - .12, az + .07), "Iron", "plate", "rust", bevel=0)
    for s in (-1, 1):
        ART.box((.08, .04, .03), (ax + s * .09, ay + .035, az + .065), "Crystal", "glow", "jade_hi", bevel=0); ART.box((.06, .16, .1), (ax + s * .15, ay + .20, az), "Timber", "plain", "gold6", r=(0, 0, -s * 14), bevel=.01)
        ART.rod((ax + s * .19, ay + .06, az), (ax, ay + .20, az), .009, 4, mat="Timber", strip="cloth", tint="cloth_cream")
    ART.box((.06, .16, .1), (ax, ay + .19, az - .03), "Timber", "plain", "gold6", bevel=.01)
gx = (-1.18, -.72, -.26); gz = (-1.28, -.98, -.68)           # string grid over a half-cleared floor
for x in gx:
    for z in gz: R.box((.03, .17, .03), (x, .075, z), tint="ochre", bevel=0, axis=1)
for z in gz: R.rod((gx[0], .13, z), (gx[-1], .13, z), .006, 3, mat="Timber", strip="cloth", tint="cream", caps=False)
for x in gx: R.rod((x, .13, gz[0]), (x, .13, gz[-1]), .006, 3, mat="Timber", strip="cloth", tint="cream", caps=False)
for i in range(4):
    for j in range(2):
        if (i, j) != (3, 0): R.box((.18, .03, .20), (-1.06 + .21 * i, .012, -1.12 + .27 * j), "Ore", "ore", ("jade_lo", "clay6", "sand_hi")[(i + j) % 3], r=(0, J(-4, 4), 0), bevel=0)
R.lathe([(.05, 0), (.12, .06), (.13, .13), (.07, .21), (.085, .25), (.06, .25)], (-.40, -.05, -.84), 10, "Timber", "plain", "urn", r=(0, 0, 24))
crate(R, (.12, 0, -1.10), .36, 10)
for i in range(6): R.rod((.02 + .035 * i, .36, -1.08), (-.04 + .06 * i, .44 + J(0, .05), -1.02), .008, 3, mat="Timber", strip="cloth", tint="brass", r2=.002)
R.lathe([(.04, 0), (.075, .06), (.04, .12), (.05, .15), (.03, .15)], (.12, .36, -1.08), 8, "Ore", "ore", "jade")

# scaffold beside the colossus gives it scale
with at_base(R, T(.80, .40, -4.62)):
    for x in (-.20, .20):
        for z in (0, .22): R.box((.035, 1.25, .035), (x, .62, z), tint="ochre", bevel=0, axis=1)
    for y in (.42, .88, 1.2): R.box((.50, .03, .28), (0, y, .11), strip="planks", tint="ochre_dark", bevel=0)
    R.beam((-.2, .05, .23), (.2, .42, .23), .025, tint="ochre_dark", bevel=0); R.beam((.2, .45, .23), (-.2, .88, .23), .025, tint="ochre_dark", bevel=0); ladder(R, (-.30, 0, .26), .95, .12, r=(-6, 0, 0), step=.12); lantern(R, (.10, .99, .2), .55, 0)

# --- Cut face: buried courses showing in section, bones, hanging roots -------------------------------------------------------------------------------------------------------
for i, x in enumerate((-2.55, -1.98, -1.42, .55, 1.12, 1.70, 2.9, 3.5)):
    y = 3.62 + (.02 if i % 2 else -.02); block(R, (.53, .25, .22), (x, y, 1.42), "sand" if i % 3 else "sand_hi", r=(0, 0, J(-4, 4))); glyph(R, (x, y, 1.535), .17, "jade" if i in (2, 4) else "sand_lo", "Crystal" if i in (2, 4) else "Rock", "glow" if i in (2, 4) else "rock", d=.02)
for x in (-1.75, -.55, .95, 3.95): block(R, (J(.45, .7), .20, .5), (x, lip(x) + .03, 1.22), "sand_lo" if x > 0 else "dusk_lo", r=(0, 0, J(-5, 5)), bevel=.03)
pillar(R, -2.84, 1.12, 2.35, .24, broken=True, bands=5); R.beam((-2.84, 2.33, 1.12), (-2.84, 3.12, 1.12), .15, tint="ochre"); R.box((.44, .10, .34), (-2.80, 3.12, 1.12), tint="ochre_dark", bevel=.02)
for x, z, sx, a in ((3.05, -.98, .4, 8), (2.45, -.95, .34, -14), (-.75, 1.36, .15, 20), (1.32, 1.36, .20, 9), (4.35, 1.20, .42, 16), (4.02, 1.36, .22, -20)): block(R, (sx, sx * .62, sx * .7), (x, sx * .30, z), "sand" if sx > .3 else "sand_lo", r=(0, a, J(-4, 4)), bevel=.02)
rubble(R, ("sand_hi", "sand_lo", "dusk_hi", "clay6"), 20); fringe(R, col, "sand", "Rock", "rock", 26); fringe(R, col, "jade_lo", count=8)

sx, sy, sz = SW.pivot; SW.rod((sx, sy + .2, sz), (sx, sy - .38, sz), .009, 4, tint="iron_dark"); lantern(SW, (sx, sy - .58, sz), 1.5, .06)
lantern(R, (-2.42, 1.42, -.70), 1.0, .36)

# --- Ore face: a collapsed treasury wall, carved blocks, urns and lit tablets ----------------------------------------------------------------------------------------------------------
def rb(sz, at, t="sand", r=(0, 0, 0), g=None, glow=False, gs=.55):
    block(D, sz, at, t, r, .035)
    if g is not None:
        m = T(*at, r=r)
        with at_base(D, m): glyph(D, (0, 0, sz[2] / 2 + .008), min(sz[:2]) * gs * 1.5, "jade" if glow else "sand_lo", "Crystal" if glow else "Rock", "glow" if glow else "rock", d=.045, kind=g)
rb((.98, .78, .8), (4.02, .39, -.30), "sand", (0, -8, 0), 1); rb((.80, .64, .7), (3.28, .32, -.05), "sand_hi", (0, 7, 0), 4); rb((.74, .60, .66), (4.12, 1.08, -.34), "sand_hi", (0, 10, 5), 0, True); rb((.66, .54, .6), (3.36, .92, -.10), "sand", (0, -9, -7), 3, True)
rb((.56, .48, .5), (3.86, 1.60, -.48), "sand", (0, 16, 13), 5); rb((.42, .34, .4), (3.12, .17, .62), "sand_lo", (0, 24, 0), 2); rb((.50, .30, .42), (4.05, .15, .72), "sand", (0, -20, 3), None); rb((.36, .30, .3), (3.38, 1.36, -.22), "sand_lo", (0, 30, 18), None); rb((.24, .18, .22), (2.88, .09, .84), "sand_hi", (0, 35, 0), None)
def tablet(at, r, s=1.0, k=2):
    with at_base(D, T(*at, r=r, s=s)):
        D.box((.27, .40, .06), (0, 0, 0), "Ore", "ore", "jade_lo", bevel=.018); D.box((.17, .07, .06), (0, .22, 0), "Ore", "ore", "jade_lo", bevel=.012); glyph(D, (0, .02, .035), .25, "jade_hi", "Crystal", "glow", d=.018, kind=k)
tablet((3.72, .24, .58), (-14, -8, 9), 1.05, 2); tablet((2.98, .86, .22), (-10, -24, 15), .85, 5); tablet((4.32, .52, .62), (-12, 14, -12), .95, 3); tablet((3.60, 1.46, .02), (-16, 6, -14), .8, 0)
def urn(at, s, r=(0, 0, 0), t="urn", b="canvas"):
    with at_base(D, T(*at, r=r, s=s)):
        D.lathe([(.10, 0), (.21, .13), (.25, .27), (.21, .40), (.10, .50), (.10, .56), (.15, .61), (.10, .61)], (0, 0, 0), 11, "Timber", "plain", t, tintfn=lambda c, m: tuple(v * J(.95, 1.05) for v in PAL[t]))
        D.ring(.258, .05, .02, (0, .27, 0), 11, mat="Timber", strip="plain", tint=b); D.ring(.20, .03, .02, (0, .43, 0), 11, mat="Timber", strip="plain", tint="jade_lo")
urn((3.62, 0, .92), .62); urn((4.10, 1.37, .06), .56, (0, 0, -8), "clay6"); urn((3.36, .13, 1.12), .42, (0, 20, 82), "clay6")
for i in range(7): D.cyl(.035, .012, (2.86 + .11 * i + J(-.03, .03), .012, 1.12 + J(-.12, .16)), n=7, tint="brass", strip="plate")
Marker("Ore", (2.85, .75, .15), D)

# --- Painted light: warm shaft on the colossus, jade fire at the stair, lantern pools at the camp ----------------------------------------------------------------------------------------------------
light((-.7, 1.9, -3.7), "ffd9a0", 4.2, 1.5); light((-.22, 1.3, -4.4), "49ffc0", .5, .8)
for x in (-1.22, .74): light((x, 1.10, -1.55), "38f0b0", 2.1, .95)
light((.92, 2.4, .62), "ffb56a", 2.0, 1.5); light((-2.42, 1.35, -.45), "ffb56a", 2.4, 1.0); light((3.2, 1.9, 1.3), "ffd09a", 1.7, 1.3); light((3.6, .7, 1.2), "49ffc0", .8, .8); light((-4, 3.8, .6), "ffd6a0", 1.3, 1.6); light((3.3, 2.30, -.2), "ffcf88", 3.0, 1.0); light((-1.5, 1.6, .1), "ffd8a8", 1.2, .8); light((-1.2, 1.6, 1.0), "ffc890", .8, 1.4)
haze("4f8f96", -2.6, -6.0, .22)

def anim(o):
    W, n = "Work", 480                                       # 16 s: one full turn of the ring
    spin(o["SunRing"], W, n, 2, 1)
    lift = lambda t: .17 * math.sin(TAU * 2 * t)
    key_loop(o["Idol"], W, n, lambda t: dict(loc=(0, lift(t), 0), rot=(0, 16 * math.sin(TAU * 2 * t + .6), 0))); key_loop(o["Line"], W, n, lambda t: dict(scale=(1, 1 - lift(t) / RL, 1)))
    key_loop(o["Drum"], W, n, lambda t: dict(rot=(math.degrees(-lift(t) / .085), 0, 0))); key_loop(o["Swing"], W, n, lambda t: dict(rot=(1.2 * math.cos(TAU * 5 * t), 0, 3 * math.sin(TAU * 5 * t))))
    for k, f in enumerate(("FlameA", "FlameB")):
        key_loop(o[f], W, n, lambda t, k=k: dict(scale=(1 + .09 * math.sin(TAU * 23 * t + k), 1 + .16 * math.sin(TAU * 17 * t + k * 2) + .10 * math.sin(TAU * 31 * t), 1), rot=(0, 0, 5 * math.sin(TAU * 11 * t + k * 1.7))))

if "deposit" not in sys.argv:
    S = Scene(6, "AncientExcavation", "Work")
    S.light("CampLight", (.6, 2.3, 1.3), "ffb870", 1.7, 3.6); S.light("FaceLight", (3.0, 1.8, 1.5), "ffc890", 1.6, 2.7); S.light("JadeLight", (-.2, 1.2, -1.9), "3cf0b4", 1.1, 2.6, (.14, 3.0, "flicker")); S.light("ColossusLight", (-.9, 1.9, -3.5), "ffd294", 3.4, 3.0)
    S.halo((sx, sy - .60, sz), "ffa050", 2.4, .34, .12); S.halo((sx, sy - .60, sz), "ffd090", .7, .7, .12); S.halo((-2.42, 1.42, -.62), "ffa050", 1.6, .4, .12); S.halo((.88, 1.39, -4.3), "ffa050", .8, .6, .15)
    for x in (-1.22, .74): S.halo((x, 1.08, -1.6), "20e8a0", 2.0, .5, .25); S.halo((x, 1.02, -1.6), "a0ffd8", .7, .5, .25)
    for s in (-1, 1): S.halo((-.22 + s * .25 - .04, 1.075 + s * .013, -4.55), "2cf0a8", .75, .55, .06)
    S.halo((3.55, .85, .6), "20e8a0", 1.9, .20, .08); S.halo((ax, ay + .03, az + .1), "2cf0a8", .8, .35, .08)
    S.beam("SunShaft", (-.35, 1.85, -4.2), 2.1, 2.9, "ffd890", .70, 9); S.beam("SunShaftB", (.6, 1.8, -3.6), .7, 2.7, "ffe0a0", .34, 12); S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "ffd8a0", .36, 3)
    S.mist("HallMist", (-.2, .46, -3.6), 3.4, .5, "7fb8a8", .28, .010); S.mist("StairMist", (-.2, .25, -1.65), 3.4, .5, "8fd8c0", .26, .008)
    S.motes("OldDust", (.4, 1.7, .2), (3.6, 1.3, 1.0), "ffdca0", 46, .05, 8, (.05, -.03, 0), 80, (0, .07), a=.7, turb=.5)
    S.motes("SandFall", (.62, 2.75, -2.9), (.05, .02, .05), "ffdca8", 26, .05, 1.3, (0, -.2, 0), 4, (0, .12), (0, -2.0, 0), add=False, a=.8)
    S.motes("Spirits", (-.2, .8, -2.2), (1.6, .3, .5), "3cf0b4", 22, .06, 5, (0, .22, 0), 25, (0, .12), color2="c0ffe4", a=1, turb=1.0)
    S.burst("d8ae7e", "ffe0a0", "40f0b8"); S.write()
split(6, [R, RING, LINE, ART, DRUM, SW, *FL], D, anim)
