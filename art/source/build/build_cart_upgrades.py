"""Mining cart upgrades: cart2 (sprung steel tipper) and cart3 (self-propelled steam cart).

python3 build_cart_upgrades.py [2 | 3]   (default: both, one process each)
Drop-in for cart.glb: same origin, 0.62 m gauge, rail top y 0.104, clips Idle 2 s and Roll 1 s, and 1.068 m per Roll toward +X.
Wheel radius is TRAVEL * n / k / TAU, so a wheel with n-fold symmetry turns k/n of a revolution per loop and still loops cleanly.
"""
import subprocess
from machinekit import *

RAIL, AX = .104, .33
TRAVEL = TAU * .17
IDLE, ROLL = 60, FPS


def sinw(t, n=1, ph=0): return math.sin(TAU * (n * t + ph))
def jolt(t): return math.exp(-14 * (t % .5)) * math.sin(TAU * 4 * (t % .5))     # two rail joints per loop, as on cart.glb


def oct_ring(hx, hz, c): return [(hx, hz - c), (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c), (-hx + c, -hz), (hx - c, -hz), (hx, -hz + c)]


def tub(n, rings, tint, inner, turn):
    """Open tub from chamfered rings (y, half x, half z, corner cut): outside up to the rim, then down the inside to a closed floor."""
    bm = bmesh.new(); R = [[bm.verts.new((x, y, z)) for x, z in oct_ring(hx, hz, c)] for y, hx, hz, c in rings]
    for A, B in zip(R, R[1:]):
        for i in range(8): bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); a, b = C3(tint), C3(inner)
    ins = {f for f in bm.faces if min(R.index(r) for r in R for v in f.verts if v in r) >= turn}; mids = [f.calc_center_median().copy() for f in ins]
    n.mesh(bm, "Iron", "plate", tint, sharp=25, jitter=0, label="tub", tintfn=lambda c, m: b if any((c - q).length < 1e-4 for q in mids) else a)


def prof(rows, y):
    for a, b in zip(rows, rows[1:]):
        if y <= b[0]: t = (y - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * t for i in range(1, 4)]
    return rows[-1][1:]


def rim(n, y, hx, hz, c, w, h, tint):
    """Rolled rim: one bar per side of the chamfered ring."""
    P = oct_ring(hx, hz, c)
    for a, b in zip(P, P[1:] + P[:1]):
        A, B = Vector((a[0], y, a[1])), Vector((b[0], y, b[1])); d = (B - A).normalized() * w * .2; n.beam(A - d, B + d, w, h, mat="Iron", strip="steel", tint=tint, bevel=w * .25)


def coil(n, base, r, h, turns, tint, wire=.009, seg=8):
    P = [Vector(base) + Vector((math.cos(TAU * i / seg) * r, h * i / (turns * seg), math.sin(TAU * i / seg) * r)) for i in range(int(turns * seg) + 1)]
    V, F = [], []
    for i, p in enumerate(P):
        o = Vector((p.x - base[0], 0, p.z - base[2])).normalized()
        for a, b in ((1, 0), (-.5, .87), (-.5, -.87)): V.append(p + o * wire * a + Vector((0, wire * b, 0)))
        if i:
            for k in range(3): j = 3 * (i - 1); F.append((j + k, j + (k + 1) % 3, j + 3 + (k + 1) % 3, j + 3 + k))
    n.poly(V, F, "Iron", "steel", tint, smooth=True, sharp=100, jitter=0)


