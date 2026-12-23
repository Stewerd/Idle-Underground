"""First-tier mining cart. Travels along X on 0.62 m gauge rails (rail top y = 0.104)."""
from props import *

reset(21)
RAIL, WR, AX = .104, .17, .33           # rail top, wheel tread radius, axle half spacing
AY = RAIL + WR
B = Node("CartBody", (0, AY, 0)); LP = Node("LoadPile", (0, .84, 0), B); LN = Node("CartLantern", (-.572, .925, .20), B)
W = [Node("WheelsFront", (AX, AY, 0)), Node("WheelsRear", (-AX, AY, 0))]
Y0, Y1 = .485, .925                      # tub floor and rim


def hx(y):  # tub half extents flare toward the rim
    t = (y - Y0) / (Y1 - Y0); return .405 + .115 * t, .285 + .115 * t


def solid(n, pts, strip, tint, mat="Timber", bevel=.012, **k):
    """Bevelled hexahedron: four outer corners then the four inner ones."""
    bm = bmesh.new(); v = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    n.mesh(bm, mat, strip, tint, label=k.pop("label", "board"), **k)


# Tub: three chunky boards per side, each slightly different
T, G = .045, .004
for i in range(3):
    a = Y0 + (Y1 - Y0) * i / 3 + G; b = Y0 + (Y1 - Y0) * (i + 1) / 3 - G
    (xa, za), (xb, zb) = hx(a), hx(b); tint = ("ochre_dark", "ochre", "timber_old")[i]
    for s in (1, -1):
        solid(B, [(-xa, a, s * za), (xa, a, s * za), (xb, b, s * zb), (-xb, b, s * zb),
                  (-xa, a, s * (za - T)), (xa, a, s * (za - T)), (xb, b, s * (zb - T)), (-xb, b, s * (zb - T))], "beam", tint, axis=0, jitter=.09, bevel=.012 if s > 0 else 0)
        e = .046
        solid(B, [(s * xa, a, -za + e), (s * xa, a, za - e), (s * xb, b, zb - e), (s * xb, b, -zb + e),
                  (s * (xa - T), a, -za + e), (s * (xa - T), a, za - e), (s * (xb - T), b, zb - e), (s * (xb - T), b, -zb + e)], "beam", tint, axis=2, jitter=.09)
B.box((.80, .04, .56), (0, Y0 + .01, 0), strip="planks", tint="timber_old", bevel=0)

# Ironwork: corner angles, straps, rim, rivets
tilt = math.degrees(math.atan2(.115, Y1 - Y0))
(x0, z0), (x1, z1) = hx(Y0), hx(Y1)
for sx in (-1, 1):
    for sz in (-1, 1): B.beam((sx * (x0 - .008), Y0 - .01, sz * (z0 - .008)), (sx * (x1 - .008), Y1 + .01, sz * (z1 - .008)), .068, mat="Iron", strip="steel", tint="iron", bevel=.014 if sz > 0 else 0)
    B.box((.05, .06, z1 * 2 + .05), (sx * (x1 - .012), Y1 + .012, 0), "Iron", "plate", "iron", bevel=.014, axis=2)
    B.box((x1 * 2 + .05, .06, .05), (0, Y1 + .012, sx * (z1 - .012)), "Iron", "plate", "iron", bevel=.014)
    B.beam((sx * (x0 + .008), Y0 - .01, 0), (sx * (x1 + .008), Y1, 0), .018, .075, mat="Iron", strip="steel", tint="iron_dark", bevel=.005)
ym = (Y0 + Y1) / 2; zm = (z0 + z1) / 2
for sz in (-1, 1):
    for x in (-.20, .20):
        B.box((.07, Y1 - Y0 + .03, .02), (x, ym, sz * (zm + .008)), "Iron", "steel", "iron_dark", r=(sz * tilt, 0, 0), bevel=.005 if sz > 0 else 0, axis=1)
        for y in (Y0 + .075, ym, Y1 - .075) if sz > 0 else (): B.cyl(.017, .022, (x, y, sz * (hx(y)[1] + .022)), n=6, tint="brass", r=(90, 0, 0), r2=.011 if sz > 0 else .017)
# mismatched repair plate, a little crooked
B.box((.20, .19, .016), (.005, ym + .025, zm + .017), "Iron", "plate", "rust", r=(tilt, 0, -7), bevel=.006)
for dx in (-.075, .075):
    for dy in (-.07, .07): B.cyl(.012, .016, (.005 + dx + dy * .12, ym + .025 + dy - dx * .12, hx(ym + .025 + dy)[1] + .029), n=5, tint="iron_dark", r=(90, 0, 0))

# Underframe, springs, axle boxes, couplings
for z in (-.185, .185): B.box((1.0, .115, .085), (0, .417, z), tint="ochre_dark", bevel=.016 if z > 0 else 0)
for x in (-.46, .46): B.box((.075, .10, .50), (x, .417, 0), tint="ochre_dark", bevel=0, axis=2)
for x in (-AX, AX):
    for z in (-.185, .185):
        B.box((.12, .13, .075), (x, AY + .035, z), "Iron", "steel", "iron_dark", bevel=0, taper=(1.35, 1))
