"""Rare miner, the Blaster: a barrel of a rock-blasting expert in a quilted blast coat, flipped-up visor helmet and two powder kegs."""
from crew import *

SKIN, COAT, COAT_D, CREAM = hexc("a9683f"), hexc("f0692a"), hexc("b8431c"), hexc("f6ead0")
KEG, HAIR, LEA, CHAR, PANTS, GAUNT = hexc("c22f2c"), hexc("2a2024"), hexc("5e3a28"), hexc("2c2426"), hexc("6e4d3c"), hexc("fbf3e2")
CREAM_D, TAN, ST, STD = hexc("efd9a8"), hexc("a0683f"), hexc("e2ded2"), hexc("857a70"); rnd = random.Random(7)
c = Crew("rare", 42, hip=.44, torso=.50, shz=.272, hz=.128, arm=1.14, pack=.055, style=dict(bob=1, sway=1.5, lean=0, swing=1, heavy=.5, stance=.02),
         extra=[("Fuse", "Chest", V3(-.36, .83, .20), V3(-.40, .52, .24), .9, 40)])
c.sit = .215

# --- Quilted coat: puffed rows between stitched seams ------------------------------------------------------------------
c.torso([(.35, 0, .10, .15), (.40, 0, .20, .255), (.48, .012, .245, .298), (.58, .022, .262, .312), (.69, .020, .258, .310), (.79, .004, .226, .296), (.875, -.012, .175, .262), (.94, -.005, .125, .165), (1.0, .01, .10, .11)], bake=False)
N = 16; rows = [(.52, .010)]
for a, b in ((.52, .635), (.635, .745), (.745, .835), (.835, .905)): rows += [((a + b) / 2 - .005, .040), (b, -.004)]
def quilt(j, a): return .955 if j % 2 and round(a / (2 * math.pi) * N - .5) % 4 == 0 else 1.0        # vertical seams sink in on the puffed rings
def coat_t(p, n): 
    row = sum(p.y > y for y in (.635, .745, .835)); block = int((math.atan2(p.z, p.x) / (2 * math.pi) + 1) * 4 + .5); return dim(mixt(COAT_D, COAT, min(1, .5 + .5 * ss((p.y - .47) / .25) + .25 * n.y)), 1.06 if (row + block) % 2 else .77)
c.stack([(y, c.at(y)[0], c.at(y)[1] + o, c.at(y)[2] + o) for y, o in rows], COAT, n=N, caps=(False, False), mod=quilt, tintfn=coat_t, sharp=42); c.skin(c.TW)

# skirt of the coat: open at the front, follows the thighs, burnt hem
def skw(p):
    d = ss((.45 - p.y) / .17); s_ = ss((p.z + .07) / .14); k = d * (.72 if p.x > 0 else .72 - .42 * ss(-p.x / .16)); return {b: w for b, w in (("Hips", 1 - k), ("UpperLeg.R", k * s_), ("UpperLeg.L", k * (1 - s_))) if w > .001}
NS = 13; hem = [(-.022 if _ % 2 else .020) * rnd.uniform(.3, 1.1) for _ in range(NS + 1)]
def skirt(u, v):
    a = math.radians(5 + 350 * u); i = round(u * NS); cx, rx, rz = c.at(.485); o = .016 + .046 * v ** .8 * (1 - 1.3 * max(0, math.cos(a)) ** 6) + (.010 if i % 2 else -.004) * v; y = .487 - (.108 if .3 < v < .9 else .168 * v) + (hem[i] if v > .99 else 0) + .02 * v * abs(math.cos(a))
    return V3(cx + (rx + o) * math.cos(a), y, (rz + o * .8) * math.sin(a))
def burnt(p, n): return CHAR if p.y < .372 else mixt(COAT, COAT_D, .35)
c.cloth(skirt, NS, 2, COAT, t=.016, tintfn=burnt); c.skin(skw)

# storm flap, belt, pouch
c.shell([[(y, a) for a in (-15, 0, 15)] for y in (.545, .70, .87)], COAT_D, t=.036)
c.stack([(y, c.at(y)[0], c.at(y)[1] + o, c.at(y)[2] + o) for y, o in ((.458, .006), (.466, .040), (.542, .040), (.550, .006))], LEA, n=12, caps=(False, False)); c.skin("Hips")
c.M.box((.030, .110, .130), c.on(.505, 0, .044), "Iron", "steel", "brass", bevel=0); c.M.box((.014, .058, .074), c.on(.505, 0, .062), "Timber", "plain", CHAR, bevel=0)
c.M.box((.080, .120, .115), c.on(.462, 66, .070), "Timber", "plain", hexc("a0683f"), r=(0, -66, 0), bevel=0); c.M.box((.092, .050, .125), c.on(.510, 66, .072), "Timber", "plain", hexc("7d4f33"), r=(0, -66, 0), bevel=0); c.skin("Hips")

