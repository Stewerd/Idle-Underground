"""Common-tier miner: one skinned mesh, reusable skeleton, rigid pickaxe, twelve baked clips.

Idle, Mine, Walk, Carry and Celebrate are posed here. The other seven come from crew.py, shared with the higher tiers.

Game space: faces +X, +Z is the character's right (camera side), origin on the floor between the feet.
"""
from props import *

reset(21)
FRONT = Vector((1, 0, 0)); UP = Vector((0, 1, 0))
V3 = lambda *a: Vector(a)

# --- Skeleton (rest joints, right side; left mirrors Z) -------------------------------------------------
ARM_D = V3(0, -.66, .75).normalized(); UA, LA, HAND = .235, .225, .085
SH = V3(.0, .955, .235); EL = SH + ARM_D * UA; WR = EL + ARM_D * LA; GRIP = WR + ARM_D * HAND
HIP, KNEE, ANK = V3(0, .50, .118), V3(.012, .295, .128), V3(-.012, .105, .132)
mir = lambda v: Vector((v.x, v.y, -v.z))
BONES = [("Hips", None, V3(0, .50, 0), V3(0, .60, 0)), ("Spine", "Hips", V3(0, .60, 0), V3(0, .78, 0)), ("Chest", "Spine", V3(0, .78, 0), V3(0, 1.0, 0)),
         ("Neck", "Chest", V3(.01, 1.0, 0), V3(.015, 1.07, 0)), ("Head", "Neck", V3(.015, 1.07, 0), V3(.015, 1.5, 0)), ("Beard", "Head", V3(.14, 1.05, 0), V3(.20, .82, 0))]
for s, m in (("R", lambda v: v), ("L", mir)):
    BONES += [(f"UpperArm.{s}", "Chest", m(SH), m(EL)), (f"LowerArm.{s}", f"UpperArm.{s}", m(EL), m(WR)), (f"Hand.{s}", f"LowerArm.{s}", m(WR), m(WR + ARM_D * .14)),
              (f"UpperLeg.{s}", "Hips", m(HIP), m(KNEE)), (f"LowerLeg.{s}", f"UpperLeg.{s}", m(KNEE), m(ANK)), (f"Foot.{s}", f"LowerLeg.{s}", m(ANK), m(V3(.15, .04, .14)))]
PARENT = {b[0]: b[1] for b in BONES}; JOINT = {b[0]: b[2] for b in BONES}

M = Node("Miner"); K = Node("Pickaxe"); WEIGHTS = []
D = 2.0   # doubled texel density on the character


def ss(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)


def skin(w):
    """Give every part added since the last call a weight: a bone name or fn(point) -> {bone: weight}."""
    inv = C.inverted()
    for p in M.parts[len(WEIGHTS):]:
        WEIGHTS.append([({w: 1.0} if isinstance(w, str) else w(inv @ v.co)) for v in p.data.vertices])


def chain(*stops):
    """Blend along Y between bones: (bone, y centre of blend to next, half width)."""
    def f(p):
        out = {}; rest = 1.0
        for b, y, h in stops[:-1]:
            t = ss((p.y - (y - h)) / (2 * h)); out[b] = rest * (1 - t); rest *= t
        out[stops[-1][0]] = rest; return {k: v for k, v in out.items() if v > .001}
    return f


def limb(b0, b1, joint, d, h):
    return lambda p: (lambda t: {k: v for k, v in ((b0, 1 - t), (b1, t)) if v > .001})(ss(((p - joint).dot(d) + h) / (2 * h)))


