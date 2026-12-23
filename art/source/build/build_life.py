"""Ambient life for the headquarters: townsfolk, animals, birds, flags, string lights, flowers, balloon.

Two meshes. `Dressing` is static. `Townsfolk` is one skinned mesh whose bones carry every moving thing,
so the whole crowd costs one or two draws. One clip, Life, 16 s, seamless. Origin: headquarters ground centre.
"""
from props import *

reset(17)
rnd = random.Random(12)
T, CLIP, RATE = 1.27, 16.0, 15             # terrace height, seconds, keys per second
bpy.context.scene.render.fps = RATE
PAL.update({k: hexc(v) for k, v in dict(coral="ef6f5a", teal="2f9a9a", plum="7d4a86", butter="f6cf6f", sky="7fb7d8", rose="e88aa0",
    skin2="c98a62", skin3="8f5b3e", hair="5a3826", grey="cfc8c0", ink="2a2430", leafy="5fa35a", pumpkin="e8863a", rope="6b5140").items()})
D = Node("Dressing")
BONES = {}                                 # name -> (pivot, parent, node, pose fn)


def bone(name, pivot, parent=None, base=None):
    n = Node(name); n.base = base or Matrix.Identity(4); BONES[name] = [Vector(pivot), parent, n, None]; return n


def ease(q): q = max(0, min(1, q)); return q * q * (3 - 2 * q)
def tri(p): p %= 1; return 4 * p - 1 if p < .5 else 3 - 4 * p
def wav(t, n, ph=0): return math.sin(math.tau * (n * t / CLIP + ph))      # n whole cycles per clip


# --- People --------------------------------------------------------------------------------------------------
LEG, STRIDE = .17, .34                     # metres at scale 1; stride is one full gait cycle


def person(name, at, s=1.0, coat="teal", legs="denim_dark", skin="skin", hat=None, hatc="brass", hair="hair", beard=None, apron=None, wide=1.0, skirt=False, scarf=None):
    """Chunky rigid puppet facing +X, about 0.66 m tall at scale 1."""
    B = Matrix.Translation(at) @ Matrix.Scale(s, 4); P = lambda x, y, z: tuple(B @ Vector((x, y, z)))
    R = bone(name, P(0, 0, 0), None, B); b = bone(name + "Body", P(0, .17, 0), name, B); h = bone(name + "Head", P(0, .42, 0), name + "Body", B)
    w = wide; k = dict(mat="Timber", strip="cloth")
    b.lathe([(.085, .0), (.118 * w, .05), (.112 * w, .15), (.075, .245), (.03, .27)], (0, .155, 0), 9, tint=coat, squash=(.92, 1.08), **k)
    if skirt: b.lathe([(.15 * w, 0), (.11 * w, .12), (.10 * w, .14)], (0, .055, 0), 9, tint=coat, **k)
    else: b.lathe([(.09, 0), (.119 * w, .05), (.12 * w, .075)], (0, .145, 0), 9, tint=legs, squash=(.93, 1.09), **k)
    b.ring(.122 * w, .026, .012, (0, .225, 0), 9, mat="Timber", strip="plain", tint="leather_dark")
    if apron: b.box((.02, .2, .15), (.112 * w, .235, 0), strip="cloth", tint=apron, bevel=.006)
    if scarf: b.lathe([(.075, 0), (.092, .025), (.07, .05)], (0, .385, 0), 8, tint=scarf, **k)
    h.lathe([(.0, -.02), (.07, .0), (.104, .055), (.106, .105), (.078, .16), (0, .185)], (0, .425, 0), 9, "Timber", "plain", skin)
    h.rock((.045, .04, .045), (.112, .495, 0), skin, n=8, mat="Timber", strip="plain")
    for z in (-.042, .042): h.box((.012, .028, .018), (.098, .528, z), "Timber", "plain", "ink", bevel=0)
    if hair: h.lathe([(.108, .035), (.116, .09), (.085, .165), (0, .195)], (-.018, .425, 0), 8, "Timber", "cloth", hair, caps=False)
    if beard: h.rock((.10, .13, .15), (.072, .448, 0), beard, n=12, mat="Timber", strip="cloth")
    if hat == "hard":
        h.lathe([(.15, 0), (.148, .014), (.112, .02), (.10, .07), (.055, .108), (0, .118)], (.01, .56, 0), 10, "Timber", "plain", hatc); h.cyl(.026, .03, (.118, .605, 0), n=6, mat="Timber", strip="plain", tint="cream", r=(0, 0, 90))
    elif hat == "straw": h.lathe([(.19, 0), (.185, .012), (.098, .022), (.09, .085), (0, .1)], (0, .565, 0), 10, "Timber", "cloth", hatc); h.ring(.101, .022, .008, (0, .6, 0), 9, mat="Timber", strip="cloth", tint="coral")
    elif hat == "cap": h.lathe([(.112, 0), (.118, .04), (0, .075)], (-.01, .565, 0), 9, "Timber", "cloth", hatc); h.box((.09, .014, .13), (.11, .575, 0), strip="cloth", tint=hatc, bevel=.004)
    elif hat == "top": h.lathe([(.15, 0), (.148, .014), (.088, .02), (.094, .15), (0, .155)], (0, .575, 0), 9, "Timber", "cloth", hatc); h.ring(.098, .025, .008, (0, .61, 0), 9, mat="Timber", strip="cloth", tint="butter")
    elif hat == "bun": h.rock((.10, .09, .10), (-.05, .635, 0), hair, n=9, mat="Timber", strip="cloth")
    for S, z in (("L", -.118 * w), ("R", .118 * w)):          # R is nearest the camera while facing +X
        a = bone(name + "Arm" + S, P(0, .375, z), name + "Body", B)
        a.lathe([(.026, -.15), (.04, -.13), (.044, -.02), (.02, .022)], (0, .375, z), 7, tint=coat, **k); a.rock((.062, .062, .06), (.004, .212, z), skin, n=8, mat="Timber", strip="plain")
        zl = .052 if S == "R" else -.052
        g = bone(name + "Leg" + S, P(0, LEG, zl), name, B)
        g.lathe([(.036, 0), (.044, .13)], (0, .04, zl), 7, tint=legs, **k); g.box((.125, .06, .075), (.022, .03, zl), strip="plain", tint="leather_dark", bevel=.018)
    return B


