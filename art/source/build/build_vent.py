"""Mine ventilation, three machines: 1 walking-beam bellows, 2 steam-belted cage blower, 3 twin turbine.

python3 build_vent.py [1 | 2 | 3]   (default: all, one process each) -> machine_vent<tier>.glb
Every mechanism is solved per frame from real link lengths, and the rest pose is the Work pose at t = 0.
"""
import subprocess
from machinekit import *

V2 = lambda a, b: Vector((a, b, 0))
def polar(p, r, deg): a = math.radians(deg); return Vector((p[0] + r * math.cos(a), p[1] + r * math.sin(a), p[2] if len(p) > 2 else 0))
def heading(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def meet(p, r, q, s, side=1):
    """Point at distance r from p and s from q (XY plane). side picks the left (+1) or right of p->q."""
    d = Vector((q[0] - p[0], q[1] - p[1])); L = d.length; assert abs(r - s) <= L <= r + s, ("linkage cannot close", L, r, s)
    x = (L * L + r * r - s * s) / (2 * L); h = math.sqrt(max(0, r * r - x * x)); u = d / L
    return V2(p[0] + u.x * x - side * u.y * h, p[1] + u.y * x + side * u.x * h)


def link(o, clip, frames, a, b, stretch=False):
    """Rigid link following pins a(t), b(t); rest pose is t = 0. stretch scales along local Y for ropes."""
    a0, b0 = a(0), b(0); h0, L0 = heading(a0, b0), (b0 - a0).length
    def f(t):
        p, q = a(t), b(t); d = dict(loc=tuple(p - a0), rot=(0, 0, heading(p, q) - h0))
        if stretch: d["scale"] = (1, (q - p).length / L0, 1)
        return d
    key_loop(o, clip, frames, f)


def hold(o, clip, frames, scale=None, amp=.0007):
    """Rest pose with an invisible tremor: the exporter drops constant channels, which would leave parts stuck mid-stroke."""
    def f(t):
        w = math.sin(TAU * t); d = dict(loc=(0, amp * w, 0), rot=(.05 * w, .05 * w, .05 * w))
        if scale: d["scale"] = tuple(s * (1 + .002 * w) for s in scale)
        return d
    key_loop(o, clip, frames, f)


def ribbon(name, at, parent, tint, seg=3, L=.2, w=.05, dirn=(-1, 0, 0)):
    """Cloth streamer: a chain of nodes so a wave can run down it."""
    out, p = [], Vector(at); d = Vector(dirn).normalized(); up = Vector((0, 1, 0)) if abs(d.y) < .8 else Vector((1, 0, 0))
    up = (up - d * up.dot(d)).normalized()
    for i in range(seg):
        n = Node(f"{name}{i + 1}", p, parent if i == 0 else out[-1]); q = p + d * L; a, b = w * (1 - .14 * i), w * (1 - .14 * (i + 1)); nn = d.cross(up) * .004
        V = [p + up * a, p - up * a, q - up * b, q + up * b]
        F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)]
        if i == seg - 1: V = [V[0], V[1], q - up * b, q - d * L * .3, q + up * b]; F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 4, 9, 5), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4)]
        n.poly([v + nn for v in V] + [v - nn for v in V], F, "Timber", "cloth", tint, smooth=False, jitter=.02); out.append(n); p = q
    return out


def flutter(o, nodes, clip, frames, amp, beats, base=0, ph=0., axis=2):
    for i, n in enumerate(nodes):
        def f(t, i=i):
            r = [0, 0, 0]; r[axis] = (base if i == 0 else base * .35) + amp * (1 + .45 * i) * math.sin(TAU * (beats * t - .19 * i + ph)); r[1 if axis == 2 else 2] = amp * .5 * math.sin(TAU * (beats * t - .15 * i + ph + .3)); return dict(rot=r)
        key_loop(o[n.name], clip, frames, f)


def puff(name, at, parent, s=.12, tint="cream"):
    n = Node(name, at, parent); x, y, z = at
    for d, k in (((0, 0, 0), 1), ((.45, .15, .1), .72), ((-.45, .05, .2), .66), ((.05, .5, -.1), .6)): n.rock((s * k * 1.3, s * k * 1.2, s * k * 1.3), (x + d[0] * s, y + d[1] * s, z + d[2] * s), tint, n=14, mat="Timber", strip="plain")
    return n


def puffing(o, nodes, clip, frames, rise, beats=1, drift=-.12, size=1.0):
    """Steam: each blob is born small, swells while it rises and shrinks away before it wraps."""
    k = len(nodes)
    for i, n in enumerate(nodes):
        def f(t, i=i):
            q = (t * beats + i / k) % 1; s = size * max(.01, math.sin(math.pi * q ** .6) ** 1.2) if 0 < q < 1 else .01
            return dict(loc=(drift * q * q, rise * q, 0), scale=(s, s, s), rot=(0, 90 * q, 0))
        # exactly one birth per loop at frame 0 for beats == 1 keeps the reset hidden at minimum size
        key_loop(o[n.name], clip, frames, f)


def skids(n, x, z, tint="ochre_dark", h=.12, cross=4, mat="Timber", strip="beam", ctint="timber_old"):
    for s in (-1, 1): n.box((2 * x, h, .14), (0, h / 2, s * z), mat, strip, tint, bevel=.018)
    for i in range(cross): n.box((.13, h * .8, 2 * z + .1), (-x + .14 + i * (2 * x - .28) / (cross - 1), h * .62, 0), mat, strip, ctint, bevel=.012, axis=2)