# bandolier of signal sticks, left shoulder to right hip
path = [(.885, -62), (.830, -34), (.735, 0), (.645, 32), (.555, 64)]
c.shell([[(y - .034, a - 7), (y + .034, a + 7)] for y, a in path], LEA, t=.044)
for y, a in ((.832, -36), (.782, -17), (.726, 3), (.670, 23), (.612, 43)):
    p = c.on(y, a, .066); f = V3(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); d = (UP * .85 + f.cross(UP) * -.45).normalized(); L = .062
    c.loft([(p + d * L * q, .026, .026, f, d.cross(f)) for q in (-1, .35, 1)], KEG, n=5, caps=(True, True), tintfn=lambda q, n, p=p, d=d, L=L: CREAM if (q - p).dot(d) > L * .4 else KEG); c.skin(c.TW)
c.shell([[(y, a - 7), (y, a + 7)] for y, a in ((.885, -62), (.915, -92), (.86, -130))], LEA, t=.040)

# --- Legs, boots with steel caps ------------------------------------------------------------------------------------------
for q in "RL":
    m = (lambda v: v) if q == "R" else mir; K_, zz = c.KNEE.y, c.ANK.z; z = zz + .007
    def lw(p, q=q):
        a = ss((p.y - .36) / .12); k = ss((K_ + .055 - p.y) / .11); return {b: w for b, w in (("Hips", a * .85), (f"UpperLeg.{q}", (1 - a * .85) * (1 - k)), (f"LowerLeg.{q}", (1 - a * .85) * k)) if w > .001}
    c.loft([(m(V3(x, y, zz + o)), a, b, FRONT, SIDE) for x, y, o, a, b in ((0, .46, -.022, .140, .123), (.008, .36, -.008, .143, .130), (.014, K_, -.004, .124, .116), (.006, .205, 0, .130, .122), (-.002, .160, 0, .105, .10))], PANTS, n=8, caps=(False, False), tintfn=lambda p, n: dim(PANTS, .85 if p.y < .21 else 1)); c.skin(lw)
    c.loft([(m(V3(-.008, y, zz)), a, a * .92, FRONT, SIDE) for y, a in ((.05, .110), (.152, .110), (.156, .127), (.192, .124))], LEA, n=8, caps=(False, False), tintfn=lambda p, n: hexc("a0683f") if p.y > .15 else LEA); c.skin(c.limb(f"Foot.{q}", f"LowerLeg.{q}", V3(0, .15, 0), UP, .04))
    c.loft([(m(V3(x, .003 + r, z)), r, w, UP, SIDE) for x, r, w in ((-.128, .036, .062), (-.108, .056, .088), (.0, .082, .100), (.112, .078, .114))], LEA, n=8, power=2.5, caps=(True, False), tintfn=lambda p, n: CHAR if p.y < .03 else LEA)
    c.loft([(m(V3(x, .003 + r, z)), r, w, UP, SIDE) for x, r, w in ((.100, .084, .123), (.185, .072, .115), (.238, .046, .072))], ST, "Iron", "steel", n=8, power=2.5, caps=(False, True)); c.skin(f"Foot.{q}")