def pose(name, fn): BONES[name][3] = fn


def stand(name, yaw, seed=0.0, body=None, head=None, armL=None, armR=None):
    pose(name, lambda t: dict(rot=(0, yaw, 0)))
    pose(name + "Body", body or (lambda t: dict(loc=(0, .006 * wav(t, 8, seed), 0), rot=(1.5 * wav(t, 4, seed), 0, 1.5 * wav(t, 8, seed)))))
    pose(name + "Head", head or (lambda t: dict(rot=(0, 24 * math.sin(2.2 * wav(t, 1, seed)) * .8, 4 * wav(t, 4, seed)))))
    pose(name + "ArmL", armL or (lambda t: dict(rot=(-7, 0, 5 * wav(t, 8, seed)))))
    pose(name + "ArmR", armR or (lambda t: dict(rot=(7, 0, 5 * wav(t, 8, seed + .1)))))


def patrol(x0, x1, stride, start=0.0, turn=1.0, trips=1):
    """Back and forth along X. Returns f(t) -> x, yaw, gait phase, speed 0..1, turn progress. Stops only on neutral feet."""
    L = CLIP / trips; W = L / 2 - turn; n = max(1, round((x1 - x0) / (stride / 2))); dist = n * stride / 2; ramp = .5
    def run(q):       # trapezoid speed profile with smooth ends, 0..W -> 0..1
        v = 1 / (W - ramp)
        if q < ramp: return v * q * q / (2 * ramp), q / ramp
        if q > W - ramp: p = W - q; return 1 - v * p * p / (2 * ramp), p / ramp
        return v * (q - ramp / 2), 1
    def f(t):
        q = (t + start) % L
        if q < W: d, v = run(q); return x0 + dist * d, 0, dist * d / stride, v, 0
        if q < W + turn: k = (q - W) / turn; return x0 + dist, -180 * ease(k), n / 2, 0, k
        q -= W + turn
        if q < W: d, v = run(q); return x0 + dist * (1 - d), -180, dist * d / stride, v, 0
        k = (q - W) / turn; return x0, -180 + 180 * ease(k), n / 2, 0, k
    return f


def walker(name, home, s, path, arms="swing", bounce=.014, lean=3):
    """Legs hold the stance foot still on the ground: horizontal foot offset is a triangle wave of distance."""
    hx = home[0]
    def root(t): x, yaw, p, v, k = path(t); return dict(loc=(x - hx, 0, 0), rot=(0, yaw, 0))
    def leg(o):
        def g(t):
            x, yaw, p, v, k = path(t); q = (p + o) % 1; off = tri(q + .25)      # swing is centred on q 0, stance on q .5
            a = math.degrees(math.asin(max(-1, min(1, off * STRIDE / 4 / LEG)))); lift = .045 * max(0, math.cos(math.tau * q)) * v
            if k: lift = .03 * max(0, math.sin(math.tau * (k * 2 + o))); a = 0
            return dict(loc=(0, lift * s, 0), rot=(0, 0, a))
        return g
    def body(t): x, yaw, p, v, k = path(t); return dict(loc=(0, -bounce * s * v * abs(math.cos(math.tau * p)), 0), rot=(2.5 * v * math.sin(math.tau * p), 0, -lean * v))
    def arm(o, z):
        def g(t):
            x, yaw, p, v, k = path(t)
            if arms == "carry": return dict(rot=(0, 0, 78 + 2 * v * math.sin(2 * math.tau * p)))
            return dict(rot=(z * 8, 0, 32 * v * tri(p + o + .25)))
        return g
    pose(name, root); pose(name + "LegL", leg(0)); pose(name + "LegR", leg(.5)); pose(name + "Body", body)
    pose(name + "Head", lambda t: dict(rot=(0, 14 * wav(t, 2, .2), 3 * path(t)[3] + 3 * wav(t, 4))))
    pose(name + "ArmL", arm(.5, -1)); pose(name + "ArmR", arm(0, 1))


