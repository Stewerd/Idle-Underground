"""Epic miner: the Steam Engineer. Tall, elegant inventor with a silver bun, a copper boiler on the back and a brass mechanical left arm."""
import crew
from crew import *

PLUM, PLUM_D, PLUM_L = hexc("8a3d78"), hexc("5c2652"), hexc("ad5a94")
KHAKI, SKIN, SILVER, STREAK = hexc("dcae68"), hexc("d99468"), hexc("bdb7b9"), hexc("fbf6ee")
SHIRT, BRASS, COPPER, MINT, DARK = hexc("f6e6c2"), hexc("e6b04e"), hexc("dc7f4a"), PAL["mint"], PAL["iron_dark"]
c = Crew("epic", 77, hip=.55, torso=.50, shz=.215, hz=.100, arm=1.08, glow=("58f2c0", 1.5), pack=.075, style=dict(bob=.8, sway=.6, swing=.9),
         extra=[(n + q, par, V3(*a, z * g), V3(*b, z2 * g), st, lim) for q, g in (("R", 1), ("L", -1)) for n, par, a, z, b, z2, st, lim in
                (("Tail", "Hips", (-.13, .62), .08, (-.21, .44), .10, 1.1, 32), ("TailEnd", "Tail" + q, (-.21, .44), .10, (-.27, .27), .11, .8, 34))])
M = c.M
def metal(tint, strip="steel", **k): return dict(tint=tint, mat="Iron", strip=strip, **k)
def disc(p, axis, prof, n, tint, mat="Iron", strip="steel", node=None, up=UP, **k):
    """Turned part along any axis: prof is (distance along the axis, radius)."""
    axis = Vector(axis).normalized(); u = Vector(up); u = (u - axis * u.dot(axis)).normalized(); w = axis.cross(u)
    c.loft([(Vector(p) + axis * d, r, r, u, w) for d, r in prof], tint, mat=mat, strip=strip, n=n, node=node, **{"caps": (False, True), "sharp": 40, **k})
def gear(p, axis, rad, w, teeth, tint, node=None, up=UP, tooth=.8, per=4, back=True):
    disc(p, axis, [(-w / 2, rad), (w / 2, rad)], teeth * per, tint, strip="plate", node=node, up=up, flat=1, caps=(back, True), mod=lambda j, a: 1 if int(a / (2 * math.pi) * teeth * per) % per < per // 2 else tooth)

def cut(pred):
    """Drop faces nobody can see (pred on game-space centre) from the parts added since the last skin()."""
    for p in M.parts[len(c.W):]:     # a part cut away completely is dropped
        bm = bmesh.new(); bm.from_mesh(p.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if pred(CI @ f.calc_center_median())], context="FACES"); bm.to_mesh(p.data); bm.free()
    M.parts[:] = [p for p in M.parts if len(p.data.polygons)]
def held(build):
    """Run a crew.py builder but leave its parts unskinned, so they can be cut first."""
    c.skin = lambda w: None; out = build(); del c.skin; return out

# --- Body: khaki breeches, plum waistcoat with a cream shirt front ---------------------------------------------------------
held(lambda: c.torso([(.45, 0, .07, .09), (.50, 0, .135, .160), (.57, 0, .160, .185), (.655, .005, .128, .150), (.76, .018, .146, .165), (.87, .022, .165, .184), (.96, 0, .142, .180), (1.02, -.005, .094, .122), (1.055, .0, .068, .072)], lower=KHAKI, upper=PLUM, split=3, n=14)); cut(lambda p: p.y < .474); c.skin(c.TW)
c.shell([[(y, a) for a in (-w, 0, w)] for y, w in ((.80, 5), (.87, 15), (.96, 27), (1.03, 52))], SHIRT, t=.010)
for g in (1, -1):     # lapels, straps, buttons
    c.shell([[(y, g * a), (y, g * b)] for y, a, b in ((.775, 0, 9), (.86, 13, 40), (.905, 20, 56), (.93, 24, 42), (1.03, 48, 80))], PLUM_L, t=.024)
    path = [(.74, 62), (.86, 52), (.965, 60), (1.012, 88), (.96, 132), (.80, 150)]
    c.shell([[(y, g * (a - w)), (y, g * (a + w))] for (y, a), w in zip(path, (7, 7, 8, 13, 9, 8))], "leather", t=.030)
    M.box((.02, .042, .05), c.on(.80, g * 57, .034), "Iron", "steel", BRASS, bevel=0, r=(0, -g * 57, 0)); c.skin("Chest")
    for y, a in ((.710, 16), (.775, 19)): disc(c.on(y, g * a, -.004), c.on(y, g * a, 1) - c.on(y, g * a), [(0, .021), (.020, .017)], 4, BRASS); c.skin(c.TW)
