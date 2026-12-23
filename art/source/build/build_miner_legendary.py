"""Legendary miner: the Old Foreman. A giant with a braided snow-white beard and lanterns on his helmet horns.

Gameplay space as in crew.py: faces +X, +Z is his right. Extra physics bones: Beard, two braids, two-part cape, two lanterns.
"""
from crew import *

SNOW, SNOW_LO, IVORY, CRIMSON, WINE = "ffeed0", "d6c6b8", "ffdc96", "c23338", "7a1f2c"
BRONZE, BRONZE_LO, GOLD, HIDE, HIDE_LO = "b06c3c", "74452c", "f6bd4a", "9a5f38", "5f3826"
STEEL, GLOVE = "62525a", "d39b5e"                                 # smoked iron, pale buckskin
QUILT, QUILT_LO, HOSE, SKIN = "efb25c", "a8642e", "5a4148", "e8a57c"
HOOK = V3(.165, 1.655, .300)                                      # horn tip, where a lantern hangs

c = Crew("legendary", 77, hip=.50, torso=.56, shz=.285, hz=.128, arm=1.15, pack=.0,
         extra=[("Beard", "Head", V3(.13, 1.10, 0), V3(.23, .90, 0), 1.5, 14),
                ("BraidR", "Beard", V3(.265, .955, .105), V3(.292, .70, .118), .9, 26), ("BraidL", "Beard", V3(.265, .955, -.105), V3(.292, .70, -.118), .9, 26),
                ("Cape", "Chest", V3(-.22, 1.0, 0), V3(-.31, .72, 0), 1.8, 11), ("Cape2", "Cape", V3(-.31, .72, 0), V3(-.35, .45, 0), 1.2, 18),
                ("LampR", "Head", HOOK, HOOK - V3(0, .17, 0), .5, 32), ("LampL", "Head", mir(HOOK), mir(HOOK) - V3(0, .17, 0), .5, 32)],
         style=dict(bob=.8, sway=1.2, heavy=1, stance=.03))
M, K = c.M, c.K
SIDES = (("R", lambda v: v, 1), ("L", mir, -1))
def hoop(at, r, h, t, ax=UP, n=8, w=None, node=None):
    """Gold band with bevelled edges around `ax`."""
    ax = Vector(ax).normalized(); u = ax.orthogonal().normalized(); c.loft([(Vector(at) + ax * d, q, q, u, ax.cross(u)) for d, q in ((-h, r - t), (-h * .7, r), (h * .7, r), (h, r - t))], GOLD, "Iron", "steel", n=n, caps=(False, False), node=node)

# ------------------------------------------------ body
c.torso([(.45, .0, .19, .24), (.55, -.01, .262, .310), (.65, -.015, .280, .330), (.76, -.015, .275, .335), (.88, -.015, .252, .330), (.98, -.01, .205, .300), (1.05, -.005, .135, .170)], bake=False)
c.stack(c.rings, QUILT, n=12, caps=(True, False), tintfn=lambda p, n: dim(mixt(QUILT_LO, QUILT, .5 + 1.4 * (p.y - .56)), 1.05 if (int((math.atan2(p.z, p.x) / math.pi + 1) * 6) + sum(p.y > q for q in (.65, .76, .88, .98))) % 2 else .86) if p.y > .56 else col(HOSE)); c.skin(c.TW)
def fist(q, m, k=1.12):
    """Glove around the haft, lighter than the shared one."""
    d = m(ARM_D); v = d.cross(FRONT).normalized(); G = m(c.WR) + d * HAND; inn = v if v.y < 0 else -v; T = col(GLOVE)
    c.loft([(G + d * t - inn * .012, a * k, b * k, FRONT, v) for t, a, b in ((-.062, .066, .044), (-.025, .082, .058), (.030, .082, .058), (.062, .070, .044))], T, n=8, power=2.6, caps=(False, True))
    for i in range(4):
        e = G + FRONT * (-.057 + .038 * i) * k
        c.loft([(e + d * .040 - inn * .034, .0205 * k, .030, FRONT, v), (e + d * .068 + inn * .012, .0215 * k, .029, FRONT, (v + d * .5).normalized()), (e + d * .020 + inn * .060, .019 * k, .024, FRONT, d)], T if i % 2 else dim(T, .84), n=5, caps=(False, True))
    c.loft([(G + FRONT * .05 - d * .045, .028, .028, d, v), (G + FRONT * .102 - d * .03 + inn * .022, .031, .029, d, v), (G + FRONT * .100 + d * .010 + inn * .042, .021, .020, d, v)], T, n=5, caps=(False, True)); c.skin(f"Hand.{q}")
