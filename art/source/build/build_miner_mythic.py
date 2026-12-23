"""Mythic miner: the Crystal Warden. Deep hood crowned with crystal antlers, ragged two-bone cloak, stone gauntlet, floating shard."""
from crew import *

IVORY, SILVER, GOLD, VIOLET, LILAC, PLUM = map(hexc, ("ffe3c0", "e6e4f2", "ffdc80", "ac66e4", "f0d8ff", "40295a"))
STONE, CYAN, AMETH, BEARD = map(hexc, ("a79bac", "a8f6ff", "a55cff", "eef0f7"))
RIM = V3(-.215, 1.00, 0); FOLD = V3(-.275, .60, 0); HEM = V3(-.335, .17, 0)           # cloak hinge, fold, hem


class Warden(Crew):
    """Adds a cloak solver (hangs from the shoulders, keeps clear of legs, floor and the slung pick) and the floating shard."""
    MINE = ("Cloak1", "Cloak2", "Shard")

    def physics(s, P, N, speed):
        full = s.springs; s.springs = {k: v for k, v in full.items() if k not in s.MINE}; super().physics(P, N, speed); s.springs = full
        ang_ = lambda d: math.atan2(-d.x, -d.y)                                             # 0 hangs straight down, + swings back
        dt, sub = 1 / FPS, 4; r1, r2 = ang_(FOLD - RIM), ang_(HEM - FOLD); L1, L2 = (FOLD - RIM).length, (HEM - FOLD).length
        a = [r1, 0.]; b = [r2, 0.]; seated = s.clip == "Rest"; out = {}
        def clear(h, L, balls, floor):
            lo = -9
            for c, r in balls:
                A, B = c.x - h.x, h.y - c.y; M = math.hypot(A, B); r = -r                      # cloth must pass r behind the centre
                if B < -.02 or M < 1e-3: continue
                # signed distance of the ball centre in front of the line = A cos + B sin
                r = -r; q = math.atan2(B, A)
                if M <= r: lo = max(lo, min(q, .9)); continue
                th = q - math.acos(r / M)
                if (c - h).dot(V3(-math.sin(th), -math.cos(th), 0)) < L + r * .6: lo = max(lo, th)
            pts = (V3(-.34, .14, 0) - FOLD, V3(-.205, .13, 0) - FOLD) if L == L2 else (FOLD - RIM, V3(-.10, .60, 0) - RIM); rr = r2 if L == L2 else r1; th = max(lo, -.6)
            while th < 1.75 and min(h.y - q.x * math.sin(th - rr) + q.y * math.cos(th - rr) for q in pts) < floor: th += .02
            return th if th > -.6 else -9
        for cyc in range(6):
            for f in range(N):
                p, q = P[f].T, P[(f + 1) % N].T; CH = q["Chest"]; t = (f + 1) / N; h1 = CH @ RIM; vy = (h1.y - (p["Chest"] @ RIM).y) / dt
                R = CH.to_3x3(); d0 = R @ (FOLD - RIM); chest = ang_(d0) - r1; yaw = math.atan2(-(R @ FRONT).z, (R @ FRONT).x); roll = math.atan2((R @ UP).z, (R @ UP).y)
                wind = speed * .16 - max(-1.2, min(1.2, vy)) * .12
                balls = [(q["Hips"] @ V3(-.005, s.hip + .02, 0), .235), (q["Spine"] @ V3(0, s.hip + .20, 0), .225)]; low = []
                for sd, m in (("R", lambda v: v), ("L", mir)):
                    low += [(q[f"LowerLeg.{sd}"] @ m(s.KNEE), .15), (q[f"Foot.{sd}"] @ m(s.ANK + V3(0, .03, 0)), .15), (q[f"Foot.{sd}"] @ m(V3(-.115, .05, s.ANK.z)), .055), (q[f"UpperLeg.{sd}"] @ m(s.KNEE + UP * .1), .16)]
                flut = .035 * S(t * max(1, round(N / 40))) + .02 * S(t * max(1, round(N / 24)), .3)
                n1 = clear(h1, L1, balls + low, .22 if not seated else .16)
                hi = max(n1, chest * .97 + r1 + math.radians(7)) if P[(f + 1) % N].tool and not seated else 1.7
                for _ in range(sub):
                    k = dt / sub; tgt = r1 + chest * .30 + wind * .7 + flut * .4; a[1] += ((tgt - a[0]) * 55 - a[1] * 8) * k; a[0] += a[1] * k
                    if a[0] < n1: a = [n1, max(a[1], 0)]
                    if a[0] > hi: a = [hi, min(a[1], 0)]
                h2 = h1 + V3(-math.sin(a[0]), -math.cos(a[0]), 0) * L1; n2 = clear(h2, L2, low + balls[:1], .055 if not seated else .035)
                for _ in range(sub):
                    tgt = r2 + (a[0] - r1) * .35 + wind * 1.5 + flut; b[1] += ((tgt - b[0]) * 38 - b[1] * 5.5) * k; b[0] += b[1] * k
                    if b[0] < n2: b = [n2, max(b[1], 0)]
                    if b[0] > 1.62: b = [1.62, min(b[1], 0)]
                Y = lambda w: rot((0, math.degrees(yaw * w), 0)).to_3x3()
                T1 = Matrix.Translation(h1) @ (Y(.85) @ E3(math.degrees(roll) * .5, 0, -math.degrees(a[0] - r1))).to_4x4() @ Matrix.Translation(-RIM)
                T2 = Matrix.Translation(T1 @ FOLD) @ (Y(.6) @ E3(math.degrees(roll) * .2, 0, -math.degrees(b[0] - r2))).to_4x4() @ Matrix.Translation(-FOLD)
                out[(f + 1) % N] = (T1, T2)
        for f in range(N):
            T = P[f].T; T["Cloak1"], T["Cloak2"] = out[f]
            if "Shard" not in P[f].hold: T["Shard"] = T["Chest"] @ about(PIV, E3(3 * S(f / N, .1), 5 * S(f / N), 3 * CO(f / N)))


        if os.environ.get("LOW"):
            res = {}
            for f in range(0, N, 3):
                for k, (part, ws) in enumerate(zip(s.M.parts, s.W)):
                    for v, w in zip(part.data.vertices, ws):
                        y = sum(x * (P[f].T[b] @ (CI @ v.co)).y for b, x in w.items())
                        if y < res.get(k, (9,))[0]: res[k] = (y, f, CI @ v.co)
            print("CLIPLOW", s.clip, [(s.M.parts[k].name[6:], round(v[0], 3), v[1], [round(z, 2) for z in v[2]]) for k, v in sorted(res.items(), key=lambda e: e[1][0]) if v[0] < -.012][:6])