# Merchant behind the ore stall, waving customers over
at = (-2.32, .20, .05); person("Merchant", at, 1.0, "teal", hat="straw", hatc="butter", beard="grey", hair=None, apron="cream", wide=1.12)
def wave(t):
    q = t % 8; up = ease(q / .6) * (1 - ease((q - 3.4) / .6)); return dict(rot=(8 + up * (150 + 16 * math.sin(math.tau * 1.6 * q)), 0, 10 * up))
stand("Merchant", -90, .1, armR=wave, armL=lambda t: dict(rot=(-14, 0, 38 + 6 * wav(t, 4))))
D.box((.4, .16, .2), (-2.32, .1, .04), strip="planks", tint="timber_old", bevel=0)

# Blacksmith: hammer lands at every multiple of 1.6 s, matched by the spark emitter in atmosphere.gd
at = (2.10, .10, .43); B = person("Smith", at, 1.04, "leather", hat=None, hair="ink", beard="ink", skin="skin2", apron="leather_dark", wide=1.22)
n = BONES["SmithArmR"][2]; n.rod((.0, .212, .144), (.17, .212, .144), .011, 5, mat="Timber", strip="beam", tint="ochre"); n.box((.055, .11, .06), (.17, .212, .144), "Timber", "plain", "iron", bevel=.01)
def swing(t):
    q = (t % 1.6) / 1.6
    if q < .10: return 40 + 26 * math.sin(math.pi * q / .10) * .6
    if q < .72: return 40 + 120 * ease((q - .10) / .62)
    return 160 - 120 * ((q - .72) / .28) ** 2.2
stand("Smith", 180, .3, armR=lambda t: dict(rot=(0, 0, swing(t))), armL=lambda t: dict(rot=(-6, 0, 58)),
      body=lambda t: dict(rot=(0, 0, -4 - 9 * (1 - (swing(t) - 40) / 120))), head=lambda t: dict(rot=(0, 0, -12 + 4 * wav(t, 10))))

# Scientist beside the lab, swirling a glowing flask
at = (2.0, T - .02, -.56); person("Scientist", at, 1.0, "cream", legs="plum", hair="grey", hat="bun", skirt=True, wide=.95)
n = BONES["ScientistArmR"][2]; n.lathe([(.012, .06), (.012, .03), (.045, -.03), (.0, -.045)], (.0, .175, .118), 7, "Lamp", "glow", "glow")
n = BONES["ScientistHead"][2]
for z in (-.042, .042): n.ring(.032, .014, .008, (.112, .528, z), 7, mat="Timber", strip="plain", tint="brass", r=(0, 0, 90))
stand("Scientist", -60, .45, armR=lambda t: dict(rot=(20 * wav(t, 8), 0, 118 + 22 * wav(t, 2) + 5 * wav(t, 24))), armL=lambda t: dict(rot=(-30, 0, 40 + 10 * wav(t, 3))),
      head=lambda t: dict(rot=(0, 12 * wav(t, 1), 10 + 10 * wav(t, 2))))

# Museum visitor, hat in the air at the ammonite
at = (2.52, T + .02, -.42); person("Visitor", at, 1.0, "plum", legs="leather_dark", skin="skin3", hat="top", hatc="ink", hair="ink", scarf="butter", wide=.95)
n = BONES["VisitorArmL"][2]; n.box((.012, .15, .2), (.02, .2, -.10), "Timber", "cloth", "cream", bevel=0)
stand("Visitor", -20, .7, head=lambda t: dict(rot=(0, 28 + 26 * wav(t, 1), 16 + 6 * wav(t, 2))), armL=lambda t: dict(rot=(14, 0, 74 + 5 * wav(t, 4))),
      armR=lambda t: dict(rot=(6, 0, 12 + 120 * max(0, wav(t, 1)) ** 2 + 5 * wav(t, 8))))

# Porters. Front lane, lodge terrace, warehouse terrace
def porter(name, at, s, coat, x0, x1, start, load, **k):
    person(name, at, s, coat, **k); b = BONES[name + "Body"][2]
    if load == "crate": b.box((.17, .15, .2), (.21, .355, 0), strip="planks", tint="ochre", bevel=.01); [b.box((.18, .024, .21), (.21, y, 0), tint="ochre_dark", bevel=0) for y in (.295, .415)]
    else: b.rock((.17, .20, .26), (.20, .37, 0), "cloth_cream", n=14, mat="Timber", strip="cloth", chamfer=.015)
    walker(name, at, s, patrol(x0, x1, STRIDE * s, start), "carry")
porter("PorterA", (-.95, 0, 1.33), 1.04, "denim", -.9, 2.25, 0, "crate", hat="hard", hatc="brass", beard="beard", hair=None, wide=1.1)
porter("PorterB", (-2.85, T + .02, -.42), .98, "coral", -2.8, -1.42, 5, "sack", hat="cap", hatc="denim_dark", skin="skin2")
porter("PorterC", (3.3, T + .02, -.42), 1.0, "teal", 3.32, 4.72, 9, "crate", hat="hard", hatc="coral", skin="skin3", hair="ink")

