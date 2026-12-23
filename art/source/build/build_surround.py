"""Rock mass around one shaft module: flanks to x +-20, bedrock below, same origin as the shaft.

Shown at every Layer 1 depth, so nothing here is ore specific. Secrets sit in hollows cut into the face:
x -10.6 stone guardian, -7.9 geode, -6.5 treasure, -6.2 rabbits, 6.4 mole, 6.8 collapsed tunnel, 8.7 geode, 11.4 pool.
A sea monster fossil swims through the dark bed under the shaft floor (x -4..4, y -0.5..-2.6).
"""
from props import *

reset(21)
rnd = random.Random(6)
R = Node("Surround")
WIDE = 20.0
FRONT = 1.47


def mix(a, b, t):
    t = max(0, min(1, t)); return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
def mul(c, k): return tuple(min(1, max(0, v * k)) for v in c)


GOLD, GOLD_LO = hexc("d3b45c"), hexc("a9984a")   # underground lights reach this turf, so it is tinted to match the sunlit meadow
BED = dict(PAL, soil=hexc("7d5a45"), loam=hexc("a57352"), ochre_bed=hexc("bd9068"), sand=hexc("bfa68c"), violet=hexc("8e8488"),
           violet_lo=hexc("766c74"), dusk=hexc("655a60"), night=hexc("463f48"), bone=hexc("ffe9bd"), bone_lo=hexc("c4af92"),
           cyan=hexc("45e0e6"), cyan_hi=hexc("c4fffb"), mag=hexc("e052c8"), mag_hi=hexc("ffc2f2"), vio=hexc("8a63f2"), vio_hi=hexc("dccbff"), glyph=hexc("59d8c8"))


def fold(x, y):
    """Shared folding so every bed bends together. Quiet next to the shaft for a clean join."""
    a = min(1, max(0, (abs(x) - 5) / 3)) if y >= 0 else min(1, max(0, -y / .8))
    return a * (.17 * math.sin(x * .55 + .7) + .08 * math.sin(x * 1.35 + y * .6) + .10 * math.sin(x * .21 + 2))


def falloff(x, y):
    """Darker with depth and toward the far sides so the mine stays the brightest thing on screen."""
    k = 1.0 - .018 * max(0, abs(x) - 5) ** 1.15
    return max(.34, k * (1 - .045 * max(0, -y) ** 1.1))


# --- Hollows: (x, y, half width, half height, seed) ------------------------------------------------
HOLE = dict(guardian=(-10.6, 1.75, 1.25, 1.15, 1), geodeL=(-8.05, 2.35, .50, .42, 2), chest=(-6.55, 1.15, .82, .52, 3), rabbits=(-6.25, 3.14, .66, .34, 4),
            mole=(6.25, 3.20, .56, .32, 5), tunnel=(6.95, 1.35, 1.25, .92, 6), geodeR=(9.05, 2.75, .52, .46, 7), pool=(11.7, 1.3, 1.6, .80, 8),
            geodeA=(-4.75, -1.95, .60, .46, 9), geodeB=(4.75, -1.35, .52, .48, 10), geodeC=(-13.9, 2.6, .5, .5, 11), geodeD=(15.2, 2.3, .6, .5, 12), geodeE=(1.0, -3.9, .8, .5, 13))


def rim(a, s): return 1 + .09 * math.sin(3 * a + s) + .07 * math.sin(5 * a + s * 2.1)
def inside(x, y, pad=1.0):
    for hx, hy, w, h, s in HOLE.values():
        dx, dy = (x - hx) / w, (y - hy) / h; a = math.atan2(dy, dx)
        if math.hypot(dx, dy) < rim(a, s) * pad: return True
    return False


# --- Bedded face ---------------------------------------------------------------------------------------
# (top height, depth offset, tint). Alternating strong and weak beds give ledges and undercuts.
FLANK = [(0, 0, None), (.34, .02, "violet_lo"), (.46, .17, "slate_lo"), (1.02, .00, "violet"), (1.14, .15, "seam"), (1.72, .05, "slate_mid"), (2.12, .12, "violet"),
         (2.24, .20, "ochre_bed"), (2.78, .02, "sand"), (2.92, .16, "loam"), (3.42, .05, "ochre_bed"), (3.72, .13, "loam"), (4.0, .03, "soil")]
DEEP = [(-10, .1, None), (-5.2, .03, "night"), (-4.9, .18, "violet_lo"), (-3.9, .04, "dusk"), (-3.65, .17, "violet"),
        (-2.95, .02, "violet_lo"), (-2.80, .15, "ochre_bed"), (-1.72, .11, "night"), (-.58, .12, "dusk"), (-.42, .02, "seam"), (-.14, .13, "violet_lo"), (0, .01, "violet")]


