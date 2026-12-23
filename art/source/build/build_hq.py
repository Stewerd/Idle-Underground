"""Surface headquarters: a terraced mining settlement in one 10 x 4 x 3 m module.

Lower street (y 0): market, headquarters, workshop, refinery. Upper terrace (y 1.25):
recruitment lodge, laboratory, museum, warehouse. Left 2 m: headframe over the open lift well.
"""
from props import *

reset(9)
rnd = random.Random(4)
H = Node("Settlement")
T = 1.25      # terrace height


def at(x, y, z, r=0): H.base = Matrix.Translation((x, y, z)) @ rot((0, r, 0))
def home(): H.base = Matrix.Identity(4)
def shade(c, n, k=.05): q = .86 + .14 * n.y + rnd.uniform(-k, k); return tuple(min(1, v * q) for v in c)


PAL.update({k: hexc(v) for k, v in dict(roof_teal="2c9a9c", roof_coral="e8694e", roof_plum="8a4c94", roof_rose="c9566e", roof_slate="4d6fa0", moss="8fae4e", roof_teal2="4fb8a6", roof_plum2="a866a4").items()})


def rail_line(n, x0, x1, z, gauge=.62, step=.42):
    """Track for the street: same gauge and height as the shaft rails, unbevelled sleepers to save triangles."""
    x = x0 + .12
    while x < x1: n.box((.15, .05, gauge + .34), (x, .025, z), tint="timber_old", bevel=0, r=(0, rnd.uniform(-5, 5), 0)); x += step
    for s in (-1, 1):
        n.box((x1 - x0, .035, .035), ((x0 + x1) / 2, .068, z + s * gauge / 2), "Iron", "steel", "iron", bevel=0); n.box((x1 - x0, .02, .06), ((x0 + x1) / 2, .094, z + s * gauge / 2), "Iron", "steel", "steel", bevel=.006)


def story_roof(n, w, d, h, at_, tint, over=.14, k=5, t=.05, board="ochre_dark", tint2=None, wall=None, moss=0, flare=1.32, finial=True):
    """Storybook roof, ridge along Z: flared eaves, stepped uneven shingle courses, curved bargeboards. at_ = eave centre."""
    old = n.base; n.base = old @ Matrix.Translation(at_); drop = .10 * h + .03; W = w / 2 + over
    P = lambda q: Vector((W * (1 - q), (h + drop) * q ** flare - drop, 0))
    for s in (-1, 1):
        for i in range(k):
            a, b = P(i / k), P(min(1, (i + 1.28) / k)); a.x *= s; b.x *= s; v = b - a; ang = math.degrees(math.atan2(v.y, v.x)); m = (a + b) / 2; jz = rnd.uniform(-.02, .035)
            col = PAL["moss"] if i < moss and rnd.random() < .7 else PAL[tint2] if tint2 and i % 2 else PAL[tint]
            up = Vector((-v.y, v.x, 0)).normalized() * (1 if s < 0 else -1); up = up if up.y > 0 else -up
            n.box((v.length, t, d + 2 * over + jz), m + up * (t * .55) + Vector((0, 0, jz * .4)), strip="shingle", tint=col, r=(0, 0, ang + s * 2.5), bevel=0, axis=2, label="roof", jitter=.10)
        Z = d / 2 + over + .012
        for i in range(4):
            a, b = P(i / 4), P((i + 1) / 4); a.x *= s; b.x *= s; n.beam(a + Vector((0, -.01, Z)), b + Vector((0, -.01, Z)), .075, .045, tint=board, bevel=0)
        n.rock((.10, .10, .07), P(0) * 1 + Vector((-W + s * W, .0, Z)), board, n=8, mat="Timber", strip="beam")
    n.box((.10, .08, d + over * 2 + .07), (0, h + t, 0), tint=board, bevel=.018)
    if finial: n.lathe([(.028, 0), (.05, .06), (0, .17)], (0, h + t + .03, d / 2 + over - .02), 6, "Timber", "plain", "brass")
    if wall: n.extrude([(-w / 2, 0), (w / 2, 0), (0, h)], d, (0, 0, 0), strip=wall[0], tint=wall[1])
    n.base = old