# --- Arms: puffed coat shoulders, striped sleeves, blast gauntlets ------------------------------------------------------------
for q in "RL":
    m = (lambda v: v) if q == "R" else mir; w = c.armw(q); r = lambda t, a, b=None: c.arm_ring(q, t, a, b); S0 = m(c.SH); d = m(ARM_D); W0 = m(c.WR); v = d.cross(FRONT).normalized(); inn = v if v.y < 0 else -v
    bw_ = .058; T0 = [.080 + bw_ * i for i in range(5)] + [.375]
    c.loft([r(t, .106 - .005 * i, .102 - .0045 * i) for i, t in enumerate(T0)], CREAM_D, n=7, caps=(False, False), tintfn=lambda p, n: hexc("c8412e") if int(((p - S0).dot(d) - .080) / bw_) % 2 else CREAM_D); c.skin(w)
    c.loft([r(-.115, .085, .080), r(-.060, .136, .130), r(.010, .148, .138), r(.026, .134, .126), r(.075, .144, .134), r(.108, .100, .096)], COAT, n=8, caps=(True, False), tintfn=lambda p, n: COAT_D if (p - S0).dot(d) > .085 else mixt(COAT_D, COAT, min(1, .75 + .4 * n.y))); c.skin(w)
    k = 1.24; G = W0 + d * HAND
    c.loft([(W0 + d * t, a, b, FRONT, v) for t, a, b in ((-.130, .122, .118), (-.106, .126, .122), (-.050, .098, .093), (-.018, .092, .084), (.035, .092, .062))], GAUNT, n=8, caps=(True, False), tintfn=lambda p, n: TAN if (p - W0).dot(d) < -.104 or -.05 < (p - W0).dot(d) < -.018 else GAUNT); c.skin(c.limb(f"LowerArm.{q}", f"Hand.{q}", W0, d, .03))
    c.loft([(G + d * t - inn * .012, a * k, b * k, FRONT, v) for t, a, b in ((-.062, .066, .040), (-.02, .082, .058), (.062, .070, .044))], GAUNT, n=7, power=2.6, caps=(False, True))
    for i in range(3):      # three fat padded fingers
        cc = G + FRONT * (-.052 + .052 * i) * k; g_ = GAUNT if i % 2 else dim(GAUNT, .88)
        c.loft([(cc + d * .040 - inn * .032, .031, .034, FRONT, v), (cc + d * .070 + inn * .010, .033, .032, FRONT, (v + d * .5).normalized()), (cc + d * .036 + inn * .058, .031, .027, FRONT, d), (cc - d * .012 + inn * .054, .024, .020, FRONT, d)], g_, n=4, caps=(False, False))
    c.loft([(G + FRONT * .055 - d * .048, .034, .034, d, v), (G + FRONT * .116 - d * .03 + inn * .022, .036, .034, d, v), (G + FRONT * .118 + d * .006 + inn * .044, .024, .022, d, v)], GAUNT, n=5, caps=(False, True)); c.skin(f"Hand.{q}")

# --- Fleece collar --------------------------------------------------------------------------------------------------------------
c.stack([(y, cx, a, b) for y, cx, a, b in ((.888, -.012, .200, .262), (.945, -.014, .218, .250), (.985, -.012, .172, .182))], CREAM, n=14, caps=(False, False), strip="plain", mod=lambda j, a: 1 + (.045 if round(a * 14 / 2 / math.pi - .5) % 2 else -.03)); c.skin("Chest")

# --- Head: dark skin, burnt brow, walrus moustache, enormous grin ------------------------------------------------------------------
HC = V3(.03, c.head + .155, 0); P = lambda x, y, z: HC + V3(x, y, z)
c.stack([(HC.y + .205 * math.sin(math.radians(e)), HC.x, .21 * math.cos(math.radians(e)), .215 * math.cos(math.radians(e))) for e in (-58, -24, 10, 46)], SKIN, n=12, caps=(False, False))
c.ball(P(.075, -.115, 0), (.26, .19, .30), SKIN, n=9, rows=4)
def fp(yaw, y, off):      # face surface under the nose: jaw bulge
    a = math.radians(yaw); return P(.03 + (.184 - .12 * max(0, -y - .10) + off) * math.cos(a), y, (.178 + off) * math.sin(a))