# ------------------------------------------------------------------------------------------------ tier 1
def vent1():
    """Two-metre leather bellows, pumped by a timber walking beam and a hand-turned flywheel."""
    start(61)
    N = Node("Vent"); Wc, Pv, Hg = V2(-.56, .64), V2(0, 1.98), V2(.09, .57)
    ARM, CR, LC, LB = .60, .185, 1.345, 1.045; RB = Vector((.74, .09))
    def crank(t): return polar(Wc, CR, -360 * t + 20)
    def tilt(t): e = meet(Pv, ARM, crank(t), LC, -1); return heading(e, Pv)
    def eL(t): return polar(Pv, -ARM, tilt(t))
    def eR(t): return polar(Pv, ARM, tilt(t))
    rb, ab = RB.length, math.degrees(math.atan2(RB.y, RB.x))
    def pin(t): return meet(Hg, rb, eR(t), LB, -1)
    def lid(t): return heading(Hg, pin(t)) - ab
    A0 = lid(0); ks = [lid(i / 60) for i in range(60)]; print("BELLOWS lid", round(min(ks), 1), "to", round(max(ks), 1), "beam", round(min(tilt(i / 60) for i in range(60)), 1), round(max(tilt(i / 60) for i in range(60)), 1))
    assert min(ks) > 4
    BM = Node("Beam", Pv, N); WH = Node("Wheel", (Wc.x, Wc.y, -.02), N); RC = Node("CrankRod", (*eL(0).xy, .13), N); RR = Node("BellowsRod", (*eR(0).xy, 0), N)
    TB = Node("Lid", Hg, N); LE = Node("Leather", Hg, N); CV = Node("Canvas", (-.56, .55, -.42), N); LT = Node("Lantern", (.30, 1.74, .30), N)

    skids(N, .98, .44, cross=5)
    # A-frame: legs lean in to the pivot block, front and back
    for s in (-1, 1):
        for x in (-.20, .20): N.beam((x, .1, s * .47), (x * .3, 1.90, s * .20), .10, tint="ochre" if s > 0 else "ochre_dark", bevel=.014)
        N.box((.36, .09, .07), (0, 1.32, s * .315), tint="ochre_dark", bevel=.012); N.box((.24, .20, .10), (0, 1.98, s * .19), tint="ochre", bevel=.02)
        N.box((.27, .05, .115), (0, 2.07, s * .19), "Iron", "steel", "iron_dark", bevel=.008); N.cyl(.075, .05, (0, 1.98, s * .255), n=10, tint="copper", strip="plate", r=(90, 0, 0), bevel=.01)
        bolts(N, [(x, 1.32, s * .315 + .045 * s) for x in (-.13, .13)], .018)
    N.rod((0, 1.98, -.26), (0, 1.98, .29), .035, 8, tint="iron_dark")
    # walking beam: long tapered timber with iron straps, a sun face on the hub, arch heads
    q0 = tilt(0)
    with at_base(BM, T(*Pv, r=(0, 0, q0))):
        BM.extrude([(-.70, -.045), (-.70, .055), (-.1, .115), (.1, .115), (.70, .055), (.70, -.045), (.1, -.085), (-.1, -.085)], .13, (0, 0, 0), strip="beam", tint="ochre", bevel=.012)
        for x in (-.60, -.34, .34, .60): BM.box((.05, .17 if abs(x) > .5 else .20, .15), (x, .005, 0), "Iron", "steel", "iron_dark", bevel=.006, axis=1)
        for x in (-.69, .69): BM.box((.05, .16, .17), (x, .01, 0), "Iron", "plate", "copper", bevel=.012)
        BM.rod((-.60, 0, -.08), (-.60, 0, .17), .026, 8, tint="brass"); BM.rod((.60, 0, -.10), (.60, 0, .10), .026, 8, tint="brass")
        BM.cyl(.10, .16, (0, 0, 0), n=10, tint="rust", strip="plate", r=(90, 0, 0), bevel=.012)
    # crank wheel
    cx, cy, cz = Wc.x, Wc.y, -.02
    WH.ring(.43, .10, .06, (cx, cy, cz), 20, "Timber", "beam", "ochre_dark", r=(90, 0, 0)); WH.ring(.443, .045, .02, (cx, cy, cz), 20, tint="iron", r=(90, 0, 0))
    for i in range(6): a = 60 * i + 10; WH.box((.32, .06, .06), polar((cx, cy, cz), .215, a), strip="beam", tint="ochre", r=(0, 0, a), bevel=.008)
    WH.cyl(.09, .16, (cx, cy, cz), n=10, tint="rust", strip="plate", r=(90, 0, 0), bevel=.012); WH.rod((cx, cy, -.24), (cx, cy, .12), .035, 8, tint="iron_dark")
    c0 = crank(0); a0 = heading(Wc, c0); WH.box((CR + .12, .085, .04), (*((Wc + c0) / 2).xy, .065), "Iron", "plate", "iron", r=(0, 0, a0), bevel=.01); WH.rod((c0.x, c0.y, .06), (c0.x, c0.y, .19), .028, 8, tint="brass")
    g = polar((cx, cy, .1), .37, a0 + 180); WH.rod((g.x, g.y, .02), (g.x, g.y, .20), .024, 8, mat="Timber", strip="cloth", tint="red");
    for x in (-.16, .16): N.beam((cx + x, .1, -.22), (cx, cy + .05, -.22), .08, tint="ochre_dark")
    N.box((.17, .13, .10), (cx, cy, -.22), "Iron", "plate", "iron_dark", bevel=.015)
    # connecting rods with eye ends
    for n, a, b, z, tn in ((RC, eL(0), crank(0), .13, "timber_old"), (RR, eR(0), pin(0), 0, "timber_old")):
        d = (b - a).normalized(); n.beam((a + d * .05).to_tuple()[:2] + (z,), (b - d * .05).to_tuple()[:2] + (z,), .05, .045, tint=tn, bevel=.008)
        for p, s in ((a, 1), (b, -1)): n.cyl(.052, .05, (p.x, p.y, z), n=8, tint="iron", r=(90, 0, 0)); e = p + d * s * .10; n.box((.062, .13, .056), (e.x, e.y, z), "Iron", "steel", "iron_dark", r=(0, 0, heading(a, b) + 90), bevel=0, axis=1)

    # bellows: outline is a teardrop, narrow at the nozzle
    LEN = .86
    def outline(k=0.0, m=9):
        half = [(.0, .10), (.10, .16), (.30, .27), (.52, .345), (.70, .35), (.81, .30), (LEN, .19)]
        pts = [(x - (k if x > .7 else 0), max(.05, z - k)) for x, z in half]; return pts + [(x, -z) for x, z in reversed(pts)]
    def board(n, base, y0, tint):
        with at_base(n, base):
            o = outline(-.025); bm = bmesh.new(); t = .05
            A = [bm.verts.new((x, y0, z)) for x, z in o]; B = [bm.verts.new((x, y0 + t, z)) for x, z in o]
            bm.faces.new(A); bm.faces.new(B[::-1])
            for i in range(len(o)): j = (i + 1) % len(o); bm.faces.new((A[i], A[j], B[j], B[i]))
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.008, segments=1, affect="EDGES"); n.mesh(bm, "Timber", "planks", tint, label="board", axis=0)
            for i in range(1, 12):
                x, z = o[i]
                if z > 0: n.cyl(.015, .022, (x, y0 + t / 2, z + .004), n=5, tint="brass", r=(90, 0, 0))
    board(N, T(*Hg), -.055, "ochre"); board(TB, T(*Hg, r=(0, 0, A0)), .004, "ochre")
    kn = 4; tn = math.tan(math.radians(A0)); bm = bmesh.new(); R = []
    for j in range(2 * kn + 1): R.append([bm.verts.new((Hg.x + x, Hg.y + x * tn * j / (2 * kn), z)) for x, z in outline(.05 if j % 2 else -.01)])
    for A, B in zip(R, R[1:]):
        m = len(A)
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    LE.mesh(bm, "Timber", "cloth", "leather", smooth=False, jitter=0, label="pleats", tintfn=lambda c, n: tuple(x * (1.35 if n.y > 0 else 1.15) for x in PAL["copper_dark"]))
    with at_base(TB, T(*Hg, r=(0, 0, A0))):
        for z in (-.13, .13): TB.box((.74, .045, .07), (.42, .075, z), tint="ochre_dark", bevel=.01)
        for x in (.24, .56): TB.box((.07, .04, .50 if x > .4 else .36), (x, .112, 0), "Iron", "steel", "iron_dark", bevel=.006, axis=2)
        for z in (-.045, .045): TB.box((.10, .10, .025), (RB.x, .085, z), "Iron", "plate", "copper", bevel=.008)
        TB.rod((RB.x, RB.y, -.08), (RB.x, RB.y, .08), .022, 8, tint="brass")
        TB.rock((.20, .13, .16), (.40, .15, .0), "stone", blocky=True, mat="Rock"); TB.box((.21, .025, .03), (.40, .19, 0), "Iron", "steel", "iron", bevel=0)
    N.rod((Hg.x - .01, Hg.y, -.15), (Hg.x - .01, Hg.y, .15), .03, 8, tint="iron")
    # trestle under the fixed board
    for x in (.22, .76):
        for z in (-.24, .24): N.beam((x, .1, z * 1.25), (x, .52, z), .09, tint="ochre_dark", bevel=.012)
        N.box((.10, .08, .62), (x, .475, 0), tint="ochre_dark", axis=2, bevel=.012)
    N.beam((.26, .15, .29), (.74, .43, .25), .05, tint="timber_old", bevel=0)
    # air path: copper nozzle, elbow, canvas trunk, flared mouth
    pipe(N, [(.12, .50, -.02), (-.10, .46, -.20), (-.26, .40, -.42), (-.56, .40, -.42), (-.56, .56, -.42)], .085, "copper", "brass", 10)
    prof = []
    for i in range(6): y = .56 + i * .23; prof += [(.150, y), (.172, y + .115)]
    CV.lathe(prof + [(.150, 1.92)], (-.56, 0, -.42), 12, "Timber", "cloth", "cloth_cream", caps=False, sharp=20)
    N.cyl(.165, .05, (-.56, .565, -.42), n=12, tint="copper", strip="plate", bevel=.01)
    for i in range(1, 6): CV.ring(.163, .035, .02, (-.56, .56 + i * .23, -.42), 12, "Timber", "beam", "ochre_dark")
    N.box((.06, 1.86, .06), (-.78, 1.0, -.42), tint="ochre_dark", axis=1); N.box((.06, 1.86, .06), (-.34, 1.0, -.42), tint="ochre_dark", axis=1); N.box((.56, .07, .07), (-.56, 1.90, -.42 - .20), tint="ochre_dark"); 
    for x in (-.78, -.34): N.beam((x, 1.9, -.42), (x, 1.9, -.62), .06, tint="ochre_dark")
    E = [(-.56, 1.90, -.42), (-.575, 2.06, -.41), (-.64, 2.16, -.37), (-.74, 2.19, -.31)]; rr = (.158, .16, .165, .18)
    for (a, b), (r1, r2) in zip(zip(E, E[1:]), zip(rr, rr[1:])): N.rod(a, b, r1, 12, r2=r2, tint="copper", strip="plate", caps=False)
    for p in E[1:3]: N.rock((.33,) * 3, p, "copper", n=26, mat="Iron", strip="plate")
    d = Vector((-.82, .06, .57)).normalized(); M = Vector(E[-1]); N.rod(M, M + d * .16, .17, 14, r2=.235, tint="copper", strip="plate", caps=False)
    N.rod(M + d * .145, M + d * .175, .245, 14, r2=.245, tint="brass"); N.rod(M + d * .16, M + d * .178, .215, 14, tint=(.012, .014, .03), mat="Timber", strip="plain")
    Marker("Air", M + d * .2, N)
    side = Vector((0, 1, 0)); s2 = d.cross(side).normalized()
    RIB = [ribbon("RibbonA", M + d * .18 + side * .17, N, "red", 3, .13, .035, (-.30, -.9, .2)), ribbon("RibbonB", M + d * .18 - side * .16 , N, "roof_teal", 3, .12, .035, (-.25, -.9, .2))]
    # life: lantern, bucket, sack, patch
    N.rod((.10, 1.80, .24), (.33, 1.80, .30), .016, 5, tint="iron_dark"); lantern(LT, (.30, 1.56, .30), 1.15, .06); Marker("Lamp", (.30, 1.56, .30), LT)
    N.lathe([(.075, 0), (.10, .17), (.09, .17), (.07, .02)], (-.16, .10, .36), 9, "Timber", "planks", "timber_old", axis=1); N.ring(.096, .02, .012, (-.16, .21, .36), 9, tint="rust")
    N.rock((.24, .22, .20), (.52, .20, .10), "cloth_cream", n=18, mat="Timber", strip="cloth"); N.box((.30, .05, .30), (.52, .10, .1), strip="planks", tint="timber_old", bevel=0)
    F_ = 90
    def anim(o):
        for x in ("Vent", "Beam", "Wheel", "CrankRod", "BellowsRod", "Lid"): hold(o[x], "Idle", 120)
        for x in ("Leather", "Canvas"): key_loop(o[x], "Idle", 120, lambda t: dict(loc=(0, .0006 * math.sin(TAU * t), 0), rot=(0, 0, 0), scale=(1, 1 + .006 * math.sin(TAU * t) if x == "Canvas" else 1 + .002 * math.sin(TAU * t), 1)))
        move(o["Lantern"], "Idle", 120, lambda t: dict(rot=(2 * math.cos(TAU * t), 0, 3.5 * math.sin(TAU * t)))); move(o["Lantern"], "Work", F_, lambda t: dict(rot=(3 * math.cos(TAU * t), 0, 6 * math.sin(TAU * 2 * t))))
        for i, r in enumerate(RIB): flutter(o, r, "Idle", 120, 4, 2, 0, i * .3); flutter(o, r, "Work", F_, 11, 3, -42, i * .37)
        move(o["Vent"], "Work", F_, lambda t: dict(loc=(0, .0015 * (1 - math.cos(TAU * 2 * t)), 0), rot=(0, 0, .10 * math.sin(TAU * t))))
        move(o["Beam"], "Work", F_, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, tilt(t) - tilt(0)))); move(o["Wheel"], "Work", F_, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -360 * t)))
        link(o["CrankRod"], "Work", F_, eL, crank); link(o["BellowsRod"], "Work", F_, eR, pin)
        move(o["Lid"], "Work", F_, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, lid(t) - A0)))
        def leather(t): a = math.radians(lid(t)); k0 = math.radians(A0); return dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=(math.cos(a) / math.cos(k0), math.sin(a) / math.sin(k0), 1))
        move(o["Leather"], "Work", F_, leather)
        rate = [lid(i / F_) - lid((i + 1) / F_) for i in range(F_)]; top = max(abs(r) for r in rate)
        def canvas(t): k = 1 + .10 * rate[int(round(t * F_)) % F_] / top; return dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=(k, 1, k))
        move(o["Canvas"], "Work", F_, canvas)
    done("machine_vent1", anim)