def shingle_field(n, w, d, h, at_, tint, tint2, rows=6, cols=9, over=.10, sag=.05):
    """Roof seen broadside, ridge along X: every slate on the front slope is set by hand and slightly wrong."""
    old = n.base; n.base = old @ Matrix.Translation(at_); W = d / 2 + over; dr = .07
    Y = lambda q, x: (h + dr) * q ** 1.2 - dr - sag * math.sin(math.pi * (x / (w + 2 * over) + .5)) * q
    for r_ in range(rows):
        q0, q1 = r_ / rows, min(1, (r_ + 1.25) / rows); c = (w + 2 * over) / cols; x = -w / 2 - over - (c / 2 if r_ % 2 else 0)
        while x < w / 2 + over - .01:
            c2 = c * rnd.uniform(.86, 1.12); a, b = max(x, -w / 2 - over - .015) + .004, min(x + c2, w / 2 + over + .015) - .004; x += c2
            if b - a < .03: continue
            e = rnd.uniform(-.022, .022); m = (a + b) / 2; y0 = Y(max(0, q0 + e), m); y1 = Y(q1, m); z0 = W * (1 - q0 - e); z1 = W * (1 - q1); L = .034 + rnd.uniform(0, .014)
            col = PAL["moss"] if rnd.random() < (.22 if r_ < 2 else .05) else PAL[tint2] if rnd.random() < .35 else PAL[tint]
            n.poly([(a, y0 + L, z0), (b, y0 + L, z0), (b, y1 + .012, z1), (a, y1 + .012, z1), (a, y0 - .01, z0), (b, y0 - .01, z0)], [(0, 1, 2, 3), (4, 5, 1, 0)], "Timber", "beam", col, jitter=.13, smooth=False)
    n.box((w + 2 * over, .04, (W * W + h * h) ** .5), (0, h / 2 - .02, -W / 2), strip="shingle", tint=tint, r=(-math.degrees(math.atan2(h, W)), 0, 0), bevel=0)
    for i in range(5):
        a, b = [(-w / 2 - over + (w + 2 * over) * (i + j) / 5) for j in (0, 1)]; n.beam((a, Y(1, a) + .045, 0), (b, Y(1, b) + .045, 0), .085, tint="ochre_dark", bevel=0)
    for s in (-1, 1): n.extrude([(-W + .04, 0 - .02), (W - .04, 0 - .02), (0, h - .02)], .03, (s * (w / 2 + .02), 0, 0), strip="planks", tint="ochre_dark", r=(0, 90, 0)); n.beam((s * (w / 2 + over), -dr, W + .01), (s * (w / 2 + over), h + .03, 0), .05, .06, tint="ochre_dark", bevel=0)
    n.base = old


def picks(n, at_, s=1, tint="brass"):
    """Crossed pickaxe emblem, the settlement's crest."""
    for a in (-1, 1):
        n.box((.04 * s, .46 * s, .03), at_, tint="leather", r=(0, 0, a * 42), bevel=0, axis=1)
        x, y, z = at_; q = math.radians(a * 42); hx, hy = -math.sin(q) * .2 * s, math.cos(q) * .2 * s
        n.extrude([(-.17 * s, -.05 * s), (-.08 * s, .02 * s), (.08 * s, .02 * s), (.17 * s, -.05 * s), (.08 * s, .065 * s), (-.08 * s, .065 * s)], .05, (x + hx, y + hy, z + .012), "Iron", "steel", tint, r=(0, 0, a * 42))


# --- Ground ----------------------------------------------------------------------------------------
def ground(x0, x1, z0, z1, nu, nv):
    def f(u, v):
        x = x0 + (x1 - x0) * u; z = z1 + (z0 - z1) * v
        return (x, 0 if u in (0, 1) or v in (0, 1) else rnd.uniform(-.004, .022), z)
    path = lambda c: abs(c.z - .98) < .36 + .06 * math.sin(c.x * 3)
    H.grid(f, nu, nv, lambda c, n: shade(PAL["seam"] if path(c) else PAL["grass"], n), label="ground")
ground(-3.02, 5, -.3, 1.52, 26, 7); ground(-5, -3.02, -1.5, -.82, 5, 2); ground(-5, -3.02, .84, 1.52, 5, 2); ground(-5, -4.84, -.82, .84, 1, 3)
# turf lip hanging over the cut
def lipf(u, v):
    x = -5 + 10 * u; return (x, .02 - (.0 if v == 1 else .12 + .07 * math.sin(x * 5) + rnd.uniform(-.03, .05)), 1.53 + (.03 if v < 1 else 0))
H.grid(lipf, 44, 1, lambda c, n: shade(PAL["grass_dark"], n), label="turf_lip")
rail_line(H, -3.0, 4.9, .98)

# --- Terrace -----------------------------------------------------------------------------------------
for i in range(7):
    w = 8 / 7; H.box((w, T, .3), (-3 + w * (i + .5), T / 2, -.42), strip="masonry", tint=("stone", "stone_dark", "stone")[i % 3], bevel=.02, dens=.98)
H.box((8.04, .09, .38), (1, T, -.42), strip="masonry", tint="stone_warm", bevel=.02)
H.grid(lambda u, v: (-3.02 + 8.02 * u, T + .02, -.55 - .95 * v), 14, 2, lambda c, n: shade(PAL["grass"], n), label="terrace")
H.box((.06, T, 1.0), (-3.0, T / 2, -1.0), "Rock", "rock", "slate_mid", bevel=0)
for i in range(8): H.box((.40, T / 8, .12), (1.10, T / 8 * (i + .5), .60 - i * .105), strip="masonry", tint="stone_warm", bevel=0)
for i in range(4): H.box((.38, T / 4 * (i + 1), .10), (1.10, T / 8 * (i + 1), .44 - i * .21), strip="masonry", tint="stone_dark", bevel=0)
for x in (.88, 1.32): H.beam((x, .42, .66), (x, T + .42, -.24), .035, tint="ochre_dark"); H.box((.05, .48, .05), (x, .24, .66), tint="ochre", axis=1); H.box((.05, .46, .05), (x, T + .23, -.24), tint="ochre", axis=1)