# Sweeper at the front steps
at = (.62, 0, .96); person("Sweeper", at, .98, "rose", legs="plum", hair="hair", hat="bun", apron="cream", skirt=True)
n = BONES["SweeperBody"][2]; n.rod((.10, .46, .02), (.26, .06, .02), .011, 5, mat="Timber", strip="beam", tint="ochre"); n.lathe([(.05, 0), (.018, .1)], (.275, .0, .02), 6, "Timber", "cloth", "butter", r=(0, 0, 22))
stand("Sweeper", -155, .2, body=lambda t: dict(rot=(0, 20 * wav(t, 14), -5 + 3 * wav(t, 14, .25))), head=lambda t: dict(rot=(0, -14 * wav(t, 14), -8 + 6 * wav(t, 2))),
      armR=lambda t: dict(rot=(-10, 0, 62)), armL=lambda t: dict(rot=(16, 0, 78)))

# Child running with a balloon, dog chasing. Same path, the dog a beat behind.
CH = .68; at = (2.95, 0, 1.30); person("Child", at, CH, "butter", legs="teal", hair="beard", wide=.95)
kid = patrol(3.05, 4.55, STRIDE * CH, 2.0, .7, 2); walker("Child", at, CH, kid, "swing", .03, 7)
pose("ChildArmR", lambda t: dict(rot=(8, 0, 158 + 6 * wav(t, 8))))
TOY = bone("Balloon", (2.95, .42, 1.36)); TOY.rod((2.95, .42, 1.36), (2.95, .98, 1.36), .005, 3, mat="Timber", strip="plain", tint="cream"); TOY.lathe([(0, 0), (.05, .035), (.115, .14), (.105, .22), (0, .29)], (2.95, .97, 1.36), 9, "Timber", "plain", "coral")
def toy(t):
    x, yaw, *_ = kid(t); vx = (kid(t + .12)[0] - kid(t - .28)[0]) / .4; return dict(loc=(x - 2.95 - .02 * math.cos(math.radians(yaw)), .03 * wav(t, 12), 0), rot=(4 * wav(t, 3), 0, vx * 26 + 5 * wav(t, 5)))
pose("Balloon", toy)

def dog(name, at, s, tint):
    B = Matrix.Translation(at) @ Matrix.Scale(s, 4); P = lambda x, y, z: tuple(B @ Vector((x, y, z)))
    bone(name, P(0, 0, 0), None, B); b = bone(name + "Body", P(0, .14, 0), name, B); h = bone(name + "Head", P(.13, .21, 0), name + "Body", B); tl = bone(name + "Tail", P(-.14, .2, 0), name + "Body", B)
    b.lathe([(0, -.16), (.062, -.13), (.07, 0), (.078, .11), (0, .17)], (0, .17, 0), 8, "Timber", "cloth", tint, r=(0, 0, -90)); b.ring(.07, .02, .008, (.12, .19, 0), 8, mat="Timber", strip="cloth", tint="coral", r=(0, 0, -70))
    h.rock((.13, .12, .12), (.18, .27, 0), tint, n=12, mat="Timber", strip="cloth"); h.box((.08, .05, .06), (.25, .25, 0), strip="cloth", tint="cream", bevel=.015); h.box((.025, .025, .03), (.292, .265, 0), strip="plain", tint="ink", bevel=0)
    for z in (-.055, .055): h.box((.035, .09, .02), (.155, .29, z * 1.15), strip="cloth", tint="leather_dark", bevel=0, r=(z * 300, 0, 0)); h.box((.01, .018, .014), (.235, .292, z * .6), strip="plain", tint="ink", bevel=0)
    tl.rod((-.14, .2, 0), (-.23, .30, 0), .02, 5, r2=.01, mat="Timber", strip="cloth", tint=tint)
    for i, (x, z) in enumerate(((.10, -.04), (-.10, .04), (.10, .04), (-.10, -.04))): bone(f"{name}Leg{i}", P(x, .13, z), name, B).lathe([(.02, 0), (.026, .13)], (x, 0, z), 5, "Timber", "cloth", tint)
DS, DG = .92, .26; at = (2.6, 0, 1.42); dog("Dog", at, DS, "ochre"); chase = patrol(2.72, 3.95, DG * DS, 1.35, .9, 2)
def dleg(o):
    def g(t):
        x, yaw, p, v, k = chase(t); q = (p + o) % 1; a = math.degrees(math.asin(tri(q + .25) * DG / 4 / .13)); return dict(loc=(0, .03 * max(0, math.cos(math.tau * q)) * v, 0), rot=(0, 0, a))
    return g
pose("Dog", lambda t: dict(loc=(chase(t)[0] - 2.6, 0, 0), rot=(0, chase(t)[1], 0)))
pose("DogBody", lambda t: dict(loc=(0, .016 * chase(t)[3] * abs(math.sin(math.tau * chase(t)[2])), 0), rot=(0, 0, 4 * chase(t)[3] * math.sin(2 * math.tau * chase(t)[2]))))
pose("DogHead", lambda t: dict(rot=(0, 10 * wav(t, 3), 8 + 6 * wav(t, 8)))); pose("DogTail", lambda t: dict(rot=(34 * wav(t, 40), 0, 0)))
for i in range(4): pose(f"DogLeg{i}", dleg(0 if i < 2 else .5))

