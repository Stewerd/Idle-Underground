"""50 m Silver Chamber: a moonlit geode. Giant pale blades cross above a still mirror lake; one warm lantern drifts on the water."""
from areakit import *

begin(450, crystal=("8fc0ff", .55), crystal2=("dff0ff", 1.5), ambient=(.70, .78, 1.06), palette=dict(
    rock="69749a", rock_lo="4d567c", rock_hi="8d9ac0", agate="c3cfea", agate_lo="7f8fbe", agate_w="eef3ff", sil="dfe7f5", sil_hi="ffffff", sil_lo="93a2c4", blade="b9cbee", blade_hi="f6faff", blade_lo="7d84cc",
    pale="d9d2c6", pale_lo="a7a3a6", night="16224a", hull="b0583f", hull_in="e2c59a"))
R = Node("Room"); D = Node("SilverFace", (3, 0, 0)); J = NOISE.uniform; V = Node("Vista"); M = Node("Mirror")
def L(z): return -.05 + .16 * (-1.6 - z)                      # lake level: raked like a stage so the reflection reads from the fixed camera
BP = (-.72, L(-4.0) - .10, -4.0); BOAT = Node("Boat", BP)
PV, FC, CR = (-1.42, 1.72), (-1.98, .70), .15; ZP = -1.02; EL, ER = .56, .50    # beam pump: pivot, flywheel centre, crank radius, beam arms
FLY = Node("Flywheel", (*FC, ZP)); BEAM = Node("Beam", (*PV, ZP)); ROD = Node("PitmanRod", (PV[0] - EL, PV[1], ZP + .16)); PUMP = Node("PumpRod", (PV[0] + ER, PV[1], ZP))

CX, CY = -.15, 1.55
def geo(x, y): return max(abs(x - CX) / 2.62 * .92 + abs(y - CY) / 1.9 * .34, abs(y - CY) / 1.75 * .9 + abs(x - CX) / 2.62 * .30, math.hypot((x - CX) / 2.62, (y - CY) / 1.8))
def col(x, y, z):
    """Agate rings around the hollow, plain blue slate farther out."""
    m = geo(x, y) + .035 * math.sin(x * 5 + y * 3); q = PAL["rock" if n2(x * 1.5, y * 2.2) > -.1 else "rock_lo"]
    if m < 1.0: return mixc(PAL["agate_lo"], PAL["rock"], .4 + .4 * n2(x * 3, y * 3))
    b = ("agate_w", "agate_lo", "agate", "rock_lo", "agate_lo", "agate", "rock", "rock_hi")[int((m - 1) / .055) % 8]
    return mixc(PAL[b], q, smooth(1.16, 1.42, m))
_col = col
def col(x, y, z): c = _col(x, y, z); return mixc(c, lin("1a1c30"), smooth(3.0, 3.6, y) if x < -3 else 0)      # the lift well darkens toward daylight level
def lip(x): return 3.56 - .10 * abs(x + .1) - .16 * max(0, abs(x - .2) - 1.9) + .07 * n2(x * 2.6, 2, 1)
def back(x, y): m = geo(x, y); return -1.24 + .13 * n2(x * 1.4, y * 1.3, 2) - 4.35 * smooth(1.04, .74, m)
shell(R, col, lip, back, nu=48, nv=17, floor="rock_lo", floor2="agate_lo", guide=("sil", "rock_hi", "pale_lo"), rough=.08, blocks=13, ceil_back=lambda x: lip(x) + .02)
R.grid(lambda u, v: (-5 + 10 * u, -.8 + 1.5 * v, -5.64), 10, 4, lambda c, m: mixc(mixc(PAL["night"], lin("4a6fb8"), smooth(-.7, .6, c.y)), lin("a9ccff"), .75 * math.exp(-((c.x - .35) / .7) ** 2)), mat="Paint", strip="plain", label="water_glow")