for q, m, g in SIDES:
    K0, H, zz = c.KNEE.y, c.hip, c.ANK.z
    def lw(p, q=q):
        a = ss((p.y - (H - .08)) / .12) * .85; k = ss((K0 + .055 - p.y) / .11); return {b: w for b, w in (("Hips", a), (f"UpperLeg.{q}", (1 - a) * (1 - k)), (f"LowerLeg.{q}", (1 - a) * k)) if w > .001}
    c.loft([(m(V3(x, y, zz + o)), a, b, FRONT, SIDE) for x, y, o, a, b in ((0, H, -.022, .135, .122), (.01, K0 + .07, -.006, .130, .122), (.014, K0, -.004, .120, .114), (.006, .215, 0, .116, .110))], HOSE, n=9, caps=(False, False)); c.skin(lw)
    bm = bmesh.new(); R = []                                       # heavy boot with a bronze toe
    for x, h, w in ((-.125, .062, .066), (-.095, .125, .092), (.045, .125, .102), (.150, .088, .114), (.212, .064, .090), (.238, .040, .050)):
        R.append([bm.verts.new(m(V3(x, max(.004, yy * h), zz + .006 + z * w))) for z, yy in ((-1, 0), (-1.05, .30), (-.66, .88), (0, 1.05), (.66, .88), (1.05, .30), (1, 0))])
    for P, Q in zip(R, R[1:]):
        for i in range(7): bm.faces.new((P[i], P[(i + 1) % 7], Q[(i + 1) % 7], Q[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1])
    M.mesh(bm, "Timber", "plain", col(HIDE), dens=D, jitter=0, sharp=55, label="boot", tintfn=lambda p, n: col("3d2a24") if p.y < .022 else (col(BRONZE) if p.x > .14 else (col(GOLD) if p.x > .06 else col(HIDE_LO)))); c.skin(f"Foot.{q}")

# forged breastplate, raised gold border, crossed pick and hammer between the braids
c.shell([[(y, a * w) for a in (-1, -.6, -.2, .2, .6, 1)] for y, w in ((.665, 60), (.75, 68), (.86, 66), (.96, 50))], BRONZE, "plate", .020, "Iron")
c.shell([[(y, a * 61) for a in (-1, -.6, -.2, .2, .6, 1)] for y in (.668, .694)], GOLD, "steel", .028, "Iron")
def leaf(pts, out, tint):
    """Thin closed plate: a face and its back, so the winding is always right."""
    n = len(pts); M.poly([Vector(p) for p in pts] + [Vector(p) - out * .008 for p in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], "Iron", "steel", col(tint), dens=D, jitter=0)
    e = M.parts[-1].data; o = CI.to_3x3()
    if (o @ e.polygons[0].normal).dot(out) < 0: e.flip_normals()
def bar(a, b, wd, out, tint, y0=.79):
    """Flat raised strip on the breastplate between two (z, y) points."""
    A, B = Vector(a), Vector(b); d = (B - A).normalized(); q = Vector((-d.y, d.x)) * wd
    def P(p, o): y = y0 + p.y; cx, rx, rz = c.at(y); return V3(cx + rx * math.sqrt(1 - min(.9, (p.x / rz) ** 2)) + o, y, p.x)
    leaf([P(A - q, out), P(B - q, out), P(B + q, out), P(A + q, out)], FRONT, tint)
for g in (1, -1): bar((-.050 * g, -.058), (.042 * g, .046), .0085, .036, GOLD)
bar((.012, .062), (.068, .022), .017, .042, "steel"); bar((-.078, .018), (-.044, .062), .010, .042, "steel"); bar((-.044, .062), (-.004, .070), .008, .042, "steel")
c.skin(c.TW)

# belt, great buckle, kilt of studded leather panels
c.band(.575, .046, .029, HIDE_LO, n=12)
M.lathe([(.078, 0), (.070, .022), (.046, .012), (0, .022)], c.on(.575, 0, .018), 8, "Iron", "steel", col(GOLD), r=(0, 0, -90), caps=False, dens=D, jitter=0); c.skin("Hips")
def kw(p):
    t = ss((.585 - p.y) / .12) * (.96 if p.x > 0 else .5); r = ss((p.z + .06) / .12)
    k = .5 if p.x > 0 else 0                # half shin, so front panels ride forward with the knee instead of flipping up
    return {b: w for b, w in (("Hips", 1 - t), ("UpperLeg.R", t * r * (1 - k)), ("UpperLeg.L", t * (1 - r) * (1 - k)), ("LowerLeg.R", t * r * k), ("LowerLeg.L", t * (1 - r) * k)) if w > .001}
for i in range(9):
    a = -160 + 40 * i; big = i % 2; w = 21; low = .335 if big else .355
    rows = [(.565, w - 4, .002), (.47, w, .028), (low + .03, w * .92, .046), (low, w * .45, .046)]
    pts = []
    for y, hw, o in rows:
        R = c.at(max(y, .50)); pts += [V3(R[0] + (R[1] + o) * math.cos(math.radians(a + q)), y, (R[2] + o) * math.sin(math.radians(a + q))) for q in (-hw, 0, hw)]
    n = len(rows); f = [(3 * j + k, 3 * j + k + 1, 3 * j + k + 4, 3 * j + k + 3) for j in range(n - 1) for k in range(2)]
    inner = [p - V3(math.cos(math.radians(a)), 0, math.sin(math.radians(a))) * .012 for p in pts]; m = len(pts)
    fs = f + [tuple(m + q for q in g) for g in f] + [(q, q + 1, m + q + 1, m + q) for q in (9, 10)]     # front, lining, hem
    base, edge = (col(HIDE), col(GOLD)) if big else (col(CRIMSON), col(GOLD))
    M.poly(pts + inner, fs, "Timber", "plain", base, dens=D, jitter=0, tintfn=lambda p, nn, base=base, edge=edge, low=low: edge if p.y < low + .026 else dim(base, .72 + 1.3 * max(0, p.y - low))); c.skin(kw)

# greaves, knee cops, belt studs
for q, m, g in SIDES:
    z = c.ANK.z; c.loft([(m(V3(.004, y, z)), a, a * .95, FRONT, SIDE) for y, a in ((.10, .108), (.200, .128), (.203, .144), (.236, .146), (.242, .112))], BRONZE, "Iron", "plate", n=9, caps=(True, False), tintfn=lambda p, n: col(GOLD) if p.y > .2015 else col(STEEL)); c.skin(f"LowerLeg.{q}")
    c.ball(m(V3(.112, .300, z)), (.085, .115, .130), BRONZE, "plate", n=6, rows=3, mat="Iron", r=(0, 0, 90)); c.skin(c.limb(f"LowerLeg.{q}", f"UpperLeg.{q}", V3(0, .295, 0), UP, .06))

# ------------------------------------------------ arms: quilted sleeves, layered pauldrons, banded gauntlets
for q, m, g in SIDES:
    r = lambda t, a, b=None: c.arm_ring(q, t, a, b or a); w = c.armw(q); U, L = c.UA, c.LA; along = lambda p, S0=m(c.SH), d=m(ARM_D): (p - S0).dot(d)
    c.loft([r(-.03, .125, .118), r(.13, .118, .112), r(.185, .100, .096), r(.215, .118, .112), r(U + .065, .100)], QUILT, n=8, caps=(False, False), tintfn=lambda p, n: mixt(QUILT_LO, QUILT, .55 + .5 * n.y)); c.skin(w)
    shoulder = lambda p, q=q: {"Chest": .45, f"UpperArm.{q}": .55}
    c.loft([r(-.01, .150, .14), r(.128, .166, .158), r(.150, .166, .158), r(.145, .115)], STEEL, "Iron", "plate", n=10, caps=(False, False), tintfn=lambda p, n, al=along: col(GOLD) if al(p) > .129 else col(STEEL)); c.skin(f"UpperArm.{q}")
    c.loft([r(-.125, .100), r(-.03, .185, .18), r(.050, .200, .192), r(.054, .213, .205), r(.082, .209, .201), r(.074, .14)], BRONZE, "Iron", "plate", n=10, caps=(True, False), tintfn=lambda p, n, al=along: col(GOLD) if al(p) > .0505 else mixt(BRONZE_LO, BRONZE, .6 + .6 * n.y)); c.skin(shoulder)
    M.lathe([(.040, 0), (.030, .022), (0, .030)], c.arm_at(q, -.005, (0, .184)), 6, "Iron", "steel", col(GOLD), r=(g * 48, 0, 0), caps=False, dens=D, jitter=0); c.skin(shoulder)
    W = U + L; lw = c.limb(f"LowerArm.{q}", f"Hand.{q}", m(c.WR), m(ARM_D), .03)
    c.loft([r(U + .045, .092), r(U + .050, .124), r(U + .080, .126), r(U + .084, .110), r(W - .060, .106), r(W - .030, .110), r(W + .02, .078, .066)], BRONZE, "Iron", "plate", n=9, caps=(False, False),
           tintfn=lambda p, n, al=along: col(GOLD) if U + .047 < al(p) < U + .082 or W - .060 < al(p) < W - .031 else col(STEEL)); c.skin(lw)
    fist(q, m)

# ------------------------------------------------ cape, fur mantle
VS = (0, .22, .46, .70, .90, 1.)
def cape(u, v):
    v = VS[int(round(v * 5))]; a = math.radians(74 - 148 * u); k = v ** .62; f = .030 * v * math.cos(u * math.pi * 8) * abs(2 * u - 1)
    y = 1.045 - .60 * v - .016 * v * math.cos(u * math.pi * 8); return V3(-.02 - (.225 + .135 * k + f) * math.cos(a), y, (.290 + .145 * k + f) * math.sin(a))
capew = c.chain(("Cape2", .72, .12), ("Cape", .97, .07), ("Chest", 0, 1))
c.cloth(cape, 8, 5, CRIMSON, t=.016, tintfn=lambda p, n: col(GOLD) if p.y < .49 else mixt(WINE, CRIMSON, .15 + (p.y - .44) * 1.8 + .25 * abs(n.x))); c.skin(capew)
def crest(z, y, o=.012):                                        # point on the back of the cape
    a = math.asin(max(-1, min(1, z / (.290 + .145 * ((1.045 - y) / .6) ** .62)))); k = ((1.045 - y) / .6) ** .62; return V3(-.02 - (.225 + .135 * k + .006) * math.cos(a) - o, y, z)
def flat(pts, tint): leaf([crest(*p) for p in pts], V3(-1, 0, 0), tint)
def strip_(a, b, w, tint=GOLD, y0=.755):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); q = Vector((-d.y, d.x)) * w; k = a.lerp(b, .5)
    for u, v in ((a, k), (k, b)): flat([(p.x, p.y + y0) for p in (u - q, v - q, v + q, u + q)], tint)