# --- Headframe ----------------------------------------------------------------------------------------------
for x in (-4.90, -3.06):
    for z in (-.88, .90):
        lean = .30 if z > 0 else .12
        H.beam((x, 0, z), (x + (.16 if x < -4 else -.16), 3.06, z * (1 - lean) + .02), .15, tint="ochre")
        H.box((.26, .14, .28), (min(max(x, -4.87), -3.09), .07, z), strip="masonry", tint="stone_dark", bevel=.02)
        H.box((.18, .07, .18), (x + (.035 if x < -4 else -.035), .62, z * (1 - lean * .2)), "Iron", "steel", "iron_dark", bevel=.01)
    s = 1 if x < -4 else -1
    for a, b in ((1.62, 2.7), (2.7, 1.62)): H.beam((x + s * .09, a, -.8), (x + s * .13, b, .72), .07, tint="ochre_dark")
for y, w in ((1.60, 1.76), (2.98, 1.62)):
    for z in (-.80, .74 if y < 2 else .66): H.beam((-3.98 - w / 2, y, z), (-3.98 + w / 2, y, z), .13, tint="ochre")
H.beam((-4.72, 1.7, -.8), (-3.26, 2.9, -.8), .07, tint="ochre_dark"); H.beam((-3.26, 1.7, -.8), (-4.72, 2.9, -.8), .07, tint="ochre_dark")
H.box((1.72, .07, 1.62), (-3.98, 3.07, -.04), strip="planks", tint="timber_old", bevel=.012)
for x in (-4.12, -3.84): H.box((.07, .46, .5), (x, 3.30, .02), "Iron", "plate", "mint", taper=(1, .45), bevel=.012)
H.base = Matrix.Translation((-3.98, 3.50, -.42)); story_roof(H, 1.3, .55, .34, (0, 0, 0), "roof_coral", over=.12, k=4, tint2="roof_rose", wall=("planks", "ochre_dark"), flare=1.2, finial=False)
H.base = Matrix.Identity(4)
for x in (-4.5, -3.46): H.box((.09, .45, .09), (x, 3.29, -.42), tint="ochre", axis=1)
H.box((.62, .42, .06), (-3.98, 1.86, .80), strip="planks", tint="roof_teal", bevel=.02); picks(H, (-3.98, 1.86, .85), .72)
for z in (-.86, .86): H.box((1.72, .09, .10), (-3.98, .03, z), tint="ochre_dark", bevel=.015)
for x in (-4.80, -3.14): H.box((.09, .09, 1.7), (x, .03, 0), tint="ochre_dark", bevel=.015)
lantern(H, (-3.22, 1.34, .82), 1.1, .16); Marker("Lamp", (-3.22, 1.34, .82))
W = Node("HeadframeWheel", (-3.98, 3.42, .02), H)
W.ring(.38, .075, .05, (-3.98, 3.42, .02), 20, tint="mint", strip="plate", r=(90, 0, 0)); W.cyl(.075, .22, (-3.98, 3.42, .02), n=8, tint="iron_dark", r=(90, 0, 0))
for a in range(0, 180, 45): W.box((.68, .05, .035), (-3.98, 3.42, .02), "Iron", "plate", "mint_dark", r=(0, 0, a), bevel=0)


# --- Headquarters: jettied hall with clock tower ---------------------------------------------------------------
at(-.22, 0, -.30)
H.box((2.06, .44, 1.62), (0, .22, 0), strip="masonry", tint="stone", bevel=.03)
H.box((1.94, .98, 1.5), (0, .93, 0), strip="plain", tint="plaster", bevel=0)
for x in (-.94, -.40, .40, .94): H.box((.12, .98, .10), (x, .93, .74), tint="ochre_dark", bevel=.012, axis=1)
H.box((2.18, .13, 1.76), (0, 1.47, 0), tint="ochre", bevel=.025)
for x in (-.9, -.3, .3, .9): H.box((.10, .10, .16), (x, 1.37, .84), tint="ochre_dark", bevel=.01)
H.box((2.06, .76, 1.62), (0, 1.90, 0), strip="plain", tint="plaster", bevel=0)
for x in (-1.0, -.36, .36, 1.0): H.box((.11, .78, .09), (x, 1.90, .81), tint="ochre_dark", bevel=.01, axis=1)
for s in (-1, 1): window(H, (s * .68, 1.92, .82), .26, .36)
window(H, (0, 1.90, .82), .42, .42, arch=True)
for x in (-.67, .67): window(H, (x, .98, .76), .30, .40)
H.box((2.14, .10, 1.70), (0, 2.31, 0), tint="ochre", bevel=.02)
story_roof(H, 2.10, 1.64, .92, (0, 2.34, 0), "roof_teal", over=.17, k=7, t=.06, tint2="roof_teal2", wall=("plain", "plaster"), moss=2, flare=1.22)
H.beam((-.62, 2.42, .84), (0, 3.02, .84), .07, .05, tint="ochre_dark"); H.beam((.62, 2.42, .84), (0, 3.02, .84), .07, .05, tint="ochre_dark")
H.cyl(.24, .06, (0, 2.70, .86), n=16, mat="Timber", strip="beam", tint="roof_plum", r=(90, 0, 0)); H.ring(.27, .09, .04, (0, 2.70, .86), 16, tint="brass", strip="plate", r=(90, 0, 0)); picks(H, (0, 2.68, .91), .80)
# porch
for s in (-1, 1):
    H.box((.11, .86, .11), (s * .36, .60, 1.02), tint="ochre", bevel=.018, axis=1); H.box((.17, .18, .17), (s * .36, .09, 1.02), strip="masonry", tint="stone_warm", bevel=.015)
    door(H, (s * .125, .16, .765), .23, .72, tint="roof_red"); lantern(H, (s * .52, .98, .86), .9, .05)
