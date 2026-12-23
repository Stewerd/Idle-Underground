"""Upgraded mine cages, drop-in replacements for lift.glb.

python3 build_lift_upgrades.py [2 | 3]   (default: both, one process each)
2: riveted steel cage with a geared roof winch, floor dial, bell and counterweights.
3: brass and mint express lift with a domed roof, crystal regulator, whirling governors and piston rail brakes.
Same contract as build_lift.py: deck top y 0, structure 0.1 m below, guide rails at x +-0.62 z -0.86, roof over the rear half only,
tunnel side (+X) clear from z -0.48 to 0.70 up to y 1.10, markers Lamp, Load and Cable in the same places, Idle 3 s and Travel 2 s.
`Cage` sways and carries everything; all other moving parts are one skinned mesh, `Moving`.
"""
import subprocess
from machinekit import *
from build_conveyor import Rig, turn, swing

PV = Vector((0, 1.24, -.28)); FR = {"Idle": 90, "Travel": 60}
S = math.sin


def spinx(k): return lambda t: dict(rot=(-360 * k * t, 0, 0))


def deck(G, planks, edge, side, steel=True):
    """Floor, edge beams and rails: the same faces as kit 1 so the cart rolls straight on."""
    for i in range(6): G.box((1.34, .042, .212), (0, -.021, -.52 + i * .218), "Iron" if steel else "Timber", "plate" if steel else "planks", planks[i % len(planks)], bevel=.008)
    for z in (-.625, .66): G.box((1.44, .1, .07), (0, -.05, z), "Iron", "plate", edge, bevel=.014)
    for x in (-.69, .69): G.box((.06, .1, 1.22), (x, -.05, .02), "Iron", "plate", side, bevel=.012, axis=2)
    for s in (-1, 1):
        G.box((1.34, .084, .044), (0, .042, s * .312), "Iron", "plain", "iron_dark", bevel=0)
        G.box((1.34, .02, .06), (0, .094, s * .31), "Iron", "steel", "steel", bevel=.005)


def rollers(G, M, tyre, fork):
    for i, (x, y) in enumerate(((-.62, .98), (.62, .98), (-.62, .16), (.62, .16))):
        p = (x, y, -.632); n = M.bone(f"GuideRoller{i}", p, Travel=spinx(4))
        n.cyl(.05, .075, p, n=10, tint=tyre, r=(0, 0, 90), bevel=.012); n.cyl(.02, .13, p, n=6, tint="iron_dark", r=(0, 0, 90)); n.box((.08, .012, .102), p, "Iron", "steel", "brass", bevel=0)
        for s in (-1, 1): G.box((.014, .07, .075), (x + s * .052, y, -.612), "Iron", "plain", fork, bevel=0)


def sheave(G, M, tint, cheek):
    c = (0, 1.278, -.28); n = M.bone("Sheave", c, Travel=lambda t: dict(rot=(0, 0, -720 * t)))
    n.lathe([(.078, -.03), (.104, -.03), (.104, -.02), (.086, -.006), (.086, .006), (.104, .02), (.104, .03), (.078, .03), (.078, -.03)], c, 14, "Iron", "steel", tint, r=(90, 0, 0), caps=False)
    n.cyl(.026, .17, c, n=8, tint="brass", r=(90, 0, 0))
    for a in (0, 60, 120): n.box((.17, .024, .03), c, "Iron", "steel", "iron_dark", r=(0, 0, a), bevel=0)
    for s in (-1, 1): G.box((.09, .16, .02), (0, 1.27, -.28 + s * .062), "Iron", "plain", cheek, bevel=.008, taper=(.6, 1))


def markers(G): Marker("Lamp", (-.575, .655, .615), G); Marker("Load", (0, 0, .02), G); Marker("Cable", (0, 1.38, -.28), G)


def export_lift(asset, M, sway):
    def cage(a, y=0): R = rot((0, 0, a)); return dict(rot=(0, 0, a), loc=tuple(PV - (R @ PV.to_4d()).to_3d() + Vector((0, y, 0))))
    def anim(o):
        M.animate(o, FR)
        key_loop(o["Cage"], "Idle", 90, lambda t: cage(.12 * S(TAU * t)))
        key_loop(o["Cage"], "Travel", 60, lambda t: cage(sway * (.55 * S(TAU * t) + .12 * S(TAU * 3 * t)), .004 * S(TAU * 4 * t)))
    done(asset, anim)


