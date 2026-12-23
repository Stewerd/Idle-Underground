"""Shared worker rig: parametric skeleton, body builders, twelve baked loops and export.

A character file makes one Crew, adds parts in game space and skins them, then calls finish().
Game space: faces +X, +Z is the character's right (camera side), origin on the floor between the feet.
Bone names, clip names, the 0.60 s Mine contact and the 0.737 m/s walk match miner.glb, so gameplay can swap models.
The `Pickaxe` node keeps miner.glb's local frame (GRIP0, haft +X, strike ARM_D): any tool made for one miner fits all.
"""
import kit, crewglb
from props import *

FRONT, UP, SIDE = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
V3 = lambda *a: Vector(a)
mir = lambda v: Vector((v.x, v.y, -v.z))
ARM_D = V3(0, -.66, .75).normalized(); STRIKE = ARM_D; THICK = ARM_D.cross(FRONT).normalized()
HAND = .085
GRIP0 = V3(0, .955, .235) + ARM_D * (.235 + .225 + HAND)       # miner.glb fist centre, origin of every tool
HL0, HL1, SPIKE = -.235, .43, .285                               # haft butt, head and spike reach from the grip
TIP0 = GRIP0 + FRONT * (HL1 - .010 - .30 * SPIKE ** 2) + STRIKE * SPIKE
D = 2.0                                                          # doubled texel density on characters
CI = C.inverted()
BUDGET = 4000                                                    # triangles per exported miner, pick and ore lump included