H.box((1.0, .16, .52), (0, .08, .96), strip="masonry", tint="stone_warm", bevel=.02); H.box((1.16, .07, .16), (0, .035, 1.24), strip="masonry", tint="stone", bevel=.015)
story_roof(H, .84, .42, .28, (0, 1.06, .88), "roof_coral", over=.09, k=4, t=.04, tint2="roof_rose", wall=("planks", "ochre_dark"), flare=1.2)
# clock tower and chimneys
H.box((.50, 1.05, .50), (-.62, 2.98, -.40), strip="plain", tint="plaster", bevel=0)
for sx in (-1, 1): H.box((.08, 1.08, .08), (-.62 + sx * .23, 2.98, -.14), tint="ochre_dark", axis=1, bevel=.01)
H.cyl(.17, .05, (-.62, 3.24, -.13), n=14, mat="Lamp", strip="glow", tint="glow", r=(90, 0, 0)); H.ring(.195, .07, .035, (-.62, 3.24, -.12), 14, tint="brass", r=(90, 0, 0))
for L, a in ((.12, 20), (.09, -65)): H.beam((-.62, 3.24, -.095), (-.62 + L * math.sin(math.radians(a)), 3.24 + L * math.cos(math.radians(a)), -.095), .02, .01, tint="leather_dark", bevel=0)
H.lathe([(.50, -.03), (.36, .06), (.29, .09), (.17, .25), (0, .42)], (-.62, 3.49, -.40), 4, "Timber", "shingle", "roof_coral", r=(0, 45, 0), smooth=False)
H.box((.24, .95, .26), (.66, 2.98, -.35), strip="masonry", tint="stone_dark", bevel=.015); H.box((.32, .09, .34), (.66, 3.46, -.35), strip="masonry", tint="stone", bevel=.015)
for s in (-.055, .055): H.cyl(.045, .14, (.66 + s, 3.57, -.35), n=6, tint="copper_dark", strip="plate")
home()
Marker("Lamp2", (-.22, 1.0, .75))

# --- Market: striped awning over ore bins --------------------------------------------------------------------------
at(-2.18, 0, .16)
for x in (-.66, .66):
    H.box((.08, 1.10, .08), (x, .55, .38), tint="ochre", axis=1); H.box((.08, 1.30, .08), (x, .65, -.30), tint="ochre", axis=1, bevel=0)
for i in range(8):
    x = -.70 + .2 * i; c = "red" if i % 2 else "cream"
    H.box((.2, .035, .86), (x, 1.21, .06), strip="cloth", tint=c, r=(17, 0, 0), bevel=0, axis=2)
    H.extrude([(-.1, 0), (.1, 0), (.1, -.09), (0, -.15), (-.1, -.09)], .025, (x, 1.09, .475), strip="cloth", tint=c)
H.box((1.44, .09, .46), (0, .44, .22), strip="planks", tint="ochre", bevel=.015); H.box((1.34, .40, .36), (0, .20, .20), strip="planks", tint="ochre_dark", bevel=0)
for x, c, m in ((-.48, "stone_warm", "Rock"), (0, "copper", "Ore"), (.48, "steel", "Ore")):
    H.box((.38, .13, .34), (x, .54, .22), strip="planks", tint="timber_old", bevel=.01)
    for dx, dz, s in ((-.09, .02, .15), (.08, -.04, .16), (.0, .09, .13), (.02, 0, .17)): H.rock((s, s, s), (x + dx, .62 + (s > .165) * .07, .22 + dz), c, blocky=True, mat=m, strip="rock" if m == "Rock" else "ore")
H.box((1.3, .55, .05), (0, .85, -.30), strip="planks", tint="timber_old", bevel=0)
H.rod((0, 1.10, .3), (0, .98, .3), .01, 4, tint="iron_dark"); H.box((.30, .02, .02), (0, .98, .3), "Iron", "steel", "brass", bevel=0)
for s in (-1, 1): H.rod((s * .14, .98, .3), (s * .14, .86, .3), .006, 4, tint="iron_dark"); H.cyl(.035, .025, (s * .14, .85, .3), n=8, r2=.07, tint="brass")
home(); crate(H, (-2.92, 0, .52), .26, 10); barrel(H, (-1.42, 0, .42), .34)