c.stack([(1.035, .0, .088, .094), (1.095, .012, .078, .080)], SHIRT, n=10, caps=(False, False)); c.skin("Chest")          # stand collar and cravat
c.ball(V3(.098, 1.028, 0), (.062, .058, .078), MINT, n=6, rows=4)
c.loft([(V3(.105, 1.015, 0), .012, .020, FRONT, SIDE), (V3(.150, .955, 0), .017, .046, FRONT, SIDE), (V3(.185, .895, 0), .015, .040, FRONT, SIDE), (V3(.186, .862, 0), .004, .006, FRONT, SIDE)], MINT, n=6)
disc(V3(.122, 1.026, 0), FRONT, [(0, .020), (.018, .012)], 6, BRASS); c.skin("Chest")

# --- Coat skirt: cut away in front, two long tails behind, mint lining ------------------------------------------------------
AN = (24, 32, 68, 108, 146, 178); VN = (0, .30, .62, .92, 1)
def skirt(g):
    def fn(u, v):
        i = int(round(u * 5)); v = VN[int(round(v * 4))]; a = AN[i]; L = .10 + .275 * ss((a - 20) / 118) + (.02 if i == 4 else 0) - (.03 if i == 5 else 0)
        y = .668 - v * L; fl = ss((.668 - y) / .16); down = max(0, .60 - y); wave = 1 + .05 * math.cos(math.radians(a) * 7) * v
        r = math.radians(a - 3 * v * (i == 5)); return V3(.004 + (.140 + .070 * fl + .10 * down) * math.cos(r) * wave - .10 * down * ss((a - 80) / 70), y, g * (.162 + .058 * fl + .10 * down) * math.sin(r) * wave)
    def w(p):
        d = ss((.60 - p.y) / .12); e = ss((.47 - p.y) / .14); back = ss((-.02 - p.x) / .10); q = "R" if g > 0 else "L"; top = 1 - d
        return {k: v for k, v in (("Hips", top + d * (1 - back) * .45), (f"UpperLeg.{q}", d * (1 - back) * .55), (f"Tail{q}", d * back * (1 - e)), (f"TailEnd{q}", d * back * e)) if v > .001}
    def tint(p, n):
        rad = V3(p.x, 0, p.z).normalized(); a = abs(math.degrees(math.atan2(p.z, p.x))); L = .10 + .275 * ss((a - 20) / 118); v = (.668 - p.y) / L
        if n.dot(rad) < -.25: return dim(MINT, .62 + .3 * v)
        return BRASS if v > .90 or a < 29 else mixt(PLUM_D, PLUM, .35 + .75 * v)
    c.cloth(fn, 5, 4, PLUM, t=.012 * -g, tintfn=tint); c.skin(w)
skirt(1); skirt(-1)

# --- Tool belt ----------------------------------------------------------------------------------------------------------------
c.band(.650, .034, .040, "leather_dark", n=12)
M.box((.025, .072, .085), c.on(.652, 0, .032), "Iron", "steel", BRASS, bevel=0); M.box((.03, .036, .044), c.on(.652, 0, .034), "Timber", "plain", "leather_dark", bevel=0); c.skin("Hips")
def wrench(p, L, w, deg, r, tint, hang):
    """Open-ended spanner, jaws up."""
    q = w * .5; pts = [(-q * .6, -L), (q * .6, -L), (q * .6, -w), (w, 0), (w, w * 1.1), (q * .8, w * 1.3), (q * .6, w * .4), (-q * .6, w * .4), (-q * .8, w * 1.3), (-w, w * 1.1), (-w, 0), (-q * .6, -w)]
    old = M.base; M.base = Matrix.Translation(p) @ rot((0, 90 - deg, 0)) @ rot((0, 0, r)); M.extrude(pts, .018, (0, 0, 0), "Iron", "steel", tint); M.base = old; c.skin(hang)
for a, L, w, r, t in ((100, .13, .026, 7, "steel"), (118, .12, .021, -5, BRASS)): wrench(c.on(.70, a, .066), L, w, a, r, t, "Hips")
for a, s_, y in ((109, (.045, .105, .115), .600), (64, (.055, .095, .085), .605), (-60, (.05, .10, .10), .60)):
    M.box(s_, c.on(y, a, .060), "Timber", "plain", "leather", r=(0, -a, 0), bevel=0, taper=(.9, 1.1)); c.skin("Hips")
    if a == 64: M.box((s_[0] + .012, .038, s_[2] + .014), c.on(y + .035, a, .062), "Timber", "plain", "leather_dark", r=(0, -a, 0), bevel=0); c.skin("Hips")