# ==================================================================================================== tier 2
def lift2():
    G = Node("Cage"); M = Rig("Moving"); M.n.parent = G
    deck(G, ("iron", "slate_mid"), "red", "iron_dark"); sheave(G, M, "steel", "iron_dark"); rollers(G, M, "copper", "iron_dark")
    hazard(G, (1.36, .05, .012), (0, -.05, .694), stripes=12)
    # riveted angle-iron posts on cast feet
    def post(x, z, h=1.12):
        s = -1 if x > 0 else 1
        G.box((.03, h, .085), (x - s * .024, h / 2, z), "Iron", "plate", "iron", bevel=.006, axis=1); G.box((.085, h, .028), (x, h / 2, z - .028), "Iron", "plate", "iron", bevel=.006, axis=1)
        G.box((.12, .08, .115), (x, .05, z), "Iron", "plate", "red", bevel=.016, taper=(.75, .8))
        for y in (.42, .86): G.cyl(.011, .014, (x + s * .018, y, z - .010), n=5, tint="brass", r=(90, 0, 0), r2=.007)
    for x in (-.685, .685): post(x, -.60)
    post(-.685, .10)
    for a, b in (((-.675, .90, .10), (-.53, 1.12, .10)), ((.685, .74, -.57), (.685, 1.12, -.36))): G.beam(a, b, .045, mat="Iron", strip="plate", tint="red", bevel=.008)
    # closed side: riveted wall plate, hand rail, lamp crook
    G.box((.024, .56, .62), (-.70, .31, -.25), "Iron", "plate", "red", bevel=.006, axis=2); G.box((.03, .05, .62), (-.695, .61, -.25), "Iron", "plate", "iron_dark", bevel=.006, axis=2)
    G.box((.06, .46, .06), (-.685, .23, .62), "Iron", "plate", "iron", bevel=.012, axis=1); G.box((.055, .045, .56), (-.685, .455, .36), "Iron", "steel", "brass", bevel=.012, axis=2); G.box((.03, .03, .5), (-.685, .22, .36), "Iron", "steel", "iron_dark", bevel=0, axis=2)
    G.rod((-.685, .46, .62), (-.685, .83, .62), .016, 6, tint="iron_dark"); G.rod((-.692, .825, .62), (-.565, .825, .615), .013, 6, tint="iron_dark"); G.rod((-.685, .72, .62), (-.61, .82, .617), .009, 5, tint="brass")
    G.box((.075, .13, .075), (.685, .06, .62), "Iron", "plate", "red", bevel=.014); G.cyl(.032, .045, (.685, .145, .62), n=6, tint="brass", r2=.02)
    # rear wall: riveted kick plates, crossed flats above
    for i in range(3):
        x = -.436 + i * .436; G.box((.4365, .30, .022), (x, .17, -.612), "Iron", "plate", ("red", "rust", "red")[i], bevel=.008)
        for dx in (-.17, .17):
            for y in (.05, .285): G.cyl(.012, .014, (x + dx, y, -.595), n=5, tint="brass", r=(90, 0, 0), r2=.007)
    for y in (.345, 1.085): G.box((1.33, .055, .045), (0, y, -.612), "Iron", "plate", "iron", bevel=.01)
    for s in (-1, 1):
        G.beam((s * .64, .37, -.635), (s * .02, 1.07, -.635), .04, .012, mat="Iron", strip="plate", tint="iron_dark", bevel=0); G.beam((s * .02, .37, -.648), (s * .64, 1.07, -.648), .04, .012, mat="Iron", strip="plate", tint="iron_dark", bevel=0)
    G.box((.07, .72, .05), (0, .715, -.622), "Iron", "plate", "iron", bevel=.008, axis=1)
    # counterweights: chain wheels on the rear wall, one weight climbs while the other drops
    for k, s in enumerate((-1, 1)):
        c = Vector((s * .33, .86, -.565)); r = .135; A = .13; w = (lambda s: lambda t: s * A * S(TAU * t))(s)
        G.box((.05, .30, .03), (c.x, .96, -.612), "Iron", "plate", "iron_dark", bevel=.006, axis=1); G.cyl(.022, .09, (c.x, c.y, -.57), n=6, tint="iron_dark", r=(90, 0, 0))
        n = M.bone(f"ChainWheel{k}", c, Travel=lambda t, w=w, s=s: dict(rot=(0, 0, -s * math.degrees(w(t) / r) * -1)))
        n.ring(r, .036, .03, c, 14, tint="brass", strip="plate", r=(90, 0, 0)); n.cyl(.035, .055, c, n=8, tint="red", r=(90, 0, 0))
        for i in range(5): a = TAU * i / 5; n.box((.10, .022, .02), (c.x + math.cos(a) * .068, c.y + S(a) * .068, c.z), "Iron", "steel", "brass", r=(0, 0, math.degrees(a)), bevel=0)
        x = c.x + s * r; y0 = .62
        n = M.bone(f"ChainOut{k}", (x, c.y, c.z), Travel=lambda t, w=w: dict(scale=(1, 1 - w(t) / (c.y - y0), 1), loc=(0, 0, 0)), Idle=lambda t: dict(scale=1, loc=(0, 0, 0)))
        n.box((.018, c.y - y0, .018), (x, (c.y + y0) / 2, c.z), "Iron", "steel", "iron_dark", bevel=0, axis=1)
        n = M.bone(f"Weight{k}", (x, y0, c.z), Travel=lambda t, w=w: dict(loc=(0, w(t), 0)))
        n.box((.10, .13, .065), (x, y0 - .075, c.z), "Iron", "plate", "iron_dark", bevel=.014); n.box((.106, .026, .07), (x, y0 - .075, c.z), "Iron", "steel", "brass", bevel=0); n.ring(.022, .014, .009, (x, y0 + .0, c.z), 6, tint="iron", r=(90, 0, 0))
        x = c.x - s * r; G.box((.018, c.y - .37, .018), (x, (c.y + .37) / 2, c.z), "Iron", "steel", "iron_dark", bevel=0, axis=1); G.box((.05, .05, .05), (x, .39, -.58), "Iron", "plate", "red", bevel=.01)
    # scissor gate folded against the rear post on the tunnel side; it rattles on the way up
    n = M.bone("Gate", (.70, 1.0, -.51), Travel=lambda t: dict(loc=(0, .004 * abs(S(TAU * 6 * t)), .003 * S(TAU * 6 * t)), rot=(1.1 * S(TAU * 4 * t), 0, 0)))
    for i in range(4): n.box((.016, .88, .012), (.708, .50, -.535 + i * .022), "Iron", "steel", "brass" if i % 2 else "iron_dark", bevel=0, axis=1)
    for y in (.14, .30, .46, .62, .78): n.beam((.722, y, -.54), (.722, y + .13, -.465), .016, .008, mat="Iron", strip="steel", tint="copper", bevel=0)
    n.box((.03, .10, .02), (.715, .52, -.468), "Iron", "steel", "red", bevel=.005)
    # roof: plated tray on red girders
    G.box((1.44, .024, .80), (0, 1.135, -.27), "Iron", "plate", "slate_mid", bevel=.006)
    for x in (-.70, .70): G.box((.055, .075, .80), (x, 1.143, -.27), "Iron", "plate", "red", bevel=.010, axis=2)
    for z in (-.65, .12): G.box((1.48, .085, .05), (0, 1.148, z), "Iron", "plate", "red", bevel=.012)
    G.box((1.48, .02, .066), (0, 1.196, .12), "Iron", "plate", "iron_dark", bevel=0); rivets(G, (-.68, 1.146, .147), (.68, 1.146, .147), 9)
    G.box((.62, .05, .15), (0, 1.17, -.28), "Iron", "plate", "iron_dark", bevel=.012)
    # winch: motor, pinion and bull gear, all facing the player
    z = -.02; ZB = .245
    gx, px = -.50, -.50 + .118 + .046
    for x, h in ((gx, .07), (px, .07)): G.box((.05, .13, .03), (x, 1.21, z - .06), "Iron", "plate", "iron_dark", bevel=.006, axis=1)
    n = M.bone("BullGear", (gx, 1.262, z), Travel=turn(1), Idle=lambda t: dict(rot=(0, 0, .8 * S(TAU * t)))); n.gear(.125, .045, (gx, 1.262, z), 15, "brass", spokes=5)
    n = M.bone("Pinion", (px, 1.262, z), Travel=turn(-2.5 * 1.2), Idle=lambda t: dict(rot=(0, 0, -2 * S(TAU * t)))); n.gear(.056, .055, (px, 1.262, z), 5, "red")
    G.cyl(.024, .22, (px, 1.262, z - .14), n=6, tint="iron", r=(90, 0, 0)); G.box((.15, .13, .13), (px, 1.235, -.27), "Iron", "plate", "copper", bevel=.02)
    # finned motor on the other side
    G.cyl(.082, .30, (.36, 1.252, -.10), n=12, tint="copper", strip="plate", r=(0, 0, 90), bevel=.014)
    for i in range(4): G.ring(.096, .016, .02, (.265 + i * .052, 1.252, -.10), 10, tint="iron_dark", r=(0, 0, 90))
    G.box((.24, .05, .14), (.36, 1.17, -.10), "Iron", "plate", "iron_dark", bevel=.01); G.rod((.215, 1.262, -.12), (.10, 1.262, -.22), .012, 5, tint="brass")
    G.box((.07, .05, .012), (.355, 1.255, -.002), "Lamp", "glow", "glow", bevel=0)
    # floor dial with sweeping needle
    G.cyl(.118, .05, (0, 1.245, .125), n=18, tint="brass", strip="plate", r=(90, 0, 0), bevel=.01); G.cyl(.100, .008, (0, 1.245, .152), n=18, mat="Timber", strip="plain", tint="cream", r=(90, 0, 0))
    for i in range(7): a = math.radians(210 - i * 40); G.box((.022, .008, .006), (math.cos(a) * .083, 1.245 + S(a) * .083, .158), "Iron", "plain", "red" if i == 6 else "leather_dark", r=(0, 0, math.degrees(a)), bevel=0)
    n = M.bone("Needle", (0, 1.245, .165), Travel=lambda t: dict(rot=(0, 0, 105 * math.cos(TAU * t) + 3 * S(TAU * 9 * t))), Idle=lambda t: dict(rot=(0, 0, 105 + 3 * S(TAU * 3 * t))))
    n.extrude([(-.012, -.025), (.012, -.025), (.003, .078), (-.003, .078)], .006, (0, 1.245, .165), "Iron", "plain", "red"); n.cyl(.016, .014, (0, 1.245, .167), n=8, tint="brass", r=(90, 0, 0))
    # signal bell on a gooseneck
    G.rod((.69, 1.19, .02), (.69, 1.375, .02), .012, 5, tint="iron_dark"); G.rod((.70, 1.37, .02), (.60, 1.37, .02), .012, 5, tint="iron_dark")
    n = M.bone("Bell", (.605, 1.365, .02), Travel=swing(20, 4), Idle=swing(1.5, 1)); n.lathe([(.064, -.115), (.060, -.10), (.043, -.075), (.038, -.03), (.022, -.008), (0, 0)], (.605, 1.365, .02), 10, tint="brass", strip="steel", caps=False)
    n.lathe([(.056, -.108), (.036, -.07), (0, -.03)], (.605, 1.365, .02), 8, tint="leather_dark", caps=False)
    n = M.bone("Clapper", (.605, 1.33, .02), Travel=swing(27, 4, -.2), Idle=swing(2, 1, -.2)); n.rod((.605, 1.33, .02), (.605, 1.25, .02), .006, 4, tint="iron_dark"); n.rock((.032,) * 3, (.605, 1.243, .02), "iron_dark", n=10, mat="Iron", strip="steel")
    # caged lamp
    n = M.bone("CageLantern", (-.575, .82, .615), Idle=lambda t: dict(rot=(1.2 * math.cos(TAU * t), 0, 2.5 * S(TAU * t))), Travel=lambda t: dict(rot=(3 * S(TAU * 2 * t), 0, 8 * S(TAU * t - .9))))
    x, y, z = -.575, .655, .615; n.lathe([(.10, .05), (.085, .085), (.03, .115), (.018, .16)], (x, y, z), 9, tint="red", strip="plate"); n.lathe([(.03, -.075), (.052, -.045), (.055, .02), (.045, .055)], (x, y, z), 8, "Lamp", "glow", "glow", caps=True)
    for i in range(4): a = TAU * (i + .5) / 4; n.rod((x + math.cos(a) * .066, y + .055, z + S(a) * .066), (x + math.cos(a) * .040, y - .085, z + S(a) * .040), .006, 4, tint="iron_dark")
    n.cyl(.046, .014, (x, y - .085, z), n=8, tint="iron_dark")
    markers(G); export_lift("lift2", M, 1.0)


