"""Uncommon miner: the Trail Scout. Lean, quick and curious; long auburn braid, rope coil across the body, mustard headscarf with goggles.

Shared rig, clips and export: crew.py. Everything here is bespoke dressing plus a personal Idle, Celebrate and Rest.
"""
from crew import *

MUST, MOSS, TEAL, HAIR, TAN, SKIN = col("ffbe3a"), col("74883c"), col("23938c"), col("a8431d"), col("c79c62"), col("f2b88f")
CREAM, SOCK, BOOT, SOLE, ROPE, BRASS = col("f5dfb0"), col("f3dca6"), col("80482a"), col("4a2c20"), col("e2ad5c"), col("e0b04c")
B0, B1, B2 = V3(-.245, 1.185, 0), V3(-.372, .955, -.01), V3(-.372, .68, -.01)
c = Crew("uncommon", 57, hip=.54, torso=.47, shz=.205, hz=.104, pack=-.10, arm=1.07, style=dict(bob=1.3, sway=.8),
         extra=[("Braid1", "Head", B0, B1, .8, 38), ("Braid2", "Braid1", B1, B2, .55, 42), ("Tails", "Head", V3(-.195, 1.29, 0), V3(-.33, 1.24, 0), 1.1, 40)])
M = c.M; HC = V3(.03, c.head + .155, 0); HS = V3(.375, .395, .375)


def hd(deg, y, off=0.):
    """Point on the head ball: 0 deg is the front, +90 her right, y relative to the head centre."""
    r = math.sqrt(max(.02, 1 - (y / (HS.y / 2)) ** 2)) * HS.x / 2 * jaw(y) + off; a = math.radians(deg); return HC + V3(r * math.cos(a), y, r * math.sin(a))
def jaw(y): return 1 - .20 * ss((-.02 - y) / .17)                       # cheeks taper to a small chin
def out(d):
    """Open patches get an arbitrary winding from the mesher: turn the last part to face direction d."""
    me = M.parts[-1].data
    if (CI.to_3x3() @ me.polygons[0].normal).dot(d) < 0: me.flip_normals()