# --- Legs: breeches tucked into tall buckled boots ----------------------------------------------------------------------------
c.boot = lambda q, tint, sole, k: Crew.boot(c, q, tint, sole, k, toe=hexc("b8703f"))
BOOT = hexc("6d3f2c"); c.legs(KHAKI, girth=.80, boot=BOOT, cuff=None, shaft=.262, foot=.88, n=8)
for q, m in (("R", lambda v: v), ("L", mir)):
    z = c.ANK.z
    c.loft([(m(V3(-.004, y, z)), r, r * .95, FRONT, SIDE) for y, r in ((.235, .088), (.242, .104), (.282, .110), (.288, .088))], hexc("8f5636"), n=8, caps=(False, False)); c.skin(f"LowerLeg.{q}")
    c.loft([(m(V3(-.008, y, z)), .092, .085, FRONT, SIDE) for y in (.172, .198)], "leather_dark", n=8, caps=(False, False)); M.box((.03, .036, .03), m(V3(.045, .185, z + .072)), "Iron", "steel", BRASS, r=(0, -55 if q == "R" else 55, 0), bevel=0); c.skin(f"LowerLeg.{q}")

# --- Right arm: full cream sleeve, mint garter, leather glove ------------------------------------------------------------------
U, L = c.UA, c.LA; w = c.armw("R"); R = lambda t, a, b=None: c.arm_ring("R", t, a, b)
c.loft([R(-.10, .060, .052), R(-.05, .098, .088), R(.02, .108, .100), R(.10, .086, .082), R(U - .05, .066, .064), R(U + .02, .072, .070), R(U + .09, .096, .090), R(U + L - .085, .066, .064)], SHIRT, n=8, caps=(True, False)); c.skin(w)
c.loft([R(.125, .084), R(.150, .080)], MINT, n=8, caps=(False, False)); c.skin(w)
c.fist("R", "leather", k=.92)

# --- Left arm: brass machine -----------------------------------------------------------------------------------------------------
d = mir(ARM_D); v = d.cross(FRONT).normalized(); v = v if v.y > 0 else -v; A = lambda t, x=0, o=0: c.arm_at("L", t, (x, o)); UL, LL = "UpperArm.L", "LowerArm.L"
def along(t0, x, o, prof, n, tint, **k): disc(A(t0, x, o), d, prof, n, tint, up=FRONT, **k)
c.loft([c.arm_ring("L", t, r) for t, r in ((-.09, .07), (-.02, .06), (U, .050), (U + .10, .050))], DARK, mat="Iron", n=7, caps=(True, False)); c.skin(c.armw("L"))
along(0, 0, .012, [(-.115, .045), (-.085, .100), (-.03, .132), (.035, .134), (.050, .118)], 10, COPPER, caps=(True, True), strip="plate")          # shoulder dome
along(0, 0, .012, [(.022, .132), (.030, .143), (.052, .143)], 10, BRASS)
c.skin(UL)
gear(A(-.02, 0, .135), v, .128, .034, 7, BRASS, up=FRONT, back=False); disc(A(-.02, 0, .150), v, [(0, .070), (.018, .062)], 8, MINT, up=FRONT); disc(A(-.02, 0, .165), v, [(0, .032), (.022, .024)], 5, DARK, up=FRONT); c.skin(UL)
for x, o in ((.070, .012), (-.070, .012)):                                                                                                     # pistons: sleeve above, bright rod below
    along(.05, x, o, [(0, .034), (.100, .034)], 6, MINT, strip="plate"); c.skin(UL)
    along(.14, x, o, [(0, .015), (.12, .015)], 4, "steel"); c.skin(c.limb(UL, LL, A(U), d, .05))