def prism(n, a, b, rad, c0, c1, sides=5, seg=1, mat="Ore", strip="plain", point=None, q=1.0):
    """Lean crystal blade: `seg` rings carry the colour run, one apex."""
    a, b = Vector(a), Vector(b); v = b - a; H = v.length; pt = point or min(.4 * H, rad * 2.1); c0, c1 = C3(c0), C3(c1); u = v.normalized()
    prof = [(rad * (.86 + .14 * i / seg), -H / 2 + (H - pt) * i / seg) for i in range(seg + 1)] + [(0, H / 2)]; f = [J(.72, 1.28) for _ in range(sides * 3)]
    def go(m): m.lathe(prof, (0, 0, 0), sides, mat, strip, tint=c0, r=(0, J(0, 90), 0), caps=False, smooth=False, axis=1, squash=(1, q), label="blade",
                       tintfn=lambda c, nn: tuple(min(1, x * f[int((math.atan2(nn.y, nn.x + nn.z * .5) + math.pi) * 2) % len(f)] * (.86 + .30 * nn.y + .10 * nn.x)) for x in mixc(c0, c1, (c - a).dot(u) / H)))
    n._oriented(Vector((0, 1, 0)).rotation_difference(v), (a + b) / 2, go)
def spray(n, at, s, count, up=(0, 1, 0), spread=.8, c0="blade_lo", c1="blade_hi", slim=.13, sides=5, mat="Ore", strip="plain"):
    U = Vector(up).normalized(); Q = Vector((0, 1, 0)).rotation_difference(U)
    for i in range(count):
        a = i * 2.39996 + J(-.4, .4); k = spread * math.sqrt(i / max(1, count - 1)); d = Q @ Vector((math.cos(a) * k, 1, math.sin(a) * k)).normalized(); b = Vector(at) - d * s * .12
        prism(n, b, b + d * s * (1.05 - .5 * k) * J(.75, 1.15), s * slim * J(.7, 1.2), c0, c1, sides, mat=mat, strip=strip)
def curl(n, at, r, turns=1.4, w=.02, a0=0, tint="sil", out=.12, flip=1, k=15, stem=None):
    """Wire silver: a ribbon-thin horn winding inward and toward the viewer."""
    P = []
    for i in range(k + 1):
        t = i / k; a = a0 + flip * TAU * turns * t; q = r * (1 - .80 * t); P.append((at[0] + math.cos(a) * q, at[1] + math.sin(a) * q, at[2] + out * t))
    if stem: P = [tuple(Vector(stem).lerp(Vector(P[0]), t) + Vector((0, .05 * math.sin(math.pi * t), 0))) for t in (0, .5)] + P
    for i, (p, q) in enumerate(zip(P, P[1:])): t = i / len(P); n.rod(p, q, w * (1.25 - t * .9), 4, r2=w * (1.25 - (t + 1 / len(P)) * .9), mat="Ore", strip="plain", tint=tint, caps=False)

# --- The hall: blades from wall to wall, standing groups in the shallows -----------------------------------------
for a, b, r, q in (((-2.75, .55, -4.9), (.55, 2.75, -5.0), .26, .8), ((2.55, .85, -4.6), (-1.05, 2.95, -4.4), .21, .8), ((-2.5, 2.75, -3.6), (-.95, .52, -4.75), .17, .9), ((2.35, 2.95, -3.5), (1.05, .45, -4.5), .24, .8), ((2.6, .35, -3.4), (1.25, 2.5, -5.2), .15, 1), ((-2.8, 1.25, -3.1), (-1.35, 2.95, -3.9), .19, .8)):
    prism(V, a, b, r, "blade_lo", "blade_hi", 6, 4, q=q)
    A, B_ = Vector(a), Vector(b); d = (B_ - A).normalized(); e = Vector((-d.y, d.x, 0))
    for k, (t0, t1, off, w) in enumerate(((.05, .72, .85, .42), (.0, .48, -.95, .5), (.25, .86, -.45, .30))):       # each beam is a bundle: slimmer blades grown along it
        prism(V, A.lerp(B_, t0) + e * r * off + Vector((0, 0, r * .4)), A.lerp(B_, t1) + e * r * off * 1.15 + Vector((0, 0, r * .55)), r * w, "blade", "blade_hi", 5, 2)