PIV = V3(0, 1.10, -.15); SHARD = V3(-.33, 1.44, -.13)                                    # the shard swings about PIV: over the back at rest, over the palm in Idle
c = Warden("mythic", 77, hip=.54, torso=.52, shz=.225, hz=.104, arm=1.12, glow=("5fe6ff", 1.25), style=dict(bob=.7, sway=.5, swing=.7), pack=-.04,
         extra=[("Cloak1", "Chest", RIM, FOLD, 1., 40), ("Cloak2", "Cloak1", FOLD, HEM, 1., 60), ("Shard", "Chest", PIV, SHARD, 1., 30)])
c.sit = .295
A = lambda d: math.radians(d)
_mix = mixt
def mixt(a, b, t): return _mix(a, b, max(0, min(1, t)))


def split(node, dull):
    """Move the faces of the last part for which dull(index) is false into a second, glowing part."""
    o = node.parts[-1]; g = o.data.copy(); g.materials.clear(); g.materials.append(bpy.data.materials["Crystal"])
    for me, keep in ((o.data, dull), (g, lambda k: not dull(k))):
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[x for k, x in enumerate(bm.faces) if not keep(k)], context="FACES"); bm.to_mesh(me); bm.free()
    node.parts.append(bpy.data.objects.new(o.name + ".glow", g))
def shard(at, d, L, r, lo=AMETH, hi=CYAN, n=5, node=None, twist=0, seat=.25, cut=.36):
    """Faceted crystal growing from `at` along d: violet painted root, glowing tip, and two painted facets so the cut still reads when it glows."""
    at, d = Vector(at), Vector(d).normalized(); u = rot_about(d, twist) @ d.orthogonal().normalized(); v = d.cross(u); N = node or c.M
    def tn(p, nn): k = max(0, min(1, ((p - at).dot(d) / L - .1) * 1.5)); g = .78 + .34 * abs(nn.dot(u)); return tuple(min(1, x * g) for x in mixt(lo, hexc("66cdf6"), k))
    c.loft([(at + d * h, k * r, k * r * .92, u, v) for h, k in ((-r * seat, .70), (L * cut, 1.0), (L * .74, .74), (L, .06))], hi, n=n, flat=1, tintfn=tn, caps=(False, False), node=N); split(N, lambda k: k < n or k % n in (1, 3))
def paint(fn, k=-1):
    """Smooth painted gradient on the last part: fn(point, face normal) per vertex."""
    me = c.M.parts[k].data; col_ = me.color_attributes["Col"].data
    for f in me.polygons:
        n = CI.to_3x3() @ f.normal
        for l in f.loop_indices: col_[l].color = (*[min(1, q) for q in fn(CI @ me.vertices[me.loops[l].vertex_index].co, n)], 1)