disc(A(U, -.088, 0), FRONT, [(0, .070), (.176, .070)], 8, BRASS, caps=(True, True), up=d); disc(A(U, -.100, 0), FRONT, [(0, .030), (.200, .030)], 6, DARK, caps=(True, True), up=d); c.skin(LL)
along(U, 0, 0, [(.045, .072), (.062, .102), (.125, .120), (.205, .112)], 10, BRASS, caps=(True, True), strip="plate")                  # forearm housing
along(U, 0, 0, [(.082, .117), (.108, .127)], 10, COPPER, caps=(True, True)); along(U, 0, 0, [(.176, .124), (.202, .120)], 10, MINT, caps=(True, True), strip="plate")
along(U + .088, .030, .112, [(0, .018), (.010, .024), (.076, .024), (.086, .018)], 6, hexc("58f2c0"), mat="Crystal", strip="plain", caps=(True, True)); c.skin(LL)       # glowing sight tube
WL = mir(c.WR); G = WL + d * HAND; inn = -v; HB = "Hand.L"
c.loft([(WL + d * t, a, a, FRONT, v) for t, a in ((-.035, .060), (.030, .060))], DARK, mat="Iron", n=8, caps=(False, False))
c.loft([(G + d * t - inn * .018, a, b, FRONT, v) for t, a, b in ((-.070, .072, .050), (-.045, .100, .066), (.020, .104, .070), (.050, .092, .056))], BRASS, mat="Iron", strip="plate", n=8, power=4)
for i in range(3):
    o = G + FRONT * (-.068 + .068 * i); P = [o + d * .036 - inn * .058, o + d * .086 - inn * .012, o + d * .070 + inn * .052, o + d * .004 + inn * .072]
    for k, (a, b) in enumerate(zip(P, P[1:])):
        e = (b - a).normalized(); y = e.cross(FRONT); rr = (.036, .033, .029)[k]
        c.loft([(a - e * .002, rr * .94, rr, FRONT, y), (b - e * .010, rr * .86, rr * .84, FRONT, y)], (BRASS, COPPER, BRASS)[k], mat="Iron", n=5, flat=1)
T = [G + FRONT * .070 - d * .050, G + FRONT * .128 - d * .020 + inn * .030, G + FRONT * .110 + d * .010 + inn * .066]
for a, b, t in ((T[0], T[1], COPPER), (T[1], T[2], BRASS)): e = (b - a).normalized(); c.loft([(a, .032, .032, v, e.cross(v)), (b, .028, .028, v, e.cross(v))], t, mat="Iron", n=5, flat=1)
c.skin(HB)

# --- Boiler pack ------------------------------------------------------------------------------------------------------------------
BX = -.300
M.lathe([(.085, .640), (.140, .690), (.140, 1.030), (.115, 1.082), (.060, 1.105)], (BX, 0, 0), 12, "Iron", "plate", COPPER, jitter=0, dens=D, tintfn=lambda p, n: dim(COPPER, .70 + .42 * ss((p.y - .62) / .45)))
for y, h, t in ((.700, .036, DARK), (1.030, .034, BRASS)): M.lathe([(.139, -h / 2), (.151, 0), (.139, h / 2)], (BX, y, 0), 12, "Iron", "steel", t, caps=False, jitter=0)
M.box((.06, .30, .20), (-.165, .86, 0), "Timber", "plain", "leather_dark", bevel=0)
F = V3(BX, .815, .125)                                                                    # firebox door on the camera side
disc(F, SIDE, [(0, .082), (.030, .078), (.034, .060), (.020, .058)], 10, DARK, caps=(False, False)); disc(F, SIDE, [(0, .062), (.024, .060)], 10, "glow", mat="Lamp", strip="glow")
for x in (-.022, .022): M.box((.012, .118, .012), F + V3(x, 0, .034), "Iron", "steel", DARK, bevel=0)
M.box((.022, .05, .02), F + V3(-.088, 0, .012), "Iron", "steel", BRASS, bevel=0)
GA = V3(BX + .045, .985, .128); ga = V3(.30, .12, 1).normalized()                           # pressure gauge
disc(GA, ga, [(-.02, .050), (.026, .060), (.022, .046)], 9, BRASS, caps=(False, False)); disc(GA, ga, [(.020, .050), (.021, .001)], 9, "white", mat="Timber", strip="plain")
gr = ga.cross(UP).normalized(); gu = gr.cross(ga); gn = (gr * -.6 + gu * .8).normalized(); q0 = GA + ga * .026; c.loft([(q0 - gn * .014, .007, .003, gn.cross(ga), ga), (q0 + gn * .040, .002, .002, gn.cross(ga), ga)], "red", n=3)
CH = [V3(BX - .035, 1.07, .03), V3(BX - .035, 1.27, .03), V3(BX - .050, 1.325, .03), V3(BX - .085, 1.355, .03), V3(BX - .108, 1.40, .03), V3(BX - .108, 1.47, .03)]      # chimney
c.tube(CH, .046, COPPER, n=7, mat="Iron", strip="plate", caps=(False, False), tintfn=lambda p, n: dim(COPPER, 1.05 - .65 * ss((p.y - 1.30) / .2)))
for y, r, p in ((1.115, .060, CH[0]), (1.255, .058, CH[0])): disc(V3(p.x, y, p.z), UP, [(-.013, r), (.013, r)], 7, BRASS, caps=(True, True), up=FRONT)
disc(CH[-1], UP, [(-.030, .050), (0, .068), (.040, .074), (.020, .050)], 8, DARK, up=FRONT, strip="plate", caps=(False, False)); disc(CH[-1], UP, [(.020, .05), (.021, .001)], 7, "glow", mat="Lamp", strip="glow", up=FRONT)
c.tube([V3(BX + .03, .70, .140), V3(BX + .12, .69, .165), V3(BX + .165, .76, .160), V3(BX + .150, .90, .150), V3(BX + .080, .955, .125)], .018, BRASS, n=5, mat="Iron", strip="steel", caps=(False, False))
M.lathe([(.02, -.13), (.052, -.10), (.052, .085), (.02, .115)], (BX - .02, .86, -.175), 7, "Iron", "plate", MINT, jitter=0)                             # feed tank
SHL = mir(c.SH)
c.tube([V3(BX, 1.02, -.10), V3(BX + .02, 1.13, -.16), V3(BX + .13, 1.165, -.235), V3(-.085, 1.09, -.265)], .032, MINT, n=6, mat="Iron", strip="steel", caps=(False, False)); c.skin("Chest")