for g in (1, -1): strip_((-.095 * g, -.105), (.070 * g, .075), .014)
strip_((.028, .105), (.115, .028), .028); strip_((-.125, .020), (-.082, .088), .014); strip_((-.082, .088), (-.010, .120), .014); c.skin(capew)
fur = lambda p, n: tuple(q * (1.0 if int((math.atan2(p.z, p.x) / math.pi * 9 + 36)) % 2 else .86) for q in mixt("8a5a3a", "eec998", ss((p.y - .955) / .13)))
c.stack([(.945, -.025, .245, .315), (.985, -.025, .292, .365), (1.055, -.02, .272, .330), (1.115, -.01, .19, .22)], "f2e4cb", strip="beam", axis=1, n=20, caps=(False, False), sharp=80, tintfn=fur,
        mod=lambda j, a: 1 + (.10, .10, .06, .03)[j] * (1 if int(round(a / (2 * math.pi) * 20 - .5)) % 2 else -1) - .26 * ss((math.cos(a) - .45) / .3) * (j < 3)); c.skin("Chest")

# ------------------------------------------------ head
HC = V3(.03, c.head + .155, 0); hy = HC.y
c.stack([(hy - .08, .035, .200, .206), (hy + .05, .03, .202, .206), (hy + .12, .025, .180, .19)], SKIN, n=12, caps=(False, False))
c.ball(V3(.272, hy - .032, 0), (.125, .108, .135), "de8566", n=8, rows=5)
for q, m, g in SIDES:
    c.ball(m(V3(.222, hy + .012, .090)), (.030, .096, .074), "3a2a2c", n=7, rows=3, r=(0, g * -22, 0)); c.ball(m(V3(.2385, hy + .034, .090)) + V3(0, 0, .012), (.012, .032, .027), "white", n=6, rows=3)
    c.loft([(m(V3(.243, hy + .080, .016)), .022, .024, UP, FRONT), (m(V3(.260, hy + .104, .072)), .042, .036, UP, FRONT), (m(V3(.232, hy + .094, .142)), .036, .030, UP, FRONT), (m(V3(.176, hy + .024, .212)), .008, .010, UP, FRONT)], "fff6e2", strip="beam", n=5)   # drooping brow
    c.ball(m(V3(.176, hy - .046, .118)), (.066, .076, .100), "f09674", n=8, rows=4)
    c.loft([(m(V3(.268, hy - .076, .004)), .040, .040, UP, FRONT), (m(V3(.290, hy - .092, .064)), .058, .050, UP, FRONT), (m(V3(.268, hy - .128, .136)), .050, .044, UP, FRONT), (m(V3(.222, hy - .160, .200)), .030, .030, UP, FRONT), (m(V3(.206, hy - .128, .256)), .006, .008, UP, FRONT)], "fff6e2", strip="beam", n=6, caps=(False, True), tintfn=lambda p, n: mixt(SNOW_LO, "fff6e2", .6 + .6 * n.y))
