"""Excavation machinery, working face toward +X: 1 crawler steam shovel, 2 the Mole tunnel borer.

python3 build_excavator.py [1 | 2]   (default: both, one process each) -> machine_excavator<tier>.glb
Clips: Idle, Work (one full dig), Move (tracks turning in place; the matching ground speed is printed).
"""
import subprocess
from build_vent import *

X_ = Vector((1, 0, 0))
def turn(o, clip, frames, axis, turns, loc=None):
    """Spin about any axis through the node pivot."""
    axis = Vector(axis).normalized()
    key_loop(o, clip, frames, lambda t: dict(loc=tuple(loc(t)) if loc else (0, 0, 0), rot=[math.degrees(a) for a in Matrix.Rotation(TAU * turns * t, 4, axis).to_euler("XYZ")]))


class Crawler:
    """Pair of caterpillar tracks from four nodes. Plate pitch equals the sprocket arc between plates, so one pitch per loop is seamless."""
    def __init__(self, N, xb, plates, R, m, z, w, frame="iron_dark", hub="red", trim="brass"):
        self.p = TAU * R / m; self.xa, self.xb, self.m = xb - plates * self.p, xb, m; cy = self.cy = R + .012; th = .034; L = self.p * .86
        def plate(n, at, r):
            for s in (-1, 1):
                with at_base(n, T(at[0], at[1], s * z, r=(0, 0, r))): n.box((L, th, w), (0, -th / 2, 0), "Iron", "steel", "iron", bevel=0); n.box((L * .28, .022, w * .94), (0, .004, 0), "Iron", "steel", "iron_dark", bevel=0)
        self.T, self.B = Node("TrackTop", (self.xa, cy, 0), N), Node("TrackBottom", (self.xa, cy, 0), N); self.W = [Node("SprocketRear", (self.xa, cy, 0), N), Node("SprocketFront", (xb, cy, 0), N)]
        for i in range(plates): plate(self.T, (self.xa + (i + .5) * self.p, cy + R, 0), 0); plate(self.B, (self.xa + (i + .5) * self.p, cy - R, 0), 180)
        for n in self.W:
            x = n.pivot.x
            for i in range(m): a = 360 * (i + .5) / m; q = polar((x, cy, 0), R, a); plate(n, q, a - 90)
            for s in (-1, 1):
                n.cyl(R - .045, w * .9, (x, cy, s * z), n=12 if s > 0 else 8, tint=frame, strip="plate", r=(90, 0, 0)); n.cyl(R * .55, w * 1.06, (x, cy, s * z), n=8, tint=hub, strip="plate", r=(90, 0, 0), bevel=.012 if s > 0 else 0); n.cyl(R * .2, w * 1.16, (x, cy, s * z), n=6, tint=trim, r=(90, 0, 0))
                for k in range(5 if s > 0 else 0): q = polar((x, cy, s * (z + w * .53)), R * .40, 72 * k); n.cyl(.014, .016, q, n=5, tint=trim, r=(90, 0, 0))
        mid = (self.xa + xb) / 2; span = xb - self.xa
        for s in (-1, 1):       # side frame with road wheels covers the inside of the loop
            N.box((span - R * .9, R * 1.05, w * .9), (mid, cy, s * z), "Iron", "plate", frame, bevel=.015); k = max(2, int(span / .27))
            for i in range(k if s > 0 else 0): x = mid + (i - (k - 1) / 2) * span / (k + .6); N.cyl(R * .36, w * 1.02, (x, cy - R * .36, s * z), n=10, tint="iron", r=(90, 0, 0)); N.cyl(R * .14, w * 1.1, (x, cy - R * .36, s * z), n=6, tint=trim, r=(90, 0, 0))
            N.box((span - R * .8, .05, w * 1.02), (mid, cy + R * .42, s * z), "Iron", "steel", hub, bevel=.01)
    def nodes(self): return [self.T.name, self.B.name] + [n.name for n in self.W]
    def drive(self, o, clip, frames):
        move(o[self.T.name], clip, frames, lambda t: dict(loc=(self.p * t, 0, 0))); move(o[self.B.name], clip, frames, lambda t: dict(loc=(-self.p * t, 0, 0)))
        for n in self.W: move(o[n.name], clip, frames, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -360 / self.m * t)))
        print(f"MOVE speed {self.p * FPS / frames:.3f} m/s toward +X, {frames / FPS:.2f} s loop")


def drop(q): return max(0., min(1., q))