c.cloth(lambda u, v: fp(-54 + 108 * u, -.088 + .062 * (2 * u - 1) ** 2 - v * .086 * (1 - (2 * u - 1) ** 2) ** .6 - v * .004, .014), 6, 1, "6b1f22", t=.022)
c.cloth(lambda u, v: fp(-47 + 94 * u, -.088 + .052 * (2 * u - 1) ** 2 - v * .052 * (1 - (2 * u - 1) ** 2) ** .5 - v * .004, .022), 6, 1, "white", t=.016)
for g in (1, -1):
    c.ball(P(-.01, -.01, g * .208), (.080, .115, .060), SKIN, n=6, rows=3, r=(0, g * 20, 0))
    c.ball(P(.176, .034, g * .084), (.050, .106, .096), "fffaf0", n=7, rows=4, r=(0, g * -20, 0)); c.ball(P(.200, .030, g * .076), (.026, .080, .060), "2b1c1c", n=7, rows=3, r=(0, g * -16, 0)); c.ball(P(.213, .048, g * .076 + .010), (.010, .026, .022), "white", n=5, rows=3)
    c.ball(P(.150, -.036, g * .130), (.075, .070, .080), hexc("d08058"), n=6, rows=3)
    # moustache wing, singed grey at the tip
    c.loft([(P(.224, -.050, g * .002), .026, .030, UP, FRONT), (P(.234, -.062, g * .050), .038, .036, UP, FRONT), (P(.206, -.066, g * .112), .031, .032, UP, FRONT), (P(.156, -.034, g * .170), .020, .022, UP, FRONT), (P(.138, .010, g * .196), .006, .007, UP, FRONT)], HAIR, strip="beam", n=5, caps=(False, False), tintfn=lambda p, n: mixt(HAIR, "a08f84", 1 if abs(p.z) > .165 else 0))
    c.loft([(P(.02, y, g * z_), a, b, FRONT, SIDE) for y, z_, a, b in ((.09, .200, .060, .022), (-.01, .210, .056, .026), (-.10, .186, .040, .022))], HAIR, strip="beam", n=5, caps=(False, True))      # chops
c.loft([(P(.196, .104, .028), .018, .016, UP, FRONT), (P(.198, .124, .082), .030, .024, UP, FRONT), (P(.150, .104, .150), .014, .014, UP, FRONT)], HAIR, strip="beam", n=5)      # full brow
c.loft([(P(.198, .112, -.034), .018, .016, UP, FRONT), (P(.200, .134, -.066), .026, .020, UP, FRONT), (P(.192, .146, -.094), .012, .012, UP, FRONT)], HAIR, strip="beam", n=5, tintfn=lambda p, n: HAIR if p.z > -.060 else hexc("a08f84"))      # burnt stub
for yaw, y, w_, h_ in ((63, -.050, 11, .030),): c.cloth(lambda u, v: fp(yaw + w_ * (2 * u - 1), y + h_ * (1 - 2 * v) * (1, .55, 1.1)[round(u * 2)] + .012 * u, .040), 2, 1, "4a3028", t=.02)      # soot
c.ball(P(.242, -.014, 0), (.105, .092, .125), hexc("c47048"), n=8, rows=4)
c.stack([(P(0, y, 0).y, -.03, a, a) for y, a in ((-.10, .180), (.09, .212))], HAIR, n=8, caps=(False, False), mod=lambda j, a: 1 if math.cos(a) < .1 else .82, strip="beam", axis=1); c.skin("Head")

# --- Blast helmet -------------------------------------------------------------------------------------------------------------------
H = c.M.base; c.M.base = Matrix.Translation(V3(.005, c.head + .283, 0)) @ rot((0, 0, 9))
def helm(prof, tint, strip="steel", n=12, **k): c.stack([(y, .012, r * 1.02, r) for r, y in prof], tint, mat="Iron", strip=strip, n=n, caps=(False, False), sharp=45, **k)
def rivet(p, d, r=.016):
    d = Vector(d).normalized(); u = d.orthogonal().normalized(); c.loft([(V3(*p), r, r, u, d.cross(u)), (V3(*p) + d * r * .8, 1e-4, 1e-4, u, d.cross(u))], "brass", "Iron", "steel", n=5, caps=(False, False), sharp=179)