c.stack([(hy - .17, -.015, .17, .185), (hy - .08, -.014, .216, .236), (hy + .10, -.012, .212, .222)], SNOW_LO, strip="beam", axis=1, n=12, caps=(False, False), mod=lambda j, a: .88 if math.cos(a) > .5 else 1); c.skin("Head")
def bw(p):
    t = ss((1.16 - p.y) / .16) * ss((p.x - .02) / .12); return {k: v for k, v in (("Head", 1 - t), ("Beard", t)) if v > .001}
LOCK = lambda p, n: tuple(q * (1.0 if int((math.atan2(p.z, p.x - .1) / math.pi * 8 + 32)) % 2 else .87) for q in mixt("c2ab98", SNOW, .25 + ss((p.y - .86) / .22)))
BR = [(hy - .02, .034, .172, .205), (hy - .09, .055, .200, .250), (hy - .19, .092, .206, .262), (hy - .28, .130, .186, .240), (hy - .355, .160, .145, .182), (hy - .42, .185, .07, .085)]
c.loft([(V3(cx, y, 0), rx, rz, V3(1, (-.40, -.25, -.08, 0, 0, 0, 0)[i], 0), SIDE) for i, (y, cx, rx, rz) in enumerate(BR)], SNOW, strip="beam", axis=1, n=16, caps=(False, True), sharp=80, tintfn=LOCK,
       mod=lambda j, a: 1 + (.055 if j > 1 else .02) * (1 if int(round(a / (2 * math.pi) * 16 - .5)) % 2 else -1)); c.skin(bw)