# ------------------------------------------------------------------------------------------------ tier 1
def excavator1():
    """Crawler steam shovel: crowds the dipper into the face, hoists, swings toward the camera and drops its load through the bucket floor."""
    start(71)
    N = Node("Excavator"); TT = Vector((-.55, .47, 0)); H = Node("House", TT, N)
    CR = Crawler(N, -.06, 6, .20, 8, .50, .27)
    N.box((.86, .17, .78), (-.53, .30, 0), "Iron", "plate", "iron_dark", bevel=.02); N.cyl(.36, .10, (TT.x, .42, 0), n=20, tint="copper", strip="plate"); N.ring(.40, .05, .05, (TT.x, .455, 0), 24, tint="iron")
    # ---- house
    H.box((1.50, .09, 1.06), (-.66, .53, 0), tint="ochre_dark", strip="planks", bevel=.015)
    for s in (-1, 1): H.box((1.54, .11, .06), (-.66, .53, s * .53), "Iron", "plate", "red", bevel=.012); rivets(H, (-1.36, .53, s * .565), (.04, .53, s * .565), 9, .015)
    H.box((.06, .11, 1.1), (.10, .53, 0), "Iron", "plate", "red", bevel=.012, axis=2); H.box((.24, .20, .92), (-1.34, .67, 0), "Iron", "plate", "iron_dark", bevel=.03, axis=2)   # counterweight
    # boiler, firebox and tall stack at the back
    bx = -1.10; H.lathe([(.25, .57), (.25, .82), (.23, .84), (.23, 1.36), (.17, 1.50), (.09, 1.55)], (bx, 0, -.05), 14, tint="copper", strip="plate")
    for y in (.86, 1.10, 1.34): H.ring(.243, .045, .018, (bx, y, -.05), 14, tint="brass")
    H.rod((bx, 1.52, -.05), (bx, 2.12, -.05), .075, 10, tint="iron_dark"); H.lathe([(.075, 0), (.14, .09), (.15, .15), (.11, .19), (.09, .19)], (bx, 2.08, -.05), 12, tint="red", strip="plate"); H.ring(.09, .04, .02, (bx, 1.80, -.05), 10, tint="brass")
    H.box((.19, .15, .03), (bx, .72, .205), "Iron", "plate", "iron_dark", bevel=.01); H.box((.13, .09, .012), (bx, .72, .224), "Crystal", "glow", "white", bevel=0)
    for i in range(3): H.box((.012, .10, .016), (bx - .035 + .035 * i, .72, .231), "Iron", "steel", "iron_dark", bevel=0)
    gauge(H, (bx, 1.22, .19), .06); H.cyl(.03, .10, (bx + .14, 1.50, -.05), n=8, tint="brass"); H.rock((.07, .06, .07), (bx + .14, 1.57, -.05), "brass", n=12, mat="Iron", strip="steel")
    Marker("Smoke", (bx, 2.28, -.05), H)
    # driver's cab: plank walls, lit arch window, curved tin roof
    c0, c1, cz = -.80, -.24, .33
    H.box((c1 - c0, .50, 2 * cz), ((c0 + c1) / 2, .82, 0), strip="planks", tint="roof_teal", bevel=.012)
    for x in (c0, c1):
        for z in (-cz, cz): H.box((.065, .98, .065), (x, 1.06, z), tint="ochre", bevel=.01, axis=1)
    H.box((c1 - c0 - .04, .44, .02), ((c0 + c1) / 2, 1.28, -cz), strip="planks", tint="ochre_dark", bevel=0); H.box((c1 - c0 + .1, .05, 2 * cz + .1), ((c0 + c1) / 2, 1.08, 0), tint="ochre", bevel=.01)
    H.box((.02, .42, 2 * cz - .05), (c0 + .01, 1.30, 0), strip="planks", tint="ochre_dark", bevel=0)
    H.rod((-.52, 1.08, .12), (-.46, 1.27, .16), .012, 5, tint="steel"); H.rock((.045,) * 3, (-.46, 1.28, .16), "red", n=10, mat="Timber", strip="plain"); H.rod((-.44, 1.08, .08), (-.40, 1.24, .12), .012, 5, tint="steel"); H.rock((.045,) * 3, (-.40, 1.25, .12), "brass", n=10, mat="Timber", strip="plain")
    prof = [(-.40 + .80 * i / 6, .085 * math.sin(math.pi * i / 6)) for i in range(7)]; pts = [(x, y) for x, y in prof] + [(x, y - .045) for x, y in reversed(prof)]
    H.extrude(pts, 2 * cz + .24, ((c0 + c1) / 2, 1.575, 0), "Iron", "plate", "red", sharp=30, label="roof"); H.box((.82, .035, .03), ((c0 + c1) / 2, 1.555, cz + .115), "Iron", "steel", "brass", bevel=.006)
    LT = Node("Lantern", (-.52, 1.55, cz - .02), H); lantern(LT, (-.52, 1.40, cz - .02), .95, .04); Marker("Lamp", (-.52, 1.40, cz), LT)
    # hoist engine on the running board: cylinder, piston, crank gear, pinion and rope drum
    G = Vector((-.40, .83, 0)); gz = .455; GR = Node("CrankGear", (G.x, G.y, gz), H); PN = Node("Pinion", (-.155, .725, gz), H); CX = Node("Piston", (0, 0, gz + .05), H); CN = Node("ConRod", (0, 0, gz + .07), H); r_, L_ = .085, .30
    def cpin(a): return polar((G.x, G.y, 0), r_, a)
    def slide(a): d = rod_angle(math.radians(180 - a), r_, L_, False)[0]; return Vector((G.x - d, G.y, 0))
    GR.gear(.20, .04, (G.x, G.y, gz), 16, "copper", spokes=5); q = cpin(40); GR.rod((q.x, q.y, gz), (q.x, q.y, gz + .10), .018, 6, tint="brass"); H.rod((G.x, G.y, .30), (G.x, G.y, gz), .03, 6, tint="iron_dark")
    PN.gear(.082, .04, (-.155, .725, gz), 7, "brass"); H.rod((-.155, .725, .1), (-.155, .725, gz), .022, 6, tint="iron_dark")
    a, b = slide(40), cpin(40); CN.pivot = Vector((a.x, a.y, gz + .07)); CX.pivot = CN.pivot.copy(); CN.rod((a.x, a.y, gz + .07), (b.x, b.y, gz + .07), .016, 6, tint="steel")
    for q in (a, b): CN.cyl(.03, .03, (q.x, q.y, gz + .07), n=7, tint="steel", r=(90, 0, 0))
    CX.rod((a.x - .22, a.y, gz + .04), (a.x, a.y, gz + .04), .014, 6, tint="steel"); CX.box((.05, .07, .05), (a.x, a.y, gz + .04), "Iron", "plate", "brass", bevel=.008)
    H.rod((-1.13, G.y, gz + .04), (-.86, G.y, gz + .04), .068, 10, tint="mint", strip="plate")
    for x in (-1.12, -.87): H.rod((x - .015, G.y, gz + .04), (x + .015, G.y, gz + .04), .082, 10, tint="brass")
    H.box((.24, .20, .12), (-1.0, .67, gz + .03), "Iron", "plate", "iron_dark", bevel=.012)
    for y in (.045, -.045): H.box((.30, .014, .03), (-.72, G.y + y, gz + .04), "Iron", "steel", "iron", bevel=0)
    # ---- boom, gantry and sheave
    F, HD, S = Vector((.02, .68, 0)), Vector((.80, 1.96, 0)), Vector((.41, 1.32, 0)); bd = (HD - F).normalized(); bn = Vector((-bd.y, bd.x, 0))
    for s in (-1, 1):
        H.beam((F.x, F.y, s * .125), (HD.x, HD.y, s * .10), .11, .055, tint="ochre", bevel=.012)
        for t in (.06, .33, .67, .95): p = F.lerp(HD, t); H.beam((p - bd * .03 + Vector((0, 0, s * .118))), (p + bd * .03 + Vector((0, 0, s * .118))), .125, .075, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
        H.box((.16, .22, .05), (F.x, F.y - .04, s * .19), "Iron", "plate", "iron_dark", bevel=.012); H.cyl(.085, .03, (S.x, S.y, s * .165), n=10, tint="brass", r=(90, 0, 0))
    H.rod((F.x, F.y, -.24), (F.x, F.y, .24), .03, 8, tint="brass"); H.rod((S.x, S.y, -.18), (S.x, S.y, .18), .028, 8, tint="iron_dark")
    for t in (.2, .82): p = F.lerp(HD, t); H.box((.06, .05, .20), p + bn * (.03 if t < .5 else .0), tint="ochre_dark", bevel=0, axis=2)
    SH = Node("Sheave", HD, H); SH.ring(.115, .035, .035, HD, 14, tint="red", strip="plate", r=(90, 0, 0))
    for i in range(3): SH.box((.20, .025, .02), HD, "Iron", "steel", "iron", r=(0, 0, 60 * i), bevel=0)
    SH.rod((HD.x, HD.y, -.14), (HD.x, HD.y, .14), .024, 6, tint="brass")
    gp = Vector((-.16, 1.80, 0))
    for s in (-1, 1): H.beam((c1 + .02, .6, s * .28), (gp.x, gp.y, s * .10), .05, mat="Iron", strip="steel", tint="iron_dark", bevel=0); H.rod((gp.x, gp.y, s * .10), (HD.x - .03, HD.y + .05, s * .10), .009, 4, tint="iron_dark", caps=False); H.rod((gp.x, gp.y, s * .10), (-1.30, .62, s * .40), .009, 4, tint="iron_dark", caps=False)
    H.box((.07, .07, .30), (gp.x, gp.y, 0), "Iron", "plate", "red", bevel=.01, axis=2)
    H.rod((-.155, .76, 0), HD + bn * .10, .008, 4, tint="iron_dark", caps=False); H.rod((-.155, .725, -.16), (-.155, .725, .16), .065, 10, tint="timber_old", mat="Timber", strip="beam")
    p = F.lerp(HD, .80) + Vector((.05, -.09, 0)); H.beam(F.lerp(HD, .84), p, .04, mat="Iron", strip="steel", tint="iron_dark", bevel=0); H.lathe([(.035, 0), (.08, .09), (.088, .10)], (p.x, p.y, .0), 10, tint="brass", r=(0, 0, -115), caps=True); H.lathe([(.074, .102), (0, .125)], (p.x, p.y, 0), 10, "Lamp", "glow", "glow", r=(0, 0, -115), caps=False); Marker("Lamp2", (p.x + .13, p.y - .06, 0), H)
    FL = ribbon("Pennant", (HD.x - .02, HD.y + .26, 0), H, "red", 3, .11, .05, (-1, -.15, 0)); H.rod((HD.x, HD.y, 0), (HD.x, HD.y + .32, 0), .011, 5, tint="brass")
    # ---- dipper stick: local frame has the stick along +X, bucket mouth up, teeth on the outer lip
    TH0, E0 = -35., .74; UL = lambda th: Vector((math.cos(math.radians(th)), math.sin(math.radians(th)), 0))
    ST = Node("Dipper", S, H); M0 = T(*S, r=(0, 0, TH0)) @ T(E0, 0, 0); inS = lambda v: M0 @ Vector(v)
    DR = Node("BucketDoor", inS((.03, -.17, 0)), ST); LD = Node("Scoop", inS((.17, .0, 0)), ST); RP = Node("HoistRope", HD, H); PI = Node("CrowdPinion", S, H)
    with at_base(ST, M0):
        ST.box((1.22, .085, .085), (-.61, 0, 0), strip="beam", tint="timber_old", bevel=.01); ST.box((1.14, .02, .05), (-.62, -.05, 0), "Iron", "steel", "iron_dark", bevel=0)
        for i in range(18): ST.box((.03, .02, .05), (-1.16 + .063 * i, -.066, 0), "Iron", "steel", "iron_dark", bevel=0)
        ST.box((.06, .13, .12), (-1.21, 0, 0), "Iron", "plate", "red", bevel=.012)
        # bucket: open top, hinged floor, flared walls
        w = .19
        for z in (-w, w): ST.extrude([(.0, -.16), (.30, -.16), (.36, .15), (-.02, .13)], .025, (0, 0, z), "Iron", "plate", "mint", bevel=.006)
        ST.box((.03, .30, 2 * w), (-.005, -.015, 0), "Iron", "plate", "mint_dark", bevel=.006); ST.box((.03, .33, 2 * w + .02), (.33, .0, 0), "Iron", "plate", "mint", r=(0, 0, -10.5), bevel=.006)
        ST.box((.045, .06, 2 * w + .06), (.355, .135, 0), "Iron", "steel", "iron", r=(0, 0, -10), bevel=.01, axis=2); ST.box((.42, .035, .03), (.165, .125, w + .012), "Iron", "steel", "iron", r=(0, 0, 3), bevel=0); ST.box((.42, .035, .03), (.165, .125, -w - .012), "Iron", "steel", "iron", r=(0, 0, 3), bevel=0)
        for z in (-.15, -.05, .05, .15): ST.box((.045, .15, .05), (.385, .205, z), "Iron", "steel", "steel", r=(0, 0, -14), bevel=.006, taper=(.35, .6))
        bolts(ST, [(x, y, w + .018) for x, y in ((.05, -.10), (.27, -.10), (.05, .06), (.29, .06))], .014)
        ST.box((.10, .16, .15), (-.05, 0, 0), "Iron", "plate", "iron_dark", bevel=.012)
        for z in (-w - .02, w + .02): ST.rod((.16, .11, z), (.16, .30, 0), .014, 6, tint="iron_dark")
        ST.cyl(.04, .06, (.16, .31, 0), n=8, tint="red", r=(90, 0, 0))
        Marker("Ore", inS((.40, .27, 0)), ST)
    with at_base(DR, M0): DR.box((.31, .03, 2 * w - .03), (.165, -.175, 0), "Iron", "plate", "copper", bevel=.006); DR.box((.33, .025, .06), (.17, -.197, 0), "Iron", "steel", "iron_dark", bevel=0)
    with at_base(LD, M0):
        for sz, at_, tn in (((.20, .17, .20), (.10, .06, .07), "stone"), ((.20, .17, .2), (.24, .07, -.05), "stone_warm"), ((.16, .15, .16), (.10, .07, -.09), "stone_dark"), ((.17, .14, .15), (.24, .06, .10), "stone"), ((.15, .13, .15), (.17, .15, .02), "stone_warm")): LD.rock(sz, at_, tn, blocky=True, r=(NOISE.uniform(-20, 20), NOISE.uniform(0, 90), NOISE.uniform(-20, 20)))
        ore_lump(LD, (.18, .17, .10), .075, bright=True); ore_lump(LD, (.07, .15, -.02), .06, bright=True)
    PI.gear(.075, .10, S - Vector((0, 0, 0)), 9, "brass"); PI.pivot = S
    def bail(th, e): u = UL(th); return S + u * (e + .16) + Vector((-u.y, u.x, 0)) * .31
    RL0 = (bail(TH0, E0) - HD).length; RP.rod(HD - Vector((0, .0, 0)), HD - Vector((0, RL0, 0)), .011, 5, tint="iron_dark", caps=False)
    Marker("Load", (TT.x + 1.9 * math.cos(math.radians(38)), .3, 1.9 * math.sin(math.radians(38))), N)
    SM = [puff(f"Steam{i}", (bx, 2.24, -.05), H, .11) for i in range(3)]
    K_th = [(0, TH0), (.09, -78), (.12, -78), (.24, -50), (.36, -22), (.42, -12), (.70, -12), (.86, -30), (1, TH0)]
    K_e = [(0, E0), (.09, .92), (.12, .92), (.24, .85), (.36, .74), (.42, .78), (.70, .78), (.86, .80), (1, E0)]
    def dip(t): return track(K_th, t), track(K_e, t)
    def swing(t): return track([(0, 0), (.40, 0), (.55, -38), (.68, -38), (.84, 0), (1, 0)], t)
    def pose(o, clip, fr, dp, sw, eng, door, load, bob, steam):
        def fdip(t): th, e = dp(t); return dict(loc=tuple(UL(th) * (e - E0)), rot=(0, 0, th - TH0))
        move(o["Dipper"], clip, fr, fdip)
        def rope(t): v = bail(*dp(t)) - HD; k = v.length / RL0; return dict(loc=(0, 0, 0), rot=(0, 0, heading(HD, HD + v) + 90), scale=(1, k, 1))
        move(o["HoistRope"], clip, fr, rope); move(o["Sheave"], clip, fr, lambda t: dict(rot=(0, 0, math.degrees(((bail(*dp(t)) - HD).length - RL0) / .115))))
        move(o["CrowdPinion"], clip, fr, lambda t: dict(rot=(0, 0, math.degrees((dp(t)[1] - E0) / .075) + dp(t)[0] - TH0)))
        move(o["House"], clip, fr, lambda t: dict(loc=(0, bob(t), 0), rot=(0, sw(t), .25 * math.sin(TAU * 3 * t) if clip != "Idle" else .02 * math.sin(TAU * t))))
        g = lambda t: 40 + eng(t); move(o["CrankGear"], clip, fr, lambda t: dict(rot=(0, 0, eng(t)))); move(o["Pinion"], clip, fr, lambda t: dict(rot=(0, 0, -eng(t) * 16 / 7)))
        link(o["ConRod"], clip, fr, lambda t: slide(g(t)), lambda t: cpin(g(t))); move(o["Piston"], clip, fr, lambda t: dict(loc=tuple(slide(g(t)) - slide(40)), rot=(0, 0, 0)))
        move(o["BucketDoor"], clip, fr, lambda t: dict(rot=(0, 0, -door(t)))); move(o["Scoop"], clip, fr, load)
        puffing(o, SM, clip, fr, *steam)
    def door(t): return track([(0, 0), (.575, 0), (.60, 84), (.61, 70), (.63, 78), (.70, 74), (.80, 0), (1, 0)], t)
    FALL = [.95 * v for v in (math.cos(math.radians(TH0 + 12 - 90)), math.sin(math.radians(TH0 + 12 - 90)))]      # straight down, seen from the dipper as it dumps at -12 degrees
    def load(t):
        g = ease((t - .15) / .16); q = drop((t - .59) / .085); s = .01 if t >= .675 else max(.01, g * (1 - .985 * ease((q - .75) / .25)))
        return dict(loc=(FALL[0] * q * q, FALL[1] * q * q, 0) if t < .675 else (0, 0, 0), rot=(0, 0, 25 * q if t < .675 else 0), scale=(s, s, s))
    def anim(o):
        W_ = 156; gone = lambda t: dict(loc=(0, .0004 * math.sin(TAU * t), 0), rot=(0, 0, .03 * math.sin(TAU * t)), scale=(.01 + .0004 * math.sin(TAU * t),) * 3)
        pose(o, "Idle", 120, lambda t: (TH0 + .8 * math.sin(TAU * t), E0 + .004 * math.sin(TAU * t + 1)), lambda t: .3 * math.sin(TAU * t), lambda t: -360 * t, lambda t: 1 + math.sin(TAU * 2 * t), gone, lambda t: .0015 * math.sin(TAU * 6 * t), (.20, 1, -.10, .6))
        pose(o, "Work", W_, dip, swing, lambda t: -360 * 9 * t, door, load, lambda t: .004 * math.sin(TAU * 9 * t) - .012 * math.exp(-((t - .22) / .06) ** 2), (.30, 2, -.16, 1.1))
        pose(o, "Move", 24, lambda t: (TH0 + 1.0 * math.sin(TAU * t), E0), lambda t: .4 * math.sin(TAU * t), lambda t: -360 * t, lambda t: 2 + 2 * math.sin(TAU * t), gone, lambda t: .006 * abs(math.sin(TAU * t)), (.22, 1, -.22, .9))
        for x in ("Excavator",): shake(o[x], "Idle", 120, .0008, 6, .02); shake(o[x], "Work", W_, .002, 9, .05); shake(o[x], "Move", 24, .003, 2, .1)
        for c, f, a, b in (("Idle", 120, 3, 1), ("Work", W_, 9, 4), ("Move", 24, 5, 1)): move(o["Lantern"], c, f, lambda t, a=a, b=b: dict(rot=(a * .5 * math.cos(TAU * b * t), 0, a * math.sin(TAU * b * t)))); flutter(o, FL, c, f, 9, max(1, b + (c == "Idle")), 0)
        for x in CR.nodes(): hold(o[x], "Idle", 120); hold(o[x], "Work", W_)
        CR.drive(o, "Move", 24)
    done("machine_excavator1", anim)


# ------------------------------------------------------------------------------------------------ tier 2
def excavator2():
    """The Mole: a spiral cone behind a counter-rotating cutter ring, shoved into the rock by thrust rams; an open auger carries spoil out of the tail."""
    start(72)
    AY = 1.06; N = Node("Excavator"); HD = Node("Head", (.45, AY, 0), N); CO = Node("Drill", (.70, AY, 0), HD); RG = Node("CutterRing", (.58, AY, 0), HD)
    CR = Crawler(N, .30, 8, .235, 9, .53, .32, "slate_lo", "red", "brass")
    N.box((1.45, .20, .74), (-.33, .42, 0), "Iron", "plate", "iron_dark", bevel=.03)
    for x in (-.80, .10):
        for s in (-1, 1): N.box((.16, .30, .16), (x, .60, s * .36), "Iron", "plate", "copper", r=(s * 14, 0, 0), bevel=.02)
    L = lambda prof, n=20, tint="mint", node=N, **k: node.lathe([(r, -x) for x, r in prof], (0, AY, 0), n, tint=tint, strip=k.pop("strip", "plate"), r=(0, 0, 90), **k)   # profile runs along world X
    L([(-1.12, .20), (-1.08, .33), (-.95, .47), (-.78, .535), (-.70, .55), (.20, .55), (.30, .52), (.33, .46)])
    for x, w in ((-.72, .06), (-.32, .05), (.17, .07)): L([(x - w / 2, .55), (x - w / 2, .578), (x + w / 2, .578), (x + w / 2, .55)], tint="brass", strip="steel", caps=False)
    for x in (-.72, .17):
        for i in range(10): a = math.pi * (i + .5) / 10 - .75; N.rod((x, AY + .57 * math.sin(a), .57 * math.cos(a)), (x, AY + .595 * math.sin(a), .595 * math.cos(a)), .014, 5, tint="iron_dark", caps=False, r2=.010)
    # armour ribs, glowing heat grille, portholes and a red racing stripe on both flanks
    for s in (1,):      # flank detail only where the fixed camera can see it
        for x in (-.56,): N.cyl(.115, .05, (x, AY + .16, s * .535), n=14, tint="brass", r=(90, 0, 0), bevel=.012); N.cyl(.08, .012, (x, AY + .16, s * .566), n=14, mat="Lamp", strip="glow", tint="glow", r=(90, 0, 0))
        N.box((.34, .20, .05), (-.05, AY + .13, s * .525), "Iron", "steel", "iron_dark", r=(-s * 13, 0, 0), bevel=.012)
        for i in range(5): N.box((.030, .15, .02), (-.17 + .06 * i, AY + .13, s * .553), "Crystal", "glow", "white", r=(-s * 13, 0, 0), bevel=0)
        N.box((.90, .045, .03), (-.27, AY + .30, s * .465), "Iron", "steel", "red", r=(-s * 33, 0, 0), bevel=.006)
    # crank gears on the camera side drive a side rod, like a locomotive
    gz = .60; Gc = [Vector((x, AY - .20, 0)) for x in (-.55, -.05)]; GN = [Node(f"Gear{i + 1}", (c.x, c.y, gz), N) for i, c in enumerate(Gc)]; SR = Node("SideRod", (*polar(Gc[0], .10, 0).xy, gz + .075), N)
    for n, c in zip(GN, Gc): n.gear(.185, .04, (c.x, c.y, gz), 13, "copper", spokes=3); p = polar(c, .10, 0); n.rod((p.x, p.y, gz), (p.x, p.y, gz + .10), .02, 6, tint="brass"); N.rod((c.x, c.y, .40), (c.x, c.y, gz), .04, 8, tint="iron_dark")
    ID = Node("Idler", (-.30, AY - .20, gz), N); ID.gear(.082, .04, (-.30, AY - .20, gz), 6, "brass"); N.rod((-.30, AY - .20, .40), (-.30, AY - .20, gz), .025, 6, tint="iron_dark")
    a, b = [polar(c, .10, 0) for c in Gc]; SR.box(((b - a).length, .045, .028), ((a.x + b.x) / 2, a.y, gz + .075), "Iron", "steel", "red", bevel=.008)
    for p in (a, b): SR.cyl(.036, .036, (p.x, p.y, gz + .075), n=8, tint="steel", r=(90, 0, 0))
    # driver's dome
    dx = -.30; N.cyl(.30, .10, (dx, AY + .53, 0), n=18, tint="copper", strip="plate", bevel=.015); N.ring(.31, .035, .03, (dx, AY + .585, 0), 18, tint="brass")
    N.lathe([(.265, 0), (.255, .11), (.21, .20), (.12, .265), (0, .285)], (dx, AY + .575, 0), 14, "Lamp", "glow", "glow", caps=False)
    for i in range(4):
        for k in range(3):
            f = lambda q: (.275 * math.cos(q * math.pi / 2), .30 * math.sin(q * math.pi / 2)); (r0, y0), (r1, y1) = f(k / 3), f((k + 1) / 3); a = math.radians(45 + 90 * i); N.rod((dx + r0 * math.cos(a), AY + .575 + y0, r0 * math.sin(a)), (dx + r1 * math.cos(a), AY + .575 + y1, r1 * math.sin(a)), .017, 4, tint="brass", caps=False)
    N.ring(.262, .028, .02, (dx, AY + .70, 0), 16, tint="brass"); N.lathe([(.07, 0), (.075, .03), (.03, .05), (.03, .09), (0, .11)], (dx, AY + .85, 0), 10, tint="red", strip="plate")
    PS = Node("Periscope", (dx + .20, AY + .55, -.18), N); PS.rod((dx + .20, AY + .55, -.18), (dx + .20, 2.10, -.18), .03, 8, tint="copper"); PS.rod((dx + .17, 2.12, -.18), (dx + .33, 2.12, -.18), .045, 8, tint="brass"); PS.rod((dx + .325, 2.12, -.18), (dx + .34, 2.12, -.18), .034, 8, tint="glow", mat="Lamp", strip="glow")
    # headlights on a brass bar
    for i, s in enumerate((-1, 1)):
        c = Vector((.12, AY + .68, s * .25)); N.rod((.10, AY + .48, s * .22), c, .025, 6, tint="iron_dark"); N.lathe([(.045, -.09), (.085, -.02), (.105, .07), (.115, .08), (.115, .10), (.095, .10)], c, 12, tint="brass", r=(0, 0, -90)); N.lathe([(.095, .095), (.06, .125), (0, .135)], c, 12, "Lamp", "glow", "glow", r=(0, 0, -90), caps=False); Marker("Lamp" if i else "Lamp2", c + X_ * .2, N)
    N.rod((.10, AY + .63, -.25), (.10, AY + .63, .25), .018, 6, tint="brass")
    # exhaust stacks
    for i, (x, z, h) in enumerate(((-.70, .20, .86), (-.80, 0, 1.0), (-.70, -.20, .86))):
        N.rod((x, AY + .40, z), (x - .05, AY + h, z), .05, 9, tint="copper"); N.lathe([(.05, 0), (.075, .05), (.078, .14), (.055, .14)], (x - .05, AY + h - .02, z), 9, tint="iron_dark", r=(0, 0, 6)); N.ring(.062, .03, .02, (x - .018, AY + .58, z), 9, tint="brass", r=(0, 0, 4))
    Marker("Smoke", (-.86, 2.30, 0), N); SM = [puff(f"Steam{i}", (-.86, 2.20, 0), N, .10) for i in range(3)]
    # ---- thrust rams: sleeves on the body, polished rods on the head
    for i in (0, 1, 2, 5):      # the two hidden rams at the back are left out
        a = math.radians(60 * i + 30); y, z = AY + .40 * math.sin(a), .40 * math.cos(a); N.rod((.22, y, z), (.40, y, z), .062, 9, tint="copper"); N.rod((.385, y, z), (.41, y, z), .073, 9, tint="brass"); HD.rod((.24, y, z), (.56, y, z), .036, 8, tint="steel")
    N.rod((.28, AY, 0), (.40, AY, 0), .27, 14, tint="iron_dark"); HD.rod((.22, AY, 0), (.56, AY, 0), .20, 14, tint="iron")
    HL = lambda prof, node, tint, n=20, **k: node.lathe([(r, -(x)) for x, r in prof], (0, AY, 0), n, tint=tint, strip=k.pop("strip", "plate"), r=(0, 0, 90), **k)
    HL([(.52, .47), (.525, .55), (.56, .58), (.62, .58), (.64, .55), (.645, .30)], HD, "mint")
    # counter-rotating ring of rock picks
    HL([(.645, .40), (.645, .565), (.70, .575), (.735, .53), (.74, .40)], RG, "red")
    for i in range(12):
        a = TAU * i / 12; d = Vector((0, math.sin(a), math.cos(a))); p = Vector((.70, AY, 0)) + d * .555; RG.rod(p, p + X_ * .10 + d * .075, .034, 6, r2=.008, tint="steel" if i % 2 else "brass")
    # drill cone with two proud flights and studs along them
    CL = lambda x: .47 * (1 - ((x - .74) / .76) ** 1.15) + .012
    HL([(.72, .40), (.735, .47), (.80, CL(.80)), (.95, CL(.95)), (1.10, CL(1.10)), (1.25, CL(1.25)), (1.40, CL(1.40)), (1.5, .004)], CO, "iron", 18)
    for st in (0, .5):
        V, F = [], []; K = 42; turns = 2.6
        for i in range(K + 1):
            q = i / K; x = .755 + .70 * q; a = TAU * (turns * q + st); d = Vector((0, math.sin(a), math.cos(a))); r = CL(x); h = .085 * (1 - .72 * q)
            for rr, o in ((r - .02, -.045 * (1 - .6 * q)), (r + h, .006), (r + h, .022), (r - .02, .05 * (1 - .6 * q))): V.append(Vector((x + o, AY, 0)) + d * rr)
            if i: b = 4 * (i - 1); F += [(b + j, b + j + 1, b + j + 5, b + j + 4) for j in range(3)]
        F += [(0, 1, 2, 3), (4 * K + 3, 4 * K + 2, 4 * K + 1, 4 * K)]; CO.poly(V, F, "Iron", "steel", "brass" if st else "steel", smooth=True, sharp=40, jitter=0)
        for i in range(8): q = (i + .5) / 8.6; x = .755 + .70 * q; a = TAU * (turns * q + st); d = Vector((0, math.sin(a), math.cos(a))); p = Vector((x, AY, 0)) + d * (CL(x) + .06 * (1 - .7 * q)); CO.rod(p, p + d * .055 + X_ * .045, .026 * (1 - .4 * q), 5, r2=.006, tint="steel" if st else "copper")
    CO.rod((1.42, AY, 0), (1.5, AY, 0), .045, 8, r2=.004, tint="steel"); Marker("Ore", (1.5, AY, 0), HD)
    # ---- tail auger in an open trough
    A, B = Vector((-.92, .80, 0)), Vector((-1.40, 1.02, 0)); ax = (B - A).normalized(); up = Vector((-ax.y, ax.x, 0)); up = up if up.y > 0 else -up; AU = Node("Auger", (A + B) / 2, N); LA = (B - A).length
    for i in range(7):       # half-round trough, open at the top
        a0, a1 = [math.radians(180 + 180 * k / 7) for k in (i, i + 1)]; f = lambda a, r: up * math.sin(a) * r + Vector((0, 0, math.cos(a) * r))
        N.poly([A - ax * .16 + f(a0, .155), B + f(a0, .155), B + f(a1, .155), A - ax * .16 + f(a1, .155), A - ax * .16 + f(a0, .175), B + f(a0, .175), B + f(a1, .175), A - ax * .16 + f(a1, .175)], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2)], "Iron", "plate", "copper", smooth=False, jitter=0)
    for s in (-1, 1): N.rod(A - ax * .1 + Vector((0, 0, s * .165)), B + ax * .01 + Vector((0, 0, s * .165)), .022, 6, tint="brass")
    N.beam((-1.0, .50, -.10), B - ax * .10 - up * .17 + Vector((0, 0, -.10)), .05, mat="Iron", strip="steel", tint="iron_dark", bevel=0); N.beam((-1.0, .50, .10), B - ax * .10 - up * .17 + Vector((0, 0, .10)), .05, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
    AU.rod(A - ax * .12, B + ax * .02, .032, 7, tint="iron_dark"); V, F = [], []; K = 40; TN = 3.0; e1 = up; e2 = ax.cross(up)
    for i in range(K + 1):
        q = i / K; a = TAU * TN * q; d = e1 * math.cos(a) + e2 * math.sin(a); c = A - ax * .08 + ax * (LA + .06) * q
        V += [c + d * .02, c + d * .135, c + d * .135 + ax * .012, c + d * .02 + ax * .012]
        if i: b = 4 * (i - 1); F += [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]
    AU.poly(V, F, "Iron", "steel", "steel", smooth=True, sharp=40, jitter=0)
    Marker("Load", (-1.46, .95, 0), N); RK = []
    for i in range(3):
        n = Node(f"Spoil{i + 1}", A + up * .10, N); RK.append(n); s = .085 + .012 * (i % 2); p = A + up * .10; n.rock((s * 1.3, s, s * 1.2), p + Vector((0, 0, .05)), "stone_warm" if i % 2 else "stone", blocky=True); n.rock((s, s * .8, s), p + Vector((.05, -.01, -.05)), "stone_dark", blocky=True)
    TL = Node("Lantern", (-1.10, 1.52, .0), N); N.rod((-1.0, 1.42, 0), (-1.10, 1.54, 0), .016, 5, tint="iron_dark"); lantern(TL, (-1.10, 1.40, 0), .85, .03)
    W_ = 120
    def push(t): return track([(0, 0), (.05, 0), (.20, -.13), (.26, -.13), (.92, 0), (1, 0)], t)
    def spoil(o, clip, fr, beats, live=True):
        for i, n in enumerate(RK):
            def f(t, i=i):
                q = (t * beats + i / 3 + .01) % 1; ride = min(1, q / .62); s = max(.01, ease(q / .08) * (1 - ease((q - .93) / .07))) if live else .01
                p = ax * (LA + .02) * ride; g = drop((q - .62) / .33); p = p + Vector((-.06 * g, -.88 * g * g, 0)); return dict(loc=tuple(p if live else p * .001), rot=(0, 0, 160 * g + 12 * math.sin(TAU * ride * 2)), scale=(s, s, s))
            key_loop(o[n.name], clip, fr, f)
    def anim(o):
        for clip, fr, dt, rt, gt, at_ in (("Idle", 120, 1, 0, 1, 0), ("Work", W_, 6, -2, 6, -7), ("Move", 18, 0, 0, 1, 0)):
            work = clip == "Work"; buzz = lambda t: .004 * math.sin(TAU * 23 * t) if .26 < t < .92 else 0
            if work: move(o["Head"], clip, fr, lambda t: dict(loc=(push(t) + buzz(t), 0, 0), rot=(0, 0, 0)))
            else: hold(o["Head"], clip, fr)
            for x, k in (("Drill", dt), ("CutterRing", rt)): turn(o[x], clip, fr, X_, -k) if k else hold(o[x], clip, fr)
            turn(o["Auger"], clip, fr, ax, at_) if at_ else hold(o["Auger"], clip, fr)
            for x in ("Gear1", "Gear2"): move(o[x], clip, fr, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -360 * gt * t)))
            move(o["Idler"], clip, fr, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, 360 * 2 * gt * t))); move(o["SideRod"], clip, fr, lambda t: dict(loc=(.10 * (math.cos(TAU * gt * t) - 1), -.10 * math.sin(TAU * gt * t), 0), rot=(0, 0, 0)))
            spoil(o, clip, fr, 2, work)
        shake(o["Excavator"], "Idle", 120, .0015, 8, .04); shake(o["Excavator"], "Move", 18, .005, 1, .2)
        move(o["Excavator"], "Work", W_, lambda t: dict(loc=(-.012 * math.sin(TAU * t) ** 2, .0035 * abs(math.sin(TAU * 12 * t)), 0), rot=(0, 0, .12 * math.sin(TAU * 12 * t) + .35 * math.sin(TAU * t))))
        puffing(o, SM, "Idle", 120, .18, 1, -.08, .55); puffing(o, SM, "Work", W_, .30, 2, -.18, 1.1); puffing(o, SM, "Move", 18, .22, 1, -.2, .8)
        look = [(0, 0), (.15, 0), (.25, 50), (.45, 50), (.6, -35), (.8, -35), (.92, 0), (1, 0)]; move(o["Periscope"], "Idle", 120, lambda t: dict(rot=(0, track(look, t), 0))); move(o["Periscope"], "Work", W_, lambda t: dict(rot=(0, 25 * math.sin(TAU * t), 0))); hold(o["Periscope"], "Move", 18)
        for c, f, a, b in (("Idle", 120, 3, 1), ("Work", W_, 7, 5), ("Move", 18, 5, 1)): move(o["Lantern"], c, f, lambda t, a=a, b=b: dict(rot=(a * .6 * math.cos(TAU * b * t), 0, a * math.sin(TAU * b * t))))
        for x in CR.nodes(): hold(o[x], "Idle", 120); hold(o[x], "Work", W_)
        CR.drive(o, "Move", 18)
    done("machine_excavator2", anim)


ALL = {"1": excavator1, "2": excavator2}
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1: ALL[want[0]]()
    else:
        for a in want or ALL: subprocess.run([sys.executable, __file__, a], check=True)