def rot_about(d, deg): return Matrix.Rotation(math.radians(deg), 3, d)
def gem(at, out, w, h, tint=CYAN, d=.012, up=UP):
    """Glowing four-sided rune stone lying on a surface."""
    at, out = Vector(at), Vector(out).normalized(); up = Vector(up); up = (up - out * up.dot(out)).normalized(); s_ = out.cross(up)
    c.M.poly([at + up * h, at + s_ * w, at - up * h, at - s_ * w, at + out * d], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)][::1], "Crystal", "glow", tint, dens=D, jitter=0)


# ------------------------------------------------------------------ body and layered robe
c.torso([(.44, 0, .13, .16), (.52, 0, .165, .190), (.61, .004, .172, .195), (.70, .010, .160, .185), (.80, .014, .182, .212), (.92, .004, .178, .226), (1.00, -.004, .145, .195), (1.06, .0, .105, .125), (1.12, .01, .085, .09)], lower=IVORY, upper=IVORY, split=3, n=12)

def legw(p):
    """Robe skirt: hangs from the hips, each side swings with its own thigh."""
    k = ss((c.hip + .10 - p.y) / .16) * (.97 - (.45 * math.exp(-(p.z / .095) ** 2) if p.x > .05 else 0)); r = ss((p.z + .075) / .15); return {b: w for b, w in (("Hips", 1 - k), ("UpperLeg.R", k * r), ("UpperLeg.L", k * (1 - r))) if w > .001}
def ragged(i, n, amp): return amp * (0, .75, .2, 1, .35, .85, .1, .6, .95, .3)[i % 10]
def skirt(rows, tint, n=16, amp=0, tintfn=None, **k):
    """Upright loft with a torn lower edge. rows top to bottom: (y, cx, rx, rz)."""
    rings = []; bm = bmesh.new(); R = []
    for j, (y, cx, rx, rz) in enumerate(rows):
        R.append([bm.verts.new((cx + rx * math.cos(a), y + (ragged(i, n, amp) if j == len(rows) - 1 else 0), rz * math.sin(a))) for i in range(n) for a in [2 * math.pi * (i + .5) / n]])
    for P, Q in zip(R, R[1:]):
        for i in range(n): bm.faces.new((P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i]))
    c.M.mesh(bm, "Timber", k.pop("strip", "plain"), col(tint), dens=D, jitter=0, sharp=70, label="skirt"); paint(tintfn); c.skin(legw)
fold = lambda p: .93 + .08 * math.cos(math.atan2(p.z, p.x) * 8)
skirt([(.38, 0, .218, .238), (.245, 0, .238, .264)], VIOLET, amp=.045, tintfn=lambda p, n: tuple(min(1, q * fold(p)) for q in mixt(LILAC, VIOLET, (p.y - .27) / .13)))
skirt([(.645, .006, .186, .206), (.55, .004, .208, .226), (.46, .002, .226, .247), (.350, 0, .238, .266)], IVORY, tintfn=lambda p, n: tuple(q * fold(p) for q in mixt(hexc("dcc0e4"), IVORY, (p.y - .36) / .10)))
c.loft([(V3(0, y, 0), rx, rz, FRONT, SIDE) for y, rx, rz in ((.380, .234, .262), (.368, .248, .276), (.340, .249, .277))], GOLD, n=16, caps=(False, False)); c.skin(legw)
for i in range(8):                                                                                              # runes above the hem
    a = 2 * math.pi * (i + .5) / 8; o = V3(math.cos(a), .15, math.sin(a)); gem(V3(.238 * math.cos(a), .435, .262 * math.sin(a)) * 1 - V3(math.cos(a), 0, math.sin(a)) * .012, o, .014 if i % 2 else .021, .017 if i % 2 else .030)
c.skin(legw)

# cuirass of overlapping moonstone plates, gold edged
PL = "Timber"
c.shell([[(y, a) for a in (-w, -w * .5, 0, w * .5, w)] for y, w in ((.755, 40), (.85, 52), (.935, 46), (.975, 30))], SILVER, "plain", t=.026, mat=PL)
c.shell([[(y - abs(a) * .0006, a) for a in (-44, -22, 0, 22, 44)] for y in (.740, .768)], GOLD, "plain", t=.034, mat=PL)
c.shell([[(y, a) for a in (-44, -22, 0, 22, 44)] for y in (.675, .742)], dim(SILVER, .86), "plain", t=.020, mat=PL)
p = c.on(.880, 0, .030); c.ball(p, (.030, .088, .076), GOLD, "steel", n=8, rows=4, mat="Iron"); gem(p + FRONT * .012, FRONT, .026, .036, d=.018); c.skin("Chest")
c.band(.635, .030, .026, hexc("6a4636")); c.stack([(y, c.at(.635)[0], c.at(.635)[1] + .032, c.at(.635)[2] + .032) for y in (.627, .643)], GOLD, mat="Iron", strip="steel", n=16, caps=(False, False)); c.skin(c.TW)
c.M.box((.022, .080, .085), c.on(.635, 0, .030), "Iron", "steel", GOLD, bevel=0, r=(45, 0, 0)); gem(c.on(.635, 0, .042), FRONT, .020, .024); c.skin("Hips")
# front stole with a gold edge
if True:
    pts = [(.61, .196, .050), (.52, .212, .050), (.40, .238, .055), (.285, .248, .060), (.215, .246, .004)]
    for o, g, t, m, st in ((0, .012, GOLD, "Timber", "plain"), (.008, 0, hexc("8f63d6"), "Timber", "cloth")):
        V = [(x + o + .010, y + (.016 if o and y < .25 else 0), q * (w + g)) for y, x, w in pts for q in (1, -1)]; c.M.poly(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], m, "plain", t, dens=D, jitter=0)
    gem((.250, .440, 0), FRONT, .020, .028); gem((.263, .335, 0), FRONT, .030, .042); c.skin(lambda p: legw(V3(p.x, p.y, p.z * .35)))