# Cat on the lodge ridge
c = (-2.66, 2.70, -.98); B = Matrix.Translation(c) @ Matrix.Scale(.95, 4); P = lambda x, y, z: tuple(B @ Vector((x, y, z)))
n = bone("Cat", P(0, 0, 0), None, B); n.lathe([(.085, 0), (.09, .05), (.05, .17), (0, .2)], (0, 0, 0), 8, "Timber", "cloth", "ink"); n.box((.04, .1, .03), (.06, .05, .03), strip="cloth", tint="cream", bevel=0)
h = bone("CatHead", P(.02, .19, 0), "Cat", B); h.rock((.11, .10, .115), (.03, .22, 0), "ink", n=12, mat="Timber", strip="cloth")
for z in (-.035, .035): h.lathe([(.024, 0), (0, .05)], (.02, .255, z), 4, "Timber", "cloth", "ink"); h.box((.012, .02, .018), (.082, .232, z * .75), "Lamp", "glow", "glow", bevel=0)
tl = bone("CatTail", P(-.06, .03, .04), "Cat", B); pts = [(-.06, .03, .04), (-.13, .0, .08), (-.16, -.09, .11), (-.13, -.17, .13)]
for a, b_ in zip(pts, pts[1:]): tl.rod(a, b_, .02, 5, mat="Timber", strip="cloth", tint="ink")
pose("Cat", lambda t: dict(rot=(0, -50, 0))); pose("CatHead", lambda t: dict(rot=(0, 34 * math.sin(2 * wav(t, 1, .3)), 5 * wav(t, 2))))
pose("CatTail", lambda t: dict(rot=(0, 0, 24 * wav(t, 6) + 12 * wav(t, 10))))

# --- Birds ------------------------------------------------------------------------------------------------------
def bird(name, at, s, tint):
    B = Matrix.Translation(at) @ Matrix.Scale(s, 4); P = lambda x, y, z: tuple(B @ Vector((x, y, z)))
    b = bone(name, P(0, 0, 0), None, B); b.lathe([(0, -.13), (.03, -.05), (.035, .03), (0, .12)], (0, 0, 0), 5, "Timber", "plain", tint, r=(0, 0, -90)); b.poly([(-.10, 0, 0), (-.2, .01, .045), (-.2, .01, -.045), (-.1, -.012, 0)], [(0, 1, 2), (3, 2, 1)], "Timber", "plain", tint)
    for S, z in (("L", -1), ("R", 1)):
        w = bone(name + "Wing" + S, P(0, .015, z * .02), name, B); v = [(.06, .015, z * .02), (-.07, .015, z * .02), (.02, .015, z * .15), (-.06, .015, z * .24)]; v += [(a, y - .012, c_) for a, y, c_ in v]
        w.poly(v, [(0, 1, 2), (1, 3, 2), (6, 5, 4), (6, 7, 5)], "Timber", "plain", tint)
for i in range(6):
    s = rnd.uniform(.85, 1.1); home = (.2 * i, 3.6, -2.6); bird(f"Bird{i}", home, s, ("ink", "denim_dark")[i % 2]); ph = i * .045 + (i % 2) * .02; rr = 1 + .10 * (i % 3); dy = .13 * ((i * 2) % 5) - .2
    def fly(t, ph=ph, rr=rr, dy=dy, home=home):
        a = math.tau * (t / CLIP + ph); x = -1.7 + 2.5 * rr * math.cos(a); z = -2.9 + 1.2 * math.sin(a); y = 4.0 + dy + .28 * math.sin(2 * a + 1)
        yaw = math.degrees(math.atan2(-1.2 * math.cos(a), -2.5 * rr * math.sin(a))); return dict(loc=(x - home[0], y - home[1], z - home[2]), rot=(-20, yaw, 0))
    pose(f"Bird{i}", fly)
    for S, z in (("L", 1), ("R", -1)):
        def flap(t, z=z, i=i): g = .5 + .5 * wav(t, 2, i * .09); return dict(rot=(z * (12 + (16 + 34 * ease(g * 1.6)) * wav(t, 40, i * .17)), 0, 0))
        pose(f"Bird{i}Wing{S}", flap)
for i, (x, y, z) in enumerate(((-4.62, 3.115, .55), (-3.34, 3.115, .60), (-3.60, 3.115, .62), (.62, 3.60, -.62))):    # headframe deck and hall chimney
    B = Matrix.Translation((x, y, z)); b = bone(f"Perch{i}", (x, y, z), None, B); c_ = ("sky", "coral", "sky", "cream")[i]
    b.rock((.15, .12, .12), (0, .065, 0), c_, n=12, mat="Timber", strip="plain"); b.rock((.085, .08, .085), (.06, .13, 0), c_, n=10, mat="Timber", strip="plain")
    b.lathe([(.018, 0), (0, .045)], (.10, .128, 0), 4, "Timber", "plain", "pumpkin", r=(0, 0, -90)); b.box((.11, .014, .05), (-.11, .075, 0), strip="plain", tint="denim_dark", r=(0, 0, -18), bevel=0)
    for z_ in (-.03, .03): b.box((.012, .016, .01), (.09, .142, z_), strip="plain", tint="ink", bevel=0)
    d0 = (-30, 200, -50, 215)[i]
    def hop(t, i=i, d0=d0):
        q = (t + i * 2.3) % 8; h_ = .085 * max(0, math.sin(math.pi * q / .35)) if q < .35 else (.055 * max(0, math.sin(math.pi * (q - .5) / .3)) if .5 < q < .8 else 0)
        turn = 38 * (ease(q / .35) - ease((q - 4) / .35)); return dict(loc=(0, h_, 0), rot=(0, d0 + turn, -30 * max(0, math.sin(math.tau * (q - 2) * 1.5)) if 2 < q < 3.33 else 0))
    pose(f"Perch{i}", hop)