helm([(.243, .035), (.225, .145), (.135, .225), (.006, .247)], ST)
helm([(.225, -.030), (.264, -.034), (.268, .034), (.240, .052)], STD)
c.cloth(lambda u, v: (lambda a, r_: V3(.012 + r_ * math.cos(a), -.028 - .095 * v, r_ * math.sin(a)))(math.radians(104 + 152 * u), .256 + .052 * v), 6, 1, ST, t=.014, strip="steel", mat="Iron")      # neck guard
rid = [(.250, .050), (.226, .160), (.125, .242), (-.11, .242), (-.206, .160), (-.232, .050)]
c.loft([(V3(x, y, 0), .012, .036, V3(x * .9, y - .04, 0).normalized(), SIDE) for x, y in rid], STD, "Iron", "steel", n=4, power=6, caps=(False, False))
for a in (0, 26, -26, 52, -52, 104, 132, 162): a = math.radians(a); rivet((.012 + .268 * math.cos(a), -.002, .266 * math.sin(a)), (math.cos(a), 0, math.sin(a)))
# visor, thrown up like a cap peak: curved plate pivoting on temple bolts, sooty lower half
VB = c.M.base; TH = 47; c.M.base = VB @ Matrix.Translation(V3(.012, .015, 0)) @ rot((0, 0, TH)); VR = .305
def vis(yaw, y, off=0): a = math.radians(yaw); k = 1 + .10 * ss(-y / .2); return V3((VR + off) * math.cos(a) * k, y, (VR - .012 + off) * math.sin(a))
def vh(u): return .225 * (1 - .45 * abs(2 * u - 1) ** 3)
VI = c.M.base.inverted()
c.cloth(lambda u, v: vis(-74 + 148 * u, .045 - vh(u) * v), 8, 2, ST, t=.016, strip="steel", mat="Iron", tintfn=lambda p, n: dim(ST, .72) if (VI @ p).y < -.09 else ST)
c.cloth(lambda u, v: vis(-74 + 148 * u, .053 - vh(u) - .030 * v, .011), 8, 1, "brass", t=.034, strip="steel", mat="Iron")      # rolled lip
c.cloth(lambda u, v: vis(-36 + 72 * u, -.018 - .095 * v, .013), 3, 1, STD, t=.036, strip="steel", mat="Iron")                                                 # window frame
c.cloth(lambda u, v: vis(-29 + 58 * u, -.036 - .059 * v, .019), 3, 1, "ffc23c", t=.046)
for g in (-52, 52): rivet(vis(g, -.01), vis(g, 0)); rivet(vis(g, -.09), vis(g, 0))
c.M.base = VB
for g in (1, -1):
    c.M.beam((.012, .015, g * .283), (.012 + .12 * math.cos(math.radians(TH - 6)), .015 + .12 * math.sin(math.radians(TH - 6)), g * .283), w=.05, d=.016, mat="Iron", strip="steel", tint=STD, bevel=0)
    c.M.lathe([(.042, 0), (.034, .036), (0, .044)], (.012, .015, g * .280), 7, tint="brass", r=(90 * g, 0, 0), caps=False)
# lamp on the camera side
LX, LY, LZ = .060, .125, .262
c.M.box((.05, .05, .06), (.03, LY - .02, LZ - .03), "Iron", "plate", STD, bevel=0)
c.loft([(V3(LX + x, LY, LZ), q, q, UP, SIDE) for x, q in ((-.045, .024), (-.025, .046), (.045, .058), (.062, .052))], "brass", "Iron", "steel", n=8, caps=(True, False))
c.M.lathe([(.053, 0), (0, .020)], (LX + .058, LY, LZ), 8, "Lamp", "glow", "glow", r=(0, 0, -90), caps=False)
c.lamp = VB @ V3(LX + .10, LY, LZ); c.M.base = H; c.skin("Head")

# --- Powder kegs, rack and fuse ---------------------------------------------------------------------------------------------------------
for g in (1, -1):
    old = c.M.base; c.M.base = Matrix.Translation(V3(-.300, .775, g * .122)) @ rot((g * 9, 0, 4)); h = .175; IV = c.M.base.inverted()
    def kt(p, n, IV=IV): q = IV @ p; return hexc("e0b070") if n.y > .8 else dim(KEG, .85 + .3 * (int((math.atan2(q.z, q.x) + 7) / (2 * math.pi) * 9 + .5) % 2))
    c.M.lathe([(.084, -h), (.112, -h * .42), (.112, h * .42), (.086, h), (0, h - .022)], (0, 0, 0), 9, "Timber", "planks", KEG, caps=False, dens=D, jitter=0, axis=1, sharp=40, tintfn=kt)
    for y, a_, b_ in ((-.112, .103, .108), (.112, .108, .103)): c.M.lathe([(a_ + .008, y - .019), (b_ + .008, y + .019)], (0, 0, 0), 9, "Iron", "steel", "brass", caps=False, jitter=0)
    c.M.cyl(.024, .05, (0, h + .006, 0), n=5, mat="Timber", strip="plain", tint=LEA, r2=.016); c.M.base = old