# small crystal lantern on the belt, camera side
L0 = c.on(.52, 118, .075); G = c.M
G.ring(.018, .008, .006, L0 + UP * .083, n=6, tint=GOLD, r=(90, 0, 0)); G.cyl(.040, .020, L0 + UP * .056, n=6, r2=.018, tint=GOLD); G.cyl(.042, .016, L0 - UP * .046, n=6, tint=GOLD)
for i in range(3): a = A(120 * i + 30); G.rod(L0 + V3(math.cos(a) * .036, -.045, math.sin(a) * .036), L0 + V3(math.cos(a) * .036, .050, math.sin(a) * .036), .005, n=3, tint=GOLD)
shard(L0 - UP * .036, UP, .085, .026, CYAN, CYAN, cut=.2); c.skin(legw)

# ------------------------------------------------------------------ legs
for q in "RL":
    m = (lambda v: v) if q == "R" else mir; Kn = c.KNEE.y
    def lw(p, q=q): a = ss((p.y - c.hip + .08) / .12); k = ss((Kn + .055 - p.y) / .11); return {b: w for b, w in (("Hips", a * .85), (f"UpperLeg.{q}", (1 - a * .85) * (1 - k)), (f"LowerLeg.{q}", (1 - a * .85) * k)) if w > .001}
    c.loft([(m(V3(x, y, c.ANK.z - (.02 if y > .5 else .006))), a, a * .93, FRONT, SIDE) for y, x, a in ((.52, 0, .095), (Kn + .05, .008, .092), (Kn, .013, .088), (.22, .008, .084))], hexc("5d4590"), n=7, caps=(False, False)); c.skin(lw); c.boot(q, hexc("9b7fd0"), hexc("49356a"), .92)
for q in "RL":
    m = (lambda v: v) if q == "R" else mir; z = c.ANK.z
    c.loft([(m(V3(x, y, z)), a, b, FRONT, SIDE) for y, x, a, b in ((.085, -.002, .094, .088), (.150, .002, .096, .090), (.255, .012, .101, .094), (.275, .012, .090, .086))], SILVER, n=8, caps=(False, False))
    c.loft([(m(V3(.012, y, z)), a, a * .93, FRONT, SIDE) for y, a in ((.252, .102), (.256, .112), (.280, .108))], GOLD, n=8, caps=(False, False)); c.skin(f"LowerLeg.{q}")
    c.ball(m(V3(.182, .036, z + .006)), (.105, .080, .135), GOLD, "steel", n=6, rows=3, mat="Iron"); c.skin(f"Foot.{q}")

# ------------------------------------------------------------------ arms: robe sleeves, wrapped left glove, stone gauntlet
U, L = c.UA, c.LA; r = lambda t, a, b=None, q="R": c.arm_ring(q, t, a, b or a)
c.fist("L", hexc("a988dc"), k=.96)
for q, e in (("R", ((U + .05, .074),)), ("L", ((U + .06, .076), (U + L - .06, .066)))):
    c.loft([r(.05, .096, .088, q), r(U - .02, .078, .075, q)] + [r(t, a, a, q) for t, a in e], LILAC, n=9, caps=(False, False))
    c.loft([r(-.105, .070, .062, q), r(-.045, .108, .100, q), r(.035, .120, .112, q), r(.085, .116, .108, q)], VIOLET, n=9, caps=(True, False), tintfn=lambda p, n: VIOLET); paint(lambda p, n, q=q: mixt(VIOLET, LILAC, ((p - c.SH if q == "R" else p - mir(c.SH)).dot(ARM_D if q == "R" else mir(ARM_D)) - .02) / .075))
    c.loft([r(.074, .114, .106, q), r(.078, .125, .117, q), r(.094, .124, .116, q), r(.097, .100, .094, q)], GOLD, n=9, caps=(False, False)); c.skin(c.armw(q))