for x, z, s, c, up in ((-2.25, -4.6, 1.15, 6, (.25, 1, .1)), (1.75, -4.9, 1.25, 7, (-.2, 1, .1)), (.55, -5.35, .7, 5, (.1, 1, 0)), (-1.15, -5.3, .8, 5, (-.1, 1, 0)), (2.25, -3.5, .75, 5, (-.35, 1, .1)), (-2.45, -3.2, .7, 5, (.3, 1, .1)), (-.05, -4.55, .34, 5, (0, 1, .1)), (1.05, -3.95, .30, 4, (.1, 1, .1))): spray(V, (x, L(z) - .03, z), s, c, up, .55)
for x, y, z, s, c in ((-1.9, 3.05, -4.0, .75, 5), (-.6, 3.05, -4.4, .5, 5), (.9, 3.1, -4.2, .7, 6), (1.8, 3.0, -3.0, .6, 5)): spray(V, (x, y, z), s, c, (0, -1, .1), .6)
V.extrude([(-.5, -.05), (-.28, .22), (.05, .16), (.30, .30), (.52, .02), (.30, -.18), (.02, -.10), (-.26, -.24)], .04, (.35, 2.28, -5.30), "Crystal2", "glow", "white")            # the sinkhole, full of moonlight

# --- Rowing boat, the one warm thing -----------------------------------------------------------------------------------
def boat(n, at, s=1.0):
    with at_base(n, T(*at, r=(0, -14, 0), s=s)):
        st = [(-.62, .30, .10), (-.42, .20, .20), (0, .16, .26), (.40, .20, .20), (.66, .34, .02)]; N = 6
        def P(i, j, k=1.0): x, y0, w = st[i]; a = math.pi * (j / N); top = y0 + .10; return (x * k, top - (.22 + .04 * (i == 2)) * math.sin(a) * k, math.cos(a) * w * k)
        vs = [P(i, j) for i in range(5) for j in range(N + 1)]; o = len(vs); vs += [tuple(Vector(P(i, j, .93)) + Vector((0, .015, 0))) for i in range(5) for j in range(N + 1)]; g = N + 1; f = []; h = []
        for i in range(4):
            for j in range(N): a = i * g + j; f.append((a, a + g, a + g + 1, a + 1)); h.append(tuple(o + q for q in (a, a + 1, a + g + 1, a + g)))
        for F_, t in ((f, "hull"), (h, "hull_in")):
            bm = bmesh.new(); W = [bm.verts.new(v) for v in vs]
            for q in F_: bm.faces.new([W[i] for i in q])
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); n.mesh(bm, "Timber", "planks", t, axis=0, label="hull")
        for s_ in (-1, 1):
            for i in range(4): a, b = (Vector(P(k, 0 if s_ > 0 else N)) for k in (i, i + 1)); n.beam(a, b, .035, mat="Timber", strip="beam", tint="cream", bevel=0)
        for x in (-.22, .16): n.box((.11, .025, .42), (x, .21, 0), strip="planks", tint="ochre", bevel=0, axis=2)
        n.rod((.52, .22, 0), (.56, .82, 0), .016, 5, mat="Timber", strip="beam", tint="ochre_dark"); n.rod((.56, .82, 0), (.70, .80, 0), .011, 4, tint="iron_dark"); lantern(n, (.70, .64, 0), .95, .03)
        n.rod((-.45, .34, .30), (.30, .20, .42), .014, 5, mat="Timber", strip="beam", tint="pale"); n.box((.20, .015, .08), (-.54, .355, .29), tint="pale", r=(0, 0, -10), bevel=0)
        crate(n, (-.36, .10, 0), .2, 20, "timber_old"); boulder(n, (-.37, .35, .0), .15, "sil", True, "Ore", "ore")