# --- Workshop: forge under a sweeping shed roof ------------------------------------------------------------------------
at(1.98, 0, .06)
H.box((1.10, .80, .06), (0, .50, -.26), strip="planks", tint="timber_old", bevel=0); H.box((1.16, .10, .82), (0, .05, .1), strip="masonry", tint="stone_dark", bevel=.015)
for x, h in ((-.52, 1.16), (.52, .86)): H.box((.10, h, .10), (x, h / 2, .44), tint="ochre", axis=1, bevel=.015); H.box((.10, h, .10), (x, h / 2, -.24), tint="ochre", axis=1)
H.box((1.44, .07, 1.0), (0, 1.09, .12), strip="shingle", tint="roof_teal", r=(0, 0, -16), bevel=.015, axis=2); H.box((1.46, .09, .05), (0, 1.08, .64), tint="ochre_dark", r=(0, 0, -16), bevel=.01)
H.box((.42, .46, .34), (.28, .33, -.04), strip="masonry", tint="stone", bevel=.02); H.box((.26, .20, .04), (.28, .32, .14), "Lamp", "glow", "glow", bevel=0)
H.box((.48, .06, .40), (.28, .58, -.04), strip="masonry", tint="stone_warm", bevel=.012); H.cyl(.075, .95, (.28, 1.05, -.08), n=8, tint="iron_dark", strip="plate"); H.cyl(.12, .06, (.28, 1.55, -.08), n=8, tint="copper_dark", strip="plate", r2=.03)
H.cyl(.085, .20, (-.20, .20, .34), n=8, mat="Timber", strip="beam", tint="leather"); H.box((.26, .09, .11), (-.20, .37, .34), "Iron", "steel", "iron", bevel=.015); H.box((.10, .06, .08), (-.34, .385, .34), "Iron", "steel", "iron", bevel=.01, r=(0, 0, 8))
for x, c in ((-.38, "steel"), (-.24, "rust"), (-.1, "copper")): H.box((.028, .32, .02), (x, .66, -.21), tint="ochre", axis=1, bevel=0); H.box((.13, .05, .03), (x, .82, -.20), "Iron", "steel", c, bevel=.008)
H.gear(.21, .06, (-.36, 1.30, .60), 9, "brass"); home()

# --- Refinery: boiler, crusher, conveyor and stack ------------------------------------------------------------------------
H.box((2.30, .12, 1.10), (3.76, .06, .12), strip="masonry", tint="stone_dark", bevel=.02)
H.lathe([(0, -.60), (.22, -.57), (.34, -.46), (.34, .46), (.22, .57), (0, .60)], (3.22, .74, -.06), 14, "Iron", "plate", "mint", r=(0, 0, 90))
for x in (2.80, 3.22, 3.64): H.ring(.365, .07, .04, (x, .74, -.06), 14, tint="copper", strip="plate", r=(0, 0, 90))
for x in (2.92, 3.52): H.box((.12, .36, .56), (x, .28, -.06), "Iron", "plate", "iron_dark", bevel=.015)
H.cyl(.17, 2.35, (2.98, 2.10, -.20), n=10, tint="copper_dark", strip="plate", r2=.12)
for y, q in ((1.30, .19), (2.15, .17), (3.0, .15)): H.ring(q, .07, .04, (2.98, y, -.20), 10, tint="iron_dark")
H.lathe([(.12, 0), (.20, .08), (.20, .15), (.14, .17)], (2.98, 3.24, -.20), 10, tint="iron_dark", strip="plate"); H.cyl(.135, .02, (2.98, 3.405, -.20), n=8, mat="Lamp", strip="glow", tint="glow")
H.box((.86, .80, .66), (4.34, .52, -.02), "Iron", "plate", "mint", bevel=.03); H.box((.94, .09, .74), (4.34, .93, -.02), "Iron", "plate", "copper", bevel=.02)
H.box((.44, .46, .42), (4.34, 1.20, -.02), "Iron", "plate", "mint_dark", r=(180, 0, 0), taper=(2.0, 1.7), bevel=0)
H.box((.96, .06, .78), (4.34, 1.44, -.02), "Iron", "steel", "iron_dark", bevel=.012)
for i in range(5): s = rnd.uniform(.20, .28); H.rock((s, s, s), (4.34 + rnd.uniform(-.3, .3), 1.48, rnd.uniform(-.22, .2)), rnd.choice(("stone_warm", "stone")), blocky=True)
H.box((.05, .05, .5), (4.80, .60, -.02), "Iron", "steel", "iron", bevel=0)
def pipe(pts, q=.045, c="copper"):
    for a, b in zip(pts, pts[1:]): H.rod(a, b, q, 7, tint=c, strip="plate")
    for p in pts[1:-1]: H.cyl(q * 1.45, q * 2.4, p, n=8, tint="iron_dark")