for q, m, g in SIDES:                                             # braids: alternating plaits, three gold rings, brush end
    P = [V3(.225, .985, .108), V3(.258, .945, .116), V3(.272, .905, .100), V3(.281, .865, .122), V3(.286, .825, .102), V3(.290, .785, .114)]
    pale = lambda p, n: mixt("c9b3a4", "fff6e2", .55 + .5 * n.x + .25 * n.y)
    c.tube([m(p) for p in P], [.058, .070, .048, .066, .046, .040], SNOW, n=7, squash=.84, strip="beam", caps=(False, False), tintfn=pale)
    c.tube([m(V3(.292, y, .113)) for y in (.768, .728, .685)], [.032, .050, .005], SNOW, n=7, squash=.84, strip="beam", caps=(False, False), tintfn=pale)
    hoop(m(V3(.290, .772, .113)), .050, .020, .016); hoop(m(V3(.264, .925, .108)), .068, .015, .012, ax=(-.25, 1, 0))
    c.skin(lambda p, q=q: (lambda t: {k: v for k, v in (("Beard", 1 - t), (f"Braid{q}", t)) if v > .001})(ss((.985 - p.y) / .06)))

# ------------------------------------------------ helmet, horns, lanterns
H0 = M.base; M.base = Matrix.Translation(V3(.005, hy + .088, 0)) @ rot((0, 0, 5))
def helm(prof, tint, strip="plate", n=14, fr=0, **k): c.loft([(V3(.012 + fr * max(0, r - .235), y, 0), r * 1.03 + fr * max(0, r - .235), r, FRONT, SIDE) for r, y in prof], tint, "Iron", strip, n=n, caps=(False, False), sharp=50, **k)
helm([(.272, -.022), (.278, .000), (.250, .020)], GOLD, "steel", fr=.9)
helm([(.248, .010), (.247, .058)], GOLD, "steel")
helm([(.241, .05), (.232, .115), (.196, .172), (.120, .212), (.0, .224)], BRONZE, tintfn=lambda p, n: mixt(BRONZE_LO, BRONZE, .4 + .8 * n.y))
ridge = [(.262, .040), (.246, .135), (.165, .215), (.012, .248), (-.145, .215), (-.232, .110), (-.242, .040)]
c.loft([(V3(x, y, 0), .024, .034, Vector((x * .9, y - .05, 0)).normalized(), SIDE) for x, y in ridge], GOLD, "Iron", "steel", n=4, power=1)
M.lathe([(.050, 0), (.044, .020), (.026, .024), (0, .034)], (.258, .085, 0), 6, "Iron", "steel", col(GOLD), r=(0, 0, -84), caps=False, dens=D, jitter=0); M.base = H0; c.skin("Head")
HORN = [(.045, 1.478, .120), (-.045, 1.470, .240), (-.165, 1.482, .300), (-.230, 1.545, .322), (-.230, 1.622, .330), (-.170, 1.678, .330), (-.080, 1.700, .327), (.010, 1.698, .320), (.095, 1.685, .310), (.165, 1.665, .300)]
HR = [.084, .098, .097, .088, .077, .064, .050, .037, .025, .014]
for q, m, g in SIDES:
    pts, rad = [], []
    for i, (p, r) in enumerate(zip(HORN, HR)):
        pts.append(m(V3(*p))); rad.append(r)
        if i < 5: pts.append(m(V3(*p).lerp(V3(*HORN[i + 1]), .55))); rad.append((r + HR[i + 1]) / 2 * .84)
    def bone(p, n, pts=pts):                                        # dark in the grooves, burnt toward the tip
        k = min(range(len(pts)), key=lambda i: (pts[i] - p).length); return dim(mixt(IVORY, "7a4c30", ss((k - 8) / 6)), .82 if k % 2 and k < 10 else 1)
    c.tube(pts, rad, IVORY, n=7, strip="plain", caps=(False, True), tintfn=bone, sharp=80)
    hoop(m(V3(-.012, 1.473, .200)), .104, .024, .020, ax=m(V3(-.6, -.05, .8)), n=9); c.skin("Head")
    h = m(HOOK); B = f"Lamp{q}"
    M.rod(h + V3(0, .012, 0), h + V3(0, -.034, 0), .009, 4, tint=col(GOLD), caps=False)
    M.lathe([(.016, 0), (.022, -.014), (.064, -.034), (.056, -.048)], h + V3(0, -.024, 0), 6, "Iron", "steel", col(GOLD), dens=D, jitter=0, caps=False)
    M.lathe([(.042, 0), (.050, -.038), (.042, -.078)], h + V3(0, -.070, 0), 6, "Lamp", "glow", "glow", caps=False)
    M.lathe([(.046, 0), (.062, -.012), (0, -.036)], h + V3(0, -.146, 0), 6, "Iron", "steel", col(GOLD), dens=D, jitter=0, caps=False)
    for k in range(3): a = 2 * math.pi * k / 3; o = V3(math.cos(a) * .054, 0, math.sin(a) * .054); M.rod(h + o + V3(0, -.064, 0), h + o + V3(0, -.154, 0), .006, 3, tint=col(BRONZE_LO), caps=False)
    c.skin(B)