for q in "RL":                                                                                                   # wide bell of the over-sleeve
    c.loft([c.arm_ring(q, t, a, a) for t, a in ((U - .085, .080), (U - .03, .100), (U + .012, .122), (U + .016, .114), (U - .02, .074))], VIOLET, n=9, caps=(False, False), tintfn=lambda p, n: VIOLET)
    c.loft([c.arm_ring(q, t, a, a) for t, a in ((U - .004, .122), (U + .018, .131), (U + .022, .112))], GOLD, n=9, caps=(False, False)); c.skin(c.armw(q))
stone = lambda p, n: tuple(min(1, k * (.84 + .22 * max(0, n.y) + .10 * math.sin(p.x * 61 + p.y * 47))) for k in STONE)
c.fist("R", STONE, cuff=False, k=1.10); H0 = c.WR + ARM_D * HAND; V = THICK if THICK.y > 0 else -THICK
c.loft([r(U + .035, .070), r(U + .045, .100, .096), r(U + .115, .096, .092), r(U + .125, .086, .082)], STONE, n=7, flat=1, caps=(False, False), tintfn=stone, power=2.6); c.skin("LowerArm.R")
c.loft([r(U + .122, .078), r(U + .130, .094, .090), r(U + L - .012, .078, .076), r(U + L + .012, .064, .060)], STONE, n=7, flat=1, caps=(False, False), tintfn=stone, power=2.6); c.skin("LowerArm.R")
c.loft([(H0 + ARM_D * t + V * .058, a, .026, FRONT, V) for t, a in ((-.066, .058), (-.03, .082), (.030, .086), (.068, .066))], STONE, n=6, flat=1, power=3, tintfn=stone); c.skin("Hand.R")
W = lambda t, deg, r_: c.SH + ARM_D * t + FRONT * r_ * math.cos(A(deg)) + V * r_ * math.sin(A(deg))
def crack(pts, w, bone): c.tube([W(*q) for q in pts], [w * k for k in (.35, 1, .8, 1, .3)[:len(pts)]], CYAN, n=4, mat="Crystal", strip="glow", caps=(False, False)); c.skin(bone)
crack([(U + .05, 60, .098), (U + .075, 78, .097), (U + .085, 60, .097), (U + .112, 72, .096)], .010, "LowerArm.R")
crack([(U + .135, 95, .092), (U + .155, 74, .087), (U + .178, 88, .083), (U + .20, 70, .077)], .010, "LowerArm.R")
crack([(U + .05, 128, .097), (U + .07, 118, .097), (U + .11, 126, .094)], .008, "LowerArm.R")
c.tube([H0 + ARM_D * t + V * .083 + FRONT * x for t, x in ((-.055, -.02), (-.02, .012), (.012, -.012), (.055, .020))], [.004, .010, .009, .003], CYAN, n=4, mat="Crystal", strip="glow", caps=(False, False)); c.skin("Hand.R")

# ------------------------------------------------------------------ mantle over the shoulders, pauldrons, shoulder crystals
def mantle(rows, tint, amp, w=None, n=16, tintfn=None):
    bm = bmesh.new(); R = []
    for j, (y, cx, rx, rz) in enumerate(rows): R.append([bm.verts.new((cx + rx * math.cos(a), y - (amp if j == len(rows) - 1 and i % 2 else 0), rz * math.sin(a))) for i in range(n) for a in [2 * math.pi * i / n]])
    for P, Q in zip(R, R[1:]):
        for i in range(n): bm.faces.new((P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i]))
    c.M.mesh(bm, "Timber", "plain", col(tint), dens=D, jitter=0, sharp=70, label="mantle"); paint(tintfn); c.skin(w or shw)
def shw(p):
    """Mantle follows the chest, its outer edge lifts partly with the arm."""
    s_ = "R" if p.z > 0 else "L"; k = ss((abs(p.z) - .15) / .16) * .55; return {b: w for b, w in (("Chest", 1 - k), (f"UpperArm.{s_}", k)) if w > .001}
mantle([(1.115, .0, .125, .145), (1.075, -.01, .175, .225), (1.010, -.02, .215, .295), (.945, -.025, .232, .322)], VIOLET, .038, tintfn=lambda p, n: mixt(LILAC, VIOLET, (p.y - .93) / .07))
mantle([(1.135, .01, .125, .150), (1.095, .0, .175, .215), (1.045, -.008, .205, .262)], IVORY, .026, tintfn=lambda p, n: mixt(hexc("d8c4e6"), IVORY, (p.y - 1.03) / .05))
c.ball(V3(.200, 1.030, 0), (.05, .062, .062), GOLD, "steel", n=8, rows=4, mat="Iron"); gem((.222, 1.030, 0), FRONT, .017, .022); c.skin("Chest")
P0 = V3(-.100, 1.030, .225)                                                                                      # rock crust the cluster grows from
c.M.rock((.19, .10, .15), P0, STONE, n=12, r=(28, 0, 0), mat="Timber", strip="plain")
for o, d, L_, r_, tw in (((-.02, .03, 0), (-.25, 1, .18), .215, .040, 0), ((.045, .02, .01), (.30, .85, .42), .135, .029, 20), ((-.075, .02, .01), (-.75, .85, .20), .185, .033, 40), ((-.02, .0, .045), (-.12, .55, .9), .115, .027, 10), ((-.06, -.01, .04), (-.8, .30, .55), .110, .024, 50)): shard(P0 + V3(*o), d, L_, r_, twist=tw)
c.skin("Chest")