def load_pile(LP):
    """Same quarried stones as cart.glb, so the pile matches the first deposit and the per-depth loads swap in."""
    LP.box((.86, .05, .62), (0, .83, 0), "Rock", "rock", "stone_dark", bevel=0)
    for sz, at, t, r, ch in (((.36, .22, .30), (-.27, .885, .16), "stone_warm", 20, .013), ((.32, .22, .26), (.05, .88, .20), "stone", -15, .013), ((.32, .22, .28), (.29, .885, .15), "stone_warm", 40, .013),
                             ((.36, .24, .30), (-.25, .885, -.16), "stone", 5, 0), ((.36, .24, .30), (.10, .89, -.17), "stone_warm", 60, 0), ((.26, .20, .28), (.33, .875, -.16), "stone", 15, 0),
                             ((.34, .20, .28), (-.09, .965, .00), "stone", 32, 0), ((.27, .17, .23), (.18, .955, .02), "stone_warm", -30, 0)):
        LP.rock(sz, at, t, r=(random.uniform(-12, 12), r, random.uniform(-10, 10)), blocky=True, chamfer=ch)
    for at, s, r in (((-.11, .93, .25), .14, 25), ((.21, .93, .22), .14, 50), ((-.33, .955, .06), .11, 10), ((.05, 1.0, .06), .11, 40), ((.37, .955, .02), .10, 70)):
        LP.rock((s * 1.25, s, s * .8), at, "ore_hi", r=(20, r, r), mat="Ore", strip="ore", blocky=True)


def headlight(n, at, r=.055, tint="brass"):
    """Lamp facing +X with a lens that bulges past the hood, so it reads from the side."""
    x, y, z = at
    n.lathe([(r * .45, -.075), (r * .8, -.06), (r, -.01), (r * 1.12, 0), (r * 1.12, .02)], at, 10, tint=tint, strip="steel", r=(0, 0, -90))
    n.lathe([(r * .95, 0), (r * .8, .022), (0, .036)], (x + .018, y, z), 10, "Lamp", "glow", "glow", r=(0, 0, -90), caps=False)