boat(BOAT, BP, 1.3)
BL = Vector((T(*BP, r=(0, -14, 0), s=1.3) @ Vector((.70, .64, 0)).to_4d()).to_3d())

# --- Jetty of bleached boards, mooring post, rope -------------------------------------------------------------------------
JX = .78
for i in range(9): z = -1.42 - i * .155; V.box((.62, .03, .125), (JX + J(-.02, .02), L(z) + .17 - .03 * min(1, i), z), strip="planks", tint="pale" if i % 3 else "pale_lo", r=(9, J(-2, 2), 0), bevel=0)
for z in (-1.75, -2.6):
    for s in (-1, 1): V.cyl(.045, .62, (JX + s * .30, L(z) + .05, z), n=6, mat="Timber", strip="beam", tint="pale_lo", r2=.04, axis=1); V.ring(.052, .05, .012, (JX + s * .30, L(z) + .28, z), 6, tint="sil", strip="plate")
rope(V, (JX - .30, L(-2.6) + .30, -2.6), (BP[0] + .80, BP[1] + .46, BP[2]), .10, .010, 5)

# --- Mirror: everything standing on the lake, flipped about its level ---------------------------------------------------------
def flip(me, off=0.0):
    for v in me.vertices: v.co.z = 2 * L(-v.co.y) - v.co.z
    me.flip_normals()
for nd in (V, BOAT):
    for o in nd.parts:
        me = o.data.copy(); me.transform(C @ Matrix.Translation(nd.pivot) @ C.inverted()); flip(me); M.parts.append(bpy.data.objects.new("Mirror." + o.name, me))
_bake = kit.bake_ao
def bake(objs):
    m = next((o for o in objs if o.name.startswith("Mirror") and o.data.users), None) if "deposit" not in sys.argv else None
    if m: flip(m.data)          # light the copy where the original stands, then turn it over again
    _bake(objs)
    if m:
        flip(m.data)
        for c in m.data.color_attributes["Col"].data: k = c.color; c.color = (k[0] * .72, k[1] * .82, k[2] * .98, 1)
kit.bake_ao = bake

# --- Geode teeth around the mouth and along the roof edge ------------------------------------------------------------------------
for i in range(46):
    a = -.32 + (math.pi + .64) * i / 45; rx, ry = 2.62, 1.86; x = CX + rx * math.cos(a) * J(.97, 1.05); y = CY + ry * math.sin(a) * J(.95, 1.03)
    if not .12 < y < 3.3: continue
    d = Vector((CX - x, CY - y, 1.3)).normalized(); s = J(.20, .42); prism(R, Vector((x, y, back(x, y) - .06)), Vector((x, y, back(x, y))) + d * s + Vector((J(-.08, .08), J(-.08, .08), 0)), s * J(.17, .25), "blade_lo", "blade_hi", 5)
for i in range(27):
    x = -2.85 + i * .285 + J(-.06, .06); s = J(.16, .30) * (1.35 if i % 5 == 2 else 1); prism(R, (x, lip(x) + .10, 1.26 + J(-.12, .10)), (x + J(-.10, .10), lip(x) - s, 1.22 + J(-.12, .12)), s * .24, "agate_lo", "blade_hi", 5)
# crystal pillars carry the roof; silver collars and tie bolts instead of timber
for x, z, r, ln in ((-2.60, -1.02, .27, .22), (2.62, -1.08, .27, -.20)):
    prism(R, (x, -.1, z), (x + ln, 3.75, z), r, "blade_lo", "blade", 6, 5, point=.05); prism(R, (x - .30, -.05, z + .05), (x - .05, 2.1, z + .02), .13, "blade_lo", "blade_hi", 5, 2); prism(R, (x + .33, -.05, z + .06), (x + .42, 1.15, z + .12), .11, "blade_lo", "blade_hi", 5, 2)
    for y in (.95, 2.45): R.ring(r * 1.13, .10, .05, (x + ln * y / 3.75, y, z), 12, tint="sil_lo", strip="plate", r=(0, 0, -math.degrees(math.atan(ln / 3.75)))); R.cyl(.035, .05, (x + ln * y / 3.75, y, z + r * 1.12), n=6, tint="brass", r=(90, 0, 0))