c.lamp = V3(HOOK.x + .10, 1.55, HOOK.z); c.lamp_bone = "Head"

# ------------------------------------------------ war-pick
A, B, GO = col("5a4b4c"), col("dfe4e8"), col(GOLD)
c.loft([(kp(x, o), a, b, STRIKE, THICK) for x, o, a, b in ((HL0 + .01, .002, .022, .020), (0, -.003, .022, .021), (.20, .002, .024, .021), (HL1 + .055, 0, .030, .024))], "7d4a2c", strip="beam", n=6, node=K)
c.loft([(kp(x, .002), a, a, STRIKE, THICK) for x, a in ((HL0 - .030, .014), (HL0 - .018, .034), (HL0 + .008, .036), (HL0 + .020, .024))], GOLD, "Iron", "steel", n=6, node=K)
for x in (.20,): c.loft([(kp(x + d, .001), .029, .027, STRIKE, THICK) for d in (-.014, .014)], GOLD, "Iron", "steel", n=8, node=K)
c.loft([(kp(x, 0), a, a * .95, STRIKE, THICK) for x, a in ((HL1 - .085, .034), (HL1 - .075, .052), (HL1 + .042, .052), (HL1 + .065, .020))], GOLD, "Iron", "steel", n=8, node=K, power=4)
arc = lambda q: kp(HL1 - .010 - .30 * q * q, q)
c.loft([(arc(q), a, b, FRONT, THICK) for q, a, b in ((-.225, .050, .050), (-.215, .062, .060), (-.165, .062, .060), (-.155, .046, .044), (.0, .046, .043), (.14, .040, .036), (.225, .024, .021), (SPIKE, .004, .004))], A, "Iron", "plate", n=8, node=K, power=3.4,
       tintfn=lambda p, n: B if (p - GRIP0).dot(STRIKE) > .172 or (p - GRIP0).dot(STRIKE) < -.156 else A)