pipe([(3.40, 1.05, -.12), (3.40, 1.32, -.12), (3.84, 1.32, -.12), (3.84, .84, -.12), (4.0, .84, -.12)]); pipe([(2.66, .56, .06), (2.58, .56, .06), (2.58, .12, .06)], .04)
H.cyl(.075, .05, (3.02, .82, .29), n=10, mat="Timber", strip="plain", tint="cream", r=(80, 0, 0)); H.ring(.095, .06, .025, (3.02, .82, .29), 10, tint="brass", r=(80, 0, 0))
H.cyl(.10, .05, (3.42, .72, .29), n=10, mat="Lamp", strip="glow", tint="glow", r=(86, 0, 0)); H.ring(.125, .07, .035, (3.42, .72, .29), 10, tint="copper_dark", r=(86, 0, 0))
# conveyor rising to the hopper
A, B = Vector((2.72, .24, .50)), Vector((4.02, 1.62, .36)); dirv = (B - A).normalized(); ang = math.degrees(math.atan2(B.y - A.y, B.x - A.x)); LEN = (B - A).length
mid = (A + B) / 2; yaw = 0
H.box((LEN, .045, .24), mid, "Iron", "steel", "iron_dark", r=(0, 0, ang), bevel=0)
for z in (-.14, .14): H.box((LEN + .06, .10, .035), mid + Vector((0, .01, z)), "Iron", "plate", "mint", r=(0, 0, ang), bevel=.01)
for P in (A, B): H.cyl(.085, .34, P, n=10, tint="copper", strip="plate", r=(90, 0, 0))
for q in (.35, .72): P = A.lerp(B, q); H.beam((P.x - .06, .1, P.z + .1), P + Vector((0, -.05, .1)), .06, tint="ochre_dark")
SP = LEN / 6; BO = Node("BeltOre", A, H)
for i in range(5):
    P = A + dirv * SP * (i + .35) + Vector((-math.sin(math.radians(ang)), math.cos(math.radians(ang)), 0)) * .07; BO.rock((.15, .12, .14), P, ("stone_warm", "stone")[i % 2], blocky=True)
GA = Node("GearA", (4.18, .50, .36), H); GA.gear(.27, .07, (4.18, .50, .36), 20, "copper", spokes=5, tooth=.13)
GB = Node("GearB", (4.565, .50, .36), H); GB.gear(.145, .07, (4.565, .50, .36), 10, "brass", tooth=.2)
FW = Node("Flywheel", (3.74, .42, .52), H); c = (3.74, .42, .52)
FW.ring(.24, .06, .045, c, 16, tint="iron", strip="plate", r=(90, 0, 0)); FW.cyl(.05, .14, c, n=8, tint="copper", r=(90, 0, 0))
for a in (0, 60, 120): FW.box((.42, .04, .03), c, "Iron", "steel", "iron", r=(0, 0, a), bevel=0)
H.cyl(.09, .26, (3.36, .28, .52), n=9, tint="mint_dark", strip="plate", r=(0, 0, 90)); H.box((.24, .12, .16), (3.36, .17, .50), "Iron", "steel", "iron_dark", bevel=0)
PI = Node("Piston", (3.52, .28, .52), H); PI.rod((3.46, .28, .56), (3.70, .30, .56), .024, 6, tint="steel"); PI.box((.05, .10, .05), (3.70, .31, .56), "Iron", "steel", "brass", bevel=.008)
Marker("Lamp3", (3.42, .72, .42)); Marker("Ore", (4.34, 1.6, 0))
crate(H, (4.78, 0, .62), .24, -8, "ochre"); H.box((.2, .05, .08), (4.74, .28, .62), "Iron", "steel", "steel", bevel=.012); H.box((.2, .05, .08), (4.80, .33, .62), "Iron", "steel", "steel", bevel=.012, r=(0, 30, 0))

# --- Recruitment lodge: long porch and a giant helmet ---------------------------------------------------------------------------
at(-2.18, T, -.98)
H.box((1.34, .14, .92), (0, .07, .06), strip="masonry", tint="stone", bevel=.015); H.box((1.24, .78, .66), (0, .52, 0), strip="planks", tint="ochre", bevel=0)
door(H, (0, .14, .34), .28, .54, tint="roof_moss"); window(H, (-.40, .52, .34), .24, .26); window(H, (.40, .52, .34), .24, .26)
shingle_field(H, 1.30, .98, .56, (0, .88, .03), "roof_plum", "roof_plum2")
for x in (-.60, -.2, .2, .60): H.box((.05, .74, .05), (x, .50, .50), tint="ochre_dark", bevel=0, axis=1)
H.lathe([(.36, 0), (.35, .035), (.25, .045), (.23, .17), (.14, .27), (0, .31)], (0, 1.12, .42), 14, tint="brass", strip="plate", r=(18, 0, 0)); H.cyl(.075, .07, (0, 1.27, .70), n=10, mat="Lamp", strip="glow", tint="glow", r=(100, 0, 0)); H.ring(.095, .08, .025, (0, 1.27, .69), 10, tint="iron_dark", r=(100, 0, 0))
H.box((.07, .40, .20), (.44, 1.42, -.18), strip="masonry", tint="stone_dark"); H.box((.20, .42, .20), (.44, 1.42, -.18), strip="masonry", tint="stone_dark", bevel=.012); home()