c.M.box((.05, .30, .30), (-.205, .76, 0), "Timber", "planks", "ochre_dark", bevel=0); c.M.box((.235, .035, .44), (-.300, .595, 0), "Timber", "beam", "ochre", bevel=0)
c.loft([(V3(-.312, .775 + y, 0), .124, .250, FRONT, SIDE) for y in (-.024, .024)], LEA, n=12, caps=(False, False), power=3); c.skin("Chest")
# fuse cord coil on the camera side; the loose end is still smouldering
q0 = V3(-.315, .775, .272)
c.tube([q0 + V3(math.cos(a) * .076, math.sin(a) * .076, .014 * math.sin(a * .5)) for a in (2 * math.pi * i / 9 for i in range(10))], .021, "ecc98a", n=4, caps=(False, False), tintfn=lambda p, n: hexc("ecc98a") if n.z > .2 else hexc("c79a58"))
c.M.box((.035, .080, .062), q0 + V3(0, .076, .0), "Timber", "plain", LEA, bevel=0); c.skin("Chest")
def fw(p): t = ss((.74 - p.y) / .10); return {k: v for k, v in (("Chest", 1 - t), ("Fuse", t)) if v > .001}
c.tube([q0 + V3(.0, -.070, .012), q0 + V3(-.050, -.165, .024), q0 + V3(-.040, -.245, .018)], .013, "ecc98a", n=4, caps=(False, False))
c.ball(q0 + V3(-.038, -.252, .018), (.036, .042, .036), "glow", "glow", n=5, rows=2, mat="Lamp"); c.skin(fw)

# --- Pick: short thick spike, splitting wedge behind ------------------------------------------------------------------------------------------
K = c.K
c.loft([(kp(x, o), a, b, STRIKE, THICK) for x, o, a, b in ((HL0 - .012, .004, .028, .025), (HL0 + .045, .004, .031, .027), (0, -.004, .022, .021), (HL1 + .060, 0, .032, .026))], "ochre", strip="beam", n=7, node=K, tintfn=lambda p, n: hexc("c8412e") if (p - GRIP0).x < HL0 + .03 else PAL["ochre"])
c.loft([(kp(x, 0), .032, .030, STRIKE, THICK) for x in (.12, .19)], CREAM, n=7, node=K, caps=(False, False))
c.loft([(kp(HL1 + x, 0), a, b, STRIKE, THICK) for x, a, b in ((-.070, .044, .040), (-.060, .056, .052), (.040, .056, .052), (.048, .044, .040))], "brass", "Iron", "steel", n=8, node=K, power=4)
c.loft([(kp(HL1 - .010 - .30 * s_ * s_, s_), a, b, FRONT, THICK) for s_, a, b in ((-.250, .082, .005), (-.200, .072, .022), (-.05, .050, .046), (.05, .050, .046), (.19, .034, .029), (SPIKE, .004, .004))], ST, "Iron", "steel", n=6, node=K, power=2.4,
       tintfn=lambda p, n: hexc("e6e6e0") if (p - GRIP0).dot(STRIKE) > .185 or (p - GRIP0).dot(STRIKE) < -.20 else hexc("e8602c"))


# --- Personal loops ------------------------------------------------------------------------------------------------------------------------------
def my_idle(c, t):
    """Rocks from heels to toes, strokes and pats his barrel chest with the free gauntlet, looks round for applause."""
    rk = S(t * 2); b = S(t * 2, .12); pat = track([(0, 0, "s"), (.12, 0, "s"), (.24, 1, "s"), (.70, 1, "s"), (.84, 0, "s"), (1, 0, "s")], t); w = S(t)
    look = track([(0, 0, "s"), (.15, 0, "s"), (.27, 1, "s"), (.52, 1, "s"), (.64, -.35, "s"), (.84, -.35, "s"), (.95, 0, "s"), (1, 0, "s")], t)
    slap = track([(0, 0, "l"), (.28, 0, "s"), (.32, 1, "s"), (.36, 0, "i"), (.40, 1, "s"), (.44, 0, "i"), (.48, 1, "s"), (.52, 0, "i"), (1, 0, "l")], t)
    p = Pose(c).body((-.012 + .020 * rk, -.018 - .004 * b, .010 * w), (1.5 * w, -8, 1 - 2.0 * rk), (-1.5 * w, 0, 3 + .8 * rk), (0, 2, 4 + 1.2 * b + 1.5 * pat), (0, look * -6, -1), (4 * look, look * -24, 2 - 1.5 * b + 3 * pat))
    p.leg("R", .03, 7 * max(0, -rk), z=.055, toe=-18).leg("L", -.02, 7 * max(0, -rk), z=.05, toe=20).pick(V3(.17, .492, .43), V3(-.10, -1, .05), V3(1, -.10, .12), poleR=(-.8, -.1, .6))
    A = V3(.10, c.hip + .14 + .004 * b, -.415); B = p.T["Chest"] @ V3(.312 + .06 * slap, .655 + .03 * S(t * 4) * (1 if t > .52 else 0) * pat, -.185 - .02 * slap)
    return p.hand("L", A.lerp(B, pat) + V3(.10, 0, -.06) * math.sin(math.pi * pat), V3(.5, -.75, .1).lerp(V3(.05, .85, .35), pat), V3(.35, -.2, .9).lerp(V3(-.15, .1, 1), pat), pole=V3(-.45, .05, -1).lerp(V3(-.1, -.5, -1), pat))