for u, v in ((.055, .165), (-.150, -.055)): c.loft([(arc(u + (v - u) * k), w, b, FRONT, THICK) for k, w, b in ((0, .010, .047), (.5, .017, .0445), (1, .008, .040))], GOLD, "Iron", "steel", n=6, node=K, power=3)


# ------------------------------------------------ personal clips
def idle_(c, t):
    """Both hands on the planted war-pick; a slow proud breath, then the left hand strokes the beard twice."""
    b = S(t * 2, -.25); w = S(t); up = track([(0, 0, "s"), (.36, 0, "s"), (.47, 1, "s"), (.80, 1, "s"), (.92, 0, "s"), (1, 0, "s")], t)
    st = track([(0, 0, "s"), (.47, 0, "s"), (.60, 1, "s"), (.66, 0, "s"), (.79, 1, "s"), (.92, 1, "s"), (1, 0, "s")], t); look = track([(0, 0, "s"), (.10, .2, "s"), (.20, 1, "s"), (.34, 1, "s"), (.46, 0, "s"), (1, 0, "s")], t)
    p = Pose(c).body((-.01, -.014 + .004 * b, .008 * w), (0, 0, 0), (.6 * w, 0, 1 + 1.2 * b), (0, 2 * up, 1.5 + 2.4 * b), (0, look * -8, 0), (2 * up, look * -20 + 6 * up, 1 + 1.5 * b - 5 * up))
    p.leg("R", .02, z=.05, toe=-20).leg("L", .0, z=.05, toe=20); X = .435; p.lay(V3(X, .494, 0), V3(0, -1, 0), V3(1, 0, 0))
    p.hand("R", V3(X - .01, .775, .015), V3(.15, 0, -1), V3(1, -.35, .15), pole=(-.6, .05, 1))
    a = V3(X - .005, .865, -.005); s0, s1 = V3(.350, 1.02, -.06), V3(.375, .85, -.09); g = a.lerp(s0.lerp(s1, st), up) + V3(.05, .02, -.06) * math.sin(math.pi * up)
    return p.hand("L", g, V3(.15, 0, 1).lerp(V3(.1, .75, .75), up), V3(1, -.35, -.15).lerp(V3(.65, .1, .7), up), pole=(-.5, .0, -1))