prism(R, (-3.02, -.05, 1.20), (-2.86, 3.75, 1.16), .13, "blade_lo", "blade", 6, 4, point=.05)
for x, z, s, c, up in ((3.35, -1.15, .75, 6, (-.1, 1, .3)), (-3.3, -1.12, .55, 5, (.1, 1, .4)), (-4.55, -1.08, .5, 5, (.3, 1, .4)), (4.45, 1.12, .42, 5, (-.3, 1, .1)), (2.2, -1.2, .45, 5, (.1, 1, .2)), (-.65, -1.42, .24, 5, (0, 1, .2)), (.15, -1.44, .20, 4, (0, 1, .2))): spray(R, (x, -.02, z), s, c, up, .7)
for x, y, s, up in ((3.5, 3.1, .5, (-.1, -1, .5)), (-4.0, 2.7, .42, (.1, -.5, 1)), (4.2, 2.0, .42, (-.8, .2, .8)), (-4.4, 1.6, .34, (.4, .3, 1))): spray(R, (x, y, -1.2), s, 6, up, .8)
for pts in ([(-4.8, .7), (-4.0, 1.15), (-3.1, 1.0)], [(3.0, 2.2), (3.6, 2.55), (4.4, 2.45)], [(-4.6, 3.1), (-3.6, 3.35), (-2.9, 3.0)]): vein(R, pts, back, .11, "sil", out=.05, alt="sil_hi", step=.15)

# --- Beam pump: silver plate, slow and quiet ------------------------------------------------------------------------------------------
fx, fy = FC; px, py = PV
R.box((1.35, .10, .40), (px - .12, .05, ZP), "Rock", "rock", "agate", bevel=.03); R.box((1.25, .05, .34), (px - .12, .12, ZP), tint="pale_lo", bevel=.01)
for s in (-1, 1): R.beam((px + s * .26, .12, ZP - .07), (px + s * .03, py - .02, ZP - .07), .075, mat="Iron", strip="plate", tint="sil", bevel=.012)
R.box((.34, .05, .05), (px, .85, ZP - .06), "Iron", "plate", "sil_lo", bevel=0); R.box((.16, .13, .13), (px, py, ZP - .09), "Iron", "plate", "brass", bevel=.02)
R.box((.14, .62, .12), (fx, .42, ZP - .10), "Iron", "plate", "sil_lo", bevel=.02)
FLY.ring(.43, .06, .05, (*FC, ZP), 24, tint="sil", r=(90, 0, 0), strip="plate"); FLY.cyl(.075, .20, (*FC, ZP + .03), n=10, r=(90, 0, 0), tint="brass", bevel=.015)
for i in range(6): a = 60 * i; FLY.box((.36, .035, .03), (fx + .21 * math.cos(math.radians(a)), fy + .21 * math.sin(math.radians(a)), ZP), "Iron", "plate", "sil_lo", r=(0, 0, a), bevel=0)
FLY.box((.24, .08, .035), (fx + CR * .5, fy, ZP + .10), "Iron", "plate", "sil", bevel=.01); FLY.cyl(.03, .12, (fx + CR, fy, ZP + .15), n=8, r=(90, 0, 0), tint="brass")
BEAM.box((EL + ER + .08, .10, .07), (px + (ER - EL) / 2, py, ZP), "Iron", "plate", "sil", bevel=.02); BEAM.box((.5, .16, .05), (px, py + .02, ZP), "Iron", "plate", "sil_lo", bevel=.02)
BEAM.cyl(.05, .2, (px, py, ZP), n=10, r=(90, 0, 0), tint="brass"); BEAM.cyl(.032, .24, (px - EL, py, ZP + .08), n=8, r=(90, 0, 0), tint="brass"); BEAM.lathe([(.10, -.035), (.10, .035)], (px + ER, py, ZP), 14, tint="sil", strip="plate", r=(90, 0, 0))
RL = py - fy; ROD.box((.045, RL, .03), (px - EL, py - RL / 2, ZP + .17), "Iron", "steel", "sil", bevel=0, axis=1)
for y in (0, -RL): ROD.cyl(.055, .035, (px - EL, py + y, ZP + .17), n=10, r=(90, 0, 0), tint="sil", strip="plate")
PUMP.rod((px + ER, py, ZP + .06), (px + ER, .62, ZP + .06), .017, 6, tint="sil", strip="plate")
R.cyl(.10, .78, (px + ER, .42, ZP + .06), n=12, tint="sil", strip="plate", bevel=.02); R.ring(.125, .05, .03, (px + ER, .80, ZP + .06), 12, tint="brass"); R.ring(.125, .05, .03, (px + ER, .22, ZP + .06), 12, tint="brass")
pipe(R, [(px + ER, .60, ZP + .06), (px + ER + .28, .60, ZP + .06), (px + ER + .28, .05, ZP + .06)], .035, "sil", "brass"); gauge(R, (px + ER, .56, ZP + .17), .065)