def kp(x, s, w=0): return GRIP0 + FRONT * x + STRIKE * s + THICK * w     # tool space: along haft, toward strike, thickness
def ss(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def mixt(a, b, t): t = max(0, min(1, t)); return tuple(p + (q - p) * t for p, q in zip(col(a), col(b)))
def col(c): return PAL[c] if isinstance(c, str) and c in PAL else (hexc(c) if isinstance(c, str) else c)
def dim(c, k): return tuple(min(1, v * k) for v in col(c))
def E3(x, y, z): return rot((x, y, z)).to_3x3()
def about(p, R): return Matrix.Translation(p) @ R.to_4x4() @ Matrix.Translation(-p)
def frame(a, q):
    a = a.normalized(); q = (q - a * q.dot(a)).normalized(); r = a.cross(q); return Matrix((a, q, r)).transposed()
def lerp(a, b, t):
    if isinstance(a, (int, float)): return a + (b - a) * t
    return tuple(lerp(x, y, t) for x, y in zip(a, b))
def track(keys, t):
    """keys: (time, value, ease into it). Eases: s smooth, i accelerate, o decelerate, l linear."""
    for (t0, a, _), (t1, b, e) in zip(keys, keys[1:]):
        if t <= t1 + 1e-9:
            k = (t - t0) / (t1 - t0); k = {"s": ss(k), "i": k ** 2.2, "o": 1 - (1 - k) ** 2.2, "l": k}[e]; return lerp(a, b, k)
    return keys[-1][1]
def S(t, ph=0): return math.sin(2 * math.pi * (t + ph))
def CO(t, ph=0): return math.cos(2 * math.pi * (t + ph))
def ang(deg): r = math.radians(deg); return V3(math.cos(r), math.sin(r), 0)


class Crew:
    def __init__(s, tier, seed, hip=.50, torso=.50, shz=.235, hz=.118, arm=1.0, extra=(), glow=None, style=None, pack=.0):
        """hip: hip joint height. torso: hip to neck. shz, hz: half widths of shoulders and hips. arm: arm length factor.
        extra: (name, parent, head, tail, stiffness, max degrees) bones driven by physics (braids, capes, coat tails, chains).
        glow: (hex, strength) adds an emissive `Crystal` material. style: motion personality. pack: extra depth on the back."""
        MATERIALS.pop("Crystal", None)
        if glow: MATERIALS["Crystal"] = dict(tex="kit", metallicFactor=0.0, roughnessFactor=.55, emissive=list(hexc(glow[0])), strength=glow[1])
        reset(seed); Node.all.clear(); Marker.all.clear(); s.skeleton(tier, hip, torso, shz, hz, arm, extra, style, pack)

    @classmethod
    def poses_only(cls, tier="common", **k):
        """Skeleton and clips without touching the scene. build_miner.py uses it to pose the first miner."""
        s = object.__new__(cls); s.skeleton(tier, **k); return s

    def skeleton(s, tier, hip=.50, torso=.50, shz=.235, hz=.118, arm=1.0, extra=(), style=None, pack=.0):
        s.tier, s.hip, s.neck, s.pack = tier, hip, hip + torso, pack
        s.style = dict(bob=1., sway=1., lean=0., swing=1., heavy=0., stance=0.); s.style.update(style or {})
        s.UA, s.LA = .235 * arm, .225 * arm
        s.SH = V3(0, hip + torso * .91, shz); s.EL = s.SH + ARM_D * s.UA; s.WR = s.EL + ARM_D * s.LA; s.GRIP = s.WR + ARM_D * HAND
        s.ANK = V3(-.012, .105, hz + .014); s.KNEE = V3(.012, .105 + (hip - .105) * .48, hz + .010); s.HIP = V3(0, hip, hz)
        s.spine, s.chest, s.head = hip + torso * .2, hip + torso * .56, s.neck + .07
        s.dy, s.dz = s.SH.y - .955, shz - .235                    # shift from miner.glb's shoulder, for poses held relative to the chest
        b = [("Hips", None, V3(0, hip, 0), V3(0, s.spine, 0)), ("Spine", "Hips", V3(0, s.spine, 0), V3(0, s.chest, 0)), ("Chest", "Spine", V3(0, s.chest, 0), V3(0, s.neck, 0)),
             ("Neck", "Chest", V3(.01, s.neck, 0), V3(.015, s.head, 0)), ("Head", "Neck", V3(.015, s.head, 0), V3(.015, s.head + .43, 0))]
        for q, m in (("R", lambda v: v), ("L", mir)):
            b += [(f"UpperArm.{q}", "Chest", m(s.SH), m(s.EL)), (f"LowerArm.{q}", f"UpperArm.{q}", m(s.EL), m(s.WR)), (f"Hand.{q}", f"LowerArm.{q}", m(s.WR), m(s.WR + ARM_D * .14)),
                  (f"UpperLeg.{q}", "Hips", m(s.HIP), m(s.KNEE)), (f"LowerLeg.{q}", f"UpperLeg.{q}", m(s.KNEE), m(s.ANK)), (f"Foot.{q}", f"LowerLeg.{q}", m(s.ANK), m(V3(.15, .04, s.ANK.z + .008)))]
        ex = list(extra)
        if not any(e[0] == "Beard" for e in ex): ex = [("Beard", "Head", V3(.14, s.head - .02, 0), V3(.20, s.head - .25, 0), 1.2, 22)] + ex
        s.springs = {e[0]: (V3(*e[2]), V3(*e[3]), e[4], e[5]) for e in ex}
        s.bones = b + [(e[0], e[1], V3(*e[2]), V3(*e[3])) for e in ex]
        s.parent = {x[0]: x[1] for x in s.bones}; s.joint = {x[0]: x[2] for x in s.bones}
        s.M, s.K, s.W, s.err, s.clip = Node("Miner"), Node("Pickaxe"), [], {}, ""
        s.lamp = V3(.35, s.head + .35, 0); s.lamp_bone = "Head"; s.load = V3(.40, .70 + s.dy, 0); s.haul_tint = "stone_warm"; s.rings = None
        s.custom = {}                                             # clip name -> fn(crew, t) replacing the shared pose
        s.TW = s.chain(("Hips", s.hip + .07, .07), ("Spine", s.chest - .01, .09), ("Chest", 0, 1))

    # ------------------------------------------------ parts and weights
    def skin(s, w):
        """Weight every part added since the last call: a bone name or fn(rest point) -> {bone: weight}."""
        for p in s.M.parts[len(s.W):]: s.W.append([({w: 1.0} if isinstance(w, str) else w(CI @ v.co)) for v in p.data.vertices])

    @staticmethod
    def chain(*stops):
        """Blend up the Y axis between bones: (bone, y of the blend to the next, half width)."""
        def f(p):
            out = {}; rest = 1.0
            for b, y, h in stops[:-1]: t = ss((p.y - (y - h)) / (2 * h)); out[b] = rest * (1 - t); rest *= t
            out[stops[-1][0]] = rest; return {k: v for k, v in out.items() if v > .001}
        return f

    @staticmethod
    def limb(b0, b1, joint, d, h):
        """Blend from b0 to b1 across `joint` along direction d, half width h."""
        return lambda p: (lambda t: {k: v for k, v in ((b0, 1 - t), (b1, t)) if v > .001})(ss(((p - joint).dot(d) + h) / (2 * h)))

    def loft(s, rings, tint="denim", mat="Timber", strip="plain", n=10, caps=(True, True), mod=None, tintfn=None, sharp=60, node=None, jitter=0, power=2.0, flat=0, axis=None):
        """rings: (centre, radius_u, radius_v, u axis, v axis). power>2 squares the section. mod(ring, angle) scales the radius."""
        bm = bmesh.new(); R = []; tint = col(tint)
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
        (node or s.M).mesh(bm, mat, strip, tint, smooth=not flat, sharp=sharp, dens=D, jitter=jitter, tintfn=tintfn, axis=axis, label="loft")

    def stack(s, rows, tint, z=0., **k):
        """Upright loft: rows of (y, centre x, radius x, radius z)."""
        s.loft([(V3(cx, y, z), rx, rz, FRONT, SIDE) for y, cx, rx, rz in rows], tint, **k)

    def tube(s, pts, rad, tint, n=6, up=SIDE, squash=1., **k):
        """Loft along a path. rad: number or one radius per point."""
        P = [Vector(p) for p in pts]; R = [rad] * len(P) if isinstance(rad, (int, float)) else rad; rings = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = Vector(up); u = (u - d * u.dot(d)); u = u.normalized() if u.length > .05 else d.orthogonal().normalized()
            rings.append((p, R[i], R[i] * squash, u, d.cross(u)))
        s.loft(rings, tint, n=n, **k)

    def ball(s, at, size, tint, strip="plain", n=10, rows=5, r=(0, 0, 0), mat="Timber", node=None, **k):
        prof = [(math.sin(math.pi * i / rows) * .5, -math.cos(math.pi * i / rows) * .5) for i in range(rows + 1)]; q = node or s.M
        old = q.base; q.base = old @ Matrix.Translation(at) @ rot(r) @ Matrix.Diagonal((*size, 1))
        q.lathe(prof, (0, 0, 0), n, mat, strip, col(tint), caps=False, sharp=70, jitter=0, **k); q.base = old

    def cloth(s, fn, nu, nv, tint, t=.012, strip="plain", mat="Timber", tintfn=None):
        """Closed sheet with thickness from fn(u, v) -> point (capes, coat tails, flags). Thickness goes along the inner normal."""
        P = [[Vector(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; bm = bmesh.new()
        def nrm(i, j):
            a = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]; b = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]; return a.cross(b).normalized()
        A = [[bm.verts.new(P[i][j]) for j in range(nv + 1)] for i in range(nu + 1)]; B = [[bm.verts.new(P[i][j] - nrm(i, j) * t) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv): bm.faces.new((A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1])); bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
        rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
        for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]): bm.faces.new((A[a][b], B[a][b], B[c][d], A[c][d]))
        s.M.mesh(bm, mat, strip, col(tint), dens=D, jitter=0, sharp=65, tintfn=tintfn, label="cloth")

    # ------------------------------------------------ body builders (all optional; replace any with bespoke parts)
    def torso(s, rings, lower="denim", upper="cloth_cream", split=4, n=16, bake=True):
        """rings: (y, centre x, radius x, radius z) from crotch to neck. Rings up to index `split` get the lower tint."""
        s.rings = rings
        if bake: s.stack(rings[:split + 1], lower, n=n, caps=(True, False)); s.stack(rings[split:], upper, n=n, caps=(False, False)); s.skin(s.TW)

    def at(s, y):
        R = s.rings
        for a, b in zip(R, R[1:]):
            if y <= b[0]: t = max(0, (y - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
        return R[-1][1:]
    def on(s, y, deg, off=.0):
        """Point on the torso surface. 0 deg is the front, +90 the character's right (camera side), 180 the back."""
        cx, rx, rz = s.at(y); a = math.radians(deg); return V3(cx + (rx + off) * math.cos(a), y, (rz + off) * math.sin(a))
    def shell(s, pts, tint, strip="plain", t=.014, mat="Timber", w=None):
        """Raised patch from a grid of (y, degrees) on the torso; edges fold back to the body. Skinned with the torso unless w is given."""
        nu, nv = len(pts), len(pts[0]); bm = bmesh.new(); O = [[bm.verts.new(s.on(*q, t)) for q in row] for row in pts]
        for i in range(nu - 1):
            for j in range(nv - 1): bm.faces.new((O[i][j], O[i][j + 1], O[i + 1][j + 1], O[i + 1][j]))
        rim = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
        I = [bm.verts.new(s.on(*pts[i][j], -.006)) for i, j in rim]
        for k in range(len(rim)):
            a, b = rim[k], rim[(k + 1) % len(rim)]; bm.faces.new((O[a[0]][a[1]], O[b[0]][b[1]], I[(k + 1) % len(rim)], I[k]))
        s.M.mesh(bm, mat, strip, col(tint), dens=D, jitter=0, sharp=65, label="shell"); s.skin(w or s.TW)
    def band(s, y, h, out, tint, n=16, w=None, **k):
        """Belt or hem around the torso."""
        s.stack([(q, s.at(q)[0], s.at(q)[1] + o, s.at(q)[2] + o) for q, o in ((y - h, .004), (y - h * .8, out), (y + h * .8, out), (y + h, .004))], tint, n=n, caps=(False, False), **k); s.skin(w or s.TW)

    def legs(s, tint="denim", girth=1., boot="leather", sole="leather_dark", cuff="denim_dark", shaft=.185, foot=1., n=9, sides="RL"):
        """Trousers, boot shaft up to height `shaft`, boots. girth and foot scale thickness. cuff=None for no rolled cuff."""
        for q in sides:
            m = (lambda v: v) if q == "R" else mir; K, H, zz = s.KNEE.y, s.hip, s.ANK.z; g = girth
            def lw(p, q=q):
                a = ss((p.y - (H - .08)) / .12); k = ss((K + .055 - p.y) / .11)
                return {b: w for b, w in (("Hips", a * .85), (f"UpperLeg.{q}", (1 - a * .85) * (1 - k)), (f"LowerLeg.{q}", (1 - a * .85) * k)) if w > .001}
            rows = ((V3(0, H + .02, zz - .022), .125, .11), (V3(.005, H - .07, zz - .010), .130, .118), (V3(.01, K + .06, zz - .006), .115, .108), (V3(.014, K, zz - .004), .108, .102), (V3(.008, K - .06, zz - .002), .108, .102), (V3(0, shaft, zz - .001), .110, .104), (V3(-.004, shaft - .02, zz - .001), .095, .09))
            s.loft([(m(c), a * g, b * g, FRONT, SIDE) for c, a, b in rows], tint, n=n, caps=(False, True)); s.skin(lw)
            if cuff:
                s.loft([(m(V3(0, shaft + d, zz - .001)), r * g, r * g * .95, FRONT, SIDE) for d, r in ((-.019, .100), (-.015, .120), (.020, .121), (.026, .106))], cuff, n=n, caps=(False, False)); s.skin(f"LowerLeg.{q}")
            F = f"Foot.{q}"
            s.loft([(m(V3(-.008, y, zz)), a * foot, b * foot, FRONT, SIDE) for y, a, b in ((.05, .098, .088), (.12, .092, .084), (max(.16, shaft), .099, .092))], boot, n=n, caps=(False, False)); s.skin(s.limb(F, f"LowerLeg.{q}", V3(0, .15, 0), UP, .04))
            s.boot(q, boot, sole, foot)

    def boot(s, q, tint, sole, k=1., toe=None):
        """Foot sections along X, flat on the floor with a bulbous toe. toe = tint of a toe cap."""
        m = (lambda v: v) if q == "R" else mir; bm = bmesh.new(); R = []; A, B, T = col(tint), col(sole), col(toe or tint)
        for x, h, w in [(-.115, .040, .055), (-.10, .066, .078), (-.01, .078, .088), (.10, .069, .100), (.20, .050, .084), (.222, .044, .052)]:
            row = []
            for i in range(10):
                zz, yy = ((-.72, .0), (-1, .0), (-1.03, .034), (-.93, .062), (-.62, 1.65), (0, 2.0), (.62, 1.65), (.93, .062), (1.03, .034), (1, .0))[i]
                yy = yy * h if yy > 1 else (yy if i not in (3, 7) else h * .95); row.append(bm.verts.new(m(V3(x * k, max(.004, yy), s.ANK.z + .006 + zz * w * k))))
            R.append(row)
        for P, Q in zip(R, R[1:]):
            for i in range(10): bm.faces.new((P[i], P[(i + 1) % 10], Q[(i + 1) % 10], Q[i]))
        bm.faces.new(R[0]); bm.faces.new(R[-1])
        s.M.mesh(bm, "Timber", "plain", A, dens=D, jitter=0, tintfn=lambda c, n: B if c.y < .030 else (T if c.x > .10 * k else A), sharp=62, label="boot"); s.skin(f"Foot.{q}")

    def armw(s, q):
        """Skin weight for anything on the arm of side q."""
        m = (lambda v: v) if q == "R" else mir; d, S0, E0 = m(ARM_D), m(s.SH), m(s.EL)
        def f(p):
            c = 1 - ss(((p - S0).dot(d) + .07) / .13); e = ss(((p - E0).dot(d) + .045) / .09)
            return {b: w for b, w in (("Chest", c), (f"UpperArm.{q}", (1 - c) * (1 - e)), (f"LowerArm.{q}", (1 - c) * e)) if w > .001}
        return f
    def arm_at(s, q, t, off=(0, 0)):
        """Point t metres below the shoulder along the resting arm; off = (toward front, outward/up)."""
        m = (lambda v: v) if q == "R" else mir; d = m(ARM_D); v = d.cross(FRONT).normalized(); v = v if v.y > 0 else -v
        return m(s.SH) + d * t + FRONT * off[0] + v * off[1]
    def arm_ring(s, q, t, a, b=None):
        """Loft ring around the resting arm, t metres below the shoulder."""
        m = (lambda v: v) if q == "R" else mir; d = m(ARM_D); return (m(s.SH) + d * t, a, b or a, FRONT, d.cross(FRONT).normalized())

    def arms(s, sleeve="cloth_cream", skin="skin", glove="leather", girth=1., long=False, cuff=None, n=9, sides="RL", fore=1.):
        """Sleeves (rolled at the elbow, or long), forearms and gloved fists."""
        g = girth
        for q in sides:
            U, L = s.UA, s.LA; r = lambda t, a, b=None: s.arm_ring(q, t, a * g, (b or a) * g); w = s.armw(q)
            s.loft([r(-.10, .085, .075), r(-.045, .115, .105), r(.03, .118, .108), r(.11, .102, .096), r(U - .02, .088, .085)], sleeve, n=n, caps=(True, False)); s.skin(w)
            if long: s.loft([r(U - .02, .088, .085), r(U + .06, .088, .084), r(U + L - .06, .078, .076)], sleeve, n=n, caps=(False, False)); s.skin(w)
            else:
                m = (lambda v: v) if q == "R" else mir
                s.loft([r(U - .040, .086), r(U - .036, .101), r(U + .018, .103), r(U + .024, .078)], cuff or dim(sleeve, .86), n=n, caps=(False, True)); s.skin(s.limb(f"UpperArm.{q}", f"LowerArm.{q}", m(s.EL) + m(ARM_D) * .02, m(ARM_D), .09))
                s.loft([s.arm_ring(q, U + t, a * fore) for t, a in ((0, .072), (.06, .076), (.15, .060))], skin, n=8, caps=(False, False)); s.skin(w)
            s.fist(q, glove)

    def fist(s, q, tint="leather", cuff=True, k=1.):
        """Glove closed around the haft. k scales the bulk."""
        m = (lambda v: v) if q == "R" else mir; d = m(ARM_D); v = d.cross(FRONT).normalized(); W0 = m(s.WR); T = col(tint)
        if cuff:
            s.loft([(W0 + d * t, a * k, b * k, FRONT, v) for t, a, b in ((-.092, .074, .072), (-.088, .088, .086), (-.05, .075, .073), (-.005, .062, .056), (.03, .074, .050))], T, n=8, caps=(True, False)); s.skin(s.limb(f"LowerArm.{q}", f"Hand.{q}", W0, d, .03))
        G = W0 + d * HAND; inn = v if v.y < 0 else -v
        s.loft([(G + d * t - inn * .012, a * k, b * k, FRONT, v) for t, a, b in ((-.062, .066, .040), (-.03, .080, .056), (.025, .082, .058), (.062, .070, .044))], T, n=8, power=2.6)
        for i in range(4):
            c = G + FRONT * (-.057 + .038 * i) * k
            s.loft([(c + d * .040 - inn * .030, .0195 * k, .030, FRONT, v), (c + d * .066 + inn * .010, .0205 * k, .028, FRONT, (v + d * .5).normalized()), (c + d * .034 + inn * .054, .0195 * k, .024, FRONT, d), (c - d * .012 + inn * .052, .017 * k, .018, FRONT, d)], T if i % 2 else dim(T, .9), n=5, caps=(False, False))
        s.loft([(G + FRONT * .05 - d * .045, .028, .028, d, v), (G + FRONT * .098 - d * .03 + inn * .022, .029, .027, d, v), (G + FRONT * .100 + d * .004 + inn * .040, .021, .020, d, v)], T, n=6); s.skin(f"Hand.{q}")

    def face(s, skin="skin", size=(.40, .42, .40), brow="beard", nose=(.095, .088, .105), eye=1., cheek="ea9c7c", nose_tint="e8927a", ears=True, iris=None):
        """Head ball centred 0.155 above the head joint, big friendly eyes, brows, nose, cheeks, ears."""
        c = V3(.03, s.head + .155, 0); fx, fy, fz = (q / k for q, k in zip(size, (.40, .42, .40))); P = lambda x, y, z: c + V3(x * fx, y * fy, z * fz)
        s.ball(c, size, skin, n=10, rows=6)
        for q in (1, -1):
            if ears: s.ball(P(-.01, -.01, q * .192), (.075, .105, .055), skin, n=6, rows=4, r=(0, q * 20, 0))
            s.ball(P(.191, .011, q * .084), (.024, .074 * eye, .054 * eye), iris or "2b2530", n=7, rows=3, r=(0, q * -22, 0)); s.ball(P(.2045, .028, q * .084 + .010), (.010, .021, .018), "white", n=5, rows=2)
            if brow: s.loft([(P(.206, .058, q * .035), .017, .016, UP, FRONT), (P(.206, .075, q * .078), .025, .020, UP, FRONT), (P(.166, .063, q * .135), .012, .013, UP, FRONT)], brow, strip="beam", n=6)
            if cheek: s.ball(P(.146, -.047, q * .108), (.075, .075, .095), cheek, n=7, rows=3)
        if nose: s.ball(P(.242, -.030, 0), nose, nose_tint, n=8, rows=5)
        s.skin("Head"); return c

    def smile(s, tint="8c3f3a", w=.075, y=-.105, x=.196, curve=.022, open=0.):
        """Curved mouth on the head, for faces without a moustache."""
        c = V3(.03, s.head + .155, 0); pts = [c + V3(x - .30 * (w * q) ** 2 * 10, y + curve * q * q, w * q) for q in (-1, -.5, 0, .5, 1)]
        s.tube(pts, [.004, .009 + open * .5, .010 + open, .009 + open * .5, .004], tint, n=5, up=UP); s.skin("Head")

    def pickaxe(s, head="iron", tips="steel", haft="timber_old", wrap="cloth_cream", collar="iron_dark", heft=1., strip="plate"):
        """Default pick in tool space, spike at TIP0. Characters may model their own with node=crew.K and kp()."""
        K = s.K; h = heft
        s.loft([(kp(x, o), a, b, STRIKE, THICK) for x, o, a, b in ((HL0 - .01, .004, .020, .018), (HL0 + .02, .004, .029, .024), (0, -.004, .022, .020), (.20, .002, .024, .020), (HL1 + .055, 0, .031, .023))], haft, strip="beam", n=8, node=K)
        if wrap: s.loft([(kp(x, 0), .030, .028, STRIKE, THICK) for x in (.13, .20)], wrap, n=6, node=K)
        s.loft([(kp(x, 0), .045 * h, .042 * h, STRIKE, THICK) for x in (HL1 - .055, HL1 + .035)], collar, "Iron", "plate", n=8, node=K, power=4)
        A, B = col(head), col(tips)
        s.loft([(kp(HL1 - .010 - .30 * q * q, q), a * h, b * h, FRONT, THICK) for q, a, b in ((-.235, .044, .010), (-.215, .046, .016), (-.12, .038, .028), (-.045, .040, .037), (.045, .040, .037), (.13, .035, .030), (.22, .022, .019), (SPIKE, .004, .004))], A, "Iron", strip, n=8, node=K, power=3.2, tintfn=lambda c, n: B if abs((c - GRIP0).dot(STRIKE)) > .185 else A)

    # ------------------------------------------------ export
    def finish(s):
        """Join, bake AO, rig, bake the clips, check them, save the .blend and export miner_<tier>.glb."""
        sc = bpy.context.scene; c3 = C.to_3x3(); s.skin("Chest") if len(s.W) < len(s.M.parts) else None
        s.H = Node("Haul"); s.H.rock((.27, .22, .25), (0, 0, 0), s.haul_tint, n=12)
        def build(nd):
            bm = bmesh.new(); mats = []; me = bpy.data.meshes.new(nd.name)
            for p in nd.parts:
                m = p.data.materials[0]
                if m not in mats: mats.append(m)
                t = p.data.copy()
                for f in t.polygons: f.material_index = mats.index(m)
                bm.from_mesh(t); bpy.data.meshes.remove(t)
            bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
            for m in mats: me.materials.append(m)
            o = bpy.data.objects.new(nd.name, me); sc.collection.objects.link(o); me.color_attributes.active_color_name = "Col"; me.color_attributes.render_color_index = 0; return o
        body, pick, haul = build(s.M), build(s.K), build(s.H)
        src = bpy.data.collections.new("SOURCE_PARTS"); sc.collection.children.link(src)
        for nd in (s.M, s.K, s.H):
            for p in nd.parts: src.objects.link(p)
        src.hide_render = True; bpy.context.view_layer.update()
        glowing = {o.name: [(l, tuple(o.data.color_attributes["Col"].data[l].color)) for p in o.data.polygons if o.data.materials[p.material_index].name in ("Lamp", "Crystal") for l in p.loop_indices] for o in (body, pick)}
        kit.bake_ao([body], dist=.3, strength=.8); kit.bake_ao([pick], dist=.2); kit.bake_ao([haul], dist=.2)
        for o in (body, pick):
            for l, c in glowing[o.name]: o.data.color_attributes["Col"].data[l].color = c
        arm = bpy.data.armatures.new("MinerRig"); rig = bpy.data.objects.new("MinerRoot", arm); sc.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
        for name, par, a, b in s.bones:
            e = arm.edit_bones.new(name); e.head = c3 @ a; e.tail = c3 @ b; e.align_roll(c3 @ (FRONT if abs((b - a).normalized().dot(FRONT)) < .8 else UP))
            if par: e.parent = arm.edit_bones[par]
        bpy.ops.object.mode_set(mode="OBJECT")
        for b in s.bones: body.vertex_groups.new(name=b[0])
        i = 0
        for part in s.W:
            for w in part:
                for b, v in w.items(): body.vertex_groups[b].add([i], v, "REPLACE")
                i += 1
        assert i == len(body.data.vertices)
        for o in (body, pick, haul):
            m = o.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 60
            with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier="WeightedNormal")
        body.parent = rig; body.modifiers.new("Armature", "ARMATURE").object = rig; REST = {b.name: b.matrix_local.copy() for b in arm.bones}
        def attach(o, bone):
            o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bone; o.matrix_parent_inverse = (REST[bone] @ Matrix.Translation((0, arm.bones[bone].length, 0))).inverted()
        attach(pick, "Hand.R"); attach(haul, "Hips")
        for name, bone, at in (("Lamp", s.lamp_bone, s.lamp), ("Load", "Chest", s.load)):
            e = bpy.data.objects.new(name, None); e.empty_display_size = .05; sc.collection.objects.link(e); attach(e, bone); e.location = c3 @ Vector(at)
        for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"
        pick.rotation_mode = haul.rotation_mode = "QUATERNION"; ORDER = [b[0] for b in s.bones]; tris = sum(len(o.data.polygons) for o in (body, pick)); print(f"TRIS {tris} modelled; the export is brought down to {BUDGET}")
        # rest-space verts for the floor check
        vs = np.array([(*(CI @ v.co), 1) for v in body.data.vertices]); idx = {b: k for k, b in enumerate(ORDER)}; WM = np.zeros((len(vs), len(ORDER))); k = 0
        for part in s.W:
            for w in part:
                for b, v in w.items(): WM[k, idx[b]] = v
                k += 1
        pv = np.array([(*(CI @ v.co), 1) for v in pick.data.vertices]); hx = vs[WM[:, idx["Head"]] > .5]; print(f"SIZE height {vs[:, 1].max():.3f} width {np.ptp(vs[:, 2]):.3f} depth {np.ptp(vs[:, 0]):.3f}")
        samples = []
        for name, N, fn in CLIPS:
            s.clip = name; s.err = {}; fn = s.custom.get(name, fn); P = [fn(s, f / N) for f in range(N)]; s.physics(P, N, RUN_SPEED if name == "Run" else (WALK_SPEED if name in ("Walk", "Carry") else 0))
            samples += [P[int(k * N / 5)].T for k in range(5)]
            objs = [(rig, bpy.data.actions.new(name)), (pick, bpy.data.actions.new(name + "_Pickaxe")), (haul, bpy.data.actions.new(name + "_Haul"))]
            for o, a in objs: o.animation_data_create().action = a
            prev = {}; low = plow = 9; tip = None
            for f in range(N + 1):
                p = P[f % N]; T = p.T; Mx = {b: C @ T[b] @ CI @ REST[b] for b in ORDER}
                for b in ORDER:
                    par = s.parent[b]; rel = REST[par].inverted() @ REST[b] if par else REST[b]; basis = rel.inverted() @ (Mx[par].inverted() @ Mx[b] if par else Mx[b]); pb = rig.pose.bones[b]; q = basis.to_quaternion()
                    if b in prev and prev[b].dot(q) < 0: q.negate()
                    prev[b] = q; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
                    if not par: pb.location = basis.to_translation(); pb.keyframe_insert("location", frame=f)
                world = p.tool or T["Hand.R"] @ Matrix.Translation(s.GRIP - GRIP0); hw, hs = p.haul or (Matrix.Translation(T["Chest"] @ s.load), .001)
                for o, L, sc_ in ((pick, C @ T["Hand.R"].inverted() @ world @ CI, 1), (haul, C @ T["Hips"].inverted() @ hw @ CI, hs)):
                    q = L.to_quaternion()
                    if o.name in prev and prev[o.name].dot(q) < 0: q.negate()
                    prev[o.name] = q; o.location = L.to_translation(); o.rotation_quaternion = q; o.scale = (sc_,) * 3
                    for path in ("location", "rotation_quaternion") + (("scale",) if o is haul else ()): o.keyframe_insert(path, frame=f)
                if f % 2 == 0:
                    y = np.einsum("vb,bk,vk->v", WM, np.array([list(T[b][1]) for b in ORDER]), vs); low = min(low, y.min())
                    if not p.free: plow = min(plow, (pv @ np.array(world[1])).min())
                if name == "Mine" and f == 18: tip = world @ TIP0
            for o, a in objs: push(o, name, a)
            flags = [f"{b} short {v:.3f}" for (_, b), v in s.err.items() if v > .02]
            if low < -.012: flags.append(f"BODY UNDER FLOOR {low:.3f}")
            if plow < -.012: flags.append(f"PICK UNDER FLOOR {plow:.3f}")
            if tip and (tip - V3(.918, .646, .19)).length > .05: flags.append("MINE TIP OFF TARGET")
            print(f"CLIP {name:10s} {N / FPS:.2f}s body low {low:+.3f}" + (f" tip {[round(v, 3) for v in tip]}" if tip else "") + ("  <<< " + "; ".join(flags) if flags else ""))
        for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        pick.location = c3 @ (s.GRIP - GRIP0); pick.rotation_quaternion = (1, 0, 0, 0); haul.location = c3 @ s.load; haul.rotation_quaternion = (1, 0, 0, 0); haul.scale = (.001,) * 3
        os.makedirs(BLEND, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{BLEND}/miner_{s.tier}.blend", compress=True)
        for p in list(src.objects): src.objects.unlink(p)
        bpy.ops.object.select_all(action="SELECT"); path = f"{RUNTIME}/miner_{s.tier}.glb"
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_normals=True, export_tangents=True, export_vertex_color="ACTIVE", export_image_format="NONE", export_animations=True,
            export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=True, export_optimize_animation_keep_anim_armature=True, export_optimize_animation_keep_anim_object=True, export_skins=True, export_def_bones=False, export_rest_position_armature=True)
        patch(path); crewglb.rest_pickaxe(path, s.GRIP - GRIP0)
        def posed(X, names, W):
            H = np.c_[X, np.ones(len(X))]; return [np.einsum("vb,bij,vj->vi", W, np.array([np.array(T[b])[:3] for b in names]), H) for T in samples]
        crewglb.cull(path, posed); crewglb.lighten(path, BUDGET)

    def physics(s, P, N, speed):
        """Damped springs for the extra bones, run until the loop repeats. Forward travel becomes headwind."""
        dt = 1 / FPS / 4; st = {b: None for b in s.springs}
        for cyc in range(5):
            for f in range(N):
                for sub in range(4):
                    A, B = P[f].T, P[(f + 1) % N].T; k = (sub + 1) / 4
                    if sub == 3 or True:
                        for b, (h, t, stiff, lim) in s.springs.items():
                            if b in P[f].hold: continue
                            par = s.parent[b]; TA, TB = A[par] if par in A else None, B[par] if par in B else None
                            if TA is None or TB is None: continue
                            head = (TA @ h).lerp(TB @ h, k); d0 = ((TA.to_3x3() @ (t - h)).lerp(TB.to_3x3() @ (t - h), k)); L = d0.length; d0 = d0.normalized()
                            if st[b] is None: st[b] = [head + d0 * L, V3(0, 0, 0)]
                            x, v = st[b]; w = 60 * stiff; acc = (head + d0 * L - x) * w + V3(-speed * 1.6, -2.2, 0) - v * 2 * .32 * math.sqrt(w)
                            v = v + acc * dt; x = x + v * dt; d = (x - head).normalized(); a = d0.angle(d, 0); m = math.radians(lim)
                            if a > m: d = d0.slerp(d, m / a); 
                            nx = head + d * L; v = v if (nx - x).length < 1e-4 else v - d * v.dot(d); st[b] = [nx, v]
                            if sub == 3: P[(f + 1) % N].T[b] = TB @ about(h, (TB.to_3x3().inverted() @ d0.rotation_difference(d).to_matrix() @ TB.to_3x3()))


class Pose:
    """Global rest-to-posed transforms, filled from the hips outward."""
    def __init__(p, c): p.c, p.T, p.tool, p.haul, p.free, p.hold = c, {}, None, None, False, ()
    def body(p, hips=(0, 0, 0), hr=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
        """hips: offset in metres. The rest are euler degrees: x rolls toward the right, y turns left, z leans back (negative z bows forward)."""
        T, c = p.T, p.c; T["Hips"] = Matrix.Translation(hips) @ about(c.joint["Hips"], E3(*hr))
        for b, r in (("Spine", spine), ("Chest", chest), ("Neck", neck), ("Head", head)): T[b] = T[c.parent[b]] @ about(c.joint[b], E3(*r))
        for b in c.springs: T.pop(b, None)
        for b in c.springs: T[b] = T[c.parent[b]].copy()
        return p
    def two(p, up, lo, end, tgt, pole, rest_q):
        c = p.c; A, B, W = c.joint[up], c.joint[lo], c.joint[end]; a, b = (B - A).length, (W - B).length; O = p.T[c.parent[up]] @ A
        v = tgt - O; L = v.length; Lc = max(min(L, (a + b) * .998), abs(a - b) + .02)
        if L > Lc + 1e-4: c.err[(c.clip, up)] = max(c.err.get((c.clip, up), 0), L - Lc)
        d = v.normalized(); p.gap = d * (Lc - L); x = (a * a - b * b + Lc * Lc) / (2 * Lc); h = math.sqrt(max(0, a * a - x * x)); pl = (pole - d * pole.dot(d)).normalized(); J = O + d * x + pl * h; En = O + d * Lc
        for bone, p0, d0, p1, d1 in ((up, A, B - A, O, J - O), (lo, B, W - B, J, En - J)):
            p.T[bone] = Matrix.Translation(p1) @ (frame(d1, -pl) @ frame(d0, rest_q).transposed()).to_4x4() @ Matrix.Translation(-p0)
        return En, (En - J).normalized()
    def leg(p, side, x=0., pitch=0., lift=0., z=0., toe=0., knee=None):
        """Foot by ground contact: positive pitch lifts the toe about the heel, negative lifts the heel about the ball."""
        m = (lambda v: v) if side == "R" else mir; A = p.c.ANK
        lift += (.082 if pitch < 0 else .016) * math.sin(math.radians(abs(pitch)))      # keeps the toe cap or heel edge on the floor
        F = Matrix.Translation(m(V3(x, lift, z))) @ about(m(V3(-.10 if pitch > 0 else .13, 0, A.z + .006)), E3(0, 0, pitch)) @ about(m(A), E3(0, toe, 0))
        p.two(f"UpperLeg.{side}", f"LowerLeg.{side}", f"Foot.{side}", F @ m(A), Vector(knee) if knee else V3(1, 0, (.12 if side == "R" else -.12)), V3(-1, 0, 0)); p.T[f"Foot.{side}"] = F; return p
    def hand(p, side, grip, axis, fwd=None, pole=None):
        """Fist centre at `grip`, thumb end along `axis`, knuckles along `fwd` (None = in line with the forearm). pole: where the elbow points."""
        c = p.c; m = (lambda v: v) if side == "R" else mir; sg = 1 if side == "R" else -1; grip, axis = Vector(grip), Vector(axis).normalized(); pole = Vector(pole or (-.35, -.55, .75 * sg)); u, l, h = f"UpperArm.{side}", f"LowerArm.{side}", f"Hand.{side}"
        if fwd is None:
            fwd = grip - p.T["Chest"] @ m(c.SH)
            for _ in range(6): f = (fwd - axis * fwd.dot(axis)).normalized(); _, fwd = p.two(u, l, h, grip - f * HAND, pole, FRONT)
        f = Vector(fwd); f = (f - axis * f.dot(axis)).normalized(); En, _ = p.two(u, l, h, grip - f * HAND, pole, FRONT)
        p.T[h] = Matrix.Translation(En + f * HAND) @ (frame(axis, f) @ frame(FRONT, m(ARM_D)).transposed()).to_4x4() @ Matrix.Translation(-m(c.GRIP)); return p
    def pick(p, grip, axis, spike, left=None, poleR=None, poleL=None):
        """Grip the pick; `left` = distance of the left fist down the haft. If an arm cannot reach, the whole pick moves toward that shoulder."""
        axis, grip = Vector(axis).normalized(), Vector(grip); E = p.c.err
        for k in range(14):
            before = dict(E); E.clear(); p.hand("R", grip, axis, spike, poleR); move = p.gap
            if left is not None: p.hand("L", grip - axis * left, axis, None, poleL); move = move + p.gap
            if k < 13: E.clear()
            for q, v in before.items(): E[q] = max(v, E.get(q, 0))
            if move.length < 5e-4: break
            grip = grip + move * 1.05
        return p
    def back(p):
        """Sling the pick across the back."""
        c = p.c; B = Matrix.Translation(V3(-.395 - c.pack, .80 + c.dy, 0)) @ (frame(V3(0, .82, .57), V3(0, -.57, .82)) @ frame(FRONT, ARM_D).transposed()).to_4x4() @ Matrix.Translation(-(GRIP0 + FRONT * .06))
        p.tool = p.T["Chest"] @ B; return p
    def lay(p, at, axis, spike):
        """Leave the pick in the world: grip point, haft axis, strike direction."""
        p.tool = Matrix.Translation(at) @ (frame(Vector(axis), Vector(spike)) @ frame(FRONT, ARM_D).transposed()).to_4x4() @ Matrix.Translation(-GRIP0); return p
    def chestpt(p, x, y, z): return p.T["Chest"] @ V3(x, y + p.c.dy, z)
    def fists(p, mid, half, fwd=(1, -.2, 0), axis=(.1, .3, 1), poleY=-.6):
        """Both fists either side of a point, holding something between them."""
        for q, g in (("R", 1), ("L", -1)): p.hand(q, Vector(mid) + V3(0, 0, g * half), V3(axis[0], axis[1] + .7, axis[2] * g * .2), V3(fwd[0], fwd[1], -g * .55), pole=(-.6, poleY, g * .7))
        return p


# =================================================== shared clips =================================================
def idle(c, t):
    b = S(t * 2); w = S(t); q = c.style; look = track([(0, 0, "s"), (.18, 0, "s"), (.28, 1, "s"), (.50, 1, "s"), (.62, -.45, "s"), (.80, -.45, "s"), (.92, 0, "s"), (1, 0, "s")], t); k = q["bob"]; sw = q["sway"]; st = q["stance"]
    p = Pose(c).body((0, -.016 - .005 * b * k, .014 + .012 * w * sw), (0, -8, 0), (3 - w * 1.2 * sw, 0, 1 - .6 * b * k), (0, 2, 1.2 + 1.4 * b * k), (0, look * -6, 0), (look * 3 - 3, look * -26, -2 - b * 1.2))
    p.leg("R", .03, z=.035 + st, toe=-14).leg("L", -.03, z=.03 + st, toe=16).pick(V3(.175, .488, .345 + c.dz), V3(-.10, -1, .05), V3(1, -.10, .12), poleR=(-.8, -.1, .6))
    H = c.hip + .10; return p.hand("L", V3(.115, H + .004 * b, -.335 - c.dz), V3(.55, -.75, .1), V3(.35, -.2, .9), pole=(-.45, .05, -1))


def mine(c, t):
    """Contact on frame 18 of 42 (0.60 s). Do not change the contact frame or tip."""
    f = 18 / 42; dy = c.dy
    a = track([(0, 58, "s"), (.10, 50, "s"), (.29, 158, "s"), (.335, 166, "s"), (f, 11, "i"), (.50, 8, "o"), (.60, 26, "o"), (.72, 30, "s"), (1, 58, "s")], t)
    g = track([(0, (.36, .84, .14), "s"), (.10, (.36, .80, .15), "s"), (.29, (.09, 1.19 + dy, .37), "s"), (.335, (.06, 1.205 + dy, .375), "s"), (f, (.475, .850, .19), "i"), (.50, (.475, .830, .19), "o"), (.60, (.44, .82, .18), "o"), (.72, (.41, .81, .16), "s"), (1, (.36, .84, .14), "s")], t)
    k = track([(0, .15, "s"), (.10, .3, "s"), (.29, -1, "s"), (.335, -1.08, "s"), (f, 1, "i"), (.50, 1.14, "o"), (.62, .7, "s"), (1, .15, "s")], t)
    tw = track([(0, -4, "s"), (.29, -32, "s"), (.335, -34, "s"), (f, -8, "i"), (.52, -7, "o"), (.66, -6, "s"), (1, -4, "s")], t)
    sq = track([(0, 0, "s"), (.10, .8, "s"), (.29, -.3, "s"), (.335, -.3, "s"), (f, 1, "i"), (.51, 1.3, "o"), (.66, .5, "s"), (1, 0, "s")], t)
    p = Pose(c).body((.06 * k, -.045 - (.045 + max(0, dy) * .5) * sq, 0), (0, tw * .35, -6 * k), (0, tw * .35, -13 * k), (0, tw * .5, -9 * k), (0, -tw * .5, 5 * k), (0, -tw * .6, 11 * k))
    p.leg("L", .145, z=.035, toe=6).leg("R", -.15, min(0, -14 * max(0, k)), z=.055, toe=-18); ax = (ang(a) + V3(0, 0, .16 * max(0, -k))).normalized()
    return p.pick(Vector(g), ax, ang(a - 90), left=.185, poleR=(-.4, -.45, .9), poleL=(-.1, -.8, -.75))


WALK_LEN, STANCE, STRIDE = 24, .56, .33
WALK_SPEED = STRIDE / (STANCE * WALK_LEN / FPS)
RUN_LEN, RUN_STANCE, RUN_STRIDE = 18, .38, .44
RUN_SPEED = RUN_STRIDE / (RUN_STANCE * RUN_LEN / FPS)
def step(t, stride=STRIDE, lift=.085, stance=STANCE, run=0):
    """In-place foot: during stance it moves back at exactly the travel speed, so it never slides."""
    t %= 1; hp, tp = (14, -22) if not run else (6, -34)
    if t < stance:
        k = t / stance; x = stride * (.5 - k); return x, (hp * (1 - ss(k / .18)) if k < .18 else tp * ss((k - (.70 if not run else .5)) / (.30 if not run else .5))), 0.
    k = (t - stance) / (1 - stance); x = stride * (-.5 + (k - math.sin(2 * math.pi * k) / (2 * math.pi) * .75))
    return x, track([(0, tp, "l"), (.35, tp * (1.2 if not run else 1.7), "s"), (1, hp, "s")], k), lift * math.sin(math.pi * k) ** 1.2
def gait(p, t, z=-.012, **k):
    for q, ph in (("R", 0), ("L", .5)): x, pt, l = step(t + ph, **k); p.leg(q, x, pt, l, z=z + p.c.style["stance"], toe=-5 if q == "R" else 5)
    return p
def walk(c, t):
    q = c.style; bob = -CO(t * 2, -.05) * q["bob"]; sw = CO(t) * q["swing"]; r = S(t) * q["sway"]; ln = q["lean"]
    p = Pose(c).body((0, -.036 + .014 * bob, .018 * S(t, -.03) * q["sway"]), (r * -2.5, 9 * sw, -3 - ln * .3), (r * 2, -8 * sw, -2 - ln * .4), (r * 1.5, -8 * sw, -ln * .3), (0, 3 * sw, 1 + ln * .4), (r * -1.5, 4 * sw, 2 + 1.5 * bob + ln * .4))
    b2 = S(t * 2, -.30); Q = p.T["Chest"]; R = Q.to_3x3(); p.pick(p.chestpt(.215, .905 + .006 * b2, .315 + c.dz), R @ E3(0, 0, 2.5 * b2) @ V3(-.80, .60, .05), R @ V3(.60, .80, 0), poleR=(-.1, -1, .55))
    a = math.radians(34 * sw + 4); p.hand("L", Q @ mir(c.SH) + V3(.06 + .30 * math.sin(a), -.40 + .10 * abs(math.sin(a)) + (.05 if a > 0 else 0), -.13), V3(.93, .25 + .5 * math.sin(a), .2), None, pole=(-.8, -.2, -.45)); return gait(p, t)
def run(c, t):
    q = c.style; sw = CO(t); r = S(t) * q["sway"]; mid = RUN_STANCE / 2      # highest halfway through flight
    fl = -CO((t - mid) * 2); p = Pose(c).body((.02, -.040 + .032 * fl * q["bob"], 0), (r * -3, 13 * sw, -7), (r * 2, -11 * sw, -7 - q["lean"] * .5), (r * 2, -11 * sw, -4), (0, 4 * sw, 6), (0, 5 * sw, 9 + 2 * fl))
    for s_, g in (("R", -1), ("L", 1)):
        m = (lambda v: v) if s_ == "R" else mir; a = g * sw; z = 1 if s_ == "R" else -1
        p.hand(s_, p.T["Chest"] @ m(c.SH) + V3(.12 + .20 * a, -.27 + .11 * a, z * (.10 - .05 * a)), V3(.35 - .5 * a, .9, 0), None, pole=(-1, -.35, z * .5))
    return gait(p, t, z=-.03, stride=RUN_STRIDE, lift=.15, stance=RUN_STANCE, run=1).back()
def carry(c, t):
    q = c.style; bob = -CO(t * 2, -.05); sw = CO(t); r = S(t) * q["sway"]
    p = Pose(c).body((-.02, -.055 + .012 * bob, -.020 * S(t, -.03)), (r * -3, 6 * sw, 3), (r * 2, -5 * sw, 5), (r * 1.5, -4 * sw, 4), (0, 2 * sw, -5), (r * -1.5, 2 * sw, -5 + 1.5 * bob)); R = p.T["Chest"].to_3x3()
    for s_, g in (("R", 1), ("L", -1)): p.hand(s_, p.chestpt(.36, .615, g * .17), R @ V3(.75, .15, g * .65), R @ V3(.55, .1, -g * .8), pole=(-.6, -.6, g * .7))
    return gait(p, t, lift=.06).back()


def drill(c, t):
    """Braced behind a two-handled drill, bit level at ore height. The tool sits in the Pickaxe node."""
    j = S(t * 12); j2 = S(t * 9, .3); push_ = track([(0, 0, "s"), (.35, 1, "s"), (.6, .8, "s"), (.75, -.5, "s"), (1, 0, "s")], t)
    p = Pose(c).body((.035 * push_ + .002 * j, -.075 + .003 * j2, 0), (0, 4, -7 - 2 * push_), (0, 5, -8 - 2 * push_ + .4 * j), (0, 5, -5 + .5 * j2), (0, -6, 4), (.8 * j2, -6, 8 + .8 * j))
    p.leg("L", .17, z=.045, toe=4).leg("R", -.17, -8 - 4 * push_, z=.06, toe=-20)
    g = V3(.13 + .035 * push_ + .004 * j, .70 + c.dy * .5 + .003 * j2, .20); fw = V3(1, -.06 + .02 * S(t), -.06).normalized(); up = (UP - fw * UP.dot(fw)).normalized()
    for _ in range(8):
        p.hand("R", g, up, fw, pole=(-1, .1, .8)); mv = p.gap; left = g + fw * .30 - fw.cross(up) * .09; p.hand("L", left, -fw.cross(up), None, pole=(-.1, -.8, -.8)); mv = mv + p.gap
        if mv.length < 5e-4: break
        g = g + mv
    p.free = True; return p


def reach(c, y):
    """Squat depth and bow that bring the hands down to height y."""
    k = ss((c.SH.y - .10 - y) / .62); return k
def heave(c, keys, haul, t, turn=None):
    """Hands follow keys (x, y, z); the body squats and leans to reach. haul(t, hands) -> (point, scale)."""
    k = reach(c, track(keys, t)[1]); E = dict(c.err)
    for i in range(9):          # squat and bow a little more until both hands arrive
        c.err = dict(E); p = heave_at(c, keys, haul, t, turn, k); miss = max([v for q, v in c.err.items() if "Arm" in q[1]] or [0])
        if miss < .012 or k < .15: break
        k += .055
    return p
def heave_at(c, keys, haul, t, turn, k):
    x, y, z = track(keys, t); tw = track(turn, t) if turn else 0; up = ss((y - .85) / .35)
    p = Pose(c).body((-.09 * k + .03 * up, -.03 - .15 * k + .01 * up, 0), (0, tw * .35, -20 * k + 3 * up), (0, tw * .35, -17 * k + 3 * up), (0, tw * .3, -12 * k + 3 * up), (0, 0, 8 * k), (0, tw * .2, 16 * k - 4 * up))
    p.leg("R", .06, z=.05, toe=-20).leg("L", .06, z=.05, toe=20); pt, op, sc_ = haul(t, V3(x, y, z)); R = E3(0, tw * .8, 0); r = R @ SIDE
    for q, g in (("R", 1), ("L", -1)): p.hand(q, V3(x, y, z) + r * g * (.165 + op), R @ V3(.35, .9, 0), R @ V3(.8, -.25, -g * .5), pole=(-.6, -.5, g * .8))
    p.haul = (Matrix.Translation(pt) @ rot((20 * S(t), 60 * t, 0)), max(.001, sc_)); return p.back()
def load(c, t):
    """Pick a lump off the floor and tip it into a cart standing in front (rim about 0.9 m up, 0.7 m ahead)."""
    keys = [(0, (.36, .72, 0), "s"), (.20, (.40, .17, 0), "s"), (.28, (.40, .16, 0), "s"), (.50, (.30, .72, 0), "s"), (.58, (.26, .74 + c.dy, 0), "s"), (.70, (.50, 1.00 + c.dy, 0), "i"), (.78, (.48, .98 + c.dy, 0), "o"), (1, (.36, .72, 0), "s")]
    def haul(t, h):
        op = track([(0, .07, "s"), (.18, .07, "s"), (.25, 0, "s"), (.68, 0, "s"), (.73, .07, "o"), (1, .07, "s")], t)
        if t < .25: return V3(.40, .13, 0), op, track([(0, .001, "l"), (.10, 1, "o"), (1, 1, "l")], t)
        if t < .70: return h + V3(.03, -.02, 0), op, 1
        k = min(1, (t - .70) / .14); return V3(.53 + .30 * k, .98 + c.dy + .10 * k - .42 * k * k, 0), op, 1 - ss((k - .7) / .3)
    return heave(c, keys, haul, t)
def unload(c, t):
    """Lift a lump out of a cart in front and set it down on the camera side."""
    keys = [(0, (.36, .74, .05), "s"), (.14, (.46, .84, 0), "s"), (.22, (.47, .78, 0), "s"), (.38, (.33, .95, .02), "s"), (.60, (.28, .24, .30), "s"), (.68, (.28, .22, .30), "s"), (.82, (.31, .55, .18), "s"), (1, (.36, .74, .05), "s")]
    def haul(t, h):
        op = track([(0, .06, "s"), (.12, .07, "s"), (.20, 0, "s"), (.62, 0, "s"), (.70, .07, "o"), (1, .06, "s")], t)
        if t < .20: return V3(.50, .75, 0), op, ss((t - .06) / .10)
        if t < .64: return h + V3(.02, -.02, 0), op, 1
        return V3(.30, .13, .31), op, 1 - ss((t - .74) / .14)
    return heave(c, keys, haul, t, [(0, 0, "s"), (.40, 0, "s"), (.60, -42, "s"), (.68, -42, "s"), (.90, 0, "s"), (1, 0, "s")])


def operate(c, t):
    """Right hand throws a tall floor lever (pivot at x .42 y .30 z .20), left hand steadies a crank box."""
    a = track([(0, 24, "s"), (.10, 27, "s"), (.38, -24, "s"), (.50, -27, "o"), (.62, -24, "s"), (.90, 24, "s"), (1, 24, "s")], t); k = a / 27; b = S(t * 2)
    d = V3(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); g = V3(.40, .34, .24 + c.dz) + d * (.50 + c.dy * .5)
    p = Pose(c).body((.045 * k, -.045 - .02 * abs(k), 0), (0, 6 * k, -4 * k), (0, 7 * k, -8 * k - 2), (0, 8 * k, -6 * k), (0, -8 * k, 3), (0, -10 * k, 4 + 3 * k)).leg("L", .13, z=.03, toe=8).leg("R", -.12, -10 * max(0, k), z=.05, toe=-16)
    p.hand("R", g, d, None, pole=(-.6, -.5, .7)); u = .05 * S(t * 2, .1); v = .05 * CO(t * 2, .1); p.hand("L", V3(.40 + u, .76 + c.dy * .5 + v, -.16), V3(0, .15, 1), V3(1, 0, .1), pole=(-.2, -.8, -.7)); return p.back()


def celebrate(c, t):
    h = (t * 2) % 1; hop = track([(0, 0, "s"), (.22, -.075, "s"), (.36, 0, "i"), (.56, .13, "o"), (.76, 0, "i"), (.86, -.06, "o"), (1, 0, "s")], h) * (1 - .45 * c.style["heavy"]); air = max(0, hop); w = S(t); dy = c.dy
    pump = track([(0, 0, "s"), (.22, -1, "s"), (.52, 1, "s"), (.80, -.2, "s"), (1, 0, "s")], h)
    p = Pose(c).body((0, hop - .015, 0), (0, -14 + 5 * w, 0), (0, 0, 3 + 2 * pump), (4 * w, 0, 4 + 3 * pump), (0, 0, 2), (6 * w, -14, 4 + 4 * pump)).leg("R", .03, -min(24, air * 200), air * .93, z=.05, toe=-14).leg("L", -.02, -min(24, air * 200), air * .93, z=.05, toe=14)
    p.pick(V3(.13, 1.27 + dy + .06 * pump + hop * .9, .40 + c.dz), V3(.25 + .06 * w, 1, .10), V3(1, -.25, .1), poleR=(.2, -.5, .9)); return p.hand("L", V3(.20, 1.15 + dy + .10 * pump + hop * .9, -.42 - c.dz), V3(.25, 1, 0), V3(-.2, .9, -.3), pole=(.2, -.6, -.9))


def discover(c, t):
    """Spots something, leans in under a raised hand, jumps back, throws both arms up, settles. Starts and ends on the same pose."""
    lean = track([(0, 0, "s"), (.10, .2, "s"), (.24, 1, "s"), (.36, 1.05, "s"), (.42, -1, "i"), (.55, -.6, "s"), (.85, -.2, "s"), (1, 0, "s")], t)
    hop = track([(0, 0, "s"), (.36, -.04, "s"), (.40, -.06, "s"), (.46, .10, "o"), (.52, 0, "i"), (.56, -.05, "o"), (.62, 0, "s"), (.67, .07, "o"), (.72, 0, "i"), (.76, -.03, "o"), (.82, 0, "s"), (1, 0, "s")], t); air = max(0, hop)
    joy = track([(0, 0, "s"), (.40, 0, "s"), (.50, 1, "o"), (.80, 1, "s"), (.94, 0, "s"), (1, 0, "s")], t); peer = track([(0, 0, "s"), (.06, 0, "s"), (.18, 1, "s"), (.37, 1, "s"), (.44, 0, "s"), (1, 0, "s")], t); w = S(t * 5) * joy; dy = c.dy
    p = Pose(c).body((.05 * lean, -.03 - .02 * max(0, lean) + hop, 0), (0, -5 * joy, -8 * lean), (0, 0, -11 * lean), (2 * w, 0, -8 * lean), (0, 0, 8 * max(0, lean)), (4 * w, -8 * joy, 14 * max(0, lean) + 6 * joy)); fp = -min(24, air * 220)
    p.leg("L", .07, fp, air * .95, z=.04, toe=10).leg("R", -.06, fp - (10 * max(0, lean) if air < .001 else 0), air * .95, z=.05, toe=-14)
    ch = p.T["Chest"]; A, B, J = V3(.20, .60 + dy, .33 + c.dz), V3(.27, c.head + .30, .27), V3(.13, 1.30 + dy + .03 * w, .38 + c.dz); g = A.lerp(ch @ B, peer).lerp(J + V3(0, hop, 0), joy)
    p.hand("R", g, V3(.9, .25, .1).lerp(V3(.2, .25, 1), peer).lerp(V3(.3, 1, .1), joy), None if peer < .5 else V3(-.1, .5, -.9), pole=(-.3, -.6, .9))
    A, J = V3(.18, .58 + dy, -.33 - c.dz), V3(.13, 1.30 + dy - .03 * w + hop, -.38 - c.dz); p.hand("L", A.lerp(V3(.24, .62 + dy, -.24), peer).lerp(J, joy), V3(.9, .25, -.1).lerp(V3(.3, 1, -.1), joy), None, pole=(-.3, -.6, -.9)); return p.back()


def rest(c, t):
    """Sits on the floor, knees up, arms on knees, pick laid alongside; head nods and catches itself."""
    b = S(t * 2); nod = track([(0, 0, "s"), (.45, .75, "s"), (.60, 1, "s"), (.66, -.15, "o"), (.74, .05, "s"), (1, 0, "s")], t); drop = c.hip - c.sit
    p = Pose(c).body((-.16, -drop, 0), (0, -4, 14), (0, 0, -8 + 1 * b), (0, 0, -8 + 1.4 * b), (0, -4, -4 - 7 * nod), (2 * nod, -6, -2 - 15 * nod - b))
    lk = (c.hip - .105) / .395 * .92; p.leg("R", .26 * lk, 0, z=.05, toe=-12, knee=(.3, 1, .15)).leg("L", .20 * lk, 0, z=.05, toe=14, knee=(.3, 1, -.15))
    for q, g in (("R", 1), ("L", -1)): J = p.T[f"UpperLeg.{q}"] @ (c.KNEE if q == "R" else mir(c.KNEE)); p.hand(q, J + V3(.10, .105, -g * .02), V3(0, .15, -g), V3(.9, -.45, 0), pole=(-.3, -.5, g * .8))
    return p.lay(V3(.12, .045, .42 + c.dz), V3(1, 0, .12), V3(-.12, .02, 1))


CLIPS = [("Idle", 120, idle), ("Mine", 42, mine), ("Walk", WALK_LEN, walk), ("Run", RUN_LEN, run), ("Carry", WALK_LEN, carry), ("Drill", 60, drill), ("Load", 72, load), ("Unload", 78, unload),
         ("Operate", 60, operate), ("Celebrate", 36, celebrate), ("Discover", 90, discover), ("Rest", 150, rest)]
Crew.sit = .20     # hip joint height when seated; set per character if the seat floats or sinks