def celebrate_(c, t):
    """Roar: a deep wind-up, the war-pick thrust high, one small heavy hop and a shaking fist."""
    dy = c.dy; r = track([(0, 0, "s"), (.18, -1, "s"), (.40, 1, "o"), (.78, 1, "s"), (1, 0, "s")], t); hop = track([(0, 0, "s"), (.20, -.075, "s"), (.32, 0, "i"), (.42, .060, "o"), (.52, 0, "i"), (.59, -.050, "o"), (.72, -.01, "s"), (1, 0, "s")], t); air = max(0, hop); sh = S(t * 6) * max(0, r) * .012; k = max(0, r)
    p = Pose(c).body((0, hop - .02, 0), (0, -10, 1 * r), (0, 0, 3 + 4 * r), (0, 0, 3 + 5 * r), (0, 0, 2 * r), (0, -10, 3 + 9 * r + sh * 90)); f = -min(20, air * 260)
    p.leg("R", .03, f, air * .93, z=.075, toe=-16).leg("L", .0, f, air * .93, z=.075, toe=16)
    p.pick(V3(.12 - .08 * k, 1.20 + dy + .16 * r * (1 if r > 0 else 1.6) + hop * .9, .47), V3(.22 - .12 * k, 1, .16), V3(1, -.2, .1), poleR=(.1, -.6, .9))
    return p.hand("L", V3(.30, .93 + dy + .10 * r + hop + sh, -.44), V3(.15, 1, .15), V3(.3, .5, -.2), pole=(-.4, -.9, -.6))


def unload_(c, t):
    """The shared clip with the lump set down closer in, within reach of a taller man."""
    dy = c.dy; keys = [(0, (.36, .74, .05), "s"), (.14, (.46, .84, 0), "s"), (.22, (.47, .78, 0), "s"), (.38, (.33, .95, .02), "s"), (.60, (.31, .27, .20), "s"), (.68, (.31, .25, .20), "s"), (.82, (.33, .55, .14), "s"), (1, (.36, .74, .05), "s")]
    def haul(t, h):
        op = track([(0, .06, "s"), (.12, .07, "s"), (.20, 0, "s"), (.62, 0, "s"), (.70, .07, "o"), (1, .06, "s")], t)
        if t < .20: return V3(.50, .75, 0), op, ss((t - .06) / .10)
        if t < .64: return h + V3(.02, -.02, 0), op, 1
        return V3(.33, .13, .22), op, 1 - ss((t - .74) / .14)
    return heave(c, keys, haul, t, [(0, 0, "s"), (.40, 0, "s"), (.60, -24, "s"), (.68, -24, "s"), (.90, 0, "s"), (1, 0, "s")])


def rest_(c, t):
    """Sits heavily, hands on knees, nods off into his beard and wakes with a start."""
    b = S(t * 2); nod = track([(0, 0, "s"), (.45, .75, "s"), (.60, 1, "s"), (.66, -.15, "o"), (.74, .05, "s"), (1, 0, "s")], t)
    p = Pose(c).body((-.14, -.25, 0), (0, -4, 8), (0, 0, -4 + 1 * b), (0, 0, -5 + 1.6 * b), (0, -4, -3 - 5 * nod), (2 * nod, -6, -1 - 11 * nod - b))
    p.leg("R", .225, 0, z=.06, toe=-16, knee=(.3, 1, .15)).leg("L", .20, 0, z=.06, toe=18, knee=(.3, 1, -.15))
    for q, g in (("R", 1), ("L", -1)): J = p.T[f"UpperLeg.{q}"] @ (c.KNEE if q == "R" else mir(c.KNEE)); p.hand(q, J + V3(.10, .125, g * .01), V3(0, .15, -g), V3(.9, -.45, 0), pole=(-.3, -.5, g * .8))
    return p.lay(V3(.12, .062, .50), V3(1, 0, .12), V3(-.12, .02, 1))


c.custom.update(Idle=idle_, Celebrate=celebrate_, Unload=unload_, Rest=rest_)
if os.environ.get("TRIS"):
    for part, w in zip(M.parts + K.parts, c.W + [[{}]] * 99): print("PART", part.name, sum(len(f.vertices) - 2 for f in part.data.polygons), next(iter(w[0]), "K"))
c.finish()