# --- Small stories, glow-worm threads, lamps ----------------------------------------------------------------------------------------------
crate(R, (1.42, 0, -.92), .36, 10, "pale_lo"); spray(R, (1.42, .30, -.90), .24, 7, (0, 1, .2), .9, "sil_lo", "sil_hi", .16)
curl(R, (.98, .17, -.98), .13, 1.3, .022, 2.6, stem=(1.15, .02, -1.05)); curl(R, (3.72, 2.72, -.98), .20, 1.5, .026, 1.6, stem=(3.70, 3.10, -1.12), flip=-1); curl(R, (-3.72, 1.75, -1.0), .19, 1.4, .025, 0, stem=(-3.45, 1.45, -1.22))
WORMS = []
for i in range(30):
    x = J(-2.3, 2.3); z = J(-4.2, -.4); y = 3.52 - .10 * abs(x) - (.22 if z < -1.5 else .02); q = J(.18, .62); WORMS.append((x, y - q, z)); R.rod((x, y + .25, z), (x, y - q, z), .0045, 3, mat="Crystal", strip="glow", tint="agate", caps=False)
    for k in (.45, .75, 1): R.rock((.022,) * 3 if k < 1 else (.034,) * 3, (x, y - q * k, z), C3("white"), n=6, mat="Crystal2", strip="glow")
for x, z, s, t in ((-2.35, 1.32, .18, "agate"), (1.5, 1.36, .13, "sil"), (4.05, 1.34, .26, "rock_hi"), (-.7, 1.40, .09, "agate")): boulder(R, (x, s * .3, z), s, t, True)
rubble(R, ("sil", "agate", "rock_hi"), 20, mat="Ore", strip="plain"); fringe(R, col, "sil", count=26); fringe(R, col, "blade", count=12, strip="plain")
LAMPS = [(1.02, 2.42, .50)]; R.rod((1.02, 2.62, .50), (1.02, 3.55, .50), .011, 4, tint="sil_lo"); lantern(R, LAMPS[0], 1.4, .02)