# --- Head: silver hair swept into a high bun, brass eyepiece on the left eye --------------------------------------------------------
HC = held(lambda: c.face(SKIN, size=(.375, .42, .375), brow=None, nose=None, eye=1.28, cheek="df8263", iris="33222b"))
c.ball(HC + V3(.198, -.036, 0), (.072, .060, .058), dim(SKIN, .95), n=6, rows=4, r=(0, 0, -18))
def unseen(p):
    q = p - HC; k = (q.x / .1875) ** 2 + (q.y / .21) ** 2 + (q.z / .1875) ** 2
    return k < .70 or (k < 1.02 and (q.x < -.06 and q.y > -.12 or q.y > .165)) or (q.x > .10 and -.05 < q.y < .06 and -.12 < q.z < -.045 and k > 1.0)       # inside the head, under the hair, behind the eyepiece
cut(unseen); c.skin("Head")
c.smile("a03a48", w=.054, y=-.108, x=.187, curve=.020)
X = lambda x, y, z: HC + V3(x, y, z)
c.loft([(X(.196, .040, .050), .004, .006, UP, FRONT), (X(.188, .056, .094), .010, .012, UP, FRONT), (X(.150, .066, .134), .002, .002, UP, FRONT)], "2b1d24", n=4); c.skin("Head")      # lashes
for g in (1, -1): c.loft([(X(.192, .082, g * .036), .011, .012, UP, FRONT), (X(.184, .096, g * .080), .015, .014, UP, FRONT), (X(.146, .076, g * .134), .004, .006, UP, FRONT)], hexc("e4dfe2"), strip="beam", n=5); c.skin("Head")
PO = V3(math.cos(math.radians(112)), math.sin(math.radians(112)), 0); PF = V3(PO.y, -PO.x, 0)          # hair is combed up to a pole under the bun
def cap(n=16):
    """Hair shell over the skull: rows run from the bun to the hairline, then tuck under."""
    bm = bmesh.new(); R = []
    for k, o in ((.16, .020), (.48, .034), (.78, .034), (1, .022), (1.03, -.02)):
        row = []
        for i in range(n):
            f = 2 * math.pi * (i + .5) / n; co = math.cos(f); th = math.radians((97 - 36 * co if co > 0 else 97 - 38 * co) + (4 if i % 2 else -3)) * k
            q = PO * math.cos(th) + (PF * co + SIDE * math.sin(f)) * math.sin(th); o_ = o + (.007 if i % 2 else -.004) * (o > 0); row.append(bm.verts.new(HC + V3(q.x * (.1875 + o_), q.y * (.21 + o_), q.z * (.1875 + o_))))
        R.append(row)
    for A_, B_ in zip(R, R[1:]):
        for i in range(n): bm.faces.new((A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i]))
    def tint(p, nn):
        q = p - HC; f = math.atan2(q.z, q.dot(PF)); i = int(f / (2 * math.pi) * n + n * 2 - .5) % n; k = ss((q.y + .16) / .40)
        return STREAK if i in (1, 2) and q.x > -.10 else dim(SILVER, (1.0 if i % 2 else .76) * (.72 + .32 * k))
    M.mesh(bm, "Timber", "beam", SILVER, dens=D, jitter=0, sharp=80, tintfn=tint, label="hair"); c.skin("Head")