def rows(beds):
    out = []
    for (y0, _, _), (y1, z, t) in zip(beds, beds[1:]):
        g = min(.03, (y1 - y0) * .2); out += [(y0 + g, z, t), (y1 - g, z, t)]
    out[0] = (beds[0][0], out[0][1], out[0][2]); out[-1] = (beds[-1][0], out[-1][1], out[-1][2]); return out


def face(x0, x1, nx, beds, label):
    rs = rows(beds); n = len(rs) - 1; jit = {}
    def lens(x, j): return .55 * math.sin(x * .8 + j * 1.9) + .45 * math.sin(x * .33 + j)   # beds thicken and pinch out
    def f(u, v):
        i, j = round(u * nx), round(v * n); x = x0 + (x1 - x0) * u; y, z, _ = rs[j]
        if 0 < i < nx: x += rnd.uniform(-.13, .13)
        end = i in (0, nx) or j in (0, n)
        if 0 < j < n: y += fold(x, y) + .035 * lens(x, (j + 1) // 2)
        k = (i, j // 2); jit.setdefault(k, rnd.uniform(-.05, .05) + (.10 if rnd.random() < .14 else 0))   # block-wise breaks, not noise
        edge = 0 < j < n and i in (0, nx) and abs(x) < 5.1
        zz = .02 if (j in (0, n) or edge) else z + jit[k] + .05 * lens(x * 1.7, j // 2)
        return (x, y, FRONT + .01 - max(0, min(.32, zz)))
    def t(c, nn, u, v):
        j = min(n - 1, int(v * n)); name = rs[j][2] if j % 2 == 0 else rs[j + 1][2]; b = BED[name]
        if j % 2: b = mul(b, .72)
        side = max(0, abs(c.x) - 7) / 13; b = mix(b, BED["dusk"], side * .6)
        return mul(b, falloff(c.x, c.y) * (.86 + .16 * nn.y + rnd.uniform(-.045, .045)))
    def cut(u, v):
        x = x0 + (x1 - x0) * u; y = rs[0][0] + 0; j = int(v * n); ya, yb = rs[j][0], rs[min(n, j + 1)][0]; dx = (x1 - x0) / nx / 2
        return any(inside(x + a * dx, q + fold(x, q), .97) for a in (-1.15, 0, 1.15) for q in (ya, yb, (ya + yb) / 2))
    R.grid(f, nx, n, t, label=label, skip=cut)


face(-WIDE, -4.98, 27, FLANK, "flank"); face(4.98, WIDE, 27, FLANK, "flank"); face(-WIDE, WIDE, 45, DEEP, "bedrock")


def hollow(name, depth=.9, wall="violet_lo", back="night", nu=16, flange=.62, floor=None, light=None, power=.5):
    """Broken rim sitting proud of the face, then a bowl behind it. floor flattens the bottom."""
    hx, hy, w, h, s = HOLE[name]; j = [[rnd.uniform(-1, 1) for _ in range(6)] for _ in range(nu)]
    def f(u, v):
        i = round(u * nu) % nu; a = 2 * math.pi * i / nu; r = rim(a, s); c, q = math.cos(a), math.sin(a); k = round(v * 5); e = j[i][k]
        if k == 0: x, y, z = c * (w * r + flange), q * (h * r + flange * .8), -.36
        elif k == 1: x, y, z = c * (w * r + .16 + e * .05), q * (h * r + .13 + e * .05), .035 + e * .03
        elif k == 2: x, y, z = c * w * r, q * h * r, -.05
        elif k == 3: x, y, z = c * w * r * 1.02, q * h * r * 1.02, -depth * .5 + e * .05
        elif k == 4: x, y, z = c * w * r * .82, q * h * r * .82, -depth + e * .06
        else: x, y, z = 0, 0, -depth * 1.06
        if floor is not None and k > 1: y = max(y, floor)
        # keep rims off the shaft module, the turf and the shaft floor line
        x = hx + x; y = hy + y
        if hx < -5 < x + 0 or x > -5.02 > hx: x = min(x, -5.02)
        if hx > 5 and x < 5.02: x = 5.02
        if hy > 0: y = min(max(y, .02), 3.93)
        else: y = min(y, -.12)
        if k == 0 and hy > 2.5: z = -.30
        return (x, y, FRONT + z)
    def t(c, n, u, v):
        k = int(v * 5); b = BED[wall] if k < 2 else mix(BED[wall], BED[back], (k - 1) / 2.2)
        if k == 0: b = mix(b, BED["ochre_bed"] if c.y > 2.2 else BED["violet_lo"], .6)
        if light and k >= 2: b = mix(b, light, power * (1 - .25 * (k - 2)) * rnd.uniform(.8, 1.1))
        elif light and k == 1: b = mix(b, light, power * .45)
        return mul(b, falloff(c.x, c.y) * (.92 + .16 * n.y + rnd.uniform(-.05, .05)))
    R.grid(f, nu, 5, t, label="hollow")


def crystal(at, h, w, col, r, n=5):
    """Hexagonal-ish shard with painted light: bright tip, saturated body, one highlight face."""
    base, hi = BED[col], BED[col + "_hi"]
    def fn(c, nn):
        k = .5 + .32 * nn.y + .28 * max(0, -nn.x) + rnd.uniform(-.06, .06); return mix(mul(base, .55 + .6 * k), hi, max(0, k - .62) * 1.5)
    bm_prof = [(w * .8, 0), (w * .92, h * .68), (0, h)]
    R.lathe(bm_prof, at, n, "Paint", "plain", col if col in PAL else base, r=r, smooth=False, caps=False, tintfn=fn, label="crystal")


def geode(name, col, count=13, second=None):
    hollow(name, .55, "violet_lo", "night", nu=11, flange=.55, light=BED[col], power=.42)
    hx, hy, w, h, s = HOLE[name]
    for i in range(count):
        a = 2 * math.pi * (i + rnd.uniform(-.3, .3)) / count; q = .92 if i % 2 else .74; L = min(w, h) * rnd.uniform(.55, 1.0) * (1.15 if i % 3 == 0 else .8)
        lean = math.degrees(a) - 90 + 180 + rnd.uniform(-16, 16)
        crystal((hx + math.cos(a) * w * q, hy + math.sin(a) * h * q, FRONT - rnd.uniform(.16, .40)), L, L * .20, second if second and i % 3 == 1 else col, (rnd.uniform(18, 38), 0, lean))
    for i in range(2): crystal((hx + rnd.uniform(-.4, .4) * w, hy + rnd.uniform(-.3, .3) * h, FRONT - .55), min(w, h) * .7, min(w, h) * .16, col, (rnd.uniform(55, 80), 0, rnd.uniform(-60, 60)))


geode("geodeA", "cyan", 14, "vio"); geode("geodeB", "mag", 13, "vio"); geode("geodeL", "vio", 12, "mag"); geode("geodeR", "cyan", 12)
geode("geodeC", "cyan", 10); geode("geodeD", "mag", 11, "vio"); geode("geodeE", "vio", 12, "cyan")
for x, y, col, sc in ((-3.2, -2.72, "cyan", .22), (3.35, -2.6, "vio", .24), (-7.5, .35, "cyan", .18), (8.45, .35, "mag", .2), (-9.0, .62, "vio", .16), (13.2, 3.0, "vio", .2), (-16.5, 1.2, "mag", .26), (17.6, 1.4, "cyan", .24)):   # stray sprays on ledges
    for i, a in enumerate((-34, -8, 22, 46)): crystal((x + (i - 1.5) * sc * .42, y, FRONT - .05), sc * (1.35, 1.8, 1.25, .8)[i], sc * .22, col, (24, 0, -a))

# --- Boulder conglomerate, loose blocks and ledges -----------------------------------------------------------
def free(x, y): return not inside(x, y, 1.55)
for i in range(10):
    x = rnd.choice((-1, 1)) * rnd.uniform(5.35, 17); y = 1.93 + fold(x, 1.9) + rnd.uniform(-.10, .10); s = rnd.uniform(.10, .26)
    if free(x, y): R.rock((s * 1.5, s, .24), (x, y, FRONT - .13), mul(BED[rnd.choice(("slate_mid", "violet", "sand", "slate"))], falloff(x, y) * .95), n=7, r=(0, rnd.uniform(0, 90), rnd.uniform(-20, 20)))
for x, y, s, t in ((-5.75, .42, .55, "violet"), (-9.35, 1.0, .62, "slate_mid"), (5.75, .5, .5, "violet"), (8.6, 1.25, .6, "slate_mid"), (10.0, .45, .5, "violet"), (-12.6, .8, .7, "violet"), (13.9, 1.1, .7, "slate_mid"), (-5.6, 2.35, .42, "sand"), (5.65, 2.55, .42, "sand"), (7.95, 2.95, .4, "ochre_bed"), (-7.35, 2.75, .36, "ochre_bed"), (-15.4, 2.2, .7, "slate_mid"), (17, 2.6, .7, "violet"),
                   (-4.1, -.36, .30, "violet"), (-1.5, -.30, .24, "violet"), (.6, -.34, .28, "violet"), (2.7, -.30, .24, "violet"), (4.3, -.36, .32, "violet"), (-2.0, -3.3, .7, "violet"), (2.6, -3.35, .8, "dusk"), (-6.6, -1.2, .7, "dusk"), (7.0, -1.9, .8, "dusk"), (-8.4, -2.6, .8, "dusk"), (9.4, -.9, .6, "violet_lo"), (-10.2, -.9, .6, "violet_lo"), (0, -5.2, 1.0, "dusk"), (4.9, -5, .9, "night"), (-5, -4.6, .9, "dusk")):
    R.rock((s * 1.8, s * .62, .42), (x, y, FRONT - .16), mul(BED[t], falloff(x, y)), blocky=True, r=(rnd.uniform(-8, 8), rnd.uniform(-10, 10), rnd.uniform(-7, 7)))
for x, y, L, a in ((-7.3, 1.75, .9, 74), (8.35, 2.05, .8, 100), (-3.6, -.9, .8, 66), (2.2, -2.75, .8, 108), (-12.0, 2.9, .9, 80), (12.9, .6, .8, 70), (6.0, -.5, .7, 95)):  # open fractures: dark slivers
    old = R.base; R.base = Matrix.Translation((x, y, FRONT + .012)) @ rot((0, 0, a))
    R.poly([(-L / 2, 0, 0), (-L * .1, -.022, 0), (L / 2, .01, 0), (L * .12, .03, 0)], [(0, 1, 2, 3)], "Paint", "plain", mul(BED["night"], .35), smooth=False); R.base = old

# --- Turf, topsoil and roots --------------------------------------------------------------------------------------
for x0, x1 in ((-WIDE, -4.98), (4.98, WIDE)):
    k = -1 if x0 < 0 else 1
    R.grid(lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, 4.0, 1.5 - 9 * v), 16, 4, lambda c, n: mul(mix(GOLD, GOLD_LO, rnd.random()), 1 - .02 * max(0, abs(c.x) - 6)), label="turf")
    lips = [.15 + .08 * abs(math.sin(i * 1.9)) + rnd.uniform(-.03, .07) for i in range(49)]
    R.grid(lambda u, v, x0=x0, x1=x1, L=lips: (x0 + (x1 - x0) * u, 4.0 - (0 if v == 1 else L[round(u * 48)]), 1.51 + (.03 if v < 1 else 0)), 48, 1, lambda c, n: mul(GOLD_LO, rnd.uniform(.85, 1.1)), label="turf_lip")
    for i in range(7):
        x = k * rnd.uniform(5.3, 15); L = rnd.uniform(.35, .85); y = 3.86; a = rnd.uniform(-.2, .2)
        if not free(x, y - L * .6): L *= .4
        p = [(x, y, FRONT), (x + a, y - L * .5, FRONT + .03), (x + a * .4 + rnd.uniform(-.12, .12), y - L, FRONT)]
        R.rod(p[0], p[1], .034, 4, r2=.022, mat="Timber", strip="beam", tint="leather"); R.rod(p[1], p[2], .022, 3, r2=.004, mat="Timber", strip="beam", tint="leather")
        if i % 2: R.rod(p[1], (p[1][0] - a * 1.2 + .08, p[1][1] - L * .28, FRONT + .01), .014, 3, r2=.003, mat="Timber", strip="beam", tint="leather")

# --- Sea monster fossil -----------------------------------------------------------------------------------------------
BZ = FRONT + .02
def spine(t):   # t 0 tail (right) .. 1 skull (left)
    x = 4.15 - 7.05 * t; return Vector((x, -1.42 + .42 * math.sin(t * 7.6 + 2.5) - .10 * math.sin(t * 15), BZ))
def bone(c, n, base=BED["bone"]):
    q = 1.05 + .32 * n.y + rnd.uniform(-.05, .05); return mul(base, q)
kw = dict(mat="Timber", strip="plain", tintfn=bone)
N = 42
for i in range(N):
    t = (i / (N - 1)) ** .92 * .985; p = spine(t); q = spine(min(1, t + .01)) - spine(max(0, t - .01)); ang = math.degrees(math.atan2(q.y, q.x)); s = .045 + .115 * math.sin(min(1, t * 1.35) * math.pi * .62) * (1 - .35 * max(0, t - .75) / .25)
    R.box((s * .95, s * 1.15, s), p, tint=BED["bone"], r=(0, 0, ang), bevel=0, **kw)
    up = Matrix.Rotation(math.radians(ang + 180), 3, "Z") @ Vector((0, -1, 0)); up = up if up.y > 0 else -up
    if .05 < t < .93: tip = p + up * s * 2.1 + Vector((s * .8, 0, 0)); R.rod(p + up * s * .5, tip, s * .24, 3, r2=s * .07, tint="cream", caps=False, **kw)
for i in range(13):          # ribs curve down and back toward the tail
    t = .34 + i * .031; p = spine(t); L = .82 * math.sin(math.pi * (i + 1.6) / 15.5)
    pts = [p + Vector((0, -.04, 0)), p + Vector((.10, -L * .30, .10)), p + Vector((.20, -L * .68, .09)), p + Vector((.16, -L, -.03))]
    for a, b, r in zip(pts, pts[1:], (.036, .032, .024)): R.rod(a, b, r, 3, r2=r * .8, tint="cream", caps=False, **kw)
def flipper(t, L, a0):
    p = spine(t) + Vector((0, -.22, .03)); ca = lambda d: Vector((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))
    k = p + ca(a0) * L * .34; R.rod(p, k, .055, 5, r2=.045, tint="cream", **kw)
    for f in range(4):
        a = k; d = a0 - 26 + f * 17
        for j in range(4 - (f in (0, 3))):
            b = a + ca(d + j * 5) * L * (.20 - .028 * j); R.rod(a.lerp(b, .12), b, .032 - .005 * j, 3, tint="cream", caps=False, **kw); a = b
flipper(.30, 1.15, -52); flipper(.79, 1.25, -58)
hd = spine(.985); old = R.base; R.base = Matrix.Translation(hd + Vector((-.12, .0, .02))) @ rot((0, 0, 7)) @ Matrix.Diagonal((1.12, 1.12, 1, 1))
R.extrude([(.16, -.10), (.20, .10), (.06, .25), (-.16, .27), (-.40, .18), (-.80, .07), (-1.04, .03), (-1.08, -.05), (-.95, -.07), (-.45, -.06), (-.12, -.10)], .20, (0, 0, 0), "Timber", "plain", "cream", bevel=.035, tintfn=bone, sharp=30, label="skull")
R.extrude([(.14, -.16), (.02, -.30), (-.35, -.33), (-.92, -.27), (-1.0, -.20), (-.90, -.18), (-.40, -.22), (-.05, -.20)], .16, (0, -.05, 0), "Timber", "plain", "cream", r=(0, 0, 5), bevel=.025, tintfn=bone, sharp=30, label="jaw")
for (x, y, w, h) in ((-.17, .115, .105, .085), (-.47, .065, .06, .032), (.07, .07, .045, .075)): R.cyl(1, .02, (x, y, .105), n=9, mat="Paint", strip="plain", tint=mul(BED["night"], .45), r=(90, 0, 0), squash=(w, h))
R.ring(1, .05, .16, (-.17, .115, .10), 10, mat="Timber", strip="plain", tint="cream", r=(90, 0, 0), squash=(.135, .115))
for i in range(9): R.lathe([(.024, 0), (0, -.105 + .004 * i)], (-.99 + i * .085, -.055, .06), 4, "Timber", "plain", "white", smooth=False, caps=False)
for i in range(8): R.lathe([(.020, 0), (0, .085)], (-.92 + i * .085, -.245 + .006 * i, .06), 4, "Timber", "plain", "white", smooth=False, caps=False)
R.base = old


def ammonite(x, y, s, a0=0, tint="bone_lo", steps=20):
    pts = [Vector((x + math.cos(a0 + i * .52) * s * .85 ** i * .8, y + math.sin(a0 + i * .52) * s * .85 ** i * .8, BZ - .03 + .003 * i)) for i in range(steps)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): R.rod(a, b + (b - a) * .15, s * .34 * .855 ** i, 4, r2=s * .31 * .855 ** i, mat="Timber", strip="plain", tint=mul(BED[tint], (.78 if i % 2 else .95) * falloff(x, y)), caps=i == 0, smooth=False)
for a in ((-4.45, -.80, .22, 1), (3.9, -2.35, .30, 2.4), (-1.1, -2.62, .2, 0), (-5.55, 1.72, .17, 1.2), (8.15, .78, .2, 3), (-9.0, 3.1, .22, .5), (10.4, 2.75, .26, 2), (-13.1, 1.4, .34, 0), (14.0, 3.1, .3, 1), (6.1, -2.7, .36, 2)): ammonite(*a, steps=13 if a[2] < .25 else 15)
for x, y, s in ((1.75, -.72, .10), (-2.2, -.70, .09), (2.4, -2.5, .11), (-7.35, 1.95, .1), (7.9, .55, .11), (-5.45, 2.9, .09), (.2, -2.72, .1)):   # scallop shells
    R.extrude([(0, -.7 * s)] + [(math.cos(math.radians(d)) * s * (1.08 if i % 2 else .94), math.sin(math.radians(d)) * s * (1.08 if i % 2 else .94)) for i, d in enumerate(range(-10, 191, 25))], .05, (x, y, BZ - .01), "Timber", "plain", mul(BED["bone_lo"], .95), r=(0, 0, rnd.uniform(-40, 40)))

# --- Treasure ---------------------------------------------------------------------------------------------------------------
hollow("chest", .85, "violet", "night", floor=-.40, light=hexc("d98a4c"), power=.62); x, y = HOLE["chest"][:2]; fy = y - .40; z = FRONT - .42
R.base = Matrix.Translation((x - .06, fy, z)) @ rot((0, 14, 0))
R.box((.62, .27, .36), (0, .135, 0), strip="planks", tint="ochre_dark", bevel=.012)
for sx in (-.24, .24): R.box((.055, .29, .39), (sx, .14, 0), "Iron", "steel", "brass", bevel=.006)
R.box((.65, .035, .39), (0, .275, 0), "Iron", "steel", "brass", bevel=.006); R.box((.10, .12, .03), (0, .21, .195), "Iron", "steel", "brass", bevel=.008)
R.cyl(.18, .62, (0, .40, -.22), n=10, mat="Timber", strip="planks", tint="ochre_dark", r=(0, 0, 90), squash=(1, 1))   # lid thrown back
for sx in (-.24, .24): R.cyl(.19, .055, (sx, .40, -.22), n=10, tint="brass", r=(0, 0, 90))
for i in range(8): R.cyl(.05, .016, (rnd.uniform(-.24, .24), .30 + rnd.uniform(0, .055), rnd.uniform(-.1, .13)), n=5, mat="Paint", strip="plain", tint="brass", tintfn=lambda c, n: mul(hexc("ffc65c"), .62 + .38 * abs(n.y) + rnd.uniform(-.12, .1)), r=(rnd.uniform(-50, 50), 0, rnd.uniform(-50, 50)))
R.base = Matrix.Identity(4)
for i in range(7): R.cyl(.046, .016, (x + rnd.uniform(-.5, .52), fy + .02, z + rnd.uniform(.20, .34)), n=5, mat="Paint", strip="plain", tint="brass", tintfn=lambda c, n: mul(hexc("ffc65c"), .62 + .38 * abs(n.y) + rnd.uniform(-.12, .1)), r=(rnd.uniform(-22, 22), 0, rnd.uniform(-22, 22)))
crystal((x + .30, fy + .02, z + .22), .13, .05, "mag", (30, 0, -30)); crystal((x + .02, fy + .33, z + .06), .13, .05, "cyan", (50, 0, 20))
R.lathe([(.05, 0), (.018, .03), (.018, .08), (.065, .12), (.055, .20)], (x + .47, fy + .02, z), 8, tint="brass", strip="plate", r=(0, 0, -16), caps=False)

# --- Burrows -----------------------------------------------------------------------------------------------------------------------
def burrow(name, up):
    hollow(name, .62, "loam", "soil", nu=16, flange=.6, floor=-.24, light=hexc("d98a4c"), power=.30); hx, hy, w, h, _ = HOLE[name]
    for i in range(9): a = i * 1.1; R.poly([(0, 0, 0), (.20, .012, .02), (.02, .035, 0)], [(0, 1, 2)], "Timber", "plain", "ochre", r=(-75, a * 60, 0), at=(hx + math.sin(a * 2) * w * .55, hy - .225, FRONT - .22 + .1 * math.cos(a)), smooth=False)
burrow("rabbits", -1); burrow("mole", 1)
def blob(size, at, tint, n=7, r=(0, 0, 0), mat="Timber"):
    old = R.base; R.base = old @ Matrix.Translation(at) @ rot(r) @ Matrix.Diagonal((*size, 1))
    R.lathe([(0, -.5), (.40, -.32), (.50, .05), (.33, .37), (0, .5)], (0, 0, 0), n, mat, "plain", tint, caps=False); R.base = old
hx, hy = HOLE["rabbits"][:2]; g = hy - .24
for dx, s, t, f in ((-.20, 1.0, "bone", 1), (.20, .86, "stone_warm", -1), (.02, .52, "cream", 1)):
    col = BED[t]; zz = FRONT - .30 + (.17 if s < .6 else 0); X = hx + dx
    blob((.36 * s, .23 * s, .24 * s), (X, g + .115 * s, zz), col); blob((.18 * s, .16 * s, .16 * s), (X + f * .19 * s, g + .10 * s, zz + .06), col)
    for e in (0, 1): blob((.20 * s, .055 * s, .06 * s), (X + f * (.10 - .02 * e) * s, g + (.185 + .03 * e) * s, zz + .06 + .05 * e), mul(col, .9), 6, r=(0, 0, -f * 14))
    blob((.09 * s,) * 3, (X - f * .19 * s, g + .10 * s, zz + .02), "white", 6)
    R.box((.035 * s, .010 * s, .01), (X + f * .215 * s, g + .115 * s, zz + .145 * s + .005), "Paint", "plain", "leather_dark", bevel=0)
hx, hy = HOLE["mole"][:2]; g = hy - .24; zz = FRONT - .26; FUR = hexc("7a6470")
blob((.50, .27, .30), (hx - .03, g + .13, zz), FUR); blob((.24, .19, .21), (hx + .22, g + .10, zz + .07), FUR); blob((.09, .07, .08), (hx + .355, g + .085, zz + .09), "skin", 6)
for s in (0, 1): blob((.11, .05, .10), (hx + .10 + .15 * s, g + .03, zz + .17), "skin", 6)
R.lathe([(.125, 0), (.12, .015), (.085, .02), (.075, .065), (0, .10)], (hx + .17, g + .165, zz + .07), 9, tint="brass", strip="plate", r=(0, 0, -16)); R.cyl(.026, .03, (hx + .245, g + .195, zz + .10), n=7, mat="Lamp", strip="glow", tint="glow", r=(70, 0, -40))
R.box((.05, .012, .01), (hx + .27, g + .115, zz + .165), "Paint", "plain", "skin", bevel=0)

# --- Collapsed side tunnel ------------------------------------------------------------------------------------------------------------------
hollow("tunnel", 1.25, "violet_lo", "night", nu=18, floor=-.72, light=hexc("d98a4c"), power=.42); hx, hy = HOLE["tunnel"][:2]; g = hy - .72
R.beam((hx - .92, g, FRONT - .35), (hx - .84, g + 1.30, FRONT - .35), .13, tint="timber_old"); R.beam((hx + .62, g, FRONT - .55), (hx + .78, g + 1.05, FRONT - .55), .13, tint="timber_grey")
R.beam((hx - .98, g + 1.34, FRONT - .36), (hx + .98, g + .92, FRONT - .46), .14, tint="timber_old"); R.beam((hx + .05, g + 1.06, FRONT - .32), (hx + .55, g + .02, FRONT - .18), .10, tint="timber_grey")
R.box((.9, .035, .20), (hx - .25, g + .08, FRONT - .20), strip="planks", tint="timber_grey", r=(0, 14, 5), bevel=0)
for dx, s, dz in ((.62, .46, -.35), (.95, .36, -.2), (.30, .30, -.55), (.80, .30, -.15), (.45, .18, -.12), (-.62, .16, -.15), (.70, .34, -.75), (.98, .5, -.65)): R.rock((s * 1.25, s, s), (hx + dx, g + s * .36, FRONT + dz), mul(BED["violet"], .95), blocky=True, r=(0, rnd.uniform(0, 90), rnd.uniform(-15, 15)))
R.rock((.6, .5, .5), (hx + .78, g + .55, FRONT - .55), mul(BED["violet"], .85), blocky=True, r=(0, 20, 25))
lantern(R, (hx - .40, g + .86, FRONT - .30), 1.0, .22)
R.ring(.17, .04, .03, (hx - .58, g + .17, FRONT - .22), 10, tint="rust", r=(76, 10, 0)); R.rod((hx - .66, g + .02, FRONT - .5), (hx - .72, g + .72, FRONT - .62), .018, 5, mat="Timber", strip="beam", tint="timber_old")
for s in (-1, 1): R.box((1.3, .025, .025), (hx - .30, g + .03, FRONT - .55 + s * .13), "Iron", "steel", "rust", r=(0, 0, 1.5 * s), bevel=0)

# --- Stone guardian: half-buried carved face, eyes still faintly lit ----------------------------------------------------------------------------
hollow("guardian", 1.0, "violet_lo", "night", nu=18, light=BED["glyph"], power=.24); hx, hy = HOLE["guardian"][:2]; z = FRONT - .55; ST = mul(BED["sand"], 1.0); SD = mul(BED["sand"], .74)
R.base = Matrix.Translation((hx, hy, z)) @ rot((0, 0, -7))
R.extrude([(-.70, -1.0), (-.78, .30), (-.55, .86), (0, .98), (.55, .86), (.78, .30), (.70, -1.0)], .34, (0, 0, -.12), "Rock", "rock", SD, bevel=.06, label="face")
R.box((1.34, .22, .30), (0, .47, .14), "Rock", "rock", ST, bevel=.04); R.box((.26, .74, .26), (0, .06, .18), "Rock", "rock", ST, bevel=.05, taper=(.62, .7)); R.box((.42, .16, .30), (0, -.29, .19), "Rock", "rock", ST, bevel=.04)
for s in (-1, 1):
    R.box((.40, .20, .10), (s * .38, .22, .09), "Paint", "plain", mul(BED["night"], .5), bevel=0); R.box((.27, .075, .03), (s * .38, .21, .15), "Paint", "plain", "mint", bevel=0, r=(0, 0, s * 8), tintfn=lambda c, n: BED["glyph"])
    R.box((.34, .52, .20), (s * .52, -.28, .06), "Rock", "rock", ST, bevel=.05, r=(0, 0, s * 6)); R.box((.18, .9, .24), (s * .86, .10, -.02), "Rock", "rock", SD, bevel=.04)
R.box((.72, .13, .22), (0, -.56, .12), "Rock", "rock", ST, bevel=.03); R.box((.60, .07, .10), (0, -.665, .12), "Paint", "plain", mul(BED["night"], .5), bevel=0); R.box((.66, .16, .20), (0, -.80, .12), "Rock", "rock", ST, bevel=.04)
for p in ([(0, .84), (.10, .73), (0, .62), (-.10, .73)], ): R.extrude(p, .03, (0, 0, .075), "Paint", "plain", "mint", tintfn=lambda c, n: BED["glyph"])
for s in (-1, 1):       # abstract carved chevrons, no writing
    for i in range(3): R.box((.13, .022, .02), (s * (.24 + .13 * i), .73 - .05 * i, .075), "Paint", "plain", "mint", r=(0, 0, -s * 32), bevel=0, tintfn=lambda c, n: mul(BED["glyph"], .75))
R.base = Matrix.Identity(4)
for dx, dy, s in ((-.85, -.92, .5), (.80, -.86, .6), (.15, -1.0, .4), (.98, .52, .4)): R.rock((s * 1.4, s, .6), (hx + dx, hy + dy, FRONT - .22), mul(BED["violet_lo"], .95), blocky=True, r=(0, rnd.uniform(-30, 30), rnd.uniform(-15, 15)))

# --- Hidden pool ------------------------------------------------------------------------------------------------------------------------------------------
hollow("pool", 1.15, "violet_lo", "night", nu=18, floor=-.42, light=BED["cyan"], power=.30); hx, hy = HOLE["pool"][:2]; g = hy - .36
def ripple(c, n): return mix(BED["cyan"], hexc("1d5a78"), .45 + .35 * math.sin(c.x * 5 + c.z * 9) + rnd.uniform(-.08, .08))
R.grid(lambda u, v: (hx - 1.36 + 2.72 * u, g, FRONT - .10 - .95 * v), 14, 4, lambda c, n: mul(ripple(c, n), .62), mat="Paint", strip="plain", tile=900, label="water")
for i in range(9): x = hx - 1.2 + i * .30; L = rnd.uniform(.16, .46); R.lathe([(.055, 0), (.03, -L * .5), (0, -L)], (x, hy + .72 * math.sqrt(max(.05, 1 - ((x - hx) / 1.6) ** 2)), FRONT - rnd.uniform(.2, .7)), 5, "Rock", "rock", mul(BED["violet"], .9), smooth=False, caps=False)
for dx, s in ((-1.1, .3), (-.85, .18), (1.12, .34), (.75, .16), (.2, .14)): R.rock((s * 1.5, s, s), (hx + dx, g + s * .15, FRONT - .10), mul(BED["violet"], .9), n=10)
for dx, h in ((-.62, .20), (-.50, .30), (-.38, .17), (.92, .24), (.80, .15)):     # glowing mushrooms on the bank
    R.rod((hx + dx, g - .02, FRONT - .12), (hx + dx + .02, g + h, FRONT - .12), .014, 4, mat="Paint", strip="plain", tint="cream", caps=False); R.lathe([(.075, 0), (.06, .035), (0, .065)], (hx + dx + .02, g + h - .01, FRONT - .12), 7, "Paint", "plain", "mint", tintfn=lambda c, n: mix(BED["cyan"], BED["cyan_hi"], max(0, n.y) * .5), smooth=False)

# pit floor closes the lift well under the lowest module
R.grid(lambda u, v: (-5 + 2.1 * u, -.14, 1.47 - 2.97 * v), 4, 4, lambda c, n: mul(PAL["slate_lo"], .75 + rnd.uniform(-.05, .05)), label="pit")
if "count" in sys.argv:
    from collections import Counter
    n = Counter()
    for q in R.parts: n[q.name.split(".")[1]] += sum(len(f.vertices) - 2 for f in q.data.polygons)
    print("COUNT", n.most_common()); sys.exit()
finalize("surround")