# --- Hot air balloon behind the roofs --------------------------------------------------------------------------------
c = (1.72, 2.62, -5.6); A = bone("Aerostat", (c[0], c[1] + .1, c[2])); cols = [PAL[k] for k in ("coral", "cream", "coral", "butter")]
def gore(p, n): a = (math.degrees(math.atan2(p.z - c[2], p.x - c[0])) + 360) % 360; q = cols[int(a // 30) % 4]; b = .72 + .3 * max(0, min(1, (p.y - c[1]) / .8)); return tuple(min(1, v * b) for v in q)
A.lathe([(.07, 0), (.13, .08), (.30, .28), (.40, .50), (.38, .70), (.24, .86), (0, .92)], c, 12, "Timber", "cloth", "coral", tintfn=gore, caps=False)
A.lathe([(.405, .47), (.412, .50), (.405, .53)], c, 12, "Timber", "plain", "teal", caps=False)
A.box((.16, .13, .16), (c[0], c[1] - .26, c[2]), strip="planks", tint="ochre_dark", bevel=.015); A.rock((.07, .1, .07), (c[0], c[1] - .03, c[2]), "glow", n=8, mat="Lamp", strip="glow")
for x in (-.07, .07):
    for z in (-.07, .07): A.rod((c[0] + x, c[1] - .2, c[2] + z), (c[0] + x * .95, c[1] + .02, c[2] + z * .95), .006, 3, mat="Timber", strip="plain", tint="rope")
pose("Aerostat", lambda t: dict(loc=(.42 * wav(t, 1), .07 * wav(t, 2, .1), 0), rot=(0, 0, -3.5 * wav(t, 1, .25))))

# --- String lights and bunting ---------------------------------------------------------------------------------------------
BULBS = []
def swag(a, b, sag, n, kind):
    a, b = Vector(a), Vector(b); P = lambda q: a.lerp(b, q) - Vector((0, sag * 4 * q * (1 - q), 0)); K = max(6, n // 2)
    for i in range(K): D.rod(P(i / K), P((i + 1) / K), .008, 3, mat="Timber", strip="plain", tint="rope", caps=False)
    for i in range(n):
        p = P((i + .5) / n)
        if kind == "bulb": D.lathe([(.014, 0), (.034, -.045), (0, -.085)], p, 5, "Lamp", "glow", "glow", caps=False); BULBS.append((round(p.x, 2), round(p.y - .045, 2), round(p.z, 2)))
        else:
            w = (b - a).normalized() * .062; t_ = ("coral", "butter", "teal", "cream", "plum")[i % 5]; f = Vector((0, 0, .004)); lo = p - Vector((0, .15, 0))
            D.poly([p - w + f, p + w + f, lo + f, p - w - f, p + w - f, lo - f], [(0, 2, 1), (3, 4, 5)], "Timber", "cloth", t_, smooth=False)
swag((-3.12, 2.42, .74), (-1.32, 2.28, .72), .30, 7, "bulb"); swag((.92, 2.28, .72), (2.84, 2.62, .02), .34, 8, "bulb"); swag((3.12, 2.62, .02), (4.80, 2.42, -.30), .26, 7, "bulb")
swag((-3.16, 3.05, .70), (-1.08, 3.38, -.38), .26, 11, "bunting"); swag((-.38, 3.42, -.40), (1.30, 2.98, -.80), .26, 9, "bunting")

# --- Flags with the crossed-pick crest --------------------------------------------------------------------------------------------
def crest(a, b, c_, d, field, mark, nu, nv, hang=False):
    """Vertex-painted cloth: one bold pickaxe and a darker hem. hang=True when u runs down a banner."""
    F, M, E = PAL[field], PAL[mark], tuple(v * .5 for v in PAL[field]); k = len(D.parts); sheet(D, a, b, c_, d, field, "Flag", nu, nv)
    me = D.parts[k].data; col = me.color_attributes["Col"].data
    for f in me.polygons:
        i, j = f.index // nv, f.index % nv; x = (i + .5) / nu * 2 - 1; y = (j + .5) / nv * 2 - 1
        ax, ay = (y * 1.0, -x * 1.9 + .1) if hang else (x * 1.75, y)
        on = (abs(ax) < .13 and -.75 < ay < .5) or (abs(ax) < .85 and abs(ay - (.52 - .62 * ax * ax)) < .17)
        edge = (i == nu - 1) if hang else (j in (0, nv - 1) or i == nu - 1)
        for li in f.loop_indices: col[li].color = (*(M if on else E if edge else F), 1)
def pole(x, y0, y1, z): D.rod((x, y0, z), (x, y1, z), .016, 5, mat="Timber", strip="beam", tint="ochre_dark"); D.rock((.055, .055, .055), (x, y1 + .02, z), "butter", n=8, mat="Timber", strip="plain")
pole(-3.98, 3.80, 4.52, -.30); crest((-3.97, 4.12, -.3), (-3.33, 4.10, -.3), (-3.33, 4.47, -.3), (-3.97, 4.49, -.3), "coral", "cream", 22, 12)
pole(-.84, 3.90, 4.36, -.70); crest((-.83, 4.12, -.7), (-.45, 4.18, -.7), (-.45, 4.24, -.7), (-.83, 4.34, -.7), "butter", "coral", 8, 3)
pole(4.12, 2.66, 3.26, -.60); crest((4.13, 2.94, -.6), (4.62, 2.92, -.6), (4.62, 3.21, -.6), (4.13, 3.23, -.6), "teal", "butter", 20, 11)
# long banners on the headframe crossbeam; hung from the top edge, so u runs downward
for x, f in ((-4.55, "plum"), (-3.42, "plum")):
    crest((x + .13, 2.94, .76), (x + .13, 2.28, .80), (x - .13, 2.28, .80), (x - .13, 2.94, .76), f, "butter", 17, 7, True)

# --- Shop sign swinging over the steps --------------------------------------------------------------------------------------------------
D.rod((.86, 1.36, .50), (1.20, 1.36, .50), .014, 5, mat="Timber", strip="plain", tint="iron_dark"); D.rod((.86, 1.20, .50), (1.04, 1.36, .50), .010, 4, mat="Timber", strip="plain", tint="iron_dark")
S = bone("Sign", (1.05, 1.36, .50))
for x in (.96, 1.14): S.rod((x, 1.36, .5), (x, 1.27, .5), .005, 3, mat="Timber", strip="plain", tint="iron_dark")
S.extrude([(-.14, .07), (.14, .07), (.14, -.04), (0, -.12), (-.14, -.04)], .03, (1.05, 1.20, .5), strip="planks", tint="plum", bevel=.008)
for a in (-42, 42): S.box((.02, .17, .01), (1.05, 1.195, .52), strip="plain", tint="butter", r=(0, 0, a), bevel=0)
S.box((.12, .022, .012), (1.05, 1.245, .522), strip="plain", tint="cream", bevel=0)
pose("Sign", lambda t: dict(rot=(0, 0, 9 * wav(t, 6) * (.7 + .3 * wav(t, 1)))))

# --- Laundry over the stair gap, from the hall to the lab -----------------------------------------------------------------------------------
for i, (x, c_, w, h_) in enumerate(((.96, "cream", .11, .20), (1.10, "rose", .10, .16))):
    sheet(D, (x + w / 2, 1.99, -.55), (x + w / 2, 1.99 - h_, -.53), (x - w / 2, 1.99 - h_, -.53), (x - w / 2, 1.99, -.55), c_, "Flag", 4, 2)
D.rod((.80, 2.02, -.55), (1.22, 2.0, -.62), .005, 3, mat="Timber", strip="plain", tint="cream")

# --- Flowers, vines, harvest -------------------------------------------------------------------------------------------------------------------
def blooms(x, y, z, w, k, cols=("coral", "rose", "butter", "cream")):
    for i in range(k):
        px = x - w / 2 + w * (i + .5) / k; s = rnd.uniform(.05, .072)
        D.rock((s * 1.3, s, s), (px, y + rnd.uniform(-.005, .02), z + rnd.uniform(-.01, .02)), "leafy", n=6, mat="Timber", strip="plain"); D.rock((s * .85, s * .8, s * .8), (px + rnd.uniform(-.015, .015), y + .04 + rnd.uniform(-.01, .02), z + .025), rnd.choice(cols), n=6, mat="Timber", strip="plain")
def planter(x, y, z, w, k): D.box((w, .065, .075), (x, y, z), strip="planks", tint="ochre_dark", bevel=.008); blooms(x, y + .045, z + .01, w, k)
for x, w in ((-.90, .32), (-.22, .46), (.46, .32)): planter(x, 1.665, .645, w, 4 if w < .4 else 6)
for x in (-.89, .45): planter(x, .73, .585, .34, 4)
for x in (-2.58, -1.78): planter(x, T + .33, -.56, .28, 3)
for x in (-.70, .26): D.lathe([(0, -.07), (.06, -.03), (.07, .02)], (x, .84, .80), 7, "Timber", "cloth", "ochre_dark", caps=False); blooms(x, .875, .80, .13, 3); D.rod((x, .87, .8), (x, 1.03, .8), .005, 3, mat="Timber", strip="plain", tint="rope")
for i in range(46):                                             # ivy climbing the hall's left corner
    q = i / 45; y = .30 + 1.95 * q; x = -1.18 + .10 * math.sin(q * 9) + rnd.uniform(-.09, .09) * (1.2 - q); s = rnd.uniform(.045, .075); z = .52 if y < 1.38 else .60
    D.poly([(0, s, 0), (-s * .8, .1 * s, .012), (0, -s, .02), (s * .8, .1 * s, .012)], [(0, 1, 2), (0, 2, 3)], "Timber", "plain", ("leafy", "leaf", "grass_dark")[i % 3], at=(x, y, z + rnd.uniform(0, .03)), r=(rnd.uniform(-25, 10), rnd.uniform(-25, 25), rnd.uniform(-50, 50)), smooth=False)
def pumpkin(x, y, z, s): D.lathe([(.35 * s, 0), (.95 * s, .25 * s), (1.0 * s, .75 * s), (.55 * s, 1.25 * s), (.12 * s, 1.15 * s)], (x, y, z), 8, "Timber", "cloth", "pumpkin"); D.rod((x, y + 1.15 * s, z), (x + .15 * s, y + 1.65 * s, z), .12 * s, 4, mat="Timber", strip="plain", tint="leaf_dark")
for p in ((-1.60, 0, .74, .085), (-1.44, 0, .80, .062), (.36, .08, 1.04, .055), (-.80, .0, .98, .07), (4.62, T, -.52, .07), (-2.92, .27, .50, .05)): pumpkin(*p)


# --- Build -----------------------------------------------------------------------------------------------------------------------------------------
def join(name, parts, groups=None):
    bm = bmesh.new(); mats = []; me = bpy.data.meshes.new(name); lay = bm.verts.layers.deform.verify()
    for p, gi in parts:
        m = p.data.materials[0]
        if m not in mats: mats.append(m)
        t = p.data.copy()
        for f in t.polygons: f.material_index = mats.index(m)
        k = len(bm.verts); bm.from_mesh(t); bm.verts.ensure_lookup_table(); bpy.data.meshes.remove(t)
        if groups:
            for v in bm.verts[k:]: v[lay][gi] = 1
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    me.color_attributes.active_color_name = "Col"; me.color_attributes.render_color_index = 0; o = bpy.data.objects.new(name, me)
    for g in groups or (): o.vertex_groups.new(name=g)
    return o


sc = bpy.context.scene; exp = bpy.data.collections.new("EXPORT"); sc.collection.children.link(exp)
for nd in Node.all:                        # editable parts, one collection per moving piece
    col = bpy.data.collections.new(nd.name); sc.collection.children.link(col)
    for p in nd.parts: col.objects.link(p)
root = bpy.data.objects.new("Life", None); exp.objects.link(root)
names = list(BONES); arm = bpy.data.objects.new("LifeRig", bpy.data.armatures.new("LifeRig")); exp.objects.link(arm); arm.parent = root
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
for nme in names:
    piv, par, *_ = BONES[nme]; e = arm.data.edit_bones.new(nme); e.head = (C @ piv.to_4d()).to_3d(); e.tail = e.head + Vector((0, .06, 0))
    if par: e.parent = arm.data.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT")
folk = join("Townsfolk", [(p, i) for i, nme in enumerate(names) for p in BONES[nme][2].parts], names); dress = join("Dressing", [(p, 0) for p in D.parts])
for o in (folk, dress): exp.objects.link(o)
bpy.context.view_layer.update(); bake_ao([dress], dist=.35); bake_ao([folk], dist=.18, strength=.7)
dress.parent = root; folk.parent = arm
for o in (folk, dress): w = o.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL"); w.keep_sharp = True
folk.modifiers.new("Armature", "ARMATURE").object = arm

N = int(CLIP * RATE); act = bpy.data.actions.new("Life"); arm.animation_data_create().action = act
Ci = C.inverted()
for nme in names:
    fn = BONES[nme][3]; pb = arm.pose.bones[nme]; pb.rotation_mode = "QUATERNION"
    if not fn: continue
    R = arm.data.bones[nme].matrix_local.to_3x3(); Ri = R.inverted(); Q, V, prev = [], [], None
    for f in range(N + 1):
        d = fn((f % N) / RATE); rx, ry, rz = d.get("rot", (0, 0, 0)); l = (C @ Vector(d.get("loc", (0, 0, 0))).to_4d()).to_3d()
        M = rot((0, ry, 0)) @ rot((rx, 0, 0)) @ rot((0, 0, rz)); q = (Ri @ (C @ M @ Ci).to_3x3() @ R).to_quaternion()
        if prev and prev.dot(q) < 0: q.negate()
        prev = q; Q.append(q); V.append(Ri @ l)
    for path, data, k in (("rotation_quaternion", Q, 4), ("location", V, 3)):
        if all((data[0] - v).magnitude < 1e-5 if k == 3 else data[0].rotation_difference(v).angle < 1e-4 for v in data) and k == 3 and data[0].length < 1e-5: continue
        for i in range(k):
            fc = act.fcurve_ensure_for_datablock(arm, f'pose.bones["{nme}"].{path}', index=i); fc.keyframe_points.add(N + 1)
            fc.keyframe_points.foreach_set("co", [c_ for f in range(N + 1) for c_ in (f, data[f][i])]); fc.keyframe_points.foreach_set("interpolation", [1] * (N + 1)); fc.update()
push(arm, "Life", act)
print("BONES", len(names)); print("BULBS", BULBS)
os.makedirs(BLEND, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{BLEND}/life.blend", compress=True)
bpy.ops.object.select_all(action="DESELECT")
for o in (root, arm, folk, dress): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f"{RUNTIME}/life.glb", export_format="GLB", use_selection=True, export_apply=True, export_tangents=False,   # Godot rebuilds tangents
    export_vertex_color="ACTIVE", export_image_format="NONE", export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=True)
patch(f"{RUNTIME}/life.glb")