cap()
c.ball(HC + PO * .305, (.200, .165, .200), SILVER, strip="beam", n=9, rows=4, tintfn=lambda p, n: dim(STREAK if abs(p.z - .03) < .02 else SILVER, .82 + .22 * (int(math.atan2(p.y - HC.y - .285, p.z) * 4 + 20) % 2)))
disc(HC + PO * .225, PO, [(-.012, .094), (.016, .084)], 10, MINT, up=SIDE, caps=(False, False))
for q, (a, b, t) in {1: (X(-.17, .22, .13), X(.02, .385, -.12), 0), -1: (X(-.19, .20, -.13), X(-.01, .405, .13), 1)}.items():                               # tool pins
    e = (b - a).normalized(); disc(a, e, [(0, .008), ((b - a).length, .008)], 4, "steel" if t else "ochre", caps=(True, True), up=UP)
    if t: disc(b, e, [(-.040, .016), (.0, .023), (.040, .017)], 6, "red", mat="Timber", strip="plain", caps=(True, True))
    else: gear(b, e.cross(UP).normalized(), .040, .014, 6, BRASS, per=2, tooth=.68)
c.skin("Head")
for g in (1,):     # loose lock at the temple, earring
    c.tube([X(.080, .100, g * .170), X(.095, .010, g * .196), X(.075, -.070, g * .192), X(.100, -.125, g * .165)], [.020, .019, .014, .002], SILVER, n=4, strip="beam"); disc(X(.0, -.072, .200), UP, [(-.030, .004), (-.014, .018), (.006, .004)], 5, BRASS); c.skin("Head")
EP = X(.170, .012, -.082)                                                                                                                                   # eyepiece and strap
disc(EP, FRONT, [(0, .068), (.030, .068), (.034, .054), (.064, .054), (.072, .066), (.106, .066), (.100, .052)], 9, BRASS, caps=(False, False), tintfn=lambda p, n: DARK if p.x < EP.x + .031 else BRASS)
disc(EP, FRONT, [(.099, .053), (.108, .001)], 10, hexc("58f2c0"), mat="Crystal", strip="plain", caps=(False, False)); gear(EP + V3(.045, .066, 0), FRONT, .034, .016, 6, COPPER, per=2, tooth=.68)
c.loft([(X(-.004, y, 0), rr, rr, V3(1, .16, 0), SIDE) for y, rr in ((.088, .226), (.116, .214))], "leather_dark", n=16, caps=(False, False), mod=lambda j, a: 1 - .20 * ss((math.cos(a) - .15) / .5)); c.skin("Head")
c.lamp = EP + V3(.13, 0, 0)

# --- Pick: turned haft, brass geared head, steel tip -----------------------------------------------------------------------------------
K = c.K; BR = lambda x, r, o=0, b=None: (kp(x, o), r, b or r * .92, STRIKE, THICK)
c.loft([BR(HL0 - .01, .020), BR(HL0 + .02, .026), BR(0, .021), BR(.20, .022), BR(HL1 + .05, .028)], hexc("7a4630"), strip="beam", n=7, node=K)
c.loft([BR(HL0 - .022, .020), BR(HL0 - .014, .031), BR(HL0 + .030, .029)], BRASS, mat="Iron", strip="steel", n=7, node=K); c.loft([BR(.125, .029), BR(.205, .029)], MINT, n=7, node=K)
c.loft([BR(HL1 - .085, .033), BR(HL1 - .040, .044)], BRASS, mat="Iron", strip="steel", n=8, node=K); c.loft([BR(HL1 + .03, .036), BR(HL1 + .062, .026)], BRASS, mat="Iron", strip="steel", n=8, node=K)
gear(kp(HL1 - .010, 0), THICK, .082, .062, 7, COPPER, node=K, up=FRONT); disc(kp(HL1 - .010, 0, -.046), THICK, [(0, .046), (.092, .046)], 6, DARK, node=K, up=FRONT, caps=(True, True))
B_, S_ = BRASS, hexc("dfe8ee")
c.loft([(kp(HL1 - .010 - .30 * q * q, q), a, b, FRONT, THICK) for q, a, b in ((-.225, .054, .009), (-.180, .046, .018), (-.14, .031, .026), (.145, .028, .026), (.153, .038, .035), (.180, .036, .033), (SPIKE, .004, .004))], B_, mat="Iron", strip="steel", n=6, node=K, power=3,
       tintfn=lambda p, n: S_ if (p - GRIP0).dot(STRIKE) > .183 or (p - GRIP0).dot(STRIKE) < -.15 else B_)