# ------------------------------------------------------------------------------------------------ tier 2
def vent2():
    """Snail-shell blower: a slatted cage drum in a riveted scroll, belted to a small vertical steam engine."""
    start(62)
    FC, EC = Vector((-.17, .90, 0)), Vector((.71, .46, 0)); RT = 3 / 4          # 4 engine turns drive 3 fan turns
    N = Node("Vent"); D = Node("Drum", FC, N); FW = Node("Flywheel", (EC.x, EC.y, .40), N); LA = Node("BeltLace", (0, 0, 0), N); CX = Node("Crosshead", (EC.x, 0, .47), N); CN = Node("ConRod", (0, 0, 0), N); SM = [puff(f"Steam{i}", (.72, 2.19, -.14), N, .10) for i in range(2)]
    # belt radius solved so the lace makes exactly one trip per four engine turns
    dist = (EC - FC).length
    def belt_len(r): R_ = r / RT; k = math.asin((R_ - r) / dist); return 2 * dist * math.cos(k) + r * (math.pi - 2 * k) + R_ * (math.pi + 2 * k)
    lo, hi = .05, .3
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if 4 * TAU * m < belt_len(m) else (lo, m)
    r1 = lo; r2 = r1 / RT; print("BELT radii", round(r1, 3), round(r2, 3)); BZ = .315
    skids(N, .98, .42, "iron_dark", .11, 4, "Iron", "plate", "iron")
    # scroll: radius grows clockwise from the cut-off, then rises as a straight chimney on the left
    Z0, Z1 = -.38, .20; pts = []
    for i in range(23): a = 150 - 330 * i / 22; pts.append(polar(FC, .50 + .31 * i / 22, a))
    TOP = 1.92; ol = pts + [V2(FC.x - .81, 1.25), V2(FC.x - .81, TOP)]; il = [V2(pts[0].x, TOP), V2(pts[0].x, 1.35)]
    out = ol + il; m = len(out); mint = lambda c, n: tuple(x * (.92 + .12 * n.y) for x in PAL["roof_teal"])
    bm = bmesh.new(); F0 = [bm.verts.new((p.x, p.y, Z1)) for p in out]; B0 = [bm.verts.new((p.x, p.y, Z0)) for p in out]
    for i in range(m):
        if i == m - 3: continue        # open at the top
        j = (i + 1) % m; bm.faces.new((F0[i], B0[i], B0[j], F0[j]))
    bm.faces.new(B0[::-1]); N.mesh(bm, "Iron", "plate", "mint_dark", label="scroll", sharp=30)
    # front plate with a round eye
    EYE = .375; bm = bmesh.new(); k = 24; ring = [bm.verts.new((*polar(FC, EYE, 150 - 360 * i / k).xy, Z1 + .004)) for i in range(k)]
    def edge(i): a = 150 - 360 * i / k; r = min(.81, .50 + .31 * (360 * i / k) / 330); return polar(FC, r, a)
    er = [bm.verts.new((*edge(i).xy, Z1 + .004)) for i in range(k)]
    for i in range(k): j = (i + 1) % k; bm.faces.new((ring[i], er[i], er[j], ring[j])) if i < k - 1 else bm.faces.new((ring[i], er[i], er[j], ring[j]))
    N.mesh(bm, "Iron", "plate", "mint", label="face")
    N.poly([(p.x, p.y, Z1 + .004) for p in (V2(FC.x - .81, FC.y), V2(FC.x - .433, 1.12), V2(FC.x - .433, TOP), V2(FC.x - .81, TOP))], [(0, 1, 2, 3)], "Iron", "plate", "mint")
    # rolled rims, ribs and rivets around the shell
    for a, b in zip(pts, pts[1:]):
        for z in (Z1, Z0): N.rod((a.x, a.y, z), (b.x, b.y, z), .024, 5, tint="copper", caps=False)
    for x in (FC.x - .81, FC.x - .433): N.rod((x, 1.0 if x < -.7 else 1.15, Z1), (x, TOP, Z1), .024, 5, tint="copper")
    for i in range(1, 21, 2): p = polar(FC, (.50 + .31 * i / 22) - .06, 150 - 330 * i / 22); N.cyl(.015, .02, (p.x, p.y, Z1 + .012), n=5, tint="brass", r=(90, 0, 0), r2=.009)
    N.ring(EYE + .035, .05, .05, (FC.x, FC.y, Z1 + .02), 24, tint="brass", r=(90, 0, 0))
    # guard cage over the eye
    for r, z in ((.27, .055), (.155, .07)): N.ring(r, .012, .012, (FC.x, FC.y, Z1 + z), 18, tint="iron_dark", r=(90, 0, 0))
    for i in range(8): a = 45 * i + 22; p, q = polar((*FC.xy, Z1 + .035), EYE + .01, a), polar((*FC.xy, Z1 + .07), .13, a); N.rod(p, q, .008, 4, tint="iron_dark", caps=False)
    # drum: twelve scooped slats between two hoops, bright so the spin reads
    for z in (-.30, .15): D.ring(.35, .035, .05, (FC.x, FC.y, z), 20, tint="copper", r=(90, 0, 0))
    for i in range(12): a = 30 * i; p = polar((FC.x, FC.y, -.075), .315, a); D.box((.085, .016, .46), p, "Iron", "plate", "brass" if i % 3 == 0 else "ochre", r=(0, 0, a + 38), bevel=0)
    D.cyl(.33, .02, (FC.x, FC.y, -.32), n=20, tint="slate_lo", strip="plate", r=(90, 0, 0))
    for i in range(3): D.box((.62, .045, .025), (FC.x, FC.y, .14), "Iron", "steel", "brass", r=(0, 0, 60 * i), bevel=0)
    D.rod((FC.x, FC.y, -.34), (FC.x, FC.y, .37), .032, 8, tint="iron_dark")
    def pulley(n, c, r, z):
        n.cyl(r - .006, .07, (c.x, c.y, z), n=16, tint="iron", r=(90, 0, 0))
        for s in (-1, 1): n.cyl(r + .022, .012, (c.x, c.y, z + s * .038), n=16, tint="red", strip="plate", r=(90, 0, 0))
    pulley(D, FC, r2, BZ); pulley(FW, EC, r1, BZ)
    for i in range(3): p = polar((*FC.xy, BZ + .046), r2 * .62, 120 * i + 20); D.cyl(.026, .01, p, n=7, tint="slate_deep", r=(90, 0, 0))
    # belt path: around both pulleys, engine and fan turn the same way (clockwise)
    u = (EC - FC).normalized(); base = math.degrees(math.atan2(u.y, u.x)); kk = math.degrees(math.asin((r2 - r1) / dist))
    a1 = base + 90 - kk; a2 = base - 90 + kk; P1, P2 = polar(FC, r2, a1), polar(EC, r1, a1); P3, P4 = polar(EC, r1, a2), polar(FC, r2, a2)
    run = (P2 - P1).length; s1 = math.radians(180 - 2 * kk) * r1; s2 = math.radians(180 + 2 * kk) * r2; tot = 2 * run + s1 + s2
    def on(s):
        s %= tot
        if s < run: return P1.lerp(P2, s / run), heading(P1, P2)
        s -= run
        if s < s1: a = a1 - math.degrees(s / r1); return polar(EC, r1, a), a - 90
        s -= s1
        if s < run: return P3.lerp(P4, s / run), heading(P3, P4)
        a = a2 - math.degrees((s - run) / r2); return polar(FC, r2, a), a - 90
    K = 40; B = [on(tot * i / K)[0] for i in range(K)]; bm = bmesh.new(); vs = []
    for i in range(K):
        p, h = on(tot * i / K); nn = Vector((-math.sin(math.radians(h)), math.cos(math.radians(h)), 0)); vs.append([bm.verts.new(p + nn * o + Vector((0, 0, BZ + z))) for o, z in ((0, -.026), (0, .026), (.012, .026), (.012, -.026))])
    for i in range(K):
        a, b = vs[i], vs[(i + 1) % K]
        for j in range(4): bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    N.mesh(bm, "Timber", "plain", "leather_dark", label="belt")
    S0 = run * .5; p0, h0 = on(S0); LA.pivot = Vector((p0.x, p0.y, BZ))
    with at_base(LA, T(p0.x, p0.y, BZ, r=(0, 0, h0))):
        LA.box((.085, .012, .056), (0, .014, 0), "Timber", "cloth", "cream", bevel=0)
    # engine: flywheel, crank pin, connecting rod, crosshead, cylinder on two columns
    CR, CL = .10, .40; ph0 = math.radians(35)
    def cpin(t): a = 35 - 360 * 4 * t; return polar(EC, CR, a)
    def slider(t): y = rod_angle(math.radians(35 - 1440 * t), CR, CL)[0]; return V2(EC.x, EC.y + y)
    c = (EC.x, EC.y, .40); FW.ring(.235, .05, .045, c, 20, tint="red", strip="plate", r=(90, 0, 0)); FW.cyl(.05, .09, c, n=8, tint="iron_dark", r=(90, 0, 0)); FW.rod((EC.x, EC.y, -.05), (EC.x, EC.y, .43), .028, 8, tint="iron_dark")
    for i in range(5): FW.box((.17, .032, .025), polar(c, .11, 72 * i + 35), "Iron", "steel", "copper", r=(0, 0, 72 * i + 35), bevel=0)
    FW.extrude([(.20 * math.cos(math.radians(a)), .20 * math.sin(math.radians(a))) for a in (175, 195, 215, 235, 255)] + [(0, 0)], .035, c, "Iron", "plate", "iron_dark")
    p = cpin(0); FW.rod((p.x, p.y, .38), (p.x, p.y, .50), .022, 8, tint="brass")
    a, b = slider(0), cpin(0); CN.pivot = Vector((a.x, a.y, .47)); CX.pivot = Vector((a.x, a.y, .47)); CN.rod((a.x, a.y, .47), (b.x, b.y, .47), .020, 6, tint="steel")
    for q in (a, b): CN.cyl(.038, .035, (q.x, q.y, .47), n=8, tint="steel", r=(90, 0, 0))
    CX.box((.17, .07, .06), (a.x, a.y + .0, .435), "Iron", "plate", "brass", bevel=.01); CX.rod((a.x, a.y, .435), (a.x, a.y + .42, .435), .018, 7, tint="steel")
    for s in (-1, 1): N.rod((EC.x + s * .115, .11, .435), (EC.x + s * .115, 1.18, .435), .022, 7, tint="iron")
    N.box((.34, .05, .20), (EC.x, 1.19, .42), "Iron", "plate", "iron_dark", bevel=.01)
    N.cyl(.115, .30, (EC.x, 1.365, .43), n=12, tint="mint", strip="plate"); N.cyl(.10, .05, (EC.x, 1.545, .43), n=12, tint="brass", r2=.05)
    for y in (1.235, 1.495): N.cyl(.132, .035, (EC.x, y, .43), n=12, tint="brass")
    N.box((.10, .22, .09), (EC.x - .15, 1.365, .43), "Iron", "plate", "copper", bevel=.012)
    # boiler behind, firebox light shows through the engine frame
    bx, bz = .72, -.14
    N.lathe([(.23, .11), (.23, .50), (.215, .52), (.215, 1.38), (.17, 1.50), (.09, 1.56), (.09, 1.60)], (bx, 0, bz), 14, tint="copper", strip="plate")
    for y in (.54, .92, 1.34): N.ring(.228, .045, .018, (bx, y, bz), 14, tint="iron_dark")
    N.box((.22, .20, .04), (bx, .80, bz + .205), "Iron", "plate", "iron_dark", bevel=.012); N.box((.15, .13, .015), (bx, .80, bz + .229), "Crystal", "glow", "white", bevel=0)
    for i in range(4): N.box((.013, .15, .02), (bx - .055 + i * .037, .80, bz + .236), "Iron", "steel", "iron_dark", bevel=0)
    gauge(N, (bx, 1.13, bz + .215), .065)
    N.rod((bx, 1.58, bz), (bx, 2.10, bz), .07, 10, tint="iron_dark"); N.lathe([(.07, 0), (.115, .05), (.115, .09), (.08, .09)], (bx, 2.07, bz), 10, tint="copper", strip="plate")
    pipe(N, [(bx - .10, 1.50, bz + .03), (bx - .10, 1.66, bz + .03), (bx - .10, 1.66, .43), (EC.x - .06, 1.52, .43)], .025, "brass", "iron_dark", 6)
    Marker("Smoke", (bx, 2.18, bz), N)
    # outlet: flared copper horn with a grille and three streamers
    ox = FC.x - .62; oz = (Z0 + Z1) / 2; w0, d0 = .19, .29
    def frame(n, w, d, y, w2, d2, y2, tint, th=.0):
        n.poly([(ox + sx * w, y, oz + sz * d) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(ox + sx * w2, y2, oz + sz * d2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "Iron", "plate", tint, smooth=False)
    N.box((.44, .07, .64), (ox, TOP, oz), "Iron", "steel", "brass", bevel=.012); frame(N, .19, .29, TOP, .215, .34, 2.12, "copper")
    for s in (-1, 1): N.box((.46, .045, .04), (ox + .0, 2.13, oz + s * .34), "Iron", "steel", "brass", bevel=.008); N.box((.04, .045, .72), (ox + s * .215, 2.13, oz), "Iron", "steel", "brass", bevel=.008)
    N.box((.40, .01, .64), (ox, 2.05, oz), "Iron", "plate", "slate_deep", bevel=0)
    for i in range(4): N.box((.40, .02, .014), (ox, 2.135, oz - .21 + .14 * i), "Iron", "steel", "iron_dark", bevel=0)
    Marker("Air", (ox, 2.2, oz), N)
    RIB = [ribbon("RibbonA", (ox - .12, 2.13, oz + .33), N, "red", 3, .105, .03, (.1, 1, 0)), ribbon("RibbonB", (ox + .01, 2.13, oz + .335), N, "cream", 3, .09, .03, (0, 1, 0)), ribbon("RibbonC", (ox + .13, 2.13, oz + .33), N, "brass", 3, .10, .03, (-.1, 1, 0))]
    # stand, lamp, oil can
    for x in (-.55, .20): N.beam((x * 1.12, .1, .12), (FC.x + (x - FC.x) * .72, .42, .12), .09, mat="Iron", strip="plate", tint="iron_dark"); N.beam((x * 1.12, .1, -.30), (FC.x + (x - FC.x) * .72, .42, -.30), .09, mat="Iron", strip="plate", tint="iron_dark")
    N.box((.5, .05, .46), (FC.x, .235, -.09), "Iron", "plate", "iron", bevel=.01)
    N.rod((-.42, 1.40, Z1), (-.42, 1.40, Z1 + .15), .014, 5, tint="iron_dark"); N.rod((-.42, 1.40, Z1 + .15), (-.30, 1.62, Z1 + .15), .014, 5, tint="iron_dark"); cage_lamp(N, (-.27, 1.46, Z1 + .15), .75, "copper", .06); N.rod((-.30, 1.62, Z1 + .15), (-.27, 1.63, Z1 + .15), .014, 5, tint="iron_dark"); Marker("Lamp", (-.27, 1.42, Z1 + .2), N)
    N.lathe([(.055, 0), (.055, .06), (.02, .10), (.008, .17)], (.36, .11, .40), 8, tint="brass")
    W_ = 60
    def anim(o):
        for x in ("Drum", "Flywheel", "BeltLace", "Crosshead", "ConRod"): hold(o[x], "Idle", 90)
        shake(o["Vent"], "Idle", 90, .0015, 6, .05); shake(o["Vent"], "Work", W_, .004, 8, .16)
        puffing(o, SM, "Idle", 90, .16, 1, -.05, .5)
        puffing(o, SM, "Work", W_, .24, 1, -.10, 1.0)
        for i, r in enumerate(RIB): flutter(o, r, "Idle", 90, 5, 1, (70, -75, -100)[i], i * .3); flutter(o, r, "Work", W_, 9, 4, (3, 0, -4)[i], i * .31)
        move(o["Drum"], "Work", W_, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -1080 * t))); move(o["Flywheel"], "Work", W_, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -1440 * t)))
        link(o["ConRod"], "Work", W_, slider, cpin); move(o["Crosshead"], "Work", W_, lambda t: dict(loc=tuple(slider(t) - slider(0)), rot=(0, 0, 0)))
        def lace(t): p, h = on(S0 + tot * t); return dict(loc=(p.x - p0.x, p.y - p0.y, 0), rot=(0, 0, h - h0))
        move(o["BeltLace"], "Work", W_, lace)
    done("machine_vent2", anim)