# ------------------------------------------------------------------ cloak
TEAR = (.02, .085, .0, .055, .115, .02, .075, .0, .10, .035, .085, .015, .06)
def cloak(u, v):
    a = (u - .5) * 2; e = abs(a); y = 1.015 - .02 * e - v * (.885 - .02 * e); w = .215 + .115 * ss(v * 1.15) + .02 * v; f = math.sin(u * math.pi * 6) * .024 * ss(v * 1.4)
    back = lerp(-.222, -.352, v ** .9); x = back + (e ** 2.2) * (.130 + .03 * v) + f
    if v > .99: y += TEAR[int(round(u * 12))]
    return V3(x, y, a * w)
cw = c.chain(("Cloak2", .60, .13), ("Cloak1", .955, .05), ("Chest", 0, 1))
def ct(p, n):
    k = (p.y - .17) / .34; inside = n.x > .25; base = mixt(LILAC, VIOLET, k); u = p.z * 18
    return tuple(min(1, q * (.60 if inside else (.94 + .12 * math.cos(u)))) for q in base)
c.cloth(cloak, 12, 5, VIOLET, t=-.014, tintfn=ct); paint(ct); c.skin(cw)
for i in range(7):                                                                                               # runes along the hem
    u = (i + .5) / 7; p, q = cloak(u, .80), cloak(u, .86); e = .01; n_ = (cloak(u + e, .8) - cloak(u - e, .8)).cross(cloak(u, .82) - cloak(u, .78)); n_ = n_ if n_.x < 0 else -n_
    gem(p + n_.normalized() * .016, n_, .022 if i % 2 == 0 else .015, .036 if i % 2 == 0 else .022, up=UP)
c.skin(cw)

# ------------------------------------------------------------------ head: shadowed face, glowing eyes, short silver beard
FC = V3(.052, c.head + .155, 0)
face = lambda p, n: mixt(hexc("b18ed0"), hexc("4a3370"), ss((p.y - FC.y + .10) / .20))
c.ball(FC, (.36, .40, .36), PLUM, n=10, rows=6, tintfn=face); paint(face)
for q in (1, -1):
    c.ball(FC + V3(.166, .012, q * .079), (.032, .112, .084), CYAN, "glow", n=9, rows=4, r=(0, q * -26, 0), mat="Crystal")
    c.loft([(FC + V3(x, y, q * z), a, b, UP, FRONT) for x, y, z, a, b in ((.186, .108, .026, .009, .012), (.176, .112, .078, .018, .016), (.134, .090, .128, .007, .010))], BEARD, strip="beam", n=5)
c.ball(FC + V3(.196, -.045, 0), (.060, .055, .070), hexc("a98bc2"), n=7, rows=4); c.skin("Head")
def bw(p): t = ss((c.head + .05 - p.y) / .13) * ss((p.x - .02) / .10); return {k: v for k, v in (("Head", 1 - t), ("Beard", t)) if v > .001}
c.loft([(FC + V3(x, y, 0), a, b, V3(1, -.3, 0), SIDE) for y, x, a, b in ((-.060, .040, .125, .150), (-.105, .055, .140, .156), (-.165, .075, .125, .132), (-.225, .095, .085, .088), (-.275, .110, .012, .014))], BEARD, strip="beam", n=12, axis=1, caps=(False, False), sharp=80,
     mod=lambda j, a: 1 + .05 * (1 if int(round(a / (2 * math.pi) * 12 - .5)) % 2 else -1), tintfn=lambda p, n: tuple(q * (1 if int((math.atan2(p.z, p.x - .06) / math.pi * 6 + 24)) % 2 else .86) for q in BEARD)); c.skin(bw)
for q in (1, -1): c.loft([(FC + V3(x, y, q * z), a, a * .8, UP, FRONT) for x, y, z, a in ((.200, -.080, .006, .020), (.196, -.096, .055, .030), (.150, -.118, .115, .006))], hexc("ffffff"), strip="beam", n=5)
c.skin("Head")