# --- Personal clips ----------------------------------------------------------------------------------------------------------------------
def idle_e(c, t):
    """Stands tall, lifts the machine fist, turns it over and tests it, then lowers it to the hip with a satisfied nod."""
    b = S(t * 2); w = S(t); up = track([(0, 0, "s"), (.14, 0, "s"), (.32, 1, "s"), (.74, 1, "s"), (.90, 0, "s"), (1, 0, "s")], t); tw = track([(0, 0, "s"), (.36, 0, "s"), (.45, 1, "s"), (.54, -.5, "s"), (.62, 1, "s"), (.70, 0, "s"), (1, 0, "s")], t)
    pump = track([(0, 0, "s"), (.40, 0, "s"), (.45, 1, "o"), (.51, 0, "s"), (.57, 0, "s"), (.62, 1, "o"), (.69, 0, "s"), (1, 0, "s")], t); nod = track([(0, 0, "s"), (.76, 0, "s"), (.82, 1, "s"), (.88, 0, "s"), (1, 0, "s")], t)
    p = Pose(c).body((0, -.014 - .004 * b, .010 + .006 * w), (0, -6 - 6 * up, 0), (1.5 - .6 * w, 0, 1 - .5 * b), (0, -4 * up, 1.5 + 1.1 * b + 2 * up), (0, 3 * up, 0), (-3 * up, 11 * up, -1 - b - 7 * up - 9 * nod - 2 * pump))
    p.leg("R", .035, z=.028, toe=-16).leg("L", -.03, z=.022, toe=18).pick(V3(.175, .488, .330), V3(-.10, -1, .05), V3(1, -.10, .12), poleR=(-.8, -.1, .6))
    lo, hi = V3(.135, .665 + .004 * b, -.350), V3(.435, 1.045 + .045 * pump + .004 * b, -.270); g = lo.lerp(hi, up); g = g + V3(.05, 0, -.07) * math.sin(math.pi * up)
    a = math.radians(40 * tw); return p.hand("L", g, V3(.55, -.75, .1).lerp(V3(-.15 + .1 * math.sin(a), math.sin(a) * .25, 1), up).normalized(), V3(.35, -.2, .9).lerp(V3(.15, 1, .12), up), pole=(-.45, .05, -1) if up < .001 else V3(-.45, .05, -1).lerp(V3(-.2, -1, -.65), up))
c.custom["Idle"] = idle_e


def celebrate_e(c, t):
    """Punches the machine fist to the sky twice, up on the toes, pick held out like a cane."""
    h = (t * 2) % 1; k = track([(0, 0, "s"), (.25, -1, "s"), (.50, 1, "o"), (.68, .85, "s"), (1, 0, "s")], h); hop = max(0, track([(0, 0, "s"), (.28, 0, "s"), (.50, .075, "o"), (.72, 0, "i"), (1, 0, "s")], h)); w = S(t)
    p = Pose(c).body((0, -.035 + .025 * k + hop, 0), (0, -8 - 4 * k, 0), (0, -3 * k, 2 + 3 * k), (3 * w, -5 * k, 3 + 4 * k), (0, 0, 2), (4 * w, 8, 5 + 5 * k)); air = min(22, hop * 280)
    p.leg("R", .05, -air, hop * .92, z=.05, toe=-14).leg("L", -.03, -air, hop * .92, z=.045, toe=14)
    p.pick(V3(.17, .80 + .03 * k + hop, .42), V3(.85, .50, .28), V3(.5, -.85, .1), poleR=(-.5, -.6, .8)); return p.hand("L", V3(.17, 1.27 + .15 * k + hop, -.36), V3(1, .05, .25), V3(0, 1, 0), pole=(-.1, -.5, -1))
c.custom["Celebrate"] = celebrate_e


def rest_e(c, t):
    """Sits on the floor with the coat tails laid out behind, nods off, catches herself."""
    b = S(t * 2); nod = track([(0, 0, "s"), (.45, .75, "s"), (.60, 1, "s"), (.66, -.15, "o"), (.74, .05, "s"), (1, 0, "s")], t)
    p = Pose(c).body((-.12, c.sit - c.hip, 0), (0, -4, 12), (0, 0, -8 + b), (0, 0, -8 + 1.4 * b), (0, -4, -4 - 7 * nod), (2 * nod, -6, -2 - 13 * nod - b))
    p.leg("R", .30, 0, z=.05, toe=-12, knee=(.3, 1, .15)).leg("L", .25, 0, z=.05, toe=14, knee=(.3, 1, -.15))
    for q, g in (("R", 1), ("L", -1)): J = p.T[f"UpperLeg.{q}"] @ (c.KNEE if q == "R" else mir(c.KNEE)); p.hand(q, J + V3(.08, .125 if g > 0 else .150, -g * .02), V3(0, .15, -g), V3(.9, -.45, 0), pole=(-.3, -.5, g * .8))
    p.lay(V3(.12, .045, .44), V3(1, 0, .12), V3(-.12, .02, 1)); p.hold = ("TailR", "TailEndR", "TailL", "TailEndL")
    for q in "RL": p.T["Tail" + q] = p.T["Hips"] @ about(c.joint["Tail" + q], E3(0, 0, -68)); p.T["TailEnd" + q] = p.T["Tail" + q] @ about(c.joint["TailEnd" + q], E3(0, 0, -16))
    return p
