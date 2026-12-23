"""Hand tools that drop into the miner's `Pickaxe` node: iron and steel pickaxes, mechanical and industrial drills.

python3 build_tools.py [pickaxe_iron | pickaxe_steel | drill_mechanical | drill_industrial]   (default: all, one process each)
Frame (miner rest space, copied from build_miner.py): grip GRIP, haft or thumb axis +X, strike direction ARM_D.
Local helper axes: h = +X, s = ARM_D, w = s x h (the miner's outer side at rest).
"""
import subprocess
from machinekit import *

ARM_D = Vector((0, -.66, .75)).normalized(); GRIP = Vector((0, .955, .235)) + ARM_D * .545
FRONT = Vector((1, 0, 0)); W_ = ARM_D.cross(FRONT).normalized()
TIP_H, TIP_S = .43 - .010 - .30 * .285 ** 2, .285          # kit 1 pickaxe tip: the 0.60 s contact depends on it
D = 2.0


def at(h, s, w=0): return GRIP + FRONT * h + ARM_D * s + W_ * w
def loft(node, rings, mat="Iron", strip="plate", tint="iron", n=8, caps=(True, True), power=2.0, tintfn=None, sharp=45, flat=False):
    bm = bmesh.new(); R = []
    for c, ru, rv, u, v in rings:
        row = []
        for i in range(n):
            a = TAU * (i + .5) / n; ca, sa = math.cos(a), math.sin(a); k = (abs(ca) ** power + abs(sa) ** power) ** (-1 / power)
            row.append(bm.verts.new(Vector(c) + Vector(u) * ru * ca * k + Vector(v) * rv * sa * k))
        R.append(row)
    for A, B in zip(R, R[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if caps[0]: bm.faces.new(R[0])
    if caps[1]: bm.faces.new(R[-1])
    node.mesh(bm, mat, strip, C3(tint), smooth=not flat, sharp=sharp, dens=D, jitter=0, tintfn=tintfn, label="loft")


def haft(K, tint, grip, end=.485, thick=1.0, wraps=(), steel=False):
    """Same length and thickness at the fists as kit 1, so both hands close on it."""
    m = dict(mat="Iron", strip="steel") if steel else dict(mat="Timber", strip="beam")
    loft(K, [(at(h, o), a, b, ARM_D, W_) for h, o, a, b in ((-.245, .004, .020, .018), (-.215, .004, .029, .024), (0, -.004, .022, .020), (.20, .002, .024 * thick, .020 * thick), (end, 0, .029, .023))], tint=tint, n=8, **m)
    for a, b in wraps: loft(K, [(at(h, -.002), q, q * .92, ARM_D, W_) for h, q in ((a, .0265), (a + .006, .0295), (b - .006, .0295), (b, .0265))], "Timber", "cloth", grip, n=8)


def spikes(K, rings, tintfn, n=8, power=3.2, w=1.0):
    """Head swept along the strike axis; rings: (s, half height along h, half width along w)."""
    loft(K, [(at(TIP_H + .30 * TIP_S ** 2 - .30 * abs(q) ** 2, q), a, b * w, FRONT, W_) for q, a, b in rings], tintfn=tintfn, n=n, power=power)


def pickaxe_iron():
    """Blacksmith's pick: forged iron head, copper socket, riveted langets, red cord grip."""
    K = Node("Tool"); haft(K, "ochre", "red", wraps=((-.17, -.03), (.115, .165)))
    K.cyl(.034, .03, at(-.25, .004), n=8, tint="copper", strip="plate", r=(0, 0, 90))
    edge = lambda c, n: PAL["steel"] if abs((c - GRIP).dot(ARM_D)) > .165 else tuple(x * (1.05 if n.x > .3 else .9) for x in PAL["iron"])
    spikes(K, ((-.262, .062, .007), (-.225, .060, .015), (-.15, .046, .028), (-.075, .041, .036), (-.05, .052, .045), (.05, .052, .045), (.075, .044, .038), (.15, .038, .032), (.225, .026, .021), (TIP_S, .004, .004)), edge)
    for h, a in ((.345, .046), (.468, .050)): loft(K, [(at(h + q, 0), a, a * .92, ARM_D, W_) for q in (-.014, .014)], "Iron", "plate", "copper", n=8, power=4)
    for s in (-1, 1):      # langets hold the head to the haft
        loft(K, [(at(h, 0, s * .024), .020 if h < .3 else .026, .007, ARM_D, W_) for h in (.235, .25, .36)], "Iron", "steel", "iron_dark", n=4, power=4)
        for h in (.265, .315): K.rod(at(h, 0, s * .028), at(h, 0, s * .039), .009, 6, tint="brass")
        K.rod(at(TIP_H + .015, 0, s * .040), at(TIP_H + .015, 0, s * .056), .020, 6, r2=.013, tint="brass")
    done("tool_pickaxe_iron")


def pickaxe_steel():
    """Master's pick: long polished crescent, brass-bound ash and steel haft, mint enamel, crystal window."""
    K = Node("Tool"); haft(K, "leather_dark", "roof_teal", end=.44, wraps=((-.18, -.02), (.10, .175)))
    loft(K, [(at(h, 0), q, q, ARM_D, W_) for h, q in ((-.275, .016), (-.268, .034), (-.245, .036), (-.232, .026))], "Iron", "steel", "brass", n=8)
    steel = lambda c, n: hexc("eef4f8") if abs((c - GRIP).dot(ARM_D)) > .20 else tuple(x * (1.0 if n.x > .2 else .82) for x in PAL["steel"])
    spikes(K, ((-.315, .006, .005), (-.27, .028, .012), (-.19, .041, .020), (-.10, .050, .027), (-.055, .050, .030), (.055, .050, .030), (.10, .049, .027), (.18, .038, .021), (.245, .022, .014), (TIP_S, .003, .003)), steel, n=8, power=2.2)
    # raised brass spine rides the outer curve of the head
    loft(K, [(at(TIP_H + .30 * TIP_S ** 2 - .30 * q * q + a, q), .012, .013, FRONT, W_) for q, a in ((-.20, .036), (-.12, .046), (-.05, .052), (.05, .052), (.12, .045), (.19, .034))], "Iron", "steel", "brass", n=5)
    # enamelled housing with a lit window each side
    loft(K, [(at(h, 0), a, b, ARM_D, W_) for h, a, b in ((.305, .028, .026), (.33, .047, .044), (.44, .060, .052), (.475, .052, .046), (.49, .032, .030))], "Iron", "plate", "mint", n=8, power=3.2)
    for h, q in ((.325, .049), (.482, .050)): loft(K, [(at(h + e, 0), q, q * .92, ARM_D, W_) for e in (-.009, .009)], "Iron", "steel", "brass", n=8, power=3)
    for s in (-1, 1):
        K.rod(at(.408, 0, s * .046), at(.408, 0, s * .062), .032, 8, tint="brass"); K.rod(at(.408, 0, s * .055), at(.408, 0, s * .072), .023, 6, r2=.010, mat="Crystal", strip="glow", tint="white")
        for h in (.215, .27): K.rod(at(h, 0, s * .018), at(h, 0, s * .030), .009, 6, tint="brass")
        loft(K, [(at(h, 0, s * .021), .013, .006, ARM_D, W_) for h in (.195, .32)], "Iron", "steel", "steel", n=4, power=4)
    done("tool_pickaxe_steel")


def stations(node, rows, **k): loft(node, [(at(h, s, w), a, b, FRONT, W_) for s, a, b, h, w in rows], **k)


def side_handle(B, s0, h0, reach, tint):
    """Left fist closes on a bar along w at (h 0, s .30), on the miner's left (-w)."""
    B.rod(at(h0, s0, 0), at(.0, .30, -.045), .013, 6, tint="iron_dark")
    loft(B, [(at(0, .30, w), .020 * q, .020 * q, FRONT, ARM_D) for w, q in ((-.035, 1.3), (-.047, 1.3), (-.050, 1), (-.150, 1.05), (-.153, 1.35), (-.166, 1.2))], "Timber", "cloth", tint, n=8)


def rear_grip(B, tint, top, bot=-.075):
    loft(B, [(at(h, o), a, b, ARM_D, W_) for h, o, a, b in ((bot - .012, -.004, .026, .024), (bot, -.004, .031, .028), (-.045, -.003, .024, .021), (0, 0, .023, .021), (.045, .002, .024, .021), (top, .008, .030, .026))], "Timber", "beam", tint, n=8)


def helix(N, s0, s1, r0, r1, turns, tint, t=.012, seg=9, core=.55):
    """Auger flight: a thin ribbon wound round the bit axis."""
    k = int(turns * seg); V, F = [], []
    for i in range(k + 1):
        q = i / k; a = TAU * turns * q; r = r0 + (r1 - r0) * q; d = FRONT * math.cos(a) + W_ * math.sin(a); s = s0 + (s1 - s0) * q
        for rr, o in ((r * core * .8, -t), (r, 0), (r * core * .8, t)): V.append(at(BIT_H, s + o) + d * rr)
        if i:
            b = 3 * (i - 1); F += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
    N.poly(V, F, "Iron", "steel", tint, smooth=True, sharp=50, dens=D, jitter=0)


BIT_H = .085      # bit axis sits above the fists, in line with the barrel


def bit(N, s0, s1, r0, turns, core, edge):
    loft(N, [(at(BIT_H, s), a, a, FRONT, W_) for s, a in ((s0, .026), (s0 + .02, r0 * .55), (s1 - .09, r0 * .42), (s1 - .05, r0 * .62), (s1, .003))], tint=core, strip="steel", n=6)
    helix(N, s0 + .02, s1 - .035, r0, r0 * .62, turns, edge)


def spin_bit(turns, frames, hammer=0., beats=0):
    """Rotation about the bit axis, plus a hammer stroke along it."""
    q = lambda t: Matrix.Rotation(TAU * turns * t, 4, ARM_D)
    def f(t):
        e = q(t).to_euler("XYZ"); k = hammer * (.5 - .5 * math.cos(TAU * beats * t)) if beats else 0
        return dict(rot=[math.degrees(a) for a in e], loc=tuple(-ARM_D * k))
    return f


def about(axis, turns): return lambda t: dict(rot=[math.degrees(a) for a in Matrix.Rotation(TAU * turns * t, 4, axis).to_euler("XYZ")])


def drill_mechanical():
    """Clockwork drill: spring drum, open bevel gears and a flywheel on an ash stock."""
    B = Node("Tool"); axis = at(BIT_H, 0); N = Node("Bit", at(BIT_H, .33), B); F = Node("Flywheel", at(BIT_H + .02, .262, .092), B); G = Node("Gear", at(BIT_H, .295), B)
    rear_grip(B, "timber_old", .05); side_handle(B, .27, .055, .1, "leather")
    stations(B, ((-.075, .030, .026, BIT_H - .005, 0), (-.06, .044, .036, BIT_H - .005, 0), (.02, .046, .038, BIT_H, 0), (.05, .040, .034, BIT_H, 0)), tint="ochre", mat="Timber", strip="beam", power=3)
    stations(B, ((-.092, .038, .032, BIT_H - .005, 0), (-.075, .050, .042, BIT_H - .005, 0), (-.062, .050, .042, BIT_H - .005, 0)), tint="copper", power=3)
    # spring drum with end plates
    stations(B, ((.045, .058, .058, BIT_H, 0), (.05, .070, .070, BIT_H, 0), (.066, .070, .070, BIT_H, 0), (.07, .060, .060, BIT_H, 0), (.18, .060, .060, BIT_H, 0), (.184, .070, .070, BIT_H, 0), (.20, .070, .070, BIT_H, 0), (.206, .05, .05, BIT_H, 0)), tint="copper", n=12)
    for s in (.09, .115, .14, .163): stations(B, ((s - .006, .064, .064, BIT_H, 0), (s + .006, .064, .064, BIT_H, 0)), tint="brass", strip="steel", n=12, caps=(False, False))
    stations(B, ((.20, .034, .034, BIT_H, 0), (.255, .034, .034, BIT_H, 0)), tint="iron_dark", strip="steel")
    for a in (35, 145, 215, 325):      # tie bars to the front bearing ring
        d = FRONT * math.cos(math.radians(a)) + W_ * math.sin(math.radians(a)); B.rod(axis + ARM_D * .195 + d * .058, axis + ARM_D * .345 + d * .050, .008, 5, tint="iron")
    stations(B, ((.325, .058, .058, BIT_H, 0), (.33, .062, .062, BIT_H, 0), (.352, .062, .062, BIT_H, 0), (.358, .040, .040, BIT_H, 0)), tint="iron", n=12)
    B.rod(at(BIT_H + .02, .262, .0), at(BIT_H + .02, .262, .105), .014, 6, tint="iron_dark")
    q = Vector((0, 1, 0)).rotation_difference(W_)
    def wheel(m):
        m.ring(.080, .020, .018, (0, 0, 0), 14, tint="mint", strip="plate"); m.cyl(.026, .045, (0, 0, 0), n=8, tint="brass")
        for i in range(5): m.box((.060, .012, .014), (math.cos(TAU * i / 5) * .040, 0, math.sin(TAU * i / 5) * .040), "Iron", "steel", "mint_dark", r=(0, -72 * i, 0), bevel=0)
        m.cyl(.012, .045, (.062, .03, 0), n=6, mat="Timber", strip="beam", tint="red")
    F._oriented(q, F.pivot, wheel)
    G._oriented(Vector((0, 1, 0)).rotation_difference(ARM_D), G.pivot, lambda m: m.gear(.052, .024, (0, 0, 0), 9, "brass", r=(0, 0, 0)))
    bit(N, .345, .72, .042, 3.2, "iron", "steel")
    for a in range(3): d = FRONT * math.cos(TAU * a / 3) + W_ * math.sin(TAU * a / 3); loft(N, [(at(BIT_H, s) + d * .026, .012, .012, FRONT, W_) for s in (.355, .40)], tint="iron_dark", strip="steel", n=4)
    def anim(o):
        for x in ("Bit", "Gear", "Flywheel"): still(o[x], "Idle", 24)
        shake(o["Tool"], "Idle", 24, .001, 2, .1)
        shake(o["Tool"], "Work", 24, .003, 6, .3); move(o["Bit"], "Work", 24, spin_bit(2, 24)); move(o["Gear"], "Work", 24, about(ARM_D, 2)); move(o["Flywheel"], "Work", 24, about(W_, 1))
    done("tool_drill_mechanical", anim)


def drill_industrial():
    """Twin-piston steam hammer: armoured mint shell, heat-lit cylinder, exhaust stacks and a wide rock bit."""
    B = Node("Tool"); N = Node("Bit", at(BIT_H, .42), B); P = [Node("PistonA", at(BIT_H + .085, .25, .045), B), Node("PistonB", at(BIT_H + .085, .25, -.045), B)]
    rear_grip(B, "leather_dark", .03, -.085); side_handle(B, .30, .02, .1, "leather_dark")
    # guard loop behind the fist
    for a, b in ((at(-.09, -.01), at(-.09, .085)), (at(-.09, .085), at(.03, .105))): B.rod(a, b, .012, 6, tint="iron_dark")
    stations(B, ((-.11, .052, .046, BIT_H, 0), (-.095, .072, .064, BIT_H, 0), (.06, .080, .072, BIT_H + .005, 0), (.235, .078, .072, BIT_H + .005, 0), (.25, .064, .058, BIT_H, 0)), tint="mint", n=8, power=3.4)
    for s in (-.07, .075, .225): stations(B, ((s - .011, .086, .078, BIT_H + .005, 0), (s + .011, .086, .078, BIT_H + .005, 0)), tint="brass", strip="steel", n=8, power=3.4)
    for s in (-1, 1):      # glowing heat vents and rivets each side
        for i in range(4): p = at(BIT_H, .10 + .03 * i, s * .070); B._oriented(Vector((0, 1, 0)).rotation_difference(FRONT), p, lambda m: m.box((.012, .062, .014), (0, 0, 0), "Crystal", "glow", "white", bevel=0))
        for h in (-.045, .05): B.rod(at(BIT_H + h, -.03, s * .060), at(BIT_H + h, -.03, s * .078), .010, 6, tint="brass")
        B.rod(at(BIT_H, -.03, s * .055), at(BIT_H, -.03, s * .080), .032, 10, tint="copper"); B.rod(at(BIT_H, -.03, s * .075), at(BIT_H, -.03, s * .084), .023, 10, tint="cream", mat="Timber", strip="plain")
    # finned hot barrel
    stations(B, ((.245, .046, .046, BIT_H, 0), (.42, .044, .044, BIT_H, 0)), tint="iron_dark", strip="steel", n=10)
    for i in range(5): stations(B, ((.265 + i * .026, .062, .062, BIT_H, 0), (.277 + i * .026, .062, .062, BIT_H, 0)), tint="copper", n=10)
    stations(B, ((.395, .050, .050, BIT_H, 0), (.40, .070, .070, BIT_H, 0), (.43, .070, .070, BIT_H, 0), (.437, .05, .05, BIT_H, 0)), tint="brass", strip="steel", n=10)
    for w in (-.045, .045):
        B.rod(at(BIT_H + .085, .06, w), at(BIT_H + .085, .24, w), .026, 8, tint="iron")
        for s in (.075, .225): B.rod(at(BIT_H + .085, s, w), at(BIT_H + .085, s + .018, w), .032, 8, tint="brass")
    for w, k in ((-.03, .06), (.03, .085)):       # exhaust stacks sweep up and back
        B.rod(at(BIT_H + .07, -.045, w), at(BIT_H + .13, -.055, w), .017, 7, tint="copper_dark"); B.rod(at(BIT_H + .125, -.053, w), at(BIT_H + .135 + k, -.10, w), .017, 7, r2=.024, tint="copper_dark")
    for n, w in zip(P, (.045, -.045)):
        n.rod(at(BIT_H + .085, .20, w), at(BIT_H + .085, .36, w), .012, 6, tint="steel"); n.rod(at(BIT_H + .085, .35, w), at(BIT_H + .085, .385, w), .023, 8, tint="red")
    bit(N, .425, .60, .040, 1.0, "iron", "steel")
    loft(N, [(at(BIT_H, s), a, a, FRONT, W_) for s, a in ((.565, .035), (.60, .078), (.645, .082), (.67, .066), (.745, .004))], tint="iron", strip="plate", n=9)
    for ring, (s, q, k) in enumerate(((.632, .080, 7), (.672, .060, 5), (.705, .034, 3))):
        for i in range(k):
            a = TAU * (i / k + ring * .11); d = FRONT * math.cos(a) + W_ * math.sin(a); p = at(BIT_H, s) + d * q; N.rod(p - d * .02, p + (d * .7 + ARM_D * .7) * .032, .014, 5, r2=.003, tint="brass" if ring % 2 else "steel")
    def anim(o):
        for x in ("Bit", "PistonA", "PistonB"): still(o[x], "Idle", 24)
        shake(o["Tool"], "Idle", 24, .0015, 4, .1)
        shake(o["Tool"], "Work", 24, .005, 6, .4); move(o["Bit"], "Work", 24, spin_bit(1, 24, .028, 6))
        for x, ph in (("PistonA", 0), ("PistonB", .5)): move(o[x], "Work", 24, lambda t, ph=ph: dict(loc=tuple(-ARM_D * (.05 * (.5 - .5 * math.cos(TAU * (3 * t + ph)))))))
    done("tool_drill_industrial", anim)


ALL = dict(pickaxe_iron=pickaxe_iron, pickaxe_steel=pickaxe_steel, drill_mechanical=drill_mechanical, drill_industrial=drill_industrial)
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1:
        start(51 + list(ALL).index(want[0]), ("4fe0c8", 1.6) if want[0] == "pickaxe_steel" else ("ff6a14", 1.35)); ALL[want[0]]()
    else:
        for a in want or ALL: subprocess.run([sys.executable, __file__, a], check=True)