# --- Ore face: mirror-bright blades and wire curls on near-black rock ---------------------------------------------------------------------------
def rk(sz, at, r=0, tilt=0, t="rock_lo"): D.rock(sz, at, C3(t), r=(J(-8, 8), r, tilt), blocky=True, chamfer=.02)
rk((1.1, 1.35, .95), (4.02, .62, -.48), 12, 6); rk((.85, .8, .85), (3.45, .36, .02), 34, -5, "rock"); rk((.72, .55, .7), (4.05, .25, .60), 60); rk((.62, .55, .6), (4.15, 1.42, -.6), 20, 12, "rock")
for at, up, s, c, sl in (((3.72, 1.02, -.12), (-.42, 1, .32), 1.10, 9, .115), ((3.42, .62, .28), (-.62, .75, .45), .66, 8, .13), ((4.15, .45, .72), (.05, .8, .7), .55, 7, .14), ((4.22, 1.62, -.4), (.0, 1, .3), .62, 7, .12), ((3.18, .12, .62), (-.3, .9, .5), .36, 6, .15), ((3.75, .10, .95), (.1, .9, .4), .30, 5, .15)): spray(D, at, s, c, up, .62, "sil_lo", "sil_hi", sl, 6, "Ore", "plain")
for at, up, s in (((3.60, .98, .18), (-.2, 1, .6), .42), ((4.05, .95, .30), (.2, .9, .6), .36)): spray(D, at, s, 5, up, .8, "blade", "white", .12, 5, "Crystal", "glow")
for at, r, a0, st, fl in (((3.20, 1.22, .34), .17, -.6, (3.45, .80, .22), 1), ((4.32, 1.02, .52), .17, 3.6, (4.12, .72, .42), -1), ((3.70, .60, .80), .15, -1.2, (3.75, .30, .60), 1), ((3.98, 2.02, -.05), .19, -1.6, (4.05, 1.60, -.3), 1), ((3.02, .52, .60), .10, -.8, (3.15, .28, .5), 1)): curl(D, at, r, 1.5, .030, a0, "sil_hi", .10, fl, 14, st)
Marker("Ore", (2.85, .75, .15), D)

# --- Painted light ---------------------------------------------------------------------------------------------------------------------------------------
light((.35, 2.3, -4.7), "e4f1ff", 3.4, 1.8); light((.3, .9, -3.6), "a8ccff", 1.5, 1.7); light((-.3, 3.2, 1.0), "b9c8ff", .7, 2.2); light((-4, 3.8, .6), "bcd4ff", 1.7, 1.7); light((3.0, 1.7, 1.6), "dfeaff", 2.4, 1.4); light((3.4, 2.7, -.2), "a9b8ff", 1.0, 1.2)
light(BL, "ff9a48", 2.8, .55); light(LAMPS[0], "ffb064", 1.7, 1.0); light((-1.6, 1.3, .6), "cfdcff", 1.0, 1.2)
haze("8fb0ea", -2.6, -5.8, .34)

def anim(o):
    W, n = "Work", 180
    S_ = lambda t: math.sin(-TAU * t); C_ = lambda t: math.cos(-TAU * t)
    spin(o["Flywheel"], W, n, 2, -1)
    key_loop(o["Beam"], W, n, lambda t: dict(rot=(0, 0, -math.degrees(math.asin(CR * S_(t) / EL)))))
    key_loop(o["PitmanRod"], W, n, lambda t: dict(loc=(0, CR * S_(t), 0), rot=(0, 0, math.degrees(math.asin(CR * C_(t) / RL)))))
    key_loop(o["PumpRod"], W, n, lambda t: dict(loc=(0, -CR * S_(t) * ER / EL, 0)))
    key_loop(o["Boat"], W, n, lambda t: dict(loc=(.03 * math.sin(TAU * t), .018 * math.sin(TAU * t + 1), 0), rot=(1.6 * math.sin(TAU * t + .6), 1.5 * math.sin(TAU * t), 1.3 * math.cos(TAU * t))))