c.custom["Rest"] = rest_e

def heave_e(c, keys, haul, t, turn=None):
    """crew.heave with a deeper squat and bow: long legs keep the shared one from reaching the floor."""
    x, y, z = track(keys, t); k = reach(c, y); tw = track(turn, t) if turn else 0; up = ss((y - .85) / .35)
    p = Pose(c).body((-.10 * k + .03 * up, -.03 - .235 * k + .01 * up, .35 * k * z), (0, tw * .4, -24 * k + 3 * up), (0, tw * .4, -20 * k + 3 * up), (0, tw * .35, -14 * k + 3 * up), (0, 0, 8 * k), (0, tw * .2, 20 * k - 4 * up))
    p.leg("R", .06, z=.06, toe=-20).leg("L", .06, z=.06, toe=20); pt, op, sc_ = haul(t, V3(x, y, z)); R = E3(0, tw * .8, 0); r = R @ SIDE
    for q, g in (("R", 1), ("L", -1)): p.hand(q, V3(x, y, z) + r * g * (.165 + op), R @ V3(.35, .9, 0), R @ V3(.8, -.25, -g * .5), pole=(-.6, -.5, g * .8))
    p.haul = (Matrix.Translation(pt) @ rot((20 * S(t), 60 * t, 0)), max(.001, sc_)); return p.back()
crew.heave = heave_e      # load() and unload() look it up in their own module


def discover_e(c, t):
    """Adjusts the eyepiece while leaning in, starts back, then punches the machine fist up and presents the find with the other hand."""
    lean = track([(0, 0, "s"), (.10, .2, "s"), (.24, 1, "s"), (.36, 1.05, "s"), (.42, -.7, "i"), (.55, -.4, "s"), (.85, -.15, "s"), (1, 0, "s")], t)
    hop = track([(0, 0, "s"), (.36, -.04, "s"), (.40, -.06, "s"), (.46, .08, "o"), (.52, 0, "i"), (.56, -.05, "o"), (.62, 0, "s"), (.67, .05, "o"), (.72, 0, "i"), (.76, -.03, "o"), (.82, 0, "s"), (1, 0, "s")], t); air = max(0, hop)
    joy = track([(0, 0, "s"), (.40, 0, "s"), (.50, 1, "o"), (.80, 1, "s"), (.94, 0, "s"), (1, 0, "s")], t); peer = track([(0, 0, "s"), (.06, 0, "s"), (.18, 1, "s"), (.36, 1, "s"), (.43, 0, "s"), (1, 0, "s")], t); w = S(t * 5) * joy; dy = c.dy
    p = Pose(c).body((.05 * lean, -.03 - .02 * max(0, lean) + hop, 0), (0, -5 * joy, -8 * lean), (0, 0, -11 * lean), (2 * w, 0, -8 * lean), (0, 0, 8 * max(0, lean)), (4 * w, -8 * joy, 14 * max(0, lean) + 4 * joy)); fp = -min(24, air * 220)
    p.leg("L", .07, fp, air * .95, z=.04, toe=10).leg("R", -.06, fp - (10 * max(0, lean) if air < .001 else 0), air * .95, z=.05, toe=-14); H = p.T["Head"]
    g = V3(.20, .62 + dy, .31).lerp(H @ V3(.27, c.head + .10, .10), peer).lerp(V3(.40, .93 + dy + .02 * w + hop, .34), joy)
    p.hand("R", g, V3(.9, .25, .1).lerp(V3(.2, .6, 1), peer).lerp(V3(-.2, .3, 1), joy), None if peer < .5 else V3(-.1, .8, -.6), pole=(-.3, -.8, .7))
    g = V3(.18, .60 + dy, -.33).lerp(V3(.26, .66 + dy, -.24), peer).lerp(V3(.17, 1.30 + dy - .03 * w + hop, -.34), joy); p.hand("L", g, V3(.9, .25, -.1).lerp(V3(.5, .2, .8), joy), None, pole=(-.3, -.6, -.9)); return p.back()
c.custom["Discover"] = discover_e

if os.environ.get("TRIS"):
    for nd in (c.M, c.K):
        for p in nd.parts: print("PART", nd.name, p.name, sum(len(f.vertices) - 2 for f in p.data.polygons), [round(x, 2) for x in p.data.vertices[0].co])
c.sit = .225; c.finish()