# ==================================================================================================== tier 3
def lift3():
    G = Node("Cage"); M = Rig("Moving"); M.n.parent = G
    deck(G, ("mint_dark", "roof_teal"), "mint", "mint_dark"); sheave(G, M, "brass", "mint_dark"); rollers(G, M, "red", "brass")
    # lit skirt with brass trim
    G.box((1.46, .016, .012), (0, -.006, .694), "Iron", "steel", "brass", bevel=0); G.box((1.46, .014, .012), (0, -.092, .694), "Iron", "steel", "brass", bevel=0)
    for i in range(7): G.box((.12, .036, .010), (-.54 + i * .18, -.05, .695), "Lamp", "glow", "glow", bevel=0)
    # turned columns
    def column(x, z):
        G.lathe([(.062, 0), (.062, .05), (.044, .075), (.034, .13), (.030, .55), (.030, .92), (.046, 1.0), (.062, 1.04), (.062, 1.105)], (x, 0, z), 9, "Iron", "plate", "mint", sharp=40)
        for y in (.115, .55, .955): G.ring(.046, .03, .02, (x, y, z), 9, tint="brass")
    for x in (-.685, .685): column(x, -.60)
    column(-.685, .10)
    G.beam((.685, .80, -.575), (.685, 1.11, -.40), .035, mat="Iron", strip="steel", tint="brass", bevel=.006)
    # closed side: panelled wall, swept brass rail ending in the lamp crook
    G.box((.024, .50, .60), (-.70, .28, -.25), "Iron", "plate", "mint", bevel=.008, axis=2); G.box((.034, .04, .60), (-.70, .55, -.25), "Iron", "steel", "brass", bevel=.006, axis=2)
    pts = [(-.685, .55, .10), (-.685, .50, .24), (-.685, .46, .42), (-.685, .50, .56), (-.688, .62, .635), (-.688, .76, .645), (-.662, .835, .635), (-.61, .855, .62), (-.572, .835, .615)]
    for a, b in zip(pts, pts[1:]): G.rod(a, b, .017, 6, tint="brass", strip="steel")
    for z_, h in ((.26, .49), (.42, .455), (.56, .49)): G.rod((-.685, 0, z_), (-.685, h, z_), .013, 6, tint="mint"); G.rock((.045,) * 3, (-.685, h * .5, z_), "brass", n=10, mat="Iron", strip="steel")
    G.lathe([(.05, 0), (.05, .03), (.03, .06), (.03, .10), (.045, .13), (0, .17)], (.685, 0, .62), 8, tint="brass", strip="steel")
    # rear wall: mint wainscot, two arched lit windows, regulator niche
    G.box((1.32, .32, .024), (0, .17, -.612), "Iron", "plate", "mint", bevel=.008)
    for i in range(4): G.box((.25, .19, .012), (-.4875 + i * .325, .165, -.596), "Iron", "plate", "mint_dark", bevel=.004); G.box((.05, .05, .012), (-.4875 + i * .325, .165, -.588), "Iron", "steel", "brass", r=(0, 0, 45), bevel=0)
    for y in (.345, 1.09): G.box((1.32, .045, .045), (0, y, -.608), "Iron", "steel", "brass", bevel=.008)
    for s in (-1, 1):
        x = s * .435; w = .16; arch = [(-w, 0), (w, 0), (w, .40)] + [(math.cos(TAU * i / 12) * w, .40 + S(TAU * i / 12) * w) for i in range(1, 6)] + [(-w, .40)]
        for a, b, tints in ((.42, .60, ("a9501a", "bb5c1c")), (.60, .80, ("d07a26", "c46c20")), (.80, .82, ("dd9034", "dd9034"))):      # firelight, brighter toward the top
            for q, h in zip((-1, 1), tints): G.box((w, b - a, .012), (x + q * w / 2, (a + b) / 2, -.625), "Paint", "plain", hexc(h), bevel=0, jitter=0)
        G.extrude([(a, b) for a, b in arch if b > .39], .012, (x, .42, -.625), "Paint", "plain", hexc("e8a040"), jitter=0)

        G.extrude([(a * 1.15, b * 1.06 - .012) for a, b in arch], .02, (x, .42, -.642), "Iron", "plate", "mint_dark")
        edge = [(x + a, .42 + b, -.614) for a, b in arch]
        for a, b in zip(edge, edge[1:] + edge[:1]): G.rod(a, b, .013, 5, tint="brass", strip="steel", caps=False)
        for a, b in (((x, .42), (x, .98)), ((x - w, .60), (x + w, .60)), ((x - w, .80), (x + w, .80))): G.rod((*a, -.612), (*b, -.612), .009, 4, tint="brass", caps=False)
    # crystal regulator: gimballed teal crystal between brass poles
    c = Vector((0, .72, -.565)); G.box((.21, .74, .02), (0, .715, -.625), "Iron", "plate", "iron_dark", bevel=.01)
    for y, d in ((.40, 1), (1.04, -1)): G.lathe([(.075, 0), (.06, d * .04), (.03, d * .06), (.018, d * .10)] if d > 0 else [(.018, d * .10), (.03, d * .06), (.06, d * .04), (.075, 0)], (0, y, -.565), 8, tint="brass", strip="steel")
    n = M.bone("Crystal", c, Travel=lambda t: dict(rot=(0, 180 * t, 0), loc=(0, .012 * S(TAU * 2 * t), 0)), Idle=lambda t: dict(rot=(0, 60 * t, 0), loc=(0, .008 * S(TAU * t), 0)))
    n.lathe([(0, -.17), (.055, -.06), (.055, .06), (0, .17)], c, 6, "Crystal", "glow", "white", caps=False, smooth=False, jitter=0)
    for k, (r, f, g) in enumerate(((.105, lambda t: dict(rot=(0, 360 * t, 0)), swing(8, 1, 0, 1)), (.082, lambda t: dict(rot=(360 * t, 0, 0)), swing(10, 1, .3, 0)))):
        n = M.bone(f"Gimbal{k}", c, Travel=f, Idle=g); n.ring(r, .012, .012, c, 16, tint="brass" if k == 0 else "copper", r=(90, 0, 0))
    # piston brakes hug the guide-rail side of the rear columns
    for k, s in enumerate((-1, 1)):
        x = s * .585; z = -.565
        G.rod((x, .36, z), (x, .56, z), .030, 8, tint="copper"); G.rod((x, .345, z), (x, .37, z), .037, 8, tint="brass"); G.rod((x, .55, z), (x, .575, z), .037, 8, tint="brass")
        n = M.bone(f"Piston{k}", (x, .65, z), Travel=lambda t, k=k: dict(loc=(0, .045 * S(TAU * (3 * t + k / 2)), 0)), Idle=lambda t, k=k: dict(loc=(0, .008 * S(TAU * (t + k / 2)), 0)))
        n.rod((x, .47, z), (x, .82, z), .013, 6, tint="steel"); n.box((.075, .05, .05), (x + s * .022, .82, z), "Iron", "plate", "red", bevel=.01)
    # cornice, lantern drum and ribbed dome
    G.box((1.48, .05, .82), (0, 1.135, -.27), "Iron", "plate", "mint", bevel=.018); G.box((1.40, .022, .76), (0, 1.170, -.27), "Iron", "plate", "mint_dark", bevel=.008)
    for y in (1.119, 1.157): G.box((1.49, .012, .012), (0, y, .140), "Iron", "steel", "brass", bevel=0)
    at = (0, 1.18, -.28); RX, RZ = .47, .38
    G.lathe([(RX, 0), (RX, .055)], at, 20, "Iron", "plate", "mint_dark", squash=(1, RZ / RX), caps=False)
    for i in range(9):
        a = math.radians(18 + i * 18); p = (math.cos(a) * RX, 1.208, -.28 + S(a) * RZ); G.box((.055, .036, .014), p, "Lamp", "glow", "glow", r=(0, math.degrees(math.atan2(math.cos(a) / RX, S(a) / RZ)), 0), bevel=0)
    prof = [(RX * 1.05, .055), (RX * 1.05, .07), (RX * .98, .075), (RX * .90, .115), (RX * .72, .152), (RX * .46, .176), (RX * .26, .184)]
    G.lathe(prof, at, 20, "Iron", "plate", "copper", squash=(1, RZ / RX), caps=False, sharp=60)
    for i in range(9):
        a = math.radians(0 + i * 22.5); P = [(math.cos(a) * r * 1.012, 1.18 + y + .006, -.28 + S(a) * r * RZ / RX * 1.012) for r, y in prof[2:]]
        for u, v in zip(P, P[1:]): G.rod(u, v, .011, 4, tint="brass", strip="steel", caps=False)
    G.lathe([(.135, 0), (.135, .018), (.11, .022)], (0, 1.352, -.28), 12, tint="brass", strip="steel", caps=False, squash=(1, .85))
    # sunburst crest with a lit star
    G.extrude([(.17 * math.cos(math.radians(a)) * (1 if i % 2 == 0 else .72), .17 * S(math.radians(a)) * (1 if i % 2 == 0 else .72)) for i, a in enumerate(range(0, 181, 15))], .024, (0, 1.160, .150), "Iron", "steel", "brass", bevel=.005, sharp=35)
    G.cyl(.066, .03, (0, 1.215, .160), n=12, tint="mint", strip="plate", r=(90, 0, 0)); G.cyl(.046, .014, (0, 1.215, .178), n=6, mat="Crystal", strip="glow", tint="white", r=(90, 0, 0), r2=.03)
    # flyball governors on the shoulders
    for k, s in enumerate((-1, 1)):
        x = s * .615; z = -.06; G.lathe([(.062, 0), (.05, .02), (.022, .035), (.012, .05), (.012, .17)], (x, 1.18, z), 8, tint="mint", strip="plate"); G.rock((.04,) * 3, (x, 1.36, z), "brass", n=10, mat="Iron", strip="steel")
        n = M.bone(f"Governor{k}", (x, 1.29, z), Travel=lambda t, s=s: dict(rot=(0, 1080 * s * t, 0)), Idle=lambda t, s=s: dict(rot=(0, 180 * s * t, 0)))
        n.cyl(.024, .03, (x, 1.335, z), n=6, tint="copper"); n.cyl(.022, .02, (x, 1.245, z), n=6, tint="copper")
        for d in (-1, 1):
            b = (x + d * .078, 1.285, z); n.rod((x, 1.335, z), b, .007, 4, tint="steel"); n.rod((x, 1.245, z), b, .006, 4, tint="steel"); n.rock((.05,) * 3, b, "red", n=14, mat="Iron", strip="steel")
    # onion lamp
    x, y, z = -.575, .655, .615
    n = M.bone("CageLantern", (x, .835, z), Idle=lambda t: dict(rot=(1.2 * math.cos(TAU * t), 0, 2.5 * S(TAU * t))), Travel=lambda t: dict(rot=(3 * S(TAU * 2 * t), 0, 8 * S(TAU * t - .9))))
    n.lathe([(.028, -.075), (.056, -.04), (.062, 0), (.045, .045), (.03, .06)], (x, y, z), 9, "Lamp", "glow", "glow"); n.lathe([(.07, .045), (.055, .075), (.018, .10), (.012, .18)], (x, y, z), 9, tint="mint", strip="plate"); n.lathe([(0, -.115), (.02, -.09), (.04, -.07), (.03, -.055)], (x, y, z), 8, tint="brass", strip="steel")
    for i in range(4):
        a = TAU * (i + .5) / 4; q = lambda r, h: (x + math.cos(a) * r, y + h, z + S(a) * r); n.rod(q(.036, -.066), q(.066, 0), .005, 4, tint="brass", caps=False); n.rod(q(.066, 0), q(.05, .05), .005, 4, tint="brass", caps=False)
    markers(G); export_lift("lift3", M, .8)


if __name__ == "__main__":
    if len(sys.argv) > 1: start(60 + int(sys.argv[1]), ("33d6c2", 1.3)); dict([("2", lift2), ("3", lift3)])[sys.argv[1]]()
    else:
        for a in "23": subprocess.run([sys.executable, __file__, a], check=True)