LAKE = """shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
void fragment() {
	float n1 = texture(noise, vec2(UV.x * 1.1 + TIME * .010, UV.y * 5.0)).r; float n2 = texture(noise, vec2(UV.x * 1.7 - TIME * .013, UV.y * 9.0 + .4)).g;
	float rip = smoothstep(.62, .80, n1 * .55 + n2 * .55); float d = (UV.x - .565 + (n1 - .5) * .10) * 7.0; float path = exp(-d * d) * (.30 + .9 * rip);
	vec3 c = mix(vec3(.10, .20, .46), vec3(.03, .06, .20), UV.y);
	ALBEDO = c + vec3(.62, .80, 1.05) * path + vec3(.34, .46, .70) * rip * .35; ALPHA = clamp(.10 + .20 * UV.y + path * .45 + rip * .14, 0.0, .9);
}
"""
if "deposit" not in sys.argv:
    S = Scene(4, "SilverChamber", "Work")
    a = math.atan(.16); c, s = math.cos(a), math.sin(a); z0 = -3.6
    sh = S.res("Shader", "LakeShader", code='"' + LAKE + '"'); mt = S.res("ShaderMaterial", "LakeMat", shader=sh, **{"shader_parameter/noise": S.ext("res://art/runtime/textures/fx_noise.png", "Texture2D")})
    S.node("Lake", "MeshInstance3D", transform=S.xf((-.15, L(z0), z0), (1, 0, 0, 0, c, -s, 0, s, c)), cast_shadow=0, mesh=S.res("PlaneMesh", "LakeMesh", size="Vector2(6.0, 4.15)", material=mt))
    S.light("Moonlight", (.3, 2.0, -2.9), "b8d6ff", 2.4, 4.6, (.08, 6.0)); S.light("FaceLight", (2.8, 1.9, 1.5), "dce8ff", 2.0, 3.0); S.light("BoatLantern", tuple(BL + Vector((.1, .05, .3))), "ff9a4a", 2.0, 1.9, (.12, 2.4, "flicker")); S.light("CrewLight", (-.6, 2.3, 1.4), "ffc790", 1.2, 4.0)
    S.halo((.35, 2.28, -5.2), "cfe6ff", 2.8, .55, .02); S.halo((.35, 2.28, -5.2), "ffffff", 1.1, .6, .02); S.halo(BL, "ff9440", 1.7, .75, .15); S.halo(BL, "ffd090", .5, .8, .15); S.halo(LAMPS[0], "ffa050", 2.2, .34, .12); S.halo(LAMPS[0], "ffd090", .65, .7, .12)
    S.halo((BL.x, 2 * L(BL.z) - BL.y + .02, BL.z + .55), "ff8a38", 1.0, .40, .3); S.halo((3.75, 1.3, .3), "a8ccff", 2.2, .22, .06)
    for i, p in enumerate(WORMS): S.halo(p, "9fd2ff" if i % 3 else "c4fff2", .26 + .1 * (i % 3), .85, .55)
    S.beam("MoonShaft", (.05, 1.55, -4.3), 1.7, 3.0, "cfe4ff", .75, -9); S.beam("MoonShaftB", (.75, 1.6, -3.9), .8, 2.9, "bcd6ff", .45, 6); S.beam("WellLight", (-3.95, 1.88, -.55), 1.7, 3.9, "bcd2ff", .38, 3)
    S.mist("LakeMist", (-.1, L(-4.6) + .16, -4.6), 5.4, .55, "a9c6ff", .42, .005); S.mist("NearMist", (-.3, L(-2.2) + .06, -2.1), 5.0, .4, "86a6ea", .28, .007)
    S.motes("Glowworms", (0, 3.02, -1.6), (2.4, .22, 1.9), "b6dcff", 46, .06, 5, (0, .001, 0), 90, (0, .004), a=1, color2="d8fff4"); S.motes("SilverDust", (.3, 1.6, -.6), (3.6, 1.2, 1.6), "d6e6ff", 44, .045, 9, (.02, -.03, 0), 60, (0, .04), a=.8, turb=.3)
    S.motes("MoonDust", (.2, 1.4, -4.0), (.7, .9, .4), "ffffff", 26, .05, 8, (.02, -.05, 0), 40, (0, .04), a=.9, turb=.3); S.motes("FaceGlints", (3.7, 1.0, .5), (.7, .8, .3), "ffffff", 14, .10, 1.6, (0, .001, 0), 90, (0, .004), a=1)
    S.burst("cfdaf0", "ffffff", "9cc8ff"); S.write()
split(4, [R, V, M, BOAT, FLY, BEAM, ROD, PUMP], D, anim)