# ------------------------------------------------------------------------------------------------ tier 3
def vent3():
    """The Owl: two counter-rotating turbines over a louvred plenum, with a spinning cowl on top."""
    start(63, ("35f0c0", 2.0), HOT)
    N = Node("Vent"); CY, CXX = 1.42, .47; R = .385
    T_ = [Node(f"Turbine{s}", (x, CY, .20), N) for s, x in (("L", -CXX), ("R", CXX))]; CW = Node("Cowl", (0, 2.17, -.06), N)
    # plinth and tapered plenum
    N.box((1.72, .12, 1.02), (0, .06, 0), "Iron", "plate", "iron_dark", bevel=.02); N.box((1.56, .06, .92), (0, .15, 0), "Iron", "steel", "brass", bevel=.012)
    N.box((1.44, .80, .78), (0, .58, 0), "Iron", "plate", "mint", taper=(.80, .84), bevel=.03)
    N.box((1.26, .07, .74), (0, 1.0, 0), "Iron", "steel", "brass", bevel=.014)
    for s in (-1, 1):
        N.beam((s * .70, .18, .385), (s * .57, .98, .315), .075, .05, mat="Iron", strip="steel", tint="brass", bevel=.012)
        rivets(N, (s * .60, .26, .392), (s * .505, .90, .335), 5, .015)
    # louvre mouth: dark well with a faint glow behind the slats
    LY = [.36 + .115 * i for i in range(5)]; zf = lambda y: .39 - .064 * (y - .18) / .80
    N.box((.78, .62, .03), (0, .59, zf(.59) - .005), "Iron", "steel", "slate_deep", r=(-4.4, 0, 0), bevel=0)
    N.box((.62, .035, .02), (0, .59, zf(.59) + .014), "Crystal", "glow", "white", r=(-4.4, 0, 0), bevel=0)
    for y in (.27, .905): N.box((.92, .055, .13), (0, y, zf(y) + .035), "Iron", "steel", "brass", bevel=.012)
    for s in (-1, 1): N.box((.055, .66, .13), (s * .435, .588, zf(.588) + .035), "Iron", "steel", "brass", r=(-4.4, 0, 0), bevel=.012, axis=1)
    SL = []
    for i, y in enumerate(LY):
        n = Node(f"Louvre{i + 1}", (0, y, zf(y) + .07), N); SL.append(n); n.box((.80, .022, .115), (0, y, zf(y) + .07), "Iron", "plate", "mint", r=(76, 0, 0), bevel=.005)
        n.rod((-.41, y, zf(y) + .07), (.41, y, zf(y) + .07), .011, 5, tint="brass")
        a = math.radians(14); n.rod((.355, y, zf(y) + .07), (.355, y + .055 * math.sin(a), zf(y) + .07 + .055 * math.cos(a)), .012, 5, tint="iron_dark")
    a0 = math.radians(14); TR = Node("TieBar", (.355, LY[0] + .055 * math.sin(a0), zf(LY[0]) + .07 + .055 * math.cos(a0)), N)
    p, q = [Vector((.355, y + .055 * math.sin(a0), zf(y) + .07 + .055 * math.cos(a0))) for y in (LY[0], LY[-1])]; TR.rod(p, q, .011, 6, tint="red")
    Marker("Air", (0, .59, .62), N)
    # nacelles
    for s, tn in zip((-1, 1), T_):
        x = s * CXX; c = (x, CY)
        N.lathe([(R - .05, -.02), (R - .02, .0), (R + .055, .03), (R + .07, .10), (R + .035, .20), (R + .02, .48), (R - .05, .62), (.20, .74), (.14, .76)], (x, CY, .33), 24, tint="mint", strip="plate", r=(-90, 0, 0), caps=False)
        N.lathe([(R - .05, .02), (R - .055, -.30)], (x, CY, .33), 24, tint="iron_dark", strip="steel", r=(90, 0, 0), caps=False)
        N.ring(R + .062, .045, .06, (x, CY, .325), 24, tint="brass", r=(90, 0, 0)); N.ring(R + .045, .05, .02, (x, CY, .02), 24, tint="copper", r=(90, 0, 0))
        N.cyl(R - .04, .02, (x, CY, .035), n=24, tint="slate_deep", strip="plate", r=(90, 0, 0)); N.ring(.27, .014, .05, (x, CY, .055), 20, "Crystal", "glow", "white", r=(90, 0, 0))
        for i in range(12): p = polar((x, CY, .352), R + .032, 30 * i + 15); N.cyl(.014, .02, p, n=5, tint="iron_dark", r=(90, 0, 0))
        # rotor: nine twisted blades, brass spinner with a painted comma that shows the spin
        for i in range(9):
            a = 40 * i; tn._oriented(rot((0, 0, a)).to_quaternion(), (x, CY, .20), lambda m: m.poly([(.07, -.045, -.035), (.07, .045, .035), (.318, .085, .028), (.318, -.04, -.04), (.07, -.045, -.047), (.07, .045, .023), (.318, .085, .016), (.318, -.04, -.052)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "Iron", "plate", "red" if i % 3 == 0 else "copper", smooth=False))
        tn.lathe([(.115, -.05), (.115, .02), (.095, .08), (.05, .13), (0, .15)], (x, CY, .20), 12, tint="brass", strip="steel", r=(90, 0, 0)); tn.rod(polar((x, CY, .285), .05, 40), polar((x, CY, .245), .092, 40), .022, 6, tint="red")
        tn.rod((x, CY, .04), (x, CY, .16), .04, 8, tint="iron_dark")
        # saddle and swept intake horn
        N.beam((x * .92, .98, .05), (x, CY - R + .02, .05), .16, .34, mat="Iron", strip="plate", tint="iron_dark", bevel=.015)
        for z in (-.12, .22): N.beam((x * .72, 1.02, z), (x * .84, CY - .32, z), .05, mat="Iron", strip="steel", tint="brass", bevel=0)
        H = [(x * .98, CY + .25, -.22), (x * 1.0, CY + .50, -.24), (x * 1.16, CY + .66, -.18), (x * 1.42, CY + .74, -.06)]; rr = (.13, .13, .125, .13)
        for (a, b), (ra, rb) in zip(zip(H, H[1:]), zip(rr, rr[1:])): N.rod(a, b, ra, 12, r2=rb, tint="copper", strip="plate", caps=False)
        for p in H[1:3]: N.rock((.262,) * 3, p, "copper", n=26, mat="Iron", strip="plate"); 
        d = (Vector(H[-1]) - Vector(H[-2])).normalized(); d = (d + Vector((0, 0, .45))).normalized(); e = Vector(H[-1]); N.rock((.27,) * 3, e, "copper", n=26, mat="Iron", strip="plate"); N.rod(e, e + d * .15, .125, 14, r2=.20, tint="copper", strip="plate", caps=False)
        N.rod(e + d * .14, e + d * .165, .21, 14, tint="brass"); N.rod(e + d * .15, e + d * .169, .18, 14, tint=(.012, .014, .03), mat="Timber", strip="plain")
        N.ring(.15, .05, .03, H[0], 12, tint="brass"); 
    # centre column carries the instruments and the cowl
    N.box((.17, .62, .30), (0, 1.32, -.04), "Iron", "plate", "mint_dark", bevel=.02); N.cyl(.125, .42, (0, 1.80, -.06), n=12, tint="mint", strip="plate"); N.cyl(.155, .05, (0, 1.62, -.06), n=12, tint="brass"); N.cyl(.165, .05, (0, 2.02, -.06), n=12, tint="brass")
    pipe(N, [(-.30, 1.83, -.23), (0, 1.80, -.20), (.30, 1.83, -.23)], .045, "brass", "iron_dark", 8)
    ND = []
    for i, (gx, gy, gz, gs) in enumerate(((0, 1.80, .10, .105), (0, 1.14, .16, .075))):
        N.cyl(gs, .07, (gx, gy, gz), n=16, tint="brass", r=(90, 0, 0), bevel=.01); N.cyl(gs * .8, .012, (gx, gy, gz + .036), n=16, mat="Lamp", strip="glow", tint="cream", r=(90, 0, 0))
        n = Node(f"Needle{i + 1}", (gx, gy, gz + .048), N); ND.append(n); n.box((gs * .13, gs * .72, .008), (gx, gy + gs * .26, gz + .048), "Iron", "steel", "red", bevel=0); n.cyl(gs * .16, .014, (gx, gy, gz + .048), n=6, tint="iron_dark", r=(90, 0, 0))
        for k in range(5): p = polar((gx, gy, gz + .044), gs * .66, 210 - 60 * k); N.box((gs * .16, gs * .06, .004), p, "Iron", "steel", "iron_dark", r=(0, 0, 210 - 60 * k), bevel=0)
    # onion cowl of curved vanes
    CW.lathe([(.15, -.08), (.16, -.06), (.10, -.05)], (0, 2.17, -.06), 12, tint="brass", caps=False); cc = Vector((0, 2.17, -.06))
    for i in range(12):
        a = TAU * i / 12; pr = [(.15, -.06), (.205, .03), (.17, .13), (.05, .19)]; V = []
        for j, (r, y) in enumerate(pr):
            for da in (-.02, .34): b = a + da + j * .10; V.append(cc + Vector((math.cos(b) * (r - (.045 if da > 0 else 0)), y, math.sin(b) * (r - (.045 if da > 0 else 0)))))
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)]; CW.poly(V + [v * 1.0 + (cc - v).normalized() * .006 for v in V], F + [tuple(8 + k for k in f[::-1]) for f in F], "Iron", "steel", "steel" if i % 2 else "copper", smooth=False)
    CW.lathe([(.055, .185), (.06, .205), (.02, .225), (0, .226)], tuple(cc), 8, tint="brass"); CW.cyl(.05, .24, (0, 2.17 + .05, -.06), n=8, tint="slate_deep")
    # side engines feed: accumulator bottles and pipes
    for s in (-1, 1):
        N.lathe([(0, 0), (.09, .02), (.10, .06), (.10, .44), (.07, .52), (.03, .54), (.03, .60)], (s * .80, .18, .20), 10, tint="copper", strip="plate", caps=False); N.ring(.107, .04, .015, (s * .80, .30, .20), 10, tint="iron_dark"); N.ring(.107, .04, .015, (s * .80, .56, .20), 10, tint="iron_dark")
        pipe(N, [(s * .80, .76, .20), (s * .80, .90, .20), (s * .80, 1.0, .05), (s * .74, 1.12, .05)], .025, "brass", "iron_dark", 6); valve(N, (s * .80, .47, .325), .065, "red")
        N.rod((s * .80, .47, .28), (s * .80, .47, .32), .015, 5, tint="brass")
        n = (s * .50, .93, .43); N.rod((s * .50, .95, .30), (s * .50, .95, .43), .014, 5, tint="iron_dark"); N.rock((.10, .11, .10), (s * .50, .885, .43), "glow", n=16, mat="Lamp", strip="glow"); N.lathe([(.085, 0), (.06, .035), (.02, .055)], (s * .50, .915, .43), 10, tint="brass"); Marker("Lamp" if s < 0 else "Lamp2", (s * .5, .87, .46), N)
    W_ = 120
    def opening(t): return track([(0, 0), (.18, 62), (.24, 54), (.30, 58), (.72, 58), (.78, 66), (1, 0)], t)
    def anim(o):
        shake(o["Vent"], "Idle", 120, .001, 8, .03); shake(o["Vent"], "Work", W_, .0025, 16, .06)
        for s, x in ((1, "TurbineL"), (-1, "TurbineR")):
            move(o[x], "Idle", 120, lambda t, s=s: dict(loc=(0, 0, 0), rot=(0, 0, 120 * s * t * 3))); move(o[x], "Work", W_, lambda t, s=s: dict(loc=(0, 0, 0), rot=(0, 0, 360 * 6 * s * t)))
        move(o["Cowl"], "Idle", 120, lambda t: dict(rot=(0, 360 * t, 0))); move(o["Cowl"], "Work", W_, lambda t: dict(rot=(0, 360 * 4 * t, 0)))
        L = .055
        def bar(q): a = a0 - math.radians(q); return (0, L * (math.sin(a) - math.sin(a0)), L * (math.cos(a) - math.cos(a0)))
        idle = lambda t: 4 + 4 * math.sin(TAU * (2 * t - .25))
        for n in SL: move(o[n.name], "Idle", 120, lambda t: dict(rot=(idle(t), 0, 0))); move(o[n.name], "Work", W_, lambda t: dict(rot=(opening(t), 0, 0)))
        move(o["TieBar"], "Idle", 120, lambda t: dict(loc=bar(idle(t)))); move(o["TieBar"], "Work", W_, lambda t: dict(loc=bar(opening(t))))
        for i, n in enumerate(ND):
            move(o[n.name], "Idle", 120, lambda t, i=i: dict(rot=(0, 0, 95 + 6 * math.sin(TAU * (3 * t + i * .3)))))
            move(o[n.name], "Work", W_, lambda t, i=i: dict(rot=(0, 0, 95 - 2.4 * opening(t) + 7 * math.sin(TAU * (9 * t + i * .3)) + 4 * math.sin(TAU * 23 * t))))
    done("machine_vent3", anim)


ALL = {"1": vent1, "2": vent2, "3": vent3}
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1: ALL[want[0]]()
    else:
        for a in want or ALL: subprocess.run([sys.executable, __file__, a], check=True)