def loft(rings, mat="Timber", strip="plain", tint="denim", n=10, caps=(True, True), fn=None, mod=None, tintfn=None, sharp=60, node=None, jitter=0, power=2.0, flat=0, axis=None):
    """rings: (centre, radius_u, radius_v, u axis, v axis). power>2 squares the section."""
    bm = bmesh.new(); R = []
    for j, (c, ru, rv, u, v) in enumerate(rings):
        row = []
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n; ca, sa = math.cos(a), math.sin(a); k = (abs(ca) ** power + abs(sa) ** power) ** (-1 / power)
            if mod: k *= mod(j, a)
            row.append(bm.verts.new(Vector(c) + Vector(u) * ru * ca * k + Vector(v) * rv * sa * k))
        R.append(row)
    for A, B in zip(R, R[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    for on, r in ((caps[0], R[0]), (caps[1], R[-1])):
        if on: bm.faces.new(r)
    (node or M).mesh(bm, mat, strip, tint, smooth=not flat, sharp=sharp, dens=D, jitter=jitter, tintfn=tintfn, axis=axis, label="loft")


def ball(at, size, tint, strip="plain", n=10, rows=5, r=(0, 0, 0), mat="Timber", **k):
    prof = [(math.sin(math.pi * i / rows) * .5, -math.cos(math.pi * i / rows) * .5) for i in range(rows + 1)]
    old = M.base; M.base = old @ Matrix.Translation(at) @ rot(r) @ Matrix.Diagonal((*size, 1))
    M.lathe(prof, (0, 0, 0), n, mat, strip, tint, caps=False, sharp=70, jitter=0, **k); M.base = old


# --- Torso --------------------------------------------------------------------------------------------------
TORSO = [(.40, .0, .10, .13), (.45, .0, .185, .225), (.53, .015, .232, .262), (.63, .035, .255, .275), (.74, .03, .240, .268), (.86, .01, .200, .258), (.95, -.005, .160, .225), (1.02, .0, .105, .135), (1.08, .01, .09, .10)]
def torso(y):
    for a, b in zip(TORSO, TORSO[1:]):
        if y <= b[0]: t = (y - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * t for i in range(1, 4)]
    return TORSO[-1][1:]
def on(y, deg, off=.0):   # point on the torso; 0 deg = front, +90 = right
    cx, rx, rz = torso(y); a = math.radians(deg); return V3(cx + (rx + off) * math.cos(a), y, (rz + off) * math.sin(a))
TW = chain(("Hips", .57, .07), ("Spine", .77, .09), ("Chest", 0, 1))
loft([(V3(cx, y, 0), rx, rz, FRONT, V3(0, 0, 1)) for y, cx, rx, rz in TORSO[:5]], tint="denim", n=16, caps=(False, False)); skin(TW)
loft([(V3(cx, y, 0), rx, rz, FRONT, V3(0, 0, 1)) for y, cx, rx, rz in TORSO[4:]], tint="cloth_cream", n=16, caps=(False, False)); skin(TW)


def shell(pts, tint, strip="plain", t=.014, mat="Timber"):
    """Raised patch from a grid of (y, degrees); edges fold back to the body."""
    nu, nv = len(pts), len(pts[0]); bm = bmesh.new(); O = [[bm.verts.new(on(*q, t)) for q in row] for row in pts]
    for i in range(nu - 1):
        for j in range(nv - 1): bm.faces.new((O[i][j], O[i][j + 1], O[i + 1][j + 1], O[i + 1][j]))
    rim = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    I = [bm.verts.new(on(*pts[i][j], -.006)) for i, j in rim]
    for k in range(len(rim)):
        a, b = rim[k], rim[(k + 1) % len(rim)]; bm.faces.new((O[a[0]][a[1]], O[b[0]][b[1]], I[(k + 1) % len(rim)], I[k]))
    M.mesh(bm, mat, strip, tint, dens=D, jitter=0, sharp=65, label="shell"); skin(TW)


shell([[(y, a) for a in (-w, -w / 2, 0, w / 2, w)] for y, w in ((.72, 50), (.80, 46), (.89, 43))], "denim", t=.016)          # bib
shell([[(y, a) for a in (98, 131, 164, 196, 229, 262)] for y in (.72, .80)], "denim", t=.020)                                      # back yoke
for s in (1, -1):                                                                                                               # straps over the shoulder
    path = [(.88, 34), (.955, 46), (1.0, 78), (.96, 128), (.76, 156)]
    shell([[(y, s * (a - w)), (y, s * (a + w))] for (y, a), w in zip(path, (9, 10, 15, 13, 9))], "leather", t=.024)
    p = on(.885, s * 34, .03); M.cyl(.026, .016, p, n=6, tint="brass", strip="steel", r=(0, 0, -78)); skin("Chest")
# belt, buckle, pouch, mended patch
BY = .575
loft([(V3(torso(y)[0], y, 0), torso(y)[1] + o, torso(y)[2] + o, FRONT, V3(0, 0, 1)) for y, o in ((BY - .036, .004), (BY - .030, .024), (BY + .030, .024), (BY + .036, .004))], tint="leather_dark", strip="plain", n=16, caps=(False, False)); skin(TW)
M.box((.03, .085, .10), on(BY, 0, .028), "Iron", "steel", "brass", bevel=0); skin("Hips")
M.box((.075, .105, .10), on(BY - .055, 62, .045), "Timber", "plain", "leather", r=(0, -62, 0), bevel=0); skin("Hips")
M.box((.085, .045, .11), on(BY - .02, 62, .05), "Timber", "plain", "leather_dark", r=(0, -62, 0), bevel=0); skin("Hips")

# --- Legs and boots -------------------------------------------------------------------------------------------
for s, m in (("R", lambda v: v), ("L", mir)):
    Z = V3(0, 0, 1)
    def lw(p, s=s, m=m):
        a = ss((p.y - .42) / .12); k = ss((.35 - p.y) / .11)
        return {b: w for b, w in (("Hips", a * .85), (f"UpperLeg.{s}", (1 - a * .85) * (1 - k)), (f"LowerLeg.{s}", (1 - a * .85) * k)) if w > .001}
    loft([(m(c), ru, rv, FRONT, Z) for c, ru, rv in ((V3(.0, .52, .11), .125, .11), (V3(.005, .43, .122), .130, .118), (V3(.01, .355, .126), .115, .108), (V3(.014, .295, .128), .108, .102), (V3(.008, .235, .130), .108, .102), (V3(.0, .185, .131), .112, .106), (V3(-.004, .165, .131), .095, .09))],
         tint="denim", n=9, caps=(False, True)); skin(lw)
    fold = "denim_dark"
    loft([(m(V3(0, y, .131)), q, q * .95, FRONT, Z) for y, q in ((.166, .100), (.170, .120), (.205, .121), (.211, .106))], tint=fold, n=9, caps=(False, False)); skin(f"LowerLeg.{s}")
    foot = f"Foot.{s}"
    loft([(m(V3(-.008, y, .132)), a, b, FRONT, Z) for y, a, b in ((.05, .098, .088), (.12, .092, .084), (.185, .099, .092))], tint="leather", strip="plain", n=9, caps=(False, False)); skin(limb(foot, f"LowerLeg.{s}", V3(0, .15, 0), UP, .04))
    # foot: sections along X, flat to the floor, bulbous toe
    sec = [(-.115, .040, .055), (-.10, .066, .078), (-.01, .078, .088), (.10, .069, .100), (.20, .050, .084), (.222, .044, .052)]
    def boot(c, nn): return PAL["leather_dark"] if c.y < .030 else PAL["leather"]
    bm = bmesh.new(); R = []
    for x, h, w in sec:
        row = []
        for i in range(10):
            zz, yy = ((-.72, .0), (-1, .0), (-1.03, .034), (-.93, .062), (-.62, 1.65), (0, 2.0), (.62, 1.65), (.93, .062), (1.03, .034), (1, .0))[i]
            yy = yy * h if yy > 1 else (yy if i not in (3, 7) else h * .95)
            row.append(bm.verts.new(m(V3(x, max(.004, yy), .138 + zz * w))))
        R.append(row)
    for A, B in zip(R, R[1:]):
        for i in range(10): bm.faces.new((A[i], A[(i + 1) % 10], B[(i + 1) % 10], B[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1])
    M.mesh(bm, "Timber", "plain", "leather", dens=D, jitter=0, tintfn=boot, sharp=62, label="boot"); skin(foot)

    # --- Arms --------------------------------------------------------------------------------------------------
    d = m(ARM_D); v = d.cross(FRONT).normalized(); S0, E0, W0 = m(SH), m(EL), m(WR)
    def aw(p, s=s, S0=S0, E0=E0, d=d):
        c = 1 - ss(((p - S0).dot(d) + .07) / .13); e = ss(((p - E0).dot(d) + .045) / .09)
        return {b: w for b, w in (("Chest", c), (f"UpperArm.{s}", (1 - c) * (1 - e)), (f"LowerArm.{s}", (1 - c) * e)) if w > .001}
    loft([(S0 + d * t, a, b, FRONT, v) for t, a, b in ((-.10, .085, .075), (-.045, .115, .105), (.03, .118, .108), (.11, .102, .096), (.215, .088, .085))], tint="cloth_cream", n=9, caps=(True, False)); skin(aw)
    loft([(E0 + d * t, a, a, FRONT, v) for t, a in ((-.040, .086), (-.036, .101), (.018, .103), (.024, .078))], tint=tuple(c * .86 for c in PAL["cloth_cream"]), n=9, caps=(False, True)); skin(limb(f"UpperArm.{s}", f"LowerArm.{s}", E0 + d * .02, d, .09))
    loft([(E0 + d * t, a, a * .95, FRONT, v) for t, a in ((.0, .072), (.06, .076), (.15, .060))], tint="skin", strip="plain", n=8, caps=(False, False)); skin(aw)
    # glove: flared cuff, palm, four wrapped fingers, thumb
    hw = limb(f"LowerArm.{s}", f"Hand.{s}", W0, d, .03)
    loft([(W0 + d * t, a, b, FRONT, v) for t, a, b in ((-.092, .074, .072), (-.088, .088, .086), (-.05, .075, .073), (-.005, .062, .056), (.03, .074, .050))], tint="leather", strip="plain", n=8, caps=(True, False)); skin(hw)
    G0 = W0 + d * HAND; inn = v if v.y < 0 else -v    # palm side points to the body, below the haft
    loft([(G0 + d * t - inn * .012, a, b, FRONT, v) for t, a, b in ((-.062, .066, .040), (-.03, .080, .056), (.025, .082, .058), (.062, .070, .044))], tint="leather", strip="plain", n=8, power=2.6); skin(f"Hand.{s}")
    for i in range(4):
        x = -.057 + .038 * i; c = G0 + FRONT * x
        loft([(c + d * .040 - inn * .030, .0195, .030, FRONT, v), (c + d * .066 + inn * .010, .0205, .028, FRONT, (v + d * .5).normalized()), (c + d * .034 + inn * .054, .0195, .024, FRONT, d), (c - d * .012 + inn * .052, .017, .018, FRONT, d)],
             tint="leather" if i % 2 else tuple(q * .9 for q in PAL["leather"]), strip="plain", n=5, caps=(False, False)); skin(f"Hand.{s}")
    loft([(G0 + FRONT * .05 - d * .045 + inn * .0, .028, .028, d, v), (G0 + FRONT * .098 - d * .03 + inn * .022, .029, .027, d, v), (G0 + FRONT * .100 + d * .004 + inn * .040, .021, .020, d, v)], tint="leather", strip="plain", n=6); skin(f"Hand.{s}")
M.box((.012, .10, .10), V3(.120, .345, .135), "Timber", "plain", "red", r=(5, 0, -6), bevel=0); skin("UpperLeg.R")    # knee patch

# --- Neckerchief ------------------------------------------------------------------------------------------------
loft([(V3(cx, y, 0), rx, rz, FRONT, V3(0, 0, 1)) for y, cx, rx, rz in ((.955, -.02, .16, .20), (.99, -.02, .175, .205), (1.050, -.01, .140, .150))], tint="red", n=12, caps=(False, False)); skin("Chest")
M.poly([(-.135, 1.03, -.15), (-.135, 1.03, .15), (-.215, .965, .10), (-.215, .965, -.10), (-.245, .85, 0)], [(0, 1, 2, 3), (3, 2, 4)], "Timber", "plain", "red", dens=D, jitter=0); skin("Chest")

# --- Head -----------------------------------------------------------------------------------------------------------
HC = V3(.03, 1.225, 0)
ball(HC, (.40, .42, .40), "skin", n=10, rows=6); skin("Head")
loft([(V3(-.012, y, 0), a, b, FRONT, V3(0, 0, 1)) for y, a, b in ((1.09, .15, .165), (1.12, .195, .205), (1.22, .212, .216), (1.33, .205, .212))], tint="beard", strip="beam", axis=1, n=12, caps=(False, False),
     mod=lambda j, a: .90 if math.cos(a) > .5 else 1.0); skin("Head")        # hair behind the face
for s in (1, -1):
    ball(V3(.02, 1.215, s * .222), (.075, .105, .055), "skin", n=6, rows=4, r=(0, s * 20, 0)); skin("Head")
    # brow, eye, highlight, cheek
    ball(V3(.221, 1.236, s * .084), (.024, .074, .054), hexc("2b2530"), n=7, rows=3, r=(0, s * -22, 0)); skin("Head")
    ball(V3(.2345, 1.253, s * .084 + .010), (.010, .021, .018), "white", n=5, rows=2); skin("Head")
    loft([(V3(.236, 1.283, s * .035), .017, .016, UP, FRONT), (V3(.236, 1.300, s * .078), .025, .020, UP, FRONT), (V3(.196, 1.288, s * .135), .012, .013, UP, FRONT)], tint="beard", strip="beam", n=6); skin("Head")
    ball(V3(.176, 1.178, s * .108), (.075, .075, .095), hexc("ea9c7c"), n=7, rows=3); skin("Head")
    # moustache
    loft([(V3(.255, 1.150, s * .005), .034, .034, UP, FRONT), (V3(.268, 1.138, s * .055), .047, .040, UP, FRONT), (V3(.238, 1.112, s * .115), .037, .034, UP, FRONT), (V3(.195, 1.112, s * .168), .021, .022, UP, FRONT), (V3(.170, 1.142, s * .200), .006, .008, UP, FRONT)],
         tint=hexc("cc6a3d"), strip="beam", n=6); skin("Head")
ball(V3(.272, 1.195, 0), (.095, .088, .105), hexc("e8927a"), n=8, rows=5); skin("Head")
# beard: broad mass from ear to ear, scalloped into locks
def bw(p):
    t = ss((1.09 - p.y) / .16) * ss((p.x - .02) / .12); return {k: v for k, v in (("Head", 1 - t), ("Beard", t)) if v > .001}
BR = [(1.225, .035, .175, .205), (1.150, .055, .185, .212), (1.075, .090, .185, .212), (1.000, .125, .172, .192), (.930, .155, .140, .152), (.870, .172, .095, .098), (.822, .180, .035, .036)]
loft([(V3(cx, y, 0), rx, rz, V3(1, (-.42, -.25, -.08, 0, 0, 0, 0)[i], 0), V3(0, 0, 1)) for i, (y, cx, rx, rz) in enumerate(BR)], tint="beard", strip="beam", axis=1, n=16, caps=(False, False), sharp=80,
     mod=lambda j, a: 1 + (.055 if j > 1 else .02) * (1 if int(round(a / (2 * math.pi) * 16 - .5)) % 2 else -1),
     tintfn=lambda c, n: tuple(q * (1.06 if int((math.atan2(c.z, c.x - .1) / math.pi * 8 + 32)) % 2 else .90) * (.80 + .25 * min(1, max(0, (c.y - .82) / .3))) for q in PAL["beard"])); skin(bw)

# --- Helmet -----------------------------------------------------------------------------------------------------------
H = M.base; M.base = Matrix.Translation(V3(.005, 1.315, 0)) @ rot((0, 0, 5))
def helm(prof, tint, strip="plate", mat="Iron", n=14, fr=0, **k):
    loft([(V3(.012 + fr * max(0, r - .235), y, 0), r * 1.03 + fr * max(0, r - .235), r, FRONT, V3(0, 0, 1)) for r, y in prof], mat, strip, tint, n=n, caps=(False, False), sharp=50, **k)
helm([(.215, -.012), (.292, -.018), (.298, -.004), (.245, .018), (.236, .022)], "copper", fr=.55)
helm([(.236, .018), (.236, .070), (.220, .130), (.180, .188), (.105, .228), (.0, .240)], "copper")
helm([(.2435, .020), (.2425, .056)], "leather_dark", "plain", "Timber")
# crest ridge front to back
ridge = [(.262, .060), (.250, .130), (.205, .200), (.125, .247), (.012, .262), (-.10, .247), (-.182, .200), (-.228, .130), (-.240, .060)]
loft([(V3(x, y, 0), .026, .030, Vector((x * .9, y - .06, 0)).normalized(), V3(0, 0, 1)) for x, y in ridge], "Iron", "steel", "brass", n=4, power=1)
# lamp and bracket
M.box((.05, .10, .085), (.250, .098, 0), "Iron", "plate", "iron_dark", bevel=0)
loft([(V3(x, .108, 0), q, q, UP, V3(0, 0, 1)) for x, q in ((.262, .034), (.275, .056), (.326, .074), (.334, .062))], "Iron", "steel", "brass", n=10)
M.lathe([(.060, 0), (0, .020)], (.333, .108, 0), 10, "Lamp", "glow", "glow", r=(0, 0, -90), caps=False)
LAMP = M.base @ V3(.37, .108, 0); M.base = H; skin("Head")

# --- Pack, bedroll, tin cup --------------------------------------------------------------------------------------------
M.box((.17, .30, .32), (-.275, .80, 0), "Timber", "plain", "roof_moss", bevel=.045, taper=(.8, .88), dens=D)
M.box((.19, .10, .34), (-.272, .915, 0), "Timber", "plain", tuple(c * .78 for c in PAL["roof_moss"]), bevel=.035, r=(0, 0, 6), dens=D)
for z in (-.09, .09):
    M.box((.03, .17, .035), (-.365, .855, z), "Timber", "plain", "leather", bevel=0, r=(0, 0, 4)); M.box((.018, .035, .045), (-.380, .80, z), "Iron", "steel", "brass", bevel=0)
loft([(V3(-.285, 1.015, z), q, q, FRONT, UP) for z, q in ((-.205, .048), (-.215, .068), (-.20, .078), (.20, .078), (.215, .068), (.205, .048))], tint="roof_teal", n=8)
for z in (-.12, .12): loft([(V3(-.285, 1.015, z + q), a, a, FRONT, UP) for q, a in ((-.018, .087), (.018, .087))], tint="leather", strip="plain", n=8, caps=(False, False))
M.lathe([(.036, -.045), (.042, .045), (.034, .045), (.030, -.02)], (-.27, .735, .205), 6, "Iron", "steel", "steel", r=(12, 0, 8)); skin("Chest")

# --- Pickaxe: authored through the right fist at rest; haft along +X, spikes along the arm direction ---------------------
s_ = ARM_D; w_ = s_.cross(FRONT).normalized()
HL0, HL1 = -.235, .43       # butt and head positions from the grip
def kp(x, s, w=0): return GRIP + FRONT * x + s_ * s + w_ * w
loft([(kp(x, o), a, b, s_, w_) for x, o, a, b in ((HL0 - .01, .004, .020, .018), (HL0 + .02, .004, .029, .024), (.0, -.004, .022, .020), (.20, .002, .024, .020), (HL1 + .055, 0, .031, .023))], tint="timber_old", strip="beam", n=8, node=K)
for x in (.15, .19): loft([(kp(x + q, 0), .030, .028, s_, w_) for q in (-.015, .015)], tint="cloth_cream", n=6, node=K)          # cord repair
loft([(kp(x, 0), .045, .042, s_, w_) for x in (HL1 - .055, HL1 + .035)], "Iron", "plate", "iron_dark", n=8, node=K, power=4)
SPIKE = .285
loft([(kp(HL1 - .010 - .30 * abs(q) ** 2.0, q), a, b, FRONT, w_) for q, a, b in ((-.235, .044, .010), (-.215, .046, .016), (-.12, .038, .028), (-.045, .040, .037), (.045, .040, .037), (.13, .035, .030), (.22, .022, .019), (SPIKE, .004, .004))], "Iron", "plate", "rust", n=8, node=K, power=3.2,
     tintfn=lambda c, n: PAL["iron"] if abs((c - GRIP).dot(s_)) > .185 else tuple(q * random.uniform(.85, 1.05) for q in PAL["rust"]))
TIP = kp(HL1 - .010 - .30 * SPIKE ** 2, SPIKE)

LOAD = V3(.40, .70, 0)

# =================================================== rig ==================================================
sc = bpy.context.scene
def build(nd, ao=True):
    bm = bmesh.new(); mats = []; me = bpy.data.meshes.new(nd.name)
    for p in nd.parts:
        m = p.data.materials[0]
        if m not in mats: mats.append(m)
        t = p.data.copy()
        for f in t.polygons: f.material_index = mats.index(m)
        bm.from_mesh(t); bpy.data.meshes.remove(t)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(nd.name, me); sc.collection.objects.link(o)
    me.color_attributes.active_color_name = "Col"; me.color_attributes.render_color_index = 0
    return o
if os.environ.get("TRIS"):
    k = 0
    for part in M.parts + K.parts: print("PART", part.name, sum(len(f.vertices) - 2 for f in part.data.polygons), part.data.polygons[0].area > 0 and [round(x, 2) for x in part.data.vertices[0].co])
body, pick = build(M), build(K)
src = bpy.data.collections.new("SOURCE_PARTS"); sc.collection.children.link(src)     # editable separate parts
for nd in (M, K):
    for p in nd.parts: src.objects.link(p)
src.hide_render = True; bpy.context.view_layer.update()
bake_ao([body], dist=.3, strength=.8); bake_ao([pick], dist=.2)

arm = bpy.data.armatures.new("MinerRig"); rig = bpy.data.objects.new("MinerRoot", arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
c3 = C.to_3x3()
for name, par, a, b in BONES:
    e = arm.edit_bones.new(name); e.head = c3 @ a; e.tail = c3 @ b
    e.align_roll(c3 @ (FRONT if abs((b - a).normalized().dot(FRONT)) < .8 else UP))
    if par: e.parent = arm.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT")
for b in BONES: body.vertex_groups.new(name=b[0])
i = 0
for part in WEIGHTS:
    for w in part:
        for b, v in w.items(): body.vertex_groups[b].add([i], v, "REPLACE")
        i += 1
assert i == len(body.data.vertices)
for o in (body, pick):
    m = o.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 60
bpy.context.view_layer.objects.active = body
for o in (body, pick):
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier="WeightedNormal")
body.parent = rig; body.modifiers.new("Armature", "ARMATURE").object = rig
CI = C.inverted(); REST = {b.name: b.matrix_local.copy() for b in arm.bones}

def attach(o, bone):
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bone
    L = arm.bones[bone].length; o.matrix_parent_inverse = (REST[bone] @ Matrix.Translation((0, L, 0))).inverted()
attach(pick, "Hand.R")
for name, bone, at in (("Lamp", "Head", LAMP), ("Load", "Chest", LOAD)):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .05; sc.collection.objects.link(e); attach(e, bone); e.location = c3 @ at

# =================================================== posing =================================================
def frame(a, q):
    a = a.normalized(); q = (q - a * q.dot(a)).normalized(); r = a.cross(q); return Matrix((a, q, r)).transposed()
def about(p, R): return Matrix.Translation(p) @ R.to_4x4() @ Matrix.Translation(-p)
def E3(x, y, z): return rot((x, y, z)).to_3x3()
ERR = {}

class Pose:
    """Global rest-to-posed transforms, filled from the hips outward."""
    def __init__(s): s.T = {}
    def body(s, hips=(0, 0, 0), hr=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), beard=(0, 0, 0)):
        T = s.T; T["Hips"] = Matrix.Translation(hips) @ about(JOINT["Hips"], E3(*hr))
        for b, r in (("Spine", spine), ("Chest", chest), ("Neck", neck), ("Head", head), ("Beard", beard)): T[b] = T[PARENT[b]] @ about(JOINT[b], E3(*r))
        return s
    def two(s, up, lo, end, tgt, pole, rest_q):
        """Analytic two-bone IK. pole: direction the elbow or knee points."""
        A, B, W = JOINT[up], JOINT[lo], JOINT[end]; a, b = (B - A).length, (W - B).length; P = s.T[PARENT[up]] @ A
        v = tgt - P; L = v.length; Lc = min(L, (a + b) * .998)
        if L > Lc + 1e-4: ERR[(CLIP, up)] = max(ERR.get((CLIP, up), 0), L - Lc)
        s.gap = v.normalized() * (Lc - L); d = v.normalized(); x = (a * a - b * b + Lc * Lc) / (2 * Lc); h = math.sqrt(max(0, a * a - x * x))
        pl = (pole - d * pole.dot(d)).normalized(); J = P + d * x + pl * h; En = P + d * Lc
        for bone, p0, d0, p1, d1 in ((up, A, B - A, P, J - P), (lo, B, W - B, J, En - J)):
            q1 = d - d1.normalized() * d.dot(d1.normalized()); q1 = -pl if bone == up or q1.length < 1e-3 else -pl
            R = frame(d1, q1) @ frame(d0, rest_q).transposed()
            s.T[bone] = Matrix.Translation(p1) @ R.to_4x4() @ Matrix.Translation(-p0)
        return En, (En - J).normalized()
    def leg(s, side, x=0., pitch=0., lift=0., z=0., toe=0.):
        """Foot placed by ground contact: positive pitch lifts the toe about the heel, negative lifts the heel about the ball."""
        m = (lambda v: v) if side == "R" else mir
        pv = V3(-.10 if pitch > 0 else .13, 0, .138); R = E3(0, 0, pitch); yaw = E3(0, toe, 0)
        off = V3(x, lift, z)
        F = Matrix.Translation(m(off)) @ about(m(pv), R) @ about(m(ANK), yaw)
        s.two(f"UpperLeg.{side}", f"LowerLeg.{side}", f"Foot.{side}", F @ m(ANK), V3(1, 0, (.12 if side == "R" else -.12)), V3(-1, 0, 0)); s.T[f"Foot.{side}"] = F
        return s
    def hand(s, side, grip, axis, fwd=None, pole=None):
        """Put the fist on `grip` with the haft along `axis` (thumb end) and knuckles along `fwd`."""
        m = (lambda v: v) if side == "R" else mir; sg = 1 if side == "R" else -1
        grip, axis = Vector(grip), Vector(axis).normalized(); pole = Vector(pole or (-.35, -.55, .75 * sg)); wr = grip
        if fwd is None:
            fwd = grip - s.T["Chest"] @ m(SH)
            for _ in range(6):      # settle the wrist in line with the forearm
                f = (fwd - axis * fwd.dot(axis)).normalized(); wr = grip - f * HAND; _, fa = s.two(f"UpperArm.{side}", f"LowerArm.{side}", f"Hand.{side}", wr, pole, FRONT); fwd = fa
        f = (Vector(fwd) - axis * Vector(fwd).dot(axis)).normalized(); wr = grip - f * HAND
        s.two(f"UpperArm.{side}", f"LowerArm.{side}", f"Hand.{side}", wr, pole, FRONT)
        d = m(ARM_D); R = frame(axis, f) @ frame(FRONT, d).transposed()
        s.T[f"Hand.{side}"] = Matrix.Translation(grip) @ R.to_4x4() @ Matrix.Translation(-m(GRIP)); return s
    def pick(s, grip, axis, spike, left=None, poleR=None, poleL=None):
        """Two-handed grip. If an arm cannot reach, the whole pick moves toward that shoulder."""
        axis, grip = Vector(axis).normalized(), Vector(grip)
        for k in range(14):
            before = dict(ERR); ERR.clear(); s.hand("R", grip, axis, spike, poleR); move = s.gap
            if left is not None: s.hand("L", grip - axis * left, axis, None, poleL); move = move + s.gap
            if k < 13: ERR.clear()
            ERR.update({q: max(v, ERR.get(q, 0)) for q, v in before.items()})
            if move.length < 5e-4: break
            grip = grip + move * 1.05
        return s


def lerp(a, b, t):
    if isinstance(a, (int, float)): return a + (b - a) * t
    if a is None: return None
    return tuple(lerp(x, y, t) for x, y in zip(a, b))
def track(keys, t):
    """keys: (time, value, ease into it). Eases: s smooth, i accelerate, o decelerate, l linear."""
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t <= t1 + 1e-9:
            k = (t - t0) / (t1 - t0); k = {"s": ss(k), "i": k ** 2.2, "o": 1 - (1 - k) ** 2.2, "l": k}[e]; return lerp(a, b, k)
    return keys[-1][1]
S = lambda t, ph=0: math.sin(2 * math.pi * (t + ph)); CO = lambda t, ph=0: math.cos(2 * math.pi * (t + ph))
CLIP = ""

def ang(deg): r = math.radians(deg); return V3(math.cos(r), math.sin(r), 0)

def idle(t):
    b = S(t * 2); w = S(t); look = track([(0, 0, "s"), (.18, 0, "s"), (.28, 1, "s"), (.50, 1, "s"), (.62, -.45, "s"), (.80, -.45, "s"), (.92, 0, "s"), (1, 0, "s")], t)
    p = Pose().body((0, -.016 - .005 * b, .014 + .012 * w), (0, -8, 0), (3 + w * -1.2, 0, 1 - .6 * b), (0, 2, 1.2 + 1.4 * b), (0, look * -6, 0), (look * 3 - 3, look * -26, -2 - b * 1.2), (0, 0, 1.5 * S(t * 2, -.12)))
    p.leg("R", .03, z=.035, toe=-14).leg("L", -.03, z=.03, toe=16)
    # pick planted head-down like a walking stick
    p.pick(V3(.175, .488, .345), V3(-.10, -1, .05), V3(1, -.10, .12), poleR=(-.8, -.1, .6))
    p.hand("L", V3(.115, .600 + .004 * b, -.335), V3(.55, -.75, .1), V3(.35, -.2, .9), pole=(-.45, .05, -1))
    return p

def mine(t):
    """Contact on frame 18 of 42 (0.60 s). Haft angle is measured in the swing plane."""
    c = 18 / 42
    a = track([(0, 58, "s"), (.10, 50, "s"), (.29, 158, "s"), (.335, 166, "s"), (c, 11, "i"), (.50, 8, "o"), (.60, 26, "o"), (.72, 30, "s"), (1, 58, "s")], t)
    g = track([(0, (.36, .84, .14), "s"), (.10, (.36, .80, .15), "s"), (.29, (.09, 1.19, .37), "s"), (.335, (.06, 1.205, .375), "s"), (c, (.475, .850, .19), "i"), (.50, (.475, .830, .19), "o"), (.60, (.44, .82, .18), "o"), (.72, (.41, .81, .16), "s"), (1, (.36, .84, .14), "s")], t)
    # bend 1 = full forward strike, -1 = wound up
    k = track([(0, .15, "s"), (.10, .3, "s"), (.29, -1, "s"), (.335, -1.08, "s"), (c, 1, "i"), (.50, 1.14, "o"), (.62, .7, "s"), (1, .15, "s")], t)
    tw = track([(0, -4, "s"), (.29, -32, "s"), (.335, -34, "s"), (c, -8, "i"), (.52, -7, "o"), (.66, -6, "s"), (1, -4, "s")], t)
    sq = track([(0, 0, "s"), (.10, .8, "s"), (.29, -.3, "s"), (.335, -.3, "s"), (c, 1, "i"), (.51, 1.3, "o"), (.66, .5, "s"), (1, 0, "s")], t)
    p = Pose().body((.06 * k, -.045 - .045 * sq, 0), (0, tw * .35, -6 * k), (0, tw * .35, -13 * k), (0, tw * .5, -9 * k), (0, -tw * .5, 5 * k), (0, -tw * .6, 11 * k), (0, 0, track([(0, 0, "s"), (.32, 7, "s"), (c, -8, "i"), (.53, 26, "o"), (.66, -7, "s"), (.80, 4, "s"), (1, 0, "s")], t)))
    p.leg("L", .145, z=.035, toe=6).leg("R", -.15, min(0, -14 * max(0, k)), z=.055, toe=-18)
    ax = ang(a); sp = ang(a - 90); ax = (ax + V3(0, 0, .16 * max(0, -k))).normalized()
    return p.pick(Vector(g), ax, sp, left=.185, poleR=(-.4, -.45, .9), poleL=(-.1, -.8, -.75))

WALK_LEN, STANCE, STRIDE = 24, .56, .33      # frames, stance fraction, stance travel in metres
WALK_SPEED = STRIDE / (STANCE * WALK_LEN / FPS)
def step(t, stride=STRIDE, lift=.085):
    t %= 1
    if t < STANCE:
        k = t / STANCE; x = stride * (.5 - k); pitch = 14 * (1 - ss(k / .18)) if k < .18 else -(22 * ss((k - .70) / .30)); return x, pitch, 0.
    k = (t - STANCE) / (1 - STANCE); x = stride * (-.5 + (k - math.sin(2 * math.pi * k) / (2 * math.pi) * .75))
    return x, track([(0, -22, "l"), (.35, -26, "s"), (1, 14, "s")], k), lift * math.sin(math.pi * k) ** 1.2
def gait(p_fn, t, stride=STRIDE, lift=.085):
    p = p_fn(t); 
    for s, ph in (("R", 0), ("L", .5)):
        x, pt, l = step(t + ph, stride, lift); p.leg(s, x, pt, l, z=-.012, toe=-5 if s == "R" else 5)
    return p
def walk(t):
    bob = -CO(t * 2, -.05); sw = CO(t)       # right foot forward at t = 0
    def f(t):
        p = Pose().body((.0, -.034 + .014 * bob, -.018 * S(t, -.03) * -1), (S(t) * -2.5, 9 * sw, -3), (S(t) * 2, -8 * sw, -2), (S(t) * 1.5, -8 * sw, 0), (0, 3 * sw, 1), (S(t) * -1.5, 4 * sw, 2 + 1.5 * bob), (S(t, -.1) * 5, 0, 3.5 * S(t * 2, -.2)))
        # pick over the right shoulder, bouncing a beat late
        b2 = S(t * 2, -.30)
        Q = p.T["Chest"]; g = Q @ V3(.215, .905 + .006 * b2, .315); ax = Q.to_3x3() @ E3(0, 0, 2.5 * b2) @ V3(-.80, .60, .05)
        p.pick(g, ax, Q.to_3x3() @ V3(.60, .80, 0), poleR=(-.1, -1, .55))
        a = -34 * sw * 1.0 - 4; a = math.radians(-a)     # left arm swings against the left leg
        S0 = p.T["Chest"] @ mir(SH); sg = V3(.06 + .30 * math.sin(a), -.40 + .10 * abs(math.sin(a)) + (.05 if a > 0 else 0), -.13)
        return p.hand("L", S0 + sg, V3(.93, .25 + .5 * math.sin(a), .2), None, pole=(-.8, -.2, -.45))
    return gait(f, t)
def carry(t):
    bob = -CO(t * 2, -.05); sw = CO(t)
    def f(t):
        p = Pose().body((-.02, -.055 + .012 * bob, .020 * S(t, -.03)), (S(t) * -3, 6 * sw, 3), (S(t) * 2, -5 * sw, 5), (S(t) * 1.5, -4 * sw, 4), (0, 2 * sw, -5), (S(t) * -1.5, 2 * sw, -5 + 1.5 * bob), (S(t, -.1) * 4, 0, 14 + 3 * S(t * 2, -.2)))
        Q = p.T["Chest"]; R = Q.to_3x3()
        for s, g in (("R", 1), ("L", -1)): p.hand(s, Q @ V3(.36, .615, g * .17), R @ V3(.75, .15, g * .65), R @ V3(.55, .1, -g * .8), pole=(-.6, -.6, g * .7))
        return p
    return gait(f, t, STRIDE, .06)
def celebrate(t):
    """Two hops a loop, pick punched overhead."""
    h = (t * 2) % 1; hop = track([(0, 0, "s"), (.22, -.075, "s"), (.36, 0, "i"), (.56, .13, "o"), (.76, 0, "i"), (.86, -.06, "o"), (1, 0, "s")], h); air = max(0, hop); w = S(t)
    pump = track([(0, 0, "s"), (.22, -1, "s"), (.52, 1, "s"), (.80, -.2, "s"), (1, 0, "s")], h)
    p = Pose().body((0, hop - .015, 0), (0, -14 + 5 * w, 0), (0, 0, 3 + 2 * pump), (4 * w, 0, 4 + 3 * pump), (0, 0, 2), (6 * w, -14, 4 + 4 * pump), (0, 0, -10 * pump))
    p.leg("R", .03, -min(24, air * 200), air * .93, z=.05, toe=-14).leg("L", -.02, -min(24, air * 200), air * .93, z=.05, toe=14)
    p.pick(V3(.13, 1.27 + .06 * pump + hop * .9, .40), V3(.25 + .06 * w, 1, .10), V3(1, -.25, .1), poleR=(.2, -.5, .9))
    return p.hand("L", V3(.20, 1.15 + .10 * pump + hop * .9, -.42), V3(.25, 1, 0), V3(-.2, .9, -.3), pole=(.2, -.6, -.9))

ORDER = [b[0] for b in BONES]
CLIPS = [("Idle", 120, idle), ("Mine", 42, mine), ("Walk", WALK_LEN, walk), ("Carry", WALK_LEN, carry), ("Celebrate", 36, celebrate)]
for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"
pick.rotation_mode = "QUATERNION"
BACK = Matrix.Translation(V3(-.395, .80, .0)) @ (frame(V3(0, .82, .57), V3(0, -.57, .82)) @ frame(FRONT, ARM_D).transposed()).to_4x4() @ Matrix.Translation(-(GRIP + FRONT * .06))
CONTACT = None; slide = 0
for CLIP, N, fn in CLIPS:
    rig.animation_data_create(); act = bpy.data.actions.new(CLIP); rig.animation_data.action = act
    pick.animation_data_create(); pact = bpy.data.actions.new(CLIP + "_Pickaxe"); pick.animation_data.action = pact; prev = {}
    low = 9
    for f in range(N + 1):
        t = (f % N) / N; P = fn(t).T; Mx = {b: C @ P[b] @ CI @ REST[b] for b in ORDER}
        for b in ORDER:
            par = PARENT[b]; rel = REST[par].inverted() @ REST[b] if par else REST[b]
            basis = rel.inverted() @ (Mx[par].inverted() @ Mx[b] if par else Mx[b]); pb = rig.pose.bones[b]; q = basis.to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
            if not par: pb.location = basis.to_translation(); pb.keyframe_insert("location", frame=f)
        L = Matrix.Identity(4)
        if CLIP == "Carry": L = C @ P["Hand.R"].inverted() @ P["Chest"] @ BACK @ CI
        q = L.to_quaternion()
        if "p" in prev and prev["p"].dot(q) < 0: q.negate()
        prev["p"] = q; pick.location = L.to_translation(); pick.rotation_quaternion = q
        pick.keyframe_insert("location", frame=f); pick.keyframe_insert("rotation_quaternion", frame=f)
        if CLIP != "Carry":
            tip = P["Hand.R"] @ TIP; low = min(low, *(((P["Hand.R"] @ kp(HL1 - .02, q)).y) for q in (-.23, 0, .28)))
            if CLIP == "Mine" and f in (16, 17, 18, 21): print("MINE tip frame", f, [round(v, 3) for v in tip])
    for o, a in ((rig, act), (pick, pact)): push(o, CLIP, a)
    print(f"CLIP {CLIP} {N / FPS:.2f}s pick lowest y {low:.3f}")
print("REACH shortfall (m):", {k: round(v, 4) for k, v in ERR.items()}); print("WALK speed m/s", round(WALK_SPEED, 3))

# ------------------------------------------------ the seven clips shared with the higher tiers
import crew as CR
crew = CR.Crew.poses_only(); crew.joint.update(JOINT); crew.HIP, crew.KNEE, crew.ANK = HIP, KNEE, ANK
assert set(crew.parent) == set(PARENT) and (crew.GRIP - GRIP).length < 1e-6
crew.H = Node("Haul"); crew.H.rock((.27, .22, .25), (0, 0, 0), "stone_warm", n=12); haul = build(crew.H); bake_ao([haul], dist=.2)
for p in crew.H.parts: src.objects.link(p)
attach(haul, "Hips"); haul.rotation_mode = "QUATERNION"; own = {n: k for n, k, _ in CLIPS}
for CLIP, N, fn in [c for c in CR.CLIPS if c[0] not in own]:
    crew.clip, crew.err = CLIP, {}; P = [fn(crew, f / N) for f in range(N)]; crew.physics(P, N, CR.RUN_SPEED if CLIP == "Run" else 0); prev = {}
    objs = [(rig, bpy.data.actions.new(CLIP)), (pick, bpy.data.actions.new(CLIP + "_Pickaxe")), (haul, bpy.data.actions.new(CLIP + "_Haul"))]
    for o, a in objs: o.animation_data_create().action = a
    for f in range(N + 1):
        p = P[f % N]; T = p.T; Mx = {b: C @ T[b] @ CI @ REST[b] for b in ORDER}
        for b in ORDER:
            par = PARENT[b]; rel = REST[par].inverted() @ REST[b] if par else REST[b]
            basis = rel.inverted() @ (Mx[par].inverted() @ Mx[b] if par else Mx[b]); pb = rig.pose.bones[b]; q = basis.to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
            if not par: pb.location = basis.to_translation(); pb.keyframe_insert("location", frame=f)
        hw, hs = p.haul or (Matrix.Translation(T["Chest"] @ LOAD), .001)
        for o, L, k in ((pick, C @ T["Hand.R"].inverted() @ (p.tool or T["Hand.R"]) @ CI, 1), (haul, C @ T["Hips"].inverted() @ hw @ CI, hs)):
            q = L.to_quaternion()
            if o.name in prev and prev[o.name].dot(q) < 0: q.negate()
            prev[o.name] = q; o.location = L.to_translation(); o.rotation_quaternion = q
            for path in ("location", "rotation_quaternion"): o.keyframe_insert(path, frame=f)
            if o is haul: o.scale = (k,) * 3; o.keyframe_insert("scale", frame=f)
    for o, a in objs: push(o, CLIP, a)
    print(f"CLIP {CLIP} {N / FPS:.2f}s", {k[1]: round(v, 3) for k, v in crew.err.items() if v > .02})
haul.location = c3 @ LOAD; haul.rotation_quaternion = (1, 0, 0, 0); haul.scale = (.001,) * 3
for name, N in own.items():           # keeps the lump hidden if Load or Unload is interrupted
    haul.animation_data.action = a = bpy.data.actions.new(name + "_Haul")
    for f in (0, N): haul.keyframe_insert("scale", frame=f)
    push(haul, name, a)
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
pick.location = (0, 0, 0); pick.rotation_quaternion = (1, 0, 0, 0)

os.makedirs(BLEND, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=f"{BLEND}/miner.blend", compress=True)
for p in list(src.objects): src.objects.unlink(p)
bpy.ops.object.select_all(action="SELECT")
path = f"{RUNTIME}/miner.glb"
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_normals=True, export_tangents=True,
    export_vertex_color="ACTIVE", export_image_format="NONE", export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=True, export_optimize_animation_keep_anim_object=True, export_skins=True, export_def_bones=False, export_rest_position_armature=True)
patch(path)
CR.crewglb.rest_pickaxe(path)