# --- Laboratory: observatory tower -------------------------------------------------------------------------------------------------
at(1.52, T, -.98)
H.cyl(.46, .22, (0, .11, 0), n=8, mat="Timber", strip="masonry", tint="stone", r=(0, 22.5, 0)); H.cyl(.40, 1.02, (0, .73, 0), n=8, mat="Timber", strip="plain", tint="cream", r=(0, 22.5, 0), r2=.37)
for i in range(8):
    a = math.radians(22.5 + 45 * i); H.beam((math.cos(a) * .405, .2, math.sin(a) * .405), (math.cos(a) * .375, 1.24, math.sin(a) * .375), .05, tint="roof_plum", bevel=0)
window(H, (0, .92, .365), .17, .30, arch=False); door(H, (0, .12, .385), .20, .44, tint="roof_plum")
H.ring(.47, .10, .10, (0, 1.28, 0), 14, tint="copper", strip="plate")
H.lathe([(.42, 0), (.41, .12), (.33, .28), (.19, .39), (0, .43)], (0, 1.32, 0), 14, tint="mint", strip="plate")
H.ring(.435, .03, .02, (0, 1.32, 0), 10, tint="mint_dark", r=(90, 90, 0))
for i in range(4):                                  # observatory slit, lit from inside
    a0, a1 = math.radians(14 + i * 17), math.radians(14 + (i + 1) * 17); p0, p1 = [(0, 1.32 + .435 * math.sin(a), .432 * math.cos(a)) for a in (a0, a1)]
    H.beam((-.10, p0[1], p0[2]), (-.10, p1[1], p1[2]), .085, .03, mat="Lamp", strip="glow", tint="glow", bevel=0)
    for x in (-.155, -.045): H.beam((x, p0[1], p0[2]), (x, p1[1], p1[2]), .022, .05, mat="Iron", strip="plate", tint="copper", bevel=0)
H.rod((.03, 1.50, .16), (.30, 1.86, .50), .075, 9, r2=.10, tint="brass", strip="plate"); H.rod((.28, 1.835, .475), (.32, 1.89, .53), .12, 9, tint="copper_dark", strip="plate")
H.rod((-.24, 1.6, -.1), (-.24, 2.05, -.1), .014, 4, tint="iron_dark"); H.rock((.09, .09, .09), (-.24, 2.08, -.1), "copper", n=9, mat="Iron", strip="plate"); home()

# --- Museum: columns, pediment and an ammonite ----------------------------------------------------------------------------------------
at(2.70, T, -.98)
for i in range(3): H.box((1.28 - .08 * i, .07, 1.02 - .10 * i), (0, .035 + .07 * i, 0), strip="masonry", tint="stone_warm", bevel=.012)
H.box((1.04, .78, .60), (0, .60, -.10), strip="plain", tint="stone_warm", bevel=0); door(H, (0, .21, .21), .28, .56, tint="roof_slate", frame="stone_dark")
for x in (-.48, -.24, .24, .48):
    H.cyl(.052, .66, (x, .57, .34), n=9, mat="Timber", strip="plain", tint="cream", r2=.043); H.box((.14, .05, .14), (x, .235, .34), strip="plain", tint="cream", bevel=0); H.box((.14, .05, .14), (x, .915, .34), strip="plain", tint="cream", bevel=0)
H.box((1.22, .13, .92), (0, 1.0, .02), strip="plain", tint="cream", bevel=.02); gable(H, 1.20, .84, .36, (0, 1.06, .02), "roof_rose", over=.05, t=.05, wall=("plain", "stone_warm"), ridge="cream")
sp = []
for i in range(15): a = i * .62; q = .135 * (.80 ** (i * .42)); sp.append((math.cos(a) * q, 1.20 + math.sin(a) * q, .47))
for i, (a, b) in enumerate(zip(sp, sp[1:])): H.rod(a, b, .038 * (.86 ** i) + .006, 5, tint="brass", strip="plate", caps=False)
for s in (-1, 1): H.box((.13, .34, .02), (s * .40, .62, .215), strip="cloth", tint="roof_plum", bevel=0)
home()

# --- Warehouse: gambrel barn with hoist ----------------------------------------------------------------------------------------------------
at(4.12, T, -.98)
H.box((1.34, .16, .92), (0, .08, 0), strip="masonry", tint="stone", bevel=.015)
g = [(-.62, .12), (.62, .12), (.62, .80), (.42, 1.22), (0, 1.44), (-.42, 1.22), (-.62, .80)]
H.extrude(g, .80, (0, 0, 0), strip="planks", tint="roof_red", axis=1)
for s in (-1, 1):
    for (x0, y0), (x1, y1) in (((.70, .72), (.44, 1.25)), ((.46, 1.22), (0, 1.47))):
        a = Vector((s * x0, y0, 0)); b = Vector((s * x1, y1, 0)); m = (a + b) / 2
        H.box(((b - a).length + .04, .06, 1.02), m, strip="shingle", tint="roof_slate", r=(0, 0, math.degrees(math.atan2(b.y - a.y, b.x - a.x))), bevel=.012, axis=2)
        H.beam(a + Vector((0, 0, .52)), b + Vector((0, 0, .52)), .055, .04, tint="cream", bevel=0)