def prune(o, hidden):
    """Drop faces that other parts always cover. hidden(centre in game space) -> bool."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if hidden(CI @ f.calc_center_median())], context="FACES_ONLY"); bm.to_mesh(o.data); bm.free()
def flecks(pts, r, tint, nrm, w="Head", n=4):
    """Tiny flat painted marks (freckles, dots, stitches)."""
    for p in pts:
        d = nrm(p).normalized(); u = d.cross(UP).normalized(); v = u.cross(d); q = [p + (u * math.cos(2 * math.pi * i / n + .4) + v * math.sin(2 * math.pi * i / n + .4)) * r for i in range(n)]
        M.poly(q[::-1], [tuple(range(n))], "Timber", "plain", col(tint), dens=D, jitter=0); out(M.base.to_3x3() @ d)
    c.skin(w)


# --- Torso: cream shirt, open moss jacket, breeches ---------------------------------------------------------
c.torso([(.44, 0, .09, .115), (.49, 0, .160, .188), (.56, 0, .180, .205), (.635, .006, .158, .176), (.72, .014, .158, .172), (.82, .018, .166, .182), (.90, .010, .152, .182), (.965, -.002, .120, .165), (1.05, .008, .056, .060)],
        lower=TAN, upper=CREAM, split=3, n=12)
prune(M.parts[1], lambda p: .70 < p.y < .93 and p.x < .06)
cols = (34, 64, 100, 140, 180, 220, 260, 296, 326)
def jk(cn, n): return tuple(q * (.80 + .30 * ss((cn.y - .64) / .30)) for q in MOSS) if cn.y > .685 else dim(MOSS, .56)
bm_rows = ((.652, 34, .044), (.688, 34, .034), (.80, 37, .022), (.89, 41, .022), (.965, 52, .020))
def coat():
    bm = bmesh.new(); R = []
    for y, w, o in bm_rows:
        R.append([bm.verts.new(c.on(y, w + (360 - 2 * w) * (a - 34) / 292, o)) for a in cols])
    R = [[bm.verts.new(c.on(.662, q, -.004)) for q in cols]] + R
    for A, B in zip(R, R[1:]):
        for i in range(len(cols) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    for e in (0, -1):          # front edges fold in to the shirt
        P = [bm.verts.new(c.on(y, w if e == 0 else 360 - w, -.006)) for y, w, o in bm_rows]
        for k in range(4): q = (R[k + 1][e], R[k + 2][e], P[k + 1], P[k]); bm.faces.new(q if e == 0 else q[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); f = max(bm.faces, key=lambda f: f.calc_center_median().z)
    if f.normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    M.mesh(bm, "Timber", "cloth", MOSS, dens=D, jitter=0, sharp=55, tintfn=jk, label="coat"); c.skin(c.TW)
coat()

for s in (1, -1):                                                                                                               # lapels
    c.shell([[(.80, s * 36), (.80, s * 52)], [(.875, s * 30), (.885, s * 60)], [(.95, s * 46), (.955, s * 78)]], dim(MOSS, 1.32), t=.028)
flecks([c.on(y, 2, .006) for y in (.72, .775, .83)], .011, "leather", lambda p: FRONT, "Spine", 5)                                  # shirt buttons

# --- Belt, compass, satchel with rolled maps ------------------------------------------------------------------
c.stack([(y, c.at(y)[0], c.at(y)[1] + o, c.at(y)[2] + o) for y, o in ((.564, .020), (.612, .026), (.619, .004))], "leather", n=12, caps=(False, False)); c.skin(c.TW)
M.box((.026, .066, .074), c.on(.592, 0, .028), "Iron", "steel", BRASS, bevel=0); M.box((.03, .036, .040), c.on(.592, 0, .029), "Timber", "plain", "leather_dark", bevel=0)
p = c.on(.545, 38, .040); M.cyl(.046, .024, p, n=8, tint=BRASS, r=(0, -38, -90))
flecks([c.on(.545, 38, .054)], .035, "white", lambda p: ang(0) * math.cos(math.radians(38)) + SIDE * math.sin(math.radians(38)), "Hips", 8)
M.box((.006, .052, .011), c.on(.545, 38, .057), "Timber", "plain", "red", r=(35, -38, 0), bevel=0); c.skin("Hips")
A = 146; R_ = (0, -A, 0); P = lambda y, o, sd=0: c.on(y, A, o) + rot(R_).to_3x3() @ V3(0, 0, sd)
M.box((.105, .155, .185), P(.525, .055), "Timber", "plain", "leather", r=R_, bevel=.022, taper=(.86, .94), dens=D)
M.box((.125, .075, .200), P(.583, .056), "Timber", "plain", dim("leather", 1.28), r=R_, bevel=0, dens=D)
M.box((.02, .10, .032), P(.535, .117), "Timber", "plain", "leather_dark", r=R_, bevel=0); M.box((.014, .032, .042), P(.535, .125), "Iron", "steel", BRASS, r=R_, bevel=0)
for sd, top, band, rad in ((-.056, .815, TEAL, .030), (.002, .87, col("red"), .033), (.058, .785, MUST, .028)):
    a, b = P(.60, .045, sd), P(top, .070, sd * 1.5); d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); pt = lambda k: a + (b - a) * k
    c.loft([(pt(k), rad, rad, u, v) for k in (0, 1)] + [(pt(.96), rad * .6, rad * .6, u, v)], col("f0cd8c"), n=6, caps=(False, True))
    c.loft([(pt(k), rad * 1.12, rad * 1.12, u, v) for k in (.68, .84)], band, n=6, caps=(False, False))
c.skin("Hips")

# --- Rope coil: over her left shoulder, bulk on the camera-side hip -------------------------------------------
def rope(lo, hi, off, ph=0., rad=.031, seg=20):
    """Twisted cord: triangular section, ridge outward, inner face dropped, strands painted as a herringbone."""
    pts = []
    for i in range(seg):
        a = 360 * i / seg; k = (1 + math.sin(math.radians(a + ph))) / 2; y = hi + (lo - hi) * k ** .92; pts.append(c.on(min(y, 1.0), a, off + .012 * k) + UP * max(0, y - 1.0))
    R = []; cen = sum(pts, V3(0, 0, 0)) / seg
    for i in range(seg + 1):
        d = (pts[(i + 1) % seg] - pts[i - 1]).normalized(); u = pts[i % seg] - V3(0, cen.y + (pts[i % seg].y - cen.y) * .55, 0); u = (u - d * u.dot(d)).normalized(); R.append((pts[i % seg], rad, rad, -u, d.cross(-u)))
    cnt = [0]
    def tw(cn, n): k = cnt[0] // 4; cnt[0] += 1; return ROPE if (k // 3 + k % 3) % 2 else dim(ROPE, .52)
    c.loft(R, ROPE, n=3, caps=(False, False), sharp=180, tintfn=tw); o = M.parts[-1]; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index % 3 == 2], context="FACES_ONLY"); bm.to_mesh(o.data); bm.free(); c.skin(c.TW); return pts
S1, S2, S3 = rope(.500, 1.036, .054, -5), rope(.556, 1.054, .072, 0), rope(.612, 1.030, .056, 6)
for i in (2, 9, 16):                                                                                                                # leather whippings
    Q = [q[i] for q in (S1, S2, S3)]; m = sum(Q, V3(0, 0, 0)) / 3 + (Q[1] - (Q[0] + Q[2]) / 2) * .1; d = (S2[i + 1] - S2[i - 1]).normalized(); w = Q[2] - Q[0]; w = (w - d * w.dot(d)); h = w.length / 2; w.normalize()
    c.loft([(m + d * t, h + .032, .046, w, d.cross(w)) for t in (-.024, .024)], "leather_dark" if i != 2 else TEAL, n=8, power=2.8, caps=(False, False)); c.skin(c.TW)

# --- Legs: breeches, thick socks, tall laced boots ------------------------------------------------------------
for q, m in (("R", lambda v: v), ("L", mir)):
    z, H, KY = c.ANK.z, c.hip, c.KNEE.y; F_ = f"Foot.{q}"; low = c.limb(F_, f"LowerLeg.{q}", V3(0, .15, 0), UP, .04)
    def lw(p, q=q):
        a = ss((p.y - (H - .08)) / .12); k = ss((KY + .055 - p.y) / .11); return {b: w for b, w in (("Hips", a * .85), (f"UpperLeg.{q}", (1 - a * .85) * (1 - k)), (f"LowerLeg.{q}", (1 - a * .85) * k)) if w > .001}
    c.loft([(m(V3(x, y, z + dz)), a, b, FRONT, SIDE) for y, x, dz, a, b in ((H + .02, 0, -.020, .108, .098), (H - .08, .004, -.006, .110, .100), (KY + .055, .010, 0, .100, .094), (KY, .014, 0, .102, .096), (.262, .006, 0, .088, .084))], TAN, n=8, caps=(False, False)); c.skin(lw)
    c.loft([(m(V3(.002, y, z)), a, a * .96, FRONT, SIDE) for y, a in ((.222, .094), (.226, .106), (.243, .107), (.290, .101), (.296, .084))], SOCK, n=8, caps=(False, False), strip="cloth", tintfn=lambda cn, n: TEAL if cn.y < .24 else SOCK); c.skin(f"LowerLeg.{q}")
    c.loft([(m(V3(-.008, y, z)), a, b, FRONT, SIDE) for y, a, b in ((.05, .088, .079), (.13, .080, .074), (.235, .089, .083))], BOOT, n=8, caps=(False, False)); c.skin(low); c.boot(q, BOOT, SOLE, .90)
    for y in (.125, .152, .179, .206):                                                                                          # lace crosses on the shin
        A = [m(V3(-.006 + .089 * math.cos(a), y + o, z + .086 * math.sin(a))) for a in (-.55, 0, .55) for o in (0, .011)]; F = [(0, 1, 3, 2), (2, 3, 5, 4)]
        M.poly(A, F if q == "L" else [f[::-1] for f in F], "Timber", "plain", CREAM, dens=D, jitter=0); out(FRONT)
    c.skin(low)
A = [V3(.011 + r * math.cos(a), y, c.KNEE.z - .004 + r * .95 * math.sin(a)) for a in (-.48, 0, .48) for y, r in ((.330, .1075), (.408, .1085))]                  # knee patch
M.poly(A, [(0, 1, 3, 2), (2, 3, 5, 4)], "Timber", "cloth", dim("leather", 1.5), dens=D, jitter=0); out(FRONT); c.skin(lambda p: lw(p, "R"))

# --- Arms: rolled moss sleeves, cream lining, fingerless gloves ----------------------------------------------
GL = dim("leather", 1.05)
def fist(s, q, tint=None, cuff=True, k=1.):
    """Fingerless glove: slim cuff and palm, two-tone wrapped fingers with bare ends."""
    m = (lambda v: v) if q == "R" else mir; d = m(ARM_D); v = d.cross(FRONT).normalized(); W0 = m(s.WR); G0 = W0 + d * HAND; inn = v if v.y < 0 else -v
    s.loft([(W0 + d * t, a, b, FRONT, v) for t, a, b in ((-.075, .072, .070), (-.045, .062, .060), (.02, .056, .046))], GL, n=8, caps=(True, False)); s.skin(s.limb(f"LowerArm.{q}", f"Hand.{q}", W0, d, .03))
    s.loft([(G0 + d * t - inn * .010, a, b, FRONT, v) for t, a, b in ((-.062, .066, .042), (.052, .070, .046))], GL, n=8, power=2.6)
    for i in range(4):
        e = G0 + FRONT * (-.054 + .036 * i); w = .0275 if i in (1, 2) else .0255
        s.loft([(e + d * .030 - inn * .032, w, .032, FRONT, v), (e + d * .064 + inn * .004, w, .032, FRONT, (v + d * .5).normalized()), (e + d * .036 + inn * .048, w * .95, .027, FRONT, d), (e - d * .012 + inn * .046, w * .85, .016, FRONT, d)], SKIN, n=4, caps=(False, False), sharp=85,
               tintfn=lambda cn, n, G0=G0, d=d, inn=inn: GL if (cn - G0).dot(inn) < .0 else (SKIN if i % 2 else dim(SKIN, .84)))
    s.loft([(G0 + FRONT * .045 - d * .045, .026, .026, d, v), (G0 + FRONT * .090 - d * .028 + inn * .020, .026, .024, d, v), (G0 + FRONT * .092 + d * .006 + inn * .040, .016, .015, d, v)], SKIN, n=5, tintfn=lambda cn, n, G0=G0: GL if (cn - G0).x < .072 else SKIN); s.skin(f"Hand.{q}")
Crew.fist = fist
for q, m in (("R", lambda v: v), ("L", mir)):
    U = c.UA; rr = lambda t, a: c.arm_ring(q, t, a, a * .95); w = c.armw(q)
    c.loft([rr(-.095, .060), rr(-.045, .088), rr(.045, .092), rr(U - .03, .074)], MOSS, n=8, caps=(True, False), strip="cloth", tintfn=lambda cn, n: dim(MOSS, .82 + .30 * ss((cn.y - .78) / .2))); c.skin(w)
    c.loft([rr(U - .052, .072), rr(U - .046, .088), rr(U + .006, .090), rr(U + .012, .052)], dim(MOSS, 1.4), n=8, caps=(False, False)); c.skin(c.limb(f"UpperArm.{q}", f"LowerArm.{q}", m(c.EL) + m(ARM_D) * .02, m(ARM_D), .09))
    c.loft([rr(U - .03, .062), rr(U + .06, .064), rr(U + .17, .050)], SKIN, n=8, caps=(False, False)); c.skin(w); c.fist(q)

# --- Teal neckerchief, knotted at the front ---------------------------------------------------------------------
c.stack([(.945, .000, .150, .166), (.985, .000, .152, .160), (1.035, .008, .108, .112), (1.050, .008, .088, .090)], TEAL, n=10, caps=(False, False), mod=lambda j, a: 1 + (.04 if j < 3 else 0) * math.sin(a * 5), tintfn=lambda cn, n: dim(TEAL, .8 + .4 * ss((cn.y - .94) / .08)))
c.ball((.158, .972, .03), (.055, .050, .060), dim(TEAL, 1.1), n=5, rows=3)
for dz, dy, dx in ((.085, -.085, .010), (.000, -.115, .012)):
    c.tube([(.160, .965, .03), (.180 + dx, .925, .03 + (dz - .03) * .5), (.178 + dx, .965 + dy, dz)], [.014, .030, .010], TEAL if dz else dim(TEAL, .86), n=4, squash=.4, up=SIDE)
c.skin("Chest")

# --- Head ---------------------------------------------------------------------------------------------------------
i0 = len(M.parts); c.ball(HC, HS, SKIN, n=12, rows=7)
for v in M.parts[i0].data.vertices:
    g = CI @ v.co; k = jaw(g.y - HC.y); g.x = HC.x + (g.x - HC.x) * k; g.z *= k; v.co = C @ g
prune(M.parts[i0], lambda p: p.y > HC.y + .13 or (p.x < HC.x - .03 and p.y > HC.y - .11))
for s in (1, -1):
    c.ball(HC + V3(-.012, -.012, s * .183), (.070, .098, .050), SKIN, n=5, rows=3, r=(0, s * 20, 0))
    c.ball(hd(s * 25, .008, -.001), (.028, .100, .064), "2a2230", n=8, rows=4, r=(0, s * -25, 0)); c.ball(hd(s * 36, -.058, -.010), (.050, .058, .074), "f39d7e", n=6, rows=3, r=(0, s * -36, 0))
flecks([hd(s * 25 + 3, .030, .0195) for s in (1, -1)], .0125, "white", lambda p: p - HC, n=5)
c.ball(hd(0, -.034, .006), (.060, .052, .062), "f5a27e", n=7, rows=4)
for s in (1, -1):
    c.tube([hd(s * 13, .092, .008), hd(s * 25, .104, .011), hd(s * 40, .088, .008)], [.006, .012, .004], dim(HAIR, .8), n=4, caps=(False, False), strip="beam")       # brows
    c.tube([hd(s * 24, .055, .010), hd(s * 35, .042, .012), hd(s * 46, .056, .022)], [.004, .009, .001], "2a2230", n=3, caps=(False, False))     # lashes
    flecks([hd(s * a, y, .022 if a > 26 else .010) for a, y in ((14, -.050), (21, -.064), (29, -.050), (37, -.044), (33, -.070))], .0075, "c56a42", lambda p: p - HC)
# open grin: dark mouth, teeth, tongue-red lower lip
G = lambda u, y, o: hd(u * 29, y + .021 * u * u, o)
U = [-1, -.6, -.2, .2, .6, 1]
def strip_(y0, y1, o, tint, us=U):
    a = [G(u, y0(u), o) for u in us]; b = [G(u, y1(u), o) for u in us]; n = len(us); M.poly(a + b, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], "Timber", "plain", col(tint), dens=D, jitter=0); out(FRONT)
strip_(lambda u: -.084, lambda u: -.086 - .036 * (1 - u * u), .015, col("7a2a2c")); strip_(lambda u: -.084, lambda u: -.084 - .016 * (1 - u * u), .0185, "white", U)
c.skin("Head")
# hair under the scarf: back mass, swept fringe, loose locks in front of the ears
c.loft([(HC + V3(-.030, y, 0), a, b, FRONT, SIDE) for y, a, b in ((-.130, .135, .140), (-.04, .184, .196), (.09, .180, .194))], HAIR, strip="beam", axis=1, n=12, caps=(True, False), mod=lambda j, a: .86 if math.cos(a) > .5 else 1)
def hh(cn, n): return tuple(q * (1.22 if n.y > .35 else .95) for q in HAIR)
for pts, rr in (([hd(-34, .150, .010), hd(-8, .142, .026), hd(24, .116, .030), hd(52, .055, .022)], [.030, .036, .030, .004]), ([hd(-26, .140, .010), hd(-46, .098, .026), hd(-62, .030, .020)], [.026, .030, .004]),
                ([hd(66, .085, .014), hd(70, .010, .026), hd(66, -.070, .020), hd(58, -.120, .024)], [.026, .029, .022, .004]), ([hd(-68, .085, .014), hd(-72, .0, .026), hd(-66, -.085, .022)], [.026, .029, .004])):
    c.tube(pts, rr, HAIR, n=5, strip="beam", tintfn=hh, caps=(False, False))
c.skin("Head")

# --- Mustard headscarf, goggles, clip lamp -----------------------------------------------------------------------
old = M.base; M.base = Matrix.Translation(HC + V3(-.006, .066, 0)) @ rot((0, 0, 18))
def sc(cn, n): return col("leather_dark") if (M.base.inverted() @ cn).y < .060 else tuple(min(1, q * (.80 + .30 * ss((cn.y - HC.y - .02) / .16))) for q in MUST)
c.stack([(-.004, 0, .188, .190), (-.008, 0, .213, .215), (.032, 0, .214, .216)], dim(MUST, .80), n=12, caps=(False, False))
c.stack([(.030, 0, .217, .219), (.066, -.006, .219, .219), (.069, -.008, .206, .206), (.122, -.022, .180, .180), (.160, -.036, .115, .118), (.180, -.045, .004, .004)], MUST, n=12, caps=(False, False), tintfn=sc, mod=lambda j, a: 1 + .035 * math.sin(a * 7) * 0)
c.skin("Head")
dots = [(.203, .084, a) for a in (75, 105, 135, -75, -105, -135)] + [(.175, .118, a) for a in (60, 120, 150, -60, -120, -150)] + [(.090, .158, a) for a in (30, 150, 270)]
flecks([V3(-.016 + (r + .003) * math.cos(math.radians(a)), y + .004, (r + .003) * math.sin(math.radians(a))) for r, y, a in dots], .0135, CREAM, lambda p: V3(p.x + .02, max(0, p.y - .03) * 1.6, p.z), n=5)
# goggles pushed up on the band
for s in (1, -1):
    fw = V3(.90, .30, s * .34).normalized(); u = (UP - fw * UP.dot(fw)).normalized(); v = fw.cross(u); g = V3(.196, .058, s * .072)
    c.loft([(g + fw * t, r, r, u, v) for t, r in ((-.010, .056), (.040, .062), (.046, .044), (.034, .040))], BRASS, "Iron", "steel", n=8, caps=(False, False))
    c.loft([(g + fw * t, r, r, u, v) for t, r in ((.034, .043), (.044, .022))], "8fe0dc", "Iron", "steel", n=8, caps=(False, True), tintfn=lambda cn, n: col("c8fff4") if n.y > .42 else col("5fc4c4"))
M.box((.030, .022, .035), (.232, .070, 0), "Iron", "steel", BRASS, bevel=0)
L0 = V3(.135, .062, .188); fw = V3(1, .05, .10).normalized(); u = (UP - fw * UP.dot(fw)).normalized(); v = fw.cross(u)                      # clip lamp on the camera side
M.box((.05, .05, .02), L0 + V3(-.02, 0, -.008), "Iron", "plate", "iron_dark", bevel=0)
c.loft([(L0 + V3(0, .012, .025) + fw * t, r, r, u, v) for t, r in ((-.030, .024), (.028, .034), (.040, .044), (.050, .036))], BRASS, "Iron", "steel", n=7, caps=(True, False))
c.loft([(L0 + V3(0, .012, .025) + fw * t, r, r, u, v) for t, r in ((.046, .037), (.060, .016))], "glow", "Lamp", "glow", n=7, caps=(False, True))
c.lamp = M.base @ (L0 + V3(0, .012, .025) + fw * .09); M.base = old; c.skin("Head")
# knot and flying tails at the back
c.ball((-.186, 1.283, 0), (.070, .062, .075), dim(MUST, .92), n=5, rows=3); c.skin("Head")
tw_ = lambda p: (lambda t: {k: v for k, v in (("Head", 1 - t), ("Tails", t)) if v > .001})(ss((-.195 - p.x) / .07))
for s, up_, ln in ((1, .035, .150), (-1, -.030, .125)):
    c.cloth(lambda u, v, s=s: V3(-.190 - ln * u - .008 * math.sin(v * 3.1), 1.285 + up_ * u * 1.6 - .070 * u * u + (v - .5) * (.022 + .072 * math.sin(min(1, u * 1.15) * 2.2)), s * (.012 + .070 * u) + .010 * math.sin(u * 5)), 3, 1, dim(MUST, 1.04 if s > 0 else .82), t=.010); c.skin(tw_)

# --- Braid: overlapping plaits on two spring bones ------------------------------------------------------------------
BP = [V3(-.135, 1.185, 0), V3(-.215, 1.205, 0), V3(-.290, 1.160, 0), V3(-.340, 1.075, 0), V3(-.365, .975, -.005), V3(-.375, .87, -.01), V3(-.374, .77, -.01), V3(-.370, .69, -.01)]
def bp(t):
    t *= len(BP) - 1; i = min(int(t), len(BP) - 2); k = t - i; P0, P1, P2, P3 = BP[max(0, i - 1)], BP[i], BP[i + 1], BP[min(len(BP) - 1, i + 2)]
    return .5 * (2 * P1 + (P2 - P0) * k + (2 * P0 - 5 * P1 + 4 * P2 - P3) * k * k + (3 * P1 - P0 - 3 * P2 + P3) * k ** 3)
def bw(p):
    a = ss((-.205 - p.x) / .09) if p.y > 1.05 else 1.; b = ss((1.03 - p.y) / .15); return {k: v for k, v in (("Head", 1 - a), ("Braid1", a * (1 - b)), ("Braid2", a * b)) if v > .001}
NB = 10
for i in range(NB):
    t = (i + .3) / NB; p = bp(t); d = (bp(min(1, t + .03)) - bp(max(0, t - .03))).normalized(); s = 1 if i % 2 else -1; w = (.066 + .014 * math.sin(math.pi * min(1, t * 1.25))) * (1 - .38 * max(0, t - .45) / .55)
    ax = (d + SIDE * -s * .62).normalized(); o = p + SIDE * s * w * .36; out = d.cross(SIDE).normalized()
    c.loft([(o + ax * w * k, w * r, w * r * .92, out, ax.cross(out)) for k, r in ((-1.1, .10), (-.45, .92), (.40, .96), (1.15, .10))], HAIR, strip="beam", n=6, caps=(False, False), tintfn=lambda cn, n, s=s, o=o: tuple(q * (1.20 if (cn - o).dot(UP) > .01 else .84) * (1.05 if s > 0 else .95) for q in HAIR))
c.loft([(V3(-.370, y, -.01), r, r, FRONT, SIDE) for y, r in ((.712, .038), (.700, .049), (.670, .046))], TEAL, n=6, caps=(True, True))
c.loft([(V3(x, y, -.01), r, r * .9, FRONT, SIDE) for x, y, r in ((-.370, .675, .030), (-.372, .635, .046), (-.366, .590, .034), (-.352, .550, .004))], HAIR, strip="beam", axis=1, n=6, caps=(False, False), tintfn=lambda cn, n: dim(HAIR, 1.25 - (.68 - cn.y) * 3))
c.skin(bw)

# --- Geologist's pick: slim ash haft, teal grip, long steel beak and a square hammer face ----------------------------
K = c.K
c.loft([(kp(x, o), a, b, STRIKE, THICK) for x, o, a, b in ((HL0 - .01, .003, .019, .017), (HL0 + .02, .003, .027, .023), (.05, -.001, .0215, .019), (HL1 + .045, 0, .025, .020))], "d9ae72", strip="beam", n=7, node=K)
c.loft([(kp(x, 0), r, r * .94, STRIKE, THICK) for x, r in ((HL0 + .035, .031), (-.070, .028))], TEAL, n=7, node=K, caps=(False, False))
c.loft([(kp(x, 0), .035, .034, STRIKE, THICK) for x in (HL1 - .050, HL1 + .030)], BRASS, "Iron", "steel", n=8, node=K, power=4)
c.loft([(kp(HL1 - .010 - .30 * q * q * (1 if q > 0 else 0), q), a, b, FRONT, THICK) for q, a, b in ((-.190, .034, .032), (-.182, .041, .039), (-.128, .041, .039), (-.112, .025, .024), (.045, .034, .030), (.13, .028, .025), (.22, .019, .016), (SPIKE, .004, .004))], "steel", "Iron", "steel", n=8, node=K, power=3.4,
       tintfn=lambda cn, n: col("eef4f6") if abs((cn - GRIP0).dot(STRIKE)) > .175 else col("a89a8c"))


# --- Personal clips ----------------------------------------------------------------------------------------------------
def idle_(c, t):
    """Shades her eyes and scans the gallery on tiptoe, then hand on hip and an impatient foot tap."""
    b = S(t * 3); w = S(t); sh = track([(0, 0, "s"), (.06, 0, "s"), (.15, 1, "s"), (.47, 1, "s"), (.57, 0, "s"), (1, 0, "s")], t)
    look = track([(0, 0, "s"), (.14, .1, "s"), (.21, 1, "s"), (.29, 1, "s"), (.37, -.55, "s"), (.46, -.55, "s"), (.58, .5, "s"), (.88, .6, "s"), (1, 0, "s")], t); tip = track([(0, 0, "s"), (.22, 0, "s"), (.29, 1, "s"), (.40, 1, "s"), (.47, 0, "s"), (1, 0, "s")], t)
    e = ss((t - .60) / .04) * ss((.90 - t) / .04); tap = e * max(0, math.sin((t - .60) / .30 * 2 * math.pi * 5)); hipk = track([(0, 1, "s"), (.10, 0, "s"), (.50, 0, "s"), (.62, 1, "s"), (1, 1, "s")], t)
    p = Pose(c).body((.018 * sh, -.018 - .005 * b + .022 * tip, .020 * hipk - .004), (2.5 * hipk, -8, -1.5 * sh), (-3 * hipk, look * -3, -3 * sh), (-1.5 * hipk, look * -5, 1.2 - 2 * sh + 1.3 * b), (0, look * -9, -2 * sh), (5 * hipk * look - 2, look * -24, 1 + 2 * sh - b))
    p.leg("R", .02, -13 * tip, 0, z=.03, toe=-12).leg("L", .05 + .02 * hipk, 15 * tap - 13 * tip, 0, z=.035, toe=20).pick(V3(.175, .488 + .02 * tip, .335 + c.dz), V3(-.10, -1, .05), V3(1, -.10, .12), poleR=(-.8, -.1, .6))
    H = V3(.075, c.hip + .085, -.300); E = p.T["Head"] @ (HC + V3(.270, .112, -.090)); m = sh * (1 - sh) * 4
    g = H.lerp(E, sh) + V3(.13, 0, -.10) * m; return p.hand("L", g, V3(.55, -.75, .1).lerp(V3(-1, .12, 0), sh), V3(.35, -.2, .9).lerp(V3(-.1, .12, 1), sh), pole=(-.45 + .3 * sh, .05 - .5 * sh, -1))


def celebrate_(c, t):
    """Two springy star jumps, kicking up one heel and then the other, pick punched at the ceiling."""
    i = int(t * 2) % 2; h = (t * 2) % 1; hop = track([(0, 0, "s"), (.20, -.085, "s"), (.32, 0, "i"), (.54, .19, "o"), (.76, 0, "i"), (.86, -.05, "o"), (1, 0, "s")], h); air = max(0, hop); k = air / .19; w = S(t); dy = c.dy
    pump = track([(0, 0, "s"), (.20, -1, "s"), (.50, 1, "s"), (.80, -.2, "s"), (1, 0, "s")], h); sd = 1 if i == 0 else -1
    p = Pose(c).body((0, hop - .015, 0), (0, -16 + 8 * w, 0), (5 * sd * k, 0, 3 + 3 * pump), (4 * sd * k, 0, 4 + 4 * pump), (0, 0, 2), (6 * sd * k, -16, 5 + 5 * pump))
    for q, on_ in (("R", i == 0), ("L", i == 1)): p.leg(q, -.02 - (.16 * k if on_ else -.05 * k), -(58 if on_ else 16) * k, air * .93 + (.12 * k if on_ else 0), z=.04 + .05 * k, toe=-12 if q == "R" else 12)
    p.pick(V3(-.09, 1.33 + dy + .06 * pump + hop * .9, .40 + c.dz), V3(.10 + .10 * w, 1, .12), V3(1, -.25, .1), poleR=(.2, -.5, .9)); return p.hand("L", V3(.16, 1.17 + dy + .11 * pump + hop * .9, -.40 - c.dz), V3(.25, 1, 0), V3(-.2, .9, -.3), pole=(.2, -.6, -.9))


def rest_(c, t):
    """Sits back on one hand, a knee up and the other boot wagging to a tune, watching the roof."""
    b = S(t * 2); wag = S(t * 5); look = track([(0, 0, "s"), (.20, 1, "s"), (.45, 1, "s"), (.62, -.5, "s"), (.82, -.5, "s"), (1, 0, "s")], t); drop = c.hip - c.sit
    p = Pose(c).body((-.14, -drop, 0), (0, -5, 17), (0, 0, 2 + b), (0, look * -5, -3 + 1.2 * b), (0, look * -8, -5), (3 * wag, look * -18, -4 + 6 * abs(look) - b))
    p.leg("R", .26, 0, z=.04, toe=-10, knee=(.3, 1, .12)).leg("L", .25, 24 + 7 * wag, 0, z=.06, toe=10 + 6 * wag, knee=(.2, 1, -.25))
    J = p.T["UpperLeg.R"] @ c.KNEE; p.hand("R", J + V3(.075, .110, -.02), V3(0, .15, -1), V3(.9, -.45, 0), pole=(-.3, -.5, .8))
    p.hand("L", V3(-.37, .10, -.32), V3(.6, .1, -.8), V3(-.25, -1, -.1), pole=(-1, .3, -.5)); return p.lay(V3(.12, .045, .42 + c.dz), V3(1, 0, .12), V3(-.12, .02, 1))


c.custom.update(Idle=idle_, Celebrate=celebrate_, Rest=rest_)
c.finish()