for s in (-1, 1):
    B.box((.05, .16, .22), (s * .515, .42, 0), "Iron", "plate", "rust", bevel=.012)
    B.ring(.045, .028, .018, (s * .565, .40, 0), 7, tint="iron", r=(90, 0, 0))

# Brake: pivot, lever, link and shoe on the visible side
P = (.02, .43, .30)
B.cyl(.038, .19, (P[0], P[1], .315), n=8, tint="iron_dark", r=(90, 0, 0))
B.rod(P[:2] + (.415,), (.30, .985, .455), .014, 6, tint="iron")
B.rod((.285, .955, .4525), (.335, 1.052, .461), .024, 6, mat="Timber", strip="beam", tint="red")
B.rod((P[0], P[1] - .02, .375), (.135, .335, .375), .013, 5, tint="iron")
B.box((.045, .13, .07), (.137, .29, .325), tint="leather", bevel=.01, axis=1)

# Lantern on a bracket at the trailing corner
B.beam((-.53, .945, .20), (-.585, .945, .20), .022, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
lantern(LN, (-.572, .815, .20), .72, .02)

# Wheels: tread sits exactly on the rail head, flange inside the gauge
for n, x in zip(W, (AX, -AX)):
    n.cyl(.028, .74, (x, AY, 0), n=8, tint="iron_dark", r=(90, 0, 0))
    for s in (-1, 1):
        n.ring(WR, .075, .042, (x, AY, s * .3175), 14 if s > 0 else 10, tint="iron", r=(90, 0, 0), sharp=40)
        n.ring(WR + .028, .018, .05, (x, AY, s * .266), 14 if s > 0 else 10, tint="iron_dark", r=(90, 0, 0), sharp=40)
        n.cyl(.058, .095, (x, AY, s * .325), n=8, tint="rust", r=(90, 0, 0), bevel=.012 if s > 0 else 0)
        n.cyl(.026, .03, (x, AY, s * .38), n=6, tint="brass", r=(90, 0, 0))
        for i in range(5):
            a = 72 * i + 18; c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            n.box((.09, .042, .032), (x + c * .092, AY + q * .092, s * .315), "Iron", "steel", "iron", r=(0, 0, a), bevel=0)

# Load: same quarried stone and bright cores as the deposit
LP.box((.86, .05, .62), (0, .83, 0), "Rock", "rock", "stone_dark", bevel=0)
def stone(sz, at, t, r, ch): LP.rock(sz, at, t, r=(random.uniform(-12, 12), r, random.uniform(-10, 10)), blocky=True, chamfer=ch)
# Loaded height stays under 1.08 m at rest so a full cart clears the lift canopy
for sz, at, t, r, ch in (((.36, .22, .30), (-.27, .885, .16), "stone_warm", 20, .013), ((.32, .22, .26), (.05, .88, .20), "stone", -15, .013), ((.32, .22, .28), (.32, .885, .15), "stone_warm", 40, .013),
                         ((.36, .24, .30), (-.25, .885, -.16), "stone", 5, 0), ((.36, .24, .30), (.10, .89, -.17), "stone_warm", 60, 0), ((.26, .20, .28), (.35, .875, -.17), "stone", 15, 0),
                         ((.34, .20, .28), (-.09, .965, .00), "stone", 32, 0), ((.27, .17, .23), (.18, .955, .02), "stone_warm", -30, 0)):
    stone(sz, at, t, r, ch)
for at, s, r in (((-.11, .93, .25), .14, 25), ((.21, .93, .22), .14, 50), ((-.33, .955, .06), .11, 10), ((.05, 1.0, .06), .11, 40), ((.37, .955, .02), .10, 70)):
    LP.rock((s * 1.25, s, s * .8), at, "ore_hi", r=(20, r, r), mat="Ore", strip="ore", blocky=True)
Marker("Load", (0, .86, 0), B)

TAU = 2 * math.pi
def anim(o):
    key_loop(o["CartBody"], "Idle", 60, lambda t: dict(loc=(0, .0025 * math.sin(TAU * t), 0), rot=(0, 0, .25 * math.sin(TAU * t))))
    key_loop(o["CartLantern"], "Idle", 60, lambda t: dict(rot=(1.5 * math.cos(TAU * t), 0, 3 * math.sin(TAU * t))))
    # One wheel revolution per second; body knocks twice per revolution as the wheels cross rail joints
    def jolt(t): return math.exp(-7 * (t % .5) * 2) * math.sin(TAU * 2 * (t % .5) * 2)
    def body(t):
        k = jolt(t); return dict(loc=(0, .004 + .011 * k, 0), rot=(.5 * math.sin(TAU * t), 0, (.9 if t % 1 < .5 else -.9) * k))
    key_loop(o["CartBody"], "Roll", FPS, body)
    key_loop(o["CartLantern"], "Roll", FPS, lambda t: dict(rot=(4 * math.sin(TAU * t + 1), 0, -5 + 9 * math.sin(TAU * 2 * t))))
    for n in ("WheelsFront", "WheelsRear"):
        key_loop(o[n], "Idle", 60, lambda t: dict(rot=(0, 0, 0)))
        key_loop(o[n], "Roll", FPS, lambda t: dict(rot=(0, 0, -360 * t)))   # rolls toward +X


finalize("cart", anim)
print(f"Roll: {TAU * WR:.4f} m per loop, 1.0 s")