for s in (-1, 1):
    H.box((.30, .56, .04), (s * .16, .42, .41), strip="planks", tint="ochre", bevel=0, axis=1); H.beam((s * .03, .18, .44), (s * .29, .66, .44), .04, .02, tint="cream", bevel=0)
H.box((.78, .05, .05), (0, .73, .43), "Iron", "steel", "iron_dark", bevel=0); window(H, (0, .99, .41), .22, .22, frame="cream")
H.box((.08, .08, .52), (0, 1.36, .55), tint="ochre_dark", axis=2, bevel=.012); home()
HO = Node("Hoist", (4.12, T + 1.32, -.24), H); HO.rod((4.12, T + 1.32, -.24), (4.12, T + .98, -.24), .01, 4, tint="iron_dark"); HO.box((.16, .14, .14), (4.12, T + .91, -.24), strip="planks", tint="ochre", bevel=.012)
crate(H, (4.72, T, -.72), .30, 6)

# --- Smoke, planting, lamp posts, fences ---------------------------------------------------------------------------------------------------------
PUFF = []
for i in range(3):
    p = Node(f"Smoke{i + 1}", (2.98, 3.44, -.20), H); p.rock((.20, .17, .20), (2.98, 3.44, -.20), "cream", n=7, mat="Timber", strip="plain")   # kept for the clip; soft smoke is a particle effect; PUFF.append(p)
for x, z, h in ((-2.98, -1.36, 1.35), (-1.42, -1.36, 1.55), (.98, -1.40, 1.45), (2.02, -1.42, 1.25), (3.38, -1.42, 1.5), (4.90, -1.36, 1.7)): pine(H, (max(-2.7, min(x, 4.56)), T, -1.10), min(h, 1.5), rnd.choice(("leaf", "grass_dark")))
pine(H, (-4.58, 0, -1.12), 1.4); pine(H, (-3.4, 0, -1.16), 1.15, "grass_dark")
for x, y, z, s in ((-2.86, T, -.42, .17), (-1.45, T, -.44, .20), (2.06, T, -.42, .16), (3.42, T, -.42, .15), (4.78, T, -.42, .15), (.95, 0, .42, .15), (-1.40, 0, -.02, .20), (1.36, 0, -.10, .17), (2.52, 0, -.12, .15), (-4.84, 0, 1.2, .17), (4.8, 0, 1.32, .15), (-1.9, 0, 1.36, .12)): bush(H, (x, y, z), s, rnd.choice(("grass_dark", "leaf")))
for i in range(9): tuft(H, (rnd.uniform(-2.9, 4.9), .0, rnd.choice((1.42, 1.46, .58))), rnd.uniform(.08, .13), rnd.choice(("grass", "grass_dark")))
for x in (-1.05 - .12, 2.52):
    H.box((.05, .95, .05), (x, .47, 1.36), tint="ochre_dark", axis=1); H.box((.24, .04, .04), (x + .09, .94, 1.36), tint="ochre_dark", bevel=0); lantern(H, (x + .18, .76, 1.36), .95, .04)
Marker("Lamp4", (2.70, .76, 1.40)); Marker("Lamp5", (-.99, .76, 1.40))
for x0, x1 in ((-2.9, -1.45), (1.38, 2.1), (3.3, 4.9)):
    k = int((x1 - x0) / .3)
    for i in range(k + 1): H.box((.035, .20, .035), (x0 + (x1 - x0) * i / k, T + .12, -.28), tint="ochre", bevel=0, axis=1)
    H.box((x1 - x0, .03, .025), ((x0 + x1) / 2, T + .18, -.28), tint="ochre_dark", bevel=0)
for i in range(5): s = rnd.uniform(.06, .14); H.rock((s, s * .7, s), (rnd.uniform(-2.8, 4.8), s * .2, rnd.choice((.56, 1.42))), "stone", n=9)


def anim(o):
    N = 120
    def put(name, fn): key_loop(o[name], "Refine", N, fn)
    put("HeadframeWheel", lambda t: dict(rot=(0, 0, -360 * t)))
    put("GearA", lambda t: dict(rot=(0, 0, -360 * t))); put("GearB", lambda t: dict(rot=(0, 0, 720 * t)))
    put("Flywheel", lambda t: dict(rot=(0, 0, -1440 * t))); put("Piston", lambda t: dict(loc=(.05 * math.cos(math.tau * 4 * t) - .05, 0, 0)))
    put("Hoist", lambda t: dict(rot=(0, 0, 6 * math.sin(math.tau * t))))
    # belt chunks advance exactly one spacing per cycle, then the pattern repeats
    put("BeltOre", lambda t: dict(loc=dirv * SP * ((t * 2) % 1 if t < 1 else 0)))
    for i in range(3): put(f"Smoke{i + 1}", lambda t: dict(loc=(0, -.12, 0), scale=(.02, .02, .02)))


finalize("hq", anim)