# ================================================= cart 2: steel tipper =================================================
def cart2():
    WR = .17 * 6 / 7; AY = RAIL + WR; TP = (0, .70, 0)
    B = Node("CartBody", (0, AY, 0)); TB = Node("Tub", TP, B); LP = Node("LoadPile", (0, .84, 0), TB); BL = Node("Bell", (-.572, .80, .22), B)
    S = Node("Springs", (0, .315, 0)); W = [Node("WheelsFront", (AX, AY, 0)), Node("WheelsRear", (-AX, AY, 0))]
    out = [(.50, .19, .22, .05), (.56, .30, .27, .07), (.68, .415, .335, .07), (.80, .488, .372, .055), (.915, .515, .385, .055)]
    tub(TB, out + [(.915, .500, .370, .05), (.80, .474, .358, .045), (.66, .38, .300, .05), (.57, .27, .245, .05)], "red", "iron_dark", 4)
    rim(TB, .925, .508, .378, .055, .042, .046, "steel")
    # ribs fan up the flared sides, riveted
    for s in (1, -1):
        for f in (-.62, 0, .62):
            P = [(f * prof(out, y)[0], y, s * (prof(out, y)[1] + .006)) for y in (.52, .56, .68, .80, .905)]
            for a, b in zip(P, P[1:]): TB.beam(a, b, .058, .022, mat="Iron", strip="steel", tint="iron_dark", bevel=.005 if s > 0 else 0)
            for y in (.62, .74, .86) if s > 0 else (): hx, hz, _ = prof(out, y); TB.cyl(.013, .018, (f * hx, y, hz + .022), n=6, r2=.007, tint="brass", r=(90, 0, 0))
        TB.cyl(.052, .07, (0, .70, s * .385), n=10 if s > 0 else 6, tint="iron", r=(90, 0, 0)); TB.cyl(.030, .10, (0, .70, s * .395), n=8, tint="brass", r=(90, 0, 0), bevel=.008)
        for e in (-1, 1):       # stiffeners follow the end plates
            Q = [(e * (prof(out, y)[0] + .005), y, s * .13) for y in (.58, .68, .80, .905)]
            for a, b in zip(Q, Q[1:]): TB.beam(a, b, .022, .05, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
    for x in (-.36, -.18, .18, .36): TB.cyl(.012, .016, (x, .925, .400), n=5, tint="brass", r=(90, 0, 0), r2=.007)
    # patched dent
    hx, hz, _ = prof(out, .80); TB.box((.13, .11, .012), (.155, .79, hz + .004), "Iron", "plate", "copper_dark", r=(13, 0, 8), bevel=.004)
    # toothed tipping quadrant with its pinion and hand crank
    q = []
    for i in range(15):
        a = math.radians(-128 + 76 * i / 14); r = .212 if i % 2 else .188; q.append((math.cos(a) * r, math.sin(a) * r))
    TB.extrude(q + [(.055, -.03), (-.055, -.03)], .02, (0, .70, .365), "Iron", "plate", "brass", bevel=.004, sharp=30)
    B.gear(.042, .026, (0, .462, .376), 8, "iron"); B.rod((0, .462, .36), (0, .462, .428), .012, 6, tint="iron_dark")
    B.rod((0, .462, .425), (.062, .425, .425), .009, 5, tint="iron"); B.rod((.062, .425, .42), (.062, .425, .452), .013, 6, mat="Timber", strip="beam", tint="ochre")
    # underframe, trunnion stands, headstocks
    for s in (-1, 1):
        B.box((1.0, .062, .06), (0, .432, s * .398), "Iron", "steel", "iron", bevel=.01 if s > 0 else 0)
        for e in (-1, 1): B.beam((e * .185, .455, s * .410), (e * .012, .700, s * .410), .050, .030, mat="Iron", strip="steel", tint="iron", bevel=.007 if s > 0 else 0)
        B.box((.12, .052, .034), (0, .728, s * .410), "Iron", "steel", "iron", bevel=.010 if s > 0 else 0)
        B.box((.055, .085, .80), (s * .495, .432, 0), "Iron", "plate", "iron_dark", bevel=.012, axis=2)
        for z in (-.25, .25):       # sprung buffers
            B.rod((s * .52, .432, z), (s * .605, .432, z), .016, 6, tint="steel")
            for x in (.532, .552, .572) if z > 0 else (): B.ring(.031, .010, .013, (s * x, .432, z), 7, tint="copper", r=(0, 0, 90))
            B.cyl(.050, .024, (s * .611, .432, z), n=10, tint="iron", r=(0, 0, 90), bevel=.006)
        B.ring(.038, .022, .015, (s * .545, .395, 0), 7, tint="iron", r=(90, 0, 0))
    for x in (-.42, -.24, .24, .42): B.cyl(.013, .014, (x, .432, .434), n=6, tint="brass", r=(90, 0, 0), r2=.008)
    B.box((.86, .035, .30), (0, .43, 0), "Iron", "plate", "iron_dark", bevel=0)
    # bell on a gooseneck at the trailing end, headlight at the leading end
    G = [(-.545, .46, .22), (-.632, .55, .22), (-.632, .80, .22), (-.605, .835, .22), (-.572, .835, .22), (-.572, .805, .22)]
    for a, b in zip(G, G[1:]): B.rod(a, b, .011, 6, tint="iron_dark")
    BL.lathe([(.012, .0), (.022, -.012), (.030, -.03), (.033, -.065), (.052, -.095), (.046, -.095), (.028, -.06)], (-.572, .80, .22), 10, tint="brass", strip="steel", caps=False)
    BL.rod((-.572, .79, .22), (-.572, .705, .22), .006, 5, tint="iron_dark"); BL.rock((.028,) * 3, (-.572, .70, .22), "iron_dark", n=10, mat="Iron", strip="steel")
    B.beam((.535, .455, .16), (.572, .615, .16), .034, mat="Iron", strip="steel", tint="iron_dark", bevel=0); headlight(B, (.585, .645, .16))
    # wheels: six-hole discs, brake rotors and calipers
    for n, x in zip(W, (AX, -AX)):
        n.cyl(.026, .80, (x, AY, 0), n=8, tint="iron_dark", r=(90, 0, 0))
        for s in (-1, 1):
            N = 18 if s > 0 else 10
            n.ring(WR, .072, .034, (x, AY, s * .3175), N, tint="steel", r=(90, 0, 0), sharp=40); n.ring(WR + .026, .017, .05, (x, AY, s * .268), N, tint="iron_dark", r=(90, 0, 0), sharp=40)
            n.cyl(WR - .03, .02, (x, AY, s * .305), n=N, tint="iron", strip="plate", r=(90, 0, 0))
            if s > 0:
                for i in range(6): a = TAU * i / 6; n.cyl(.021, .006, (x + math.cos(a) * .083, AY + math.sin(a) * .083, .317), n=7, tint=(.03, .035, .05), r=(90, 0, 0))
            if s > 0: n.ring(.062, .012, .04, (x, AY, s * .345), 12, tint="copper", r=(90, 0, 0))
        for s in (-1, 1):       # unsprung axle boxes carry the springs
            S_ = AXB
            S_.box((.11, .10, .066), (x, AY + .004, s * .400), "Iron", "plate", "iron_dark", bevel=.014 if s > 0 else 0, taper=(.8, 1))
            S_.cyl(.030, .022, (x, AY, s * .437), n=8, tint="brass", r=(90, 0, 0), bevel=.006); S_.cyl(.045, .014, (x, .309, s * .400), n=8, tint="iron")
        AXB.box((.062, .05, .046), (x + (-.085 if x > 0 else .085), AY + .035, .357), "Iron", "plate", "mint", r=(0, 0, 30 if x > 0 else -30), bevel=.010)
        AXB.beam((x, AY + .03, .372), (x + (-.085 if x > 0 else .085), AY + .035, .372), .024, .016, mat="Iron", strip="steel", tint="iron", bevel=0)
        for s in (-1, 1):
            if s > 0: coil(S, (x, .318, .400), .032, .086, 3.5, "mint")
            else: S.cyl(.034, .088, (x, .360, -.400), n=8, tint="mint")
    load_pile(LP); Marker("Load", (0, .86, 0), TB); Marker("Lamp", (.64, .645, .16), B)

    def anim(o):
        for x in ("WheelsFront", "WheelsRear"): still(o[x], "Idle", IDLE); move(o[x], "Roll", ROLL, lambda t: dict(rot=(0, 0, -math.degrees(TRAVEL / WR) * t)))
        still(o["Axleboxes"], "Idle", IDLE); move(o["Axleboxes"], "Roll", ROLL, lambda t: dict(loc=(0, .002 * max(0, jolt(t)), 0), rot=(0, 0, .02 * sinw(t))))
        def ride(clip, frames, y, tilt, sway=0):
            move(o["CartBody"], clip, frames, lambda t: dict(loc=(0, y(t), 0), rot=(sway * sinw(t), 0, tilt(t)))); move(o["Springs"], clip, frames, lambda t: dict(scale=(1, 1 + y(t) / .088, 1)))
        ride("Idle", IDLE, lambda t: .002 * sinw(t), lambda t: .12 * sinw(t, 1, .2)); ride("Roll", ROLL, lambda t: -.004 + .014 * jolt(t), lambda t: (.7 if t % 1 < .5 else -.7) * jolt(t), .4)
        move(o["Tub"], "Idle", IDLE, lambda t: dict(rot=(0, 0, .25 * sinw(t, 1, .1)))); move(o["Tub"], "Roll", ROLL, lambda t: dict(rot=(0, 0, 1.0 * sinw(t, 2) + .5 * sinw(t))))
        move(o["Bell"], "Idle", IDLE, lambda t: dict(rot=(2 * sinw(t), 0, 4 * sinw(t)))); move(o["Bell"], "Roll", ROLL, lambda t: dict(rot=(4 * sinw(t), 0, -4 + 20 * sinw(t, 2, .1))))
    done("cart2", anim)


# ================================================= cart 3: steam cart =================================================
def cart3():
    WR = .17; AY = RAIL + WR; CR = .062; ROD = .33
    A0 = Vector((-AX, AY, 0)); U = Vector((math.cos(math.radians(18)), math.sin(math.radians(18)), 0)); V_ = Vector((-U.y, U.x, 0)); AXD = 18.0
    B = Node("CartBody", (0, AY, 0)); LP = Node("LoadPile", (0, .84, 0), B); GV = Node("Governor", (-.592, .86, .06), B)
    W = [Node("WheelsFront", (AX, AY, 0)), Node("WheelsRear", (-AX, AY, 0))]
    s0 = ROD + CR                      # rest pose: crank points along the cylinder
    pin0 = A0 + U * CR; CP = Node("CouplingRod", pin0); CN = Node("ConnectingRod", pin0); PI = Node("Piston", A0 + U * s0)
    PF = [Node(f"Puff{i}", (.602, 1.0, .02), B) for i in range(2)]
    # --- tub: shallow armoured mint tray on the boiler's back
    out = [(.685, .36, .24, .06), (.72, .425, .315, .07), (.80, .488, .368, .055), (.915, .513, .385, .06)]
    tub(B, out + [(.915, .498, .370, .055), (.80, .474, .354, .045), (.725, .41, .305, .05)], "mint", "iron_dark", 3); rim(B, .926, .506, .378, .06, .040, .044, "brass")
    for s in (1, -1):
        for x in (-.30, .30):
            P = [(x, y, s * (prof(out, y)[1] + .006)) for y in (.72, .80, .905)]
            for a, b in zip(P, P[1:]): B.beam(a, b, .042, .020, mat="Iron", strip="steel", tint="brass", bevel=.005 if s > 0 else 0)
    for x in (-.40, -.20, -.12, .12, .20, .40): B.cyl(.011, .016, (x, .868, prof(out, .868)[1] + .006), n=6, tint="brass", r=(90, 0, 0), r2=.007)
    gauge(B, (0, .815, .388), .070); B.ring(.080, .03, .014, (0, .815, .388), 12, tint="copper", r=(90, 0, 0))
    for e in (-1, 1):
        for i in range(3): B.box((.030, .052, .012), (e * (.155 + .044 * i), .805, .372), "Crystal", "glow", "white", r=(10, 0, 0), bevel=0)
    # --- boiler
    BY = .525; R = .148
    B.lathe([(.05, -.47), (.12, -.455), (R, -.42), (R, .40), (R + .012, .405), (R + .012, .485), (.125, .50)], (0, BY, 0), 14, tint="mint_dark", strip="plate", r=(0, 0, -90))
    for x in (-.34, -.05, .24): B.ring(R + .010, .030, .016, (x, BY, 0), 14, tint="brass", r=(0, 0, 90))
    B.lathe([(.105, 0), (.095, .018), (.03, .026)], (.498, BY, 0), 10, tint="copper", strip="plate", r=(0, 0, -90))
    for x in (-.30, .30): B.box((.09, .06, .36), (x, .672, 0), "Iron", "steel", "iron_dark", bevel=0)
    B.box((.15, .10, .016), (-.195, .545, .146), "Iron", "plate", "iron_dark", r=(-8, 0, 0), bevel=.008)       # firebox door
    for i in range(3): B.box((.028, .066, .010), (-.235 + .040 * i, .545, .156), "Lamp", "glow", "glow", r=(-8, 0, 0), bevel=0)
    headlight(B, (.572, .515, 0), .066)
    # chimney elbow, crown and brass bands
    for a, b, q in (((.45, .625, .02), (.565, .665, .02), .036), ((.565, .665, .02), (.602, .72, .02), .036)): B.rod(a, b, q, 8, tint="copper_dark", strip="plate")
    B.lathe([(.034, .70), (.036, .90), (.030, .91), (.058, .965), (.060, .985), (.046, .985), (.030, .93)], (.602, 0, .02), 10, tint="copper", strip="plate", caps=False)
    B.ring(.045, .022, .016, (.602, .76, .02), 10, tint="brass"); B.ring(.044, .018, .014, (.602, .885, .02), 10, tint="brass")
    # crystal cell at the trailing end
    c = (-.592, 0, .06)
    B.cyl(.066, .05, (c[0], .465, c[2]), n=10, tint="brass", bevel=.012); B.cyl(.040, .27, (c[0], .62, c[2]), n=8, mat="Crystal", strip="glow", tint="white", caps=False)
    B.lathe([(.066, .75), (.066, .775), (.050, .80), (.022, .83), (.016, .86)], (c[0], 0, c[2]), 10, tint="brass", strip="steel")
    for i in range(5): a = TAU * (i + .5) / 5; B.rod((c[0] + math.cos(a) * .056, .48, c[2] + math.sin(a) * .056), (c[0] + math.cos(a) * .056, .755, c[2] + math.sin(a) * .056), .0075, 5, tint="copper")
    B.ring(.064, .014, .012, (c[0], .62, c[2]), 10, tint="copper"); pipe(B, [(-.545, .50, .02), (-.47, .50, .02)], .022, "copper", sides=6)
    B.box((.15, .05, .20), (-.565, .428, .05), "Iron", "steel", "iron_dark", bevel=.01)
    GV.rod((c[0], .845, c[2]), (c[0], .945, c[2]), .008, 6, tint="steel"); GV.rock((.030,) * 3, (c[0], .945, c[2]), "brass", n=10, mat="Iron", strip="steel")
    for e in (-1, 1):
        GV.rod((c[0], .932, c[2]), (c[0] + e * .036, .892, c[2]), .006, 4, tint="steel"); GV.rod((c[0] + e * .036, .892, c[2]), (c[0], .864, c[2]), .005, 4, tint="steel"); GV.rock((.036,) * 3, (c[0] + e * .037, .891, c[2]), "red", n=12, mat="Iron", strip="steel")
    # --- frame, buffers, cowcatcher
    for s in (-1, 1):
        B.box((1.02, .085, .030), (0, .372, s * .222), "Iron", "steel", "red", bevel=.008 if s > 0 else 0); B.box((.05, .085, .62), (s * .515, .385, 0), "Iron", "plate", "red", bevel=.012, axis=2)
        for x in (-.20, .20): B.box((.05, .10, .12), (x, .430, s * .16), "Iron", "steel", "iron_dark", bevel=0)
        for x in (-AX, AX):
            K = []       # mudguard over each wheel, on a stay from the frame
            for r, rng in ((WR + .036, range(0, 9)), (WR + .024, range(8, -1, -1))): K += [(math.cos(math.radians(24 + 16.5 * i)) * r, math.sin(math.radians(24 + 16.5 * i)) * r) for i in rng]
            B.extrude(K, .082, (x, AY, s * .312), "Iron", "plate", "mint", sharp=40); B.rod((x, AY + WR + .030, s * .29), (x, .40, s * .222), .010, 5, tint="iron_dark")
    B.rod((-.54, .385, -.2), (-.615, .385, -.2), .02, 6, tint="steel"); B.cyl(.048, .024, (-.615, .385, -.2), n=10, tint="iron", r=(0, 0, 90)); B.ring(.040, .024, .016, (-.575, .372, 0), 7, tint="iron", r=(90, 0, 0))
    for i in range(7): z = (i - 3) * .082; B.beam((.545, .345, z * .92), (.645 - abs(z) * .16, .135, z), .026, mat="Iron", strip="steel", tint="brass" if i % 2 else "red", bevel=0)
    B.box((.030, .030, .54), (.548, .345, 0), "Iron", "steel", "iron_dark", bevel=0, axis=2); B.beam((.596, .165, -.25), (.640, .165, 0), .022, mat="Iron", strip="steel", tint="iron_dark", bevel=0); B.beam((.640, .165, 0), (.596, .165, .25), .022, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
    # --- inclined cylinders and guides, both sides
    for s in (-1, 1):
        zc = Vector((0, 0, s * .408)); n0 = 10 if s > 0 else 8
        B.rod(A0 + U * .515 + zc, A0 + U * .670 + zc, .042, n0, tint="mint")
        for q in (.505, .665): B.rod(A0 + U * q + zc, A0 + U * (q + .018) + zc, .047, n0, tint="brass")
        for d in (-.026, .026): B.rod(A0 + U * .300 + V_ * d + zc, A0 + U * .51 + V_ * d + zc, .0065, 4, tint="steel")
        B.beam(A0 + U * .300 - V_ * .036 + zc, A0 + U * .300 + V_ * .036 + zc, .016, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
        p = A0 + U * .59; B.beam((p.x, p.y + .005, s * .15), (p.x, p.y + .005, s * .385), .060, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
        g = A0 + U * .300 + V_ * .036; B.beam((g.x, g.y, s * .408), (g.x, g.y + .02, s * .14), .016, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
        if s > 0: pipe(B, [tuple(A0 + U * .64 + V_ * .04 + zc * .98), (A0.x + U.x * .64, .585, s * .36), (A0.x + U.x * .64, .60, s * .12)], .013, "copper", sides=6)
        PI.box((.050, .044, .030), A0 + U * s0 + zc, "Iron", "steel", "red", r=(0, 0, AXD), bevel=.006); PI.rod(A0 + U * s0 + zc, A0 + U * (s0 + .235) + zc, .010, 6, tint="steel")
        a, b = pin0 + zc * (.398 / .408), A0 + U * s0 + zc * (.398 / .408)
        CN.beam(a, b, .024, .014, mat="Iron", strip="steel", tint="steel", bevel=.004 if s > 0 else 0)
        for q, r in ((a, .026), (b, .016)): CN.rod(q - Vector((0, 0, .009)), q + Vector((0, 0, .009)), r, 8, tint="brass")
        z2 = Vector((0, 0, s * .376)); CP.beam(pin0 + z2, pin0 + z2 + Vector((2 * AX, 0, 0)), .030, .014, mat="Iron", strip="steel", tint="steel", bevel=.004 if s > 0 else 0)
        for x in (0, 2 * AX): q = pin0 + z2 + Vector((x, 0, 0)); CP.rod(q - Vector((0, 0, .009)), q + Vector((0, 0, .009)), .025, 8, tint="brass")
    # --- wheels: eight red spokes, counterweight opposite the crank pin
    for n, x in zip(W, (AX, -AX)):
        n.cyl(.026, .70, (x, AY, 0), n=8, tint="iron_dark", r=(90, 0, 0))
        for s in (-1, 1):
            N = 20 if s > 0 else 10; ca = math.radians(AXD)
            n.ring(WR, .070, .026, (x, AY, s * .3175), N, tint="steel", r=(90, 0, 0), sharp=40); n.ring(WR + .026, .017, .044, (x, AY, s * .268), N, tint="iron_dark", r=(90, 0, 0), sharp=40)
            n.cyl(.040, .085, (x, AY, s * .318), n=8, tint="brass", r=(90, 0, 0), bevel=.008 if s > 0 else 0)
            for i in range(8 if s > 0 else 4): a = AXD + i * (45 if s > 0 else 90); n.box((.120, .022, .026), (x + math.cos(math.radians(a)) * .092, AY + math.sin(math.radians(a)) * .092, s * .315), "Iron", "steel", "red", r=(0, 0, a), bevel=0)
            n.rod((x + math.cos(ca) * CR, AY + math.sin(ca) * CR, s * .335), (x + math.cos(ca) * CR, AY + math.sin(ca) * CR, s * (.412 if x < 0 else .390)), .013, 6, tint="iron_dark")
            n.beam((x, AY, s * .352), (x + math.cos(ca) * CR, AY + math.sin(ca) * CR, s * .352), .036, .012, mat="Iron", strip="steel", tint="iron", bevel=0)
            m = [(math.cos(ca + math.pi + math.radians(d)) * .142, math.sin(ca + math.pi + math.radians(d)) * .142) for d in range(-48, 49, 16)]; n.extrude(m, .034, (x, AY, s * .318), "Iron", "plate", "iron_dark")
    for i, p in enumerate(PF):
        for o, q in (((0, 0, 0), .058), ((.030, .014, .012), .042), ((-.028, .010, -.010), .044)): p.rock((q * 1.1, q, q), (.602 + o[0], 1.0 + o[1], .02 + o[2]), "white", n=12, mat="Timber", strip="plain")
    load_pile(LP); Marker("Load", (0, .86, 0), B); Marker("Lamp", (.64, .515, 0), B); Marker("Lamp2", (-.585, .62, .13), B); Marker("Smoke", (.602, 1.0, .02), B)

    def crank(t): return -TAU * t                       # angle from the cylinder axis; wheels roll toward +X
    def pin(t): a = crank(t); return (U * math.cos(a) + V_ * math.sin(a)) * CR
    def slide(t): return rod_angle(crank(t), CR, ROD, False)
    def puff(ph, n, lo, rise, s1):
        def f(t):
            k = (n * t + ph) % 1; s = max(.02, s1 * math.sin(math.pi * k ** .6)); return dict(loc=(-.05 * k * k, lo + rise * k, 0), rot=(0, 90 * k, 0), scale=(s, s, s))
        return f
    def anim(o):
        for x in ("WheelsFront", "WheelsRear"): still(o[x], "Idle", IDLE); move(o[x], "Roll", ROLL, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -360 * t)))
        for x in ("CouplingRod", "ConnectingRod", "Piston"): still(o[x], "Idle", IDLE)
        r0 = U * CR
        move(o["CouplingRod"], "Roll", ROLL, lambda t: dict(loc=tuple(pin(t) - r0), rot=(0, 0, 0)))
        move(o["ConnectingRod"], "Roll", ROLL, lambda t: dict(loc=tuple(pin(t) - r0), rot=(0, 0, -math.degrees(math.asin(CR * math.sin(crank(t)) / ROD)))))
        move(o["Piston"], "Roll", ROLL, lambda t: dict(loc=tuple(U * (slide(t)[0] - s0)), rot=(0, 0, 0)))
        move(o["CartBody"], "Idle", IDLE, lambda t: dict(loc=(0, .0018 * abs(sinw(t, 4)), 0), rot=(0, 0, .10 * sinw(t, 4)))); move(o["CartBody"], "Roll", ROLL, lambda t: dict(loc=(0, .002 + .006 * jolt(t), 0), rot=(.3 * sinw(t), 0, .35 * sinw(t, 2))))
        move(o["Governor"], "Idle", IDLE, lambda t: dict(rot=(0, 360 * t, 0))); move(o["Governor"], "Roll", ROLL, lambda t: dict(rot=(0, 720 * t, 0)))
        for i, x in enumerate(("Puff0", "Puff1")): move(o[x], "Idle", IDLE, puff(i * .5, 1, -.02, .06, .55)); move(o[x], "Roll", ROLL, puff(i * .5, 2, -.02, .085, 1.0))
    done("cart3", anim)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x in ("2", "3")]
    if len(a) == 1:
        if a[0] == "2": start(22, None); AXB = Node("Axleboxes"); cart2()
        else: start(23, ("35d9c2", 1.5)); cart3()
    else:
        for x in ("2", "3"): subprocess.run([sys.executable, __file__, x], check=True)