c.custom["Idle"] = my_idle

def my_celebrate(c, t):
    """Shoves down an imaginary plunger, then goes off like the charge: both arms and belly thrown up."""
    k = track([(0, .55, "s"), (.16, -.6, "s"), (.32, -1, "i"), (.40, -1, "l"), (.56, 1, "o"), (.80, .85, "s"), (1, .55, "s")], t); u = (k + 1) / 2; hop = track([(0, 0, "l"), (.40, 0, "l"), (.54, .10, "o"), (.68, 0, "i"), (.75, -.035, "o"), (.86, 0, "s"), (1, 0, "s")], t); air = max(0, hop); sh = S(t * 4) * u; dy = c.dy
    p = Pose(c).body((-.03 * (1 - u), -.015 - .075 * (1 - u) + hop, 0), (0, -10, -9 * (1 - u) + 2), (2 * sh, 0, -10 * (1 - u) + 4 * u), (2 * sh, 0, -8 * (1 - u) + 7 * u), (0, 0, 3), (3 * sh, -24 * u - 8, 9 * (1 - u) + 8 * u))
    p.leg("R", .03, -min(22, air * 200), air * .93, z=.075, toe=-18).leg("L", .0, -min(22, air * 200), air * .93, z=.075, toe=18)
    lo, hi = V3(.36, .60 + dy, .26), V3(-.13, 1.38 + dy + .02 * sh + hop, .48); mid = .12 * math.sin(math.pi * u)
    p.pick(lo.lerp(hi, u) + V3(mid, 0, .02), V3(1, .30, .35).lerp(V3(-.12, 1, .30), u), V3(.3, -1, .1).lerp(V3(1, -.2, .1), u), poleR=(-.6, -.5, .9))
    lo, hi = V3(.35, .60 + dy, -.18), V3(.10, 1.36 + dy - .02 * sh + hop, -.50); return p.hand("L", lo.lerp(hi, u) + V3(mid, 0, -.02), V3(.1, .6, .8).lerp(V3(.25, 1, -.2), u), V3(1, -.5, .1).lerp(V3(-.1, .9, -.4), u), pole=(-.2, -.6, -.9))
c.custom["Celebrate"] = my_celebrate

def my_rest(c, t):
    """Sits down with short legs out, both gauntlets on the belly, dozing until his own snore wakes him."""
    b = S(t * 2); nod = track([(0, 0, "s"), (.45, .75, "s"), (.60, 1, "s"), (.66, -.25, "o"), (.76, .05, "s"), (1, 0, "s")], t)
    p = Pose(c).body((-.12, c.sit - c.hip, 0), (0, -4, 13), (0, 0, -5 + 1.2 * b), (0, 0, -5 + 1.6 * b), (0, -4, -2 - 7 * nod), (3 * nod, -8, 2 - 15 * nod - b))
    p.leg("R", .155, 4, z=.075, toe=-20, knee=(.5, 1, .3)).leg("L", .125, 4, z=.075, toe=22, knee=(.5, 1, -.3)); Q = p.T["Chest"]
    for q, g in (("R", 1), ("L", -1)): p.hand(q, Q @ V3(.355 + .006 * b, .60 + (.02 if g > 0 else -.01), g * .135), V3(.1, .9, .15 * g), V3(.1, 0, -g), pole=(-.3, -.5, g))
    return p.lay(V3(.12, .045, .57), V3(1, 0, .12), V3(-.12, .02, 1))
c.custom["Rest"] = my_rest

if os.environ.get("TRIS"):
    for part in c.M.parts + c.K.parts: print("PART", part.name, sum(len(f.vertices) - 2 for f in part.data.polygons), [round(v, 2) for v in CI @ part.data.vertices[0].co])
c.finish()