# hood: ivory shell, plum lining, gold lip
def hood(rows, n=16): return [(V3(x, FC.y + y, 0), ru, rv, V3(t, 1, 0), SIDE) for x, y, ru, rv, t in rows]
peak = lambda j, a: 1 + .13 * max(0, math.cos(a)) ** 5
OUT = [(-.480, .150, .004, .004, -.3), (-.405, .112, .046, .042, -.35), (-.315, .078, .110, .098, -.35), (-.230, .046, .175, .156, -.25), (-.140, .028, .232, .206, -.05), (-.040, .018, .264, .232, .16), (.050, .010, .256, .226, .32), (.112, .010, .240, .208, .46)]
INN = [(.100, .010, .220, .190, .46), (.02, .008, .180, .162, .2)]
HOODIN = lambda p, n: n.dot(p - V3(min(p.x, -.02), FC.y, 0)) > 0 or p.x < -.03
c.loft(hood(OUT + INN), IVORY, n=16, caps=(False, False), mod=peak); paint(lambda p, n: tuple(q * (.94 + .06 * n.y) for q in mixt(LILAC, IVORY, (p.x + .46) / .20)) if HOODIN(p, n) else PLUM)
c.loft(hood([(.082, .010, .246, .214, .44), (.118, .010, .262, .228, .48), (.122, .010, .222, .190, .48)]), GOLD, n=16, caps=(False, False), mod=peak); c.skin("Head")
# circlet and crown of crystal antlers
def hoodpt(deg, x=.015, off=0):
    a = A(deg); k = 1 + .13 * max(0, math.cos(a)) ** 5; return V3(x + .22 * .262 * math.cos(a) * k, FC.y + .014 + (.262 + off) * math.cos(a) * k, (.231 + off) * math.sin(a))
c.tube([hoodpt(d, off=.006) for d in (-48, -24, 0, 24, 48)], .021, GOLD, n=4, up=FRONT, caps=(False, False))
for q in (1, -1):
    B = hoodpt(q * 48); O = (B - V3(0, FC.y, 0)).normalized()
    c.loft([(B + O * h, a, a, FRONT, O.cross(FRONT)) for h, a in ((-.02, .066), (.018, .062), (.026, .044))], GOLD, "Iron", "steel", n=8, caps=(False, True))
    for o, d, L_, r_ in ((0, (-.16, 1, .26), .285, .040), (.034, (.50, 1, .22), .205, .031), (-.036, (-.85, 1, .34), .245, .033), (-.030, (-1, .12, .45), .130, .024)): shard(B + V3(o, .012, 0), (d[0], d[1], d[2] * q), L_, r_, twist=o * 900)
g = hoodpt(0, off=.02); c.ball(g, (.075, .03, .07), GOLD, "steel", n=6, rows=3, mat="Iron"); shard(g, (.25, 1, 0), .120, .028); c.skin("Head")
c.lamp = V3(.30, FC.y + .02, 0)

# floating shard
SD = V3(-.05, 1, 0); c.loft([(SHARD + UP * y, a, a, FRONT, SIDE) for y, a in ((-.070, .002), (-.012, .032), (.018, .030), (.085, .002))], CYAN, "Crystal", "glow", n=5, flat=1, caps=(False, False), tintfn=lambda p, n: mixt(AMETH, CYAN, (p.y - SHARD.y + .06) / .08)); c.skin("Shard")

# ------------------------------------------------------------------ crystal pick
K = c.K; HX = lambda q: HL1 - .010 - .30 * q * q
c.loft([(kp(x, o), a, b, STRIKE, THICK) for x, o, a, b in ((HL0 + .01, .004, .024, .022), (-.05, -.002, .021, .020), (.20, .002, .023, .020), (HL1 + .05, 0, .027, .022))], hexc("54386f"), strip="beam", n=7, node=K)
for x, a in ((HL0 + .015, .031), (.135, .029), (.300, .029)): c.loft([(kp(x + d, 0), a * k, a * k, STRIKE, THICK) for d, k in ((-.014, .8), (-.004, 1.1), (.014, .8))], GOLD, "Iron", "steel", n=7, node=K, caps=(False, False))
shard(kp(HL0 + .005, .004), -FRONT, .055, .022, node=K)
c.loft([(kp(x, 0), a, a * .92, STRIKE, THICK) for x, a in ((HL1 - .062, .036), (HL1 - .050, .052), (HL1 + .032, .052), (HL1 + .046, .034))], GOLD, "Iron", "steel", n=8, node=K, power=4)
for sg, end, k in ((1, SPIKE, 1), (-1, .245, .85)):
    qs = (.035, .095, .175, end); c.loft([(kp(HX(q), q * sg), a * k, b * k, FRONT, THICK) for q, a, b in zip(qs, (.036, .056, .038, .002), (.026, .034, .023, .002))], CYAN, n=6, flat=1, node=K, caps=(False, False), tintfn=lambda p, n: tuple(min(1, q * (.8 + .3 * abs(n.dot(FRONT)))) for q in mixt(AMETH, hexc("66cdf6"), (abs((p - GRIP0).dot(STRIKE)) - .05) / .13))); split(K, lambda i: i < 6 or i % 6 in (1, 4))
    c.loft([(kp(HX(q), q * sg), a, b, FRONT, THICK) for q, a, b in ((.040, .040, .034), (.062, .050, .038), (.075, .045, .030))], GOLD, "Iron", "steel", n=6, node=K, caps=(False, False))
shard(kp(HL1 + .035, 0), FRONT, .075, .026, node=K)


# ------------------------------------------------------------------ personal clips
def hold_shard(p, at, spin=0):
    """Swing the shard bone so the shard floats at `at` (kept at its own distance from the pivot)."""
    Q = p.T["Chest"]; o = Q @ PIV; d = Vector(at) - o; p.T["Shard"] = Matrix.Translation(o) @ (rot_about(d.normalized(), spin) @ (SHARD - PIV).rotation_difference(d).to_matrix()).to_4x4() @ Matrix.Translation(-PIV); p.hold = ("Shard",)
def w_idle(c, t):
    b, w = S(t * 2), S(t); look = track([(0, 0, "s"), (.15, 0, "s"), (.38, 1, "s"), (.55, 1, "s"), (.80, -.35, "s"), (1, 0, "s")], t)
    p = Pose(c).body((0, -.014 - .004 * b, .010 * w), (0, -7, 0), (1.6 - w * .8, 0, 1 - .5 * b), (0, 0, 1 + 1.2 * b), (0, look * -4, 0), (look * 9 - 2, look * -14 + 5, -4 - 1.5 * b + 3 * look))
    p.leg("R", .03, z=.030, toe=-14).leg("L", -.03, z=.025, toe=14).pick(V3(.175, .545, .345), V3(-.10, -1, .05), V3(1, -.10, .12), poleR=(-.8, -.1, .6))
    y = .835 + .022 * S(t, -.1); p.hand("L", V3(.315, y, -.300), V3(.35, .10, -1), V3(.9, .30, .15), pole=(-.35, -.9, -.45)); hold_shard(p, V3(.375, y + .235 + .012 * S(t, -.18), -.300), 360 * t); return p
def w_celebrate(c, t):
    """One slow weightless rise, pick high, free palm lifting the shard."""
    u = .5 - .5 * CO(t); up = ss(u) ; w = S(t); y = .085 * up; tip = 26 * ss(up * 1.3)
    p = Pose(c).body((0, y - .02 * (1 - up), 0), (0, -8, 0), (0, 0, 2 + 2 * up), (1.5 * w, 0, 4 + 3 * up), (0, 0, 2), (3 * w, -10, 3 + 7 * up))
    p.leg("R", .02, -tip, y * .70, z=.02, toe=-10).leg("L", -.03, -tip, y * .70, z=.015, toe=10)
    p.pick(V3(-.04, 1.37 + y + .06 * up, .46), V3(.38, .85, -.12), V3(.85, -.40, .1), poleR=(-.6, -.5, .7)); h = V3(.27, 1.05 + y + .13 * up, -.37); p.hand("L", h, V3(.35, .1, -1), V3(.6, .75, -.1), pole=(-.1, -.9, -.6))
    hold_shard(p, h + V3(.05, .20 + .03 * w, 0), 25 * w); return p
def w_rest(c, t):
    """Sits upright in meditation, palms up on the knees, shard turning above them."""
    b = S(t * 2); n = S(t); p = Pose(c).body((-.13, -(c.hip - c.sit), 0), (0, -3, 7), (0, 0, -3 + b), (0, 0, -3 + 1.2 * b), (0, 0, -4), (3 * n, -5, -8 - 3 * n - b))
    p.leg("R", .29, 0, z=.06, toe=-14, knee=(.3, 1, .30)).leg("L", .27, 0, z=.06, toe=16, knee=(.3, 1, -.30))
    for q, g in (("R", 1), ("L", -1)): J = p.T[f"UpperLeg.{q}"] @ (c.KNEE if q == "R" else mir(c.KNEE)); p.hand(q, J + V3(.04, .125, g * .02), V3(.2, .05, g), V3(1, .12, 0), pole=(-.3, -.6, g * .8))
    hold_shard(p, V3(.36, .98 + .02 * S(t, .1), 0), 360 * t); return p.lay(V3(.12, .045, .42), V3(1, 0, .12), V3(-.12, .02, 1))
import crew
crew.reach = lambda c, y: 1.40 * ss((c.SH.y - .10 - y) / .62)                             # taller than the others: squat deeper in Load and Unload
c.custom.update(Idle=w_idle, Celebrate=w_celebrate, Rest=w_rest)
if os.environ.get("PARTS"):
    for q in c.M.parts + c.K.parts: print("PART", q.name, sum(len(f.vertices) - 2 for f in q.data.polygons))
c.finish()
