"""Ore crushers, three generations: treadle stamp mill, steam jaw crusher, twin toothed rollers.

python3 build_crusher.py [1 | 2 | 3]   (default: all, one process each)
Ore enters at the top right (`Ore`) and leaves at the lower left (`Load`).
"""
import subprocess
from machinekit import *

S, CO = math.sin, math.cos
GLOW = ("ff6a14", 1.35)            # saturated enough to stay orange after tone mapping
EMBER = hexc("e0501a")


def pose(o, clip, frames, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Fixed pose with an invisible quiver on every channel: the exporter drops constant tracks, and a dropped track
    would leave the part wherever the previous clip stopped."""
    def f(t): w = S(TAU * t); return dict(loc=(loc[0], loc[1] + .0004 * w, loc[2]), rot=(rot[0], rot[1], rot[2] + .03 * w), scale=(scale * (1 + .003 * w) if scale > .01 else .002 + .001 * w,) * 3)
    key_loop(o, clip, frames, f)


def hold(o, clip, frames, names):
    for x in names: pose(o[x], clip, frames)


def strip_last(o):
    """Drop the held Idle track so a livelier one can replace it."""
    ad = o.animation_data
    for tr in [t for t in ad.nla_tracks if t.name.startswith("Idle")]: ad.nla_tracks.remove(tr)


def rest_on(o, frames, rest, key):
    """Idle: a lump lies still at one `path` key."""
    (x, y), s, r = key; pose(o, "Idle", frames, (x - rest[0], y - rest[1], 0), (0, 0, r), s)


def path(keys, t):
    """keys: (time, (x, y), scale, spin degrees), linear between keys."""
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = (t - a[0]) / (b[0] - a[0]); return tuple(a[1][i] + (b[1][i] - a[1][i]) * k for i in (0, 1)), a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k
    return keys[-1][1:]


def ride(o, clip, frames, rest, keys, phase, beats=0, amount=.8):
    """Carry a lump along `keys`; it is scaled to nothing where the loop wraps. beats: stepwise progress in time with the jaws."""
    def f(t):
        p = (t + phase) % 1
        if beats: p = min(1, max(0, p - amount * S(TAU * beats * p) / (TAU * beats)))
        (x, y), s, r = path(keys, p); s = max(s, .001); return dict(loc=(x - rest[0], y - rest[1], 0), rot=(0, 0, r), scale=(s, s, s))
    key_loop(o, clip, frames, f)


def swing(o, clip, frames, a=3, beats=1): key_loop(o, clip, frames, lambda t: dict(rot=(a * .4 * CO(TAU * beats * t), 0, a * S(TAU * beats * t))))


def needle(name, at, L, body):
    """Gauge hand on its own pivot."""
    n = Node(name, at, body); n.box((L * .16, L, .012), (at[0], at[1] + L * .35, at[2]), "Iron", "steel", "red", bevel=0); return n


def dial(n, at, s):
    n.cyl(s, .05, at, n=14, tint="brass", r=(90, 0, 0)); n.cyl(s * .82, .012, (at[0], at[1], at[2] + .026), n=14, mat="Timber", strip="plain", tint="cream", r=(90, 0, 0))


def board(n, a, b, w, t=.035, z=0, lip=.07, tint="ochre_dark", mat="Timber", strip="planks", front=1.0):
    """Trough floor from a to b (x, y) with side lips; w is its width along Z."""
    a, b = Vector((*a, z)), Vector((*b, z)); n.beam(a, b, t, w, mat=mat, strip=strip, tint=tint, bevel=0)
    d = (b - a).normalized(); up = Vector((-d.y, d.x, 0)); up = up if up.y > 0 else -up
    for s, h in ((-1, lip), (1, lip * front)): n.beam(a + up * h * .5 + Vector((0, 0, s * w / 2)), b + up * h * .5 + Vector((0, 0, s * w / 2)), h + t, .035, mat=mat, strip="beam" if mat == "Timber" else "plate", tint=tint, bevel=.008)


# ------------------------------------------------------------------------------------------------ tier 1
def crusher1():
    """Treadle stamp mill: flywheel, bevel gears and camshaft lift three iron-shod stamps and let them drop."""
    B = Node("Body"); YC, ZC, R, XW = 1.30, .185, .21, .50
    CAM = Node("Camshaft", (-.28, YC, ZC), B); WH = Node("Flywheel", (XW, YC, .47), B); ROD = Node("Pitman", (XW + .075, YC, .545), B)
    TR = Node("Treadle", (.06, .13, .47), B); GR = Node("Gravel", (-.28, .42, 0), B); LA = Node("Lantern", (-.80, 1.60, .30), B)
    XS = (-.56, -.28, 0.0); ST = [Node(f"Stamp{i + 1}", (x, .43, 0), B) for i, x in enumerate(XS)]
    # stone footing and sills
    for x, w, h in ((-.62, .50, .15), (-.14, .44, .17), (.29, .40, .14)): B.box((w, h, .86), (x, h / 2, -.02), "Timber", "masonry", "stone", bevel=.03)
    for z in (-.33, .33): B.box((1.36, .11, .12), (-.24, .20, z), tint="ochre_dark")
    # mortar box: high back, low front, iron-strapped
    for i in range(4): B.box((1.0, .135, .06), (-.28, .29 + .14 * i, -.25), strip="beam", tint=("ochre", "ochre_dark", "timber_old")[i % 3], bevel=.012, axis=0)
    B.box((1.0, .15, .07), (-.28, .29, .25), strip="beam", tint="ochre"); B.box((1.02, .035, .085), (-.28, .375, .25), "Iron", "steel", "iron", bevel=.008)
    B.box((.98, .12, .44), (-.28, .29, 0), "Iron", "plate", "iron_dark", bevel=0)
    for x in (-.70, -.42, -.14, .14): B.box((.05, .20, .02), (x, .28, .292), "Iron", "steel", "iron_dark", bevel=.005, axis=1); rivets(B, (x, .23, .307), (x, .34, .307), 2)
    # posts, caps, guides, braces
    for x in (-.82, .26):
        B.box((.14, 1.78, .16), (x, 1.03, 0), tint="ochre", axis=1, bevel=.02)
        for y in (.30, 1.50): B.box((.165, .06, .185), (x, y, 0), "Iron", "steel", "iron_dark", bevel=.008)
        for s in (-1, 1): B.beam((x, .24, s * .36), (x, 1.02, s * .07), .085, tint="ochre_dark")
    for z in (-.105, .105):
        for y, h in ((.90, .11), (1.72, .12)): B.box((1.24, h, .06), (-.28, y, z), tint="timber_old", bevel=.014)
    B.box((1.40, .10, .24), (-.28, 1.925, 0), tint="ochre", bevel=.02)
    for x in (-.42, -.14):
        for z in (-.105, .105): B.box((.05, .11, .15), (x, 1.725, 0), tint="ochre_dark", bevel=0); break
    for x, s in ((-.75, 1), (.19, -1)): B.beam((x, 1.45, .10), (x + s * .20, 1.69, .10), .07, tint="ochre_dark")
    # shingled rain cap, split so the stems poke through in front of the ridge
    for x in (-.70, -.42, -.14, .12): B.box((.24, .035, .34), (x, 2.0, -.02), strip="shingle", tint="roof_teal" if x != -.42 else "roof_moss", r=(12, 0, NOISE.uniform(-3, 3)), bevel=.008)
    # camshaft bearings
    for x in (-.82, .26): B.box((.12, .14, .10), (x, YC, .12), "Iron", "plate", "iron", bevel=.016); B.box((.13, .045, .13), (x, YC + .08, .15), "Iron", "plate", "copper", bevel=.01)
    CAM.rod((-.92, YC, ZC), (.405, YC, ZC), .038, 8, tint="iron_dark"); CAM.rod((-.95, YC, ZC), (-.91, YC, ZC), .055, 6, tint="brass")
    for i, x in enumerate(XS):
        CAM.rod((x - .055, YC, ZC), (x + .055, YC, ZC), .068, 8, tint="iron")
        for k in (0, 180):          # lobe angle 0 points at the stem (-Z)
            with at_base(CAM, T(x, YC, ZC, (60 * i + k, 0, 0))): CAM.extrude([(0, .055), (-.12, .062), (-R + .01, .03), (-R, -.005), (-R + .035, -.045), (-.10, -.05), (0, -.055)], .07, (0, 0, 0), "Iron", "plate", "copper", r=(0, -90, 0), bevel=.008)
    # bevel pair
    def bevel_gear(n, at_, q, tint):
        def go(m):
            m.lathe([(.075, -.035), (.112, .012), (.095, .032), (.03, .032)], (0, 0, 0), 12, tint=tint, strip="plate")
            for i in range(12): a = TAU * i / 12; m.box((.03, .05, .022), (CO(a) * .108, -.004, S(a) * .108), "Iron", "steel", tint, r=(0, -math.degrees(a), 40), bevel=0)
        n._oriented(q, Vector(at_), go)
    bevel_gear(CAM, (XW - .10, YC, ZC), Vector((0, 1, 0)).rotation_difference(Vector((-1, 0, 0))), "brass")
    bevel_gear(WH, (XW, YC, ZC + .10), Vector((0, 1, 0)).rotation_difference(Vector((0, 0, 1))), "copper")
    # flywheel with its own trestle
    for x in (XW - .20, XW + .20): B.beam((x, .06, .37), (XW + (x - XW) * .18, YC - .05, .37), .085, .075, tint="ochre")
    for z in (.37,): B.box((.62, .10, .13), (XW, .05, z), tint="ochre_dark"); B.box((.30, .07, .06), (XW, .62, z), tint="ochre_dark"); B.box((.16, .14, .085), (XW, YC, z), "Iron", "plate", "iron", bevel=.02)
    WH.rod((XW, YC, ZC + .08), (XW, YC, .54), .028, 8, tint="iron_dark")
    WH.ring(.42, .085, .07, (XW, YC, .47), 20, mat="Timber", strip="beam", tint="roof_red", r=(90, 0, 0), sharp=40); WH.ring(.428, .035, .02, (XW, YC, .47), 20, tint="iron_dark", r=(90, 0, 0))
    for i in range(6):
        a = 60 * i + 30; c, s = CO(math.radians(a)), S(math.radians(a)); WH.box((.31, .06, .045), (XW + c * .20, YC + s * .20, .47), tint="ochre", r=(0, 0, a), bevel=.008)
        a = math.radians(60 * i); WH.cyl(.02, .10, (XW + CO(a) * .385, YC + S(a) * .385, .53), n=6, tint="brass", r=(90, 0, 0))
    WH.cyl(.075, .11, (XW, YC, .47), n=10, tint="iron", r=(90, 0, 0), bevel=.012); WH.cyl(.02, .07, (XW + .075, YC, .54), n=6, tint="brass", r=(90, 0, 0)); WH.box((.13, .05, .02), (XW + .035, YC, .527), "Iron", "steel", "iron_dark", bevel=0)
    L = 1.06
    ROD.box((.036, L - .06, .026), (XW + .075, YC - L / 2, .555), tint="timber_old", axis=1, bevel=.006)
    for y in (YC, YC - L): ROD.cyl(.036, .032, (XW + .075, y, .555), n=8, tint="iron", r=(90, 0, 0))
    r = .075; y_end = lambda a: YC - rod_angle(-a, r, L)[0]; y0 = y_end(0)
    TR.beam((.02, .13, .47), (XW + .08, y0, .47), .045, .20, strip="planks", tint="ochre_dark", bevel=.01); TR.cyl(.03, .26, (.06, .13, .47), n=8, tint="iron_dark", r=(90, 0, 0))
    TR.cyl(.018, .09, (XW, y0, .54), n=6, tint="brass", r=(90, 0, 0)); TR.box((.10, .02, .19), (.40, y0 - .0 + .012, .47), "Timber", "cloth", "leather", bevel=0)
    for z in (.36, .58): B.box((.09, .16, .035), (.06, .08, z), "Iron", "plate", "iron_dark", bevel=.008)
    # stamps
    for i, (n, x) in enumerate(zip(ST, XS)):
        n.box((.07, 1.30, .07), (x, 1.32, 0), "Iron", "steel", "iron", bevel=.012, axis=1)
        n.cyl(.105, .22, (x, .54, 0), n=10, tint="iron_dark", strip="plate", bevel=.02); n.cyl(.088, .05, (x, .45, 0), n=10, tint="steel"); n.ring(.112, .04, .02, (x, .60, 0), 10, tint="copper")
        n.box((.13, .085, .20), (x, YC - R * S(math.radians(20)) + .043, .045), "Iron", "plate", ("mint", "brass", "roof_red")[i], bevel=.016)
        n.lathe([(.05, 0), (.062, .03), (.045, .06), (0, .075)], (x, 1.965, 0), 8, tint=("mint", "brass", "roof_red")[i], strip="steel")
    # ore in the box, feed chute, front apron, tub
    for i in range(13): x = -.74 + .92 * i / 12; ore_lump(GR, (x, .40 + NOISE.uniform(-.01, .02), .15 if i % 2 else -.15), NOISE.uniform(.07, .11), bright=i % 4 == 1)
    board(B, (.98, 1.86), (.10, .84), .26, z=-.30, lip=.12)
    B.beam((.86, .02, -.30), (.86, 1.70, -.30), .09, tint="ochre"); B.beam((.34, .1, -.30), (.84, .95, -.30), .07, tint="ochre_dark"); B.box((.20, .08, .30), (.86, .04, -.30), tint="ochre_dark")
    for i in range(7): k = i / 6; ore_lump(B, (.93 - .74 * k, 1.875 - .86 * k, -.30 + NOISE.uniform(-.06, .06)), NOISE.uniform(.10, .14), bright=i == 3)
    B.box((1.0, .03, .22), (-.28, .30, .385), "Iron", "plate", "copper_dark", r=(38, 0, 0), bevel=0, axis=0)
    for x in (-.78, .22): B.box((.035, .10, .25), (x, .315, .39), tint="ochre_dark", r=(38, 0, 0), bevel=0)
    board(B, (.18, .20), (-.80, .13), .13, z=.50, lip=.05, tint="timber_old")
    for i in range(9): ore_lump(B, (.05 - .09 * i, .215 - .006 * i, .50 + NOISE.uniform(-.03, .03)), NOISE.uniform(.035, .055), bright=i % 3 == 0)
    B.lathe([(.10, 0), (.125, .20), (.105, .20), (.095, .10)], (-.875, .0, .47), 10, "Timber", "planks", "ochre", axis=1); B.ring(.128, .03, .014, (-.875, .15, .47), 10, tint="iron_dark")
    for i in range(5): ore_lump(B, (-.875 + CO(i * 1.3) * .05, .185, .47 + S(i * 1.3) * .05), .06, bright=i % 2 == 0)
    B.beam((-.82, 1.62, .05), (-.80, 1.62, .33), .045, tint="ochre_dark", bevel=0); lantern(LA, (-.80, 1.44, .30), .85, .05)
    # shovel and spare shoe lean on the side
    B.rod((-.955, .02, .16), (-.90, .95, .10), .016, 6, mat="Timber", strip="beam", tint="timber_old"); B.box((.10, .17, .02), (-.955, .10, .165), "Iron", "steel", "iron", r=(-4, 12, -3), bevel=.006)
    Marker("Ore", (.90, 1.90, -.30), B); Marker("Load", (-.87, .22, .47), B); Marker("Lamp", (-.80, 1.44, .30), LA)

    def anim(o):
        N = 60; hold(o, "Idle", 60, [n.name for n in Node.all if n.name not in ("Body", "Lantern")]); swing(o["Lantern"], "Idle", 60, 4); swing(o["Lantern"], "Work", N, 7, 2)
        spin(o["Camshaft"], "Work", N, 0); spin(o["Flywheel"], "Work", N, 2, -1)
        lo, hi = math.radians(-20), math.radians(75)
        def lift(t, i):
            u = (TAU * t + math.radians(60 * i)) % math.pi
            if u > math.pi + lo: u -= math.pi
            if u <= hi: return R * (S(u) - S(lo))
            k = (u - hi) / math.radians(38); top = R * (S(hi) - S(lo))
            if k < 1: return top * (1 - k * k)
            j = (u - hi - math.radians(38)) / math.radians(20); return .014 * S(math.pi * j) if j < 1 else 0
        for i in range(3): move(o[f"Stamp{i + 1}"], "Work", N, lambda t, i=i: dict(loc=(0, lift(t, i), 0)))
        strip_last(o["Pitman"]); pose(o["Pitman"], "Idle", 60, rot=(0, 0, -math.degrees(math.asin(r / L))))
        def pin(t): a = -TAU * t; return r * CO(a), r * S(a)
        move(o["Pitman"], "Work", N, lambda t: dict(loc=(pin(t)[0] - r, pin(t)[1], 0), rot=(0, 0, -math.degrees(math.asin(pin(t)[0] / L)))))
        a0 = math.atan2(y0 - .13, XW - .06)
        def tread(t): x, y = pin(t); ye = YC + y - math.sqrt(L * L - x * x); return dict(rot=(0, 0, math.degrees(math.atan2(ye - .13, XW - .06) - a0)))
        move(o["Treadle"], "Work", N, tread)
        hit = math.radians(113) / math.pi
        def hop(t): k = (t * 6 - hit * 3) % 1; return dict(loc=(0, .035 * max(0, S(math.pi * min(1, k * 1.8))), 0), rot=(0, 0, .5 * S(TAU * 3 * t)))
        move(o["Gravel"], "Work", N, hop)
    done("machine_crusher1", anim)


# ------------------------------------------------------------------------------------------------ tier 2
def crusher2():
    """Steam jaw crusher. The swing jaw is a real four-bar: eccentric at the top, toggle plate at the bottom."""
    E, e, Q = Vector((-.28, 1.42)), .045, Vector((-.36, .50)); RP, L, ZR = .13, .52, .515
    def jaw(a, Lj=.93, Lt=.52):
        t = E + Vector((CO(a), S(a))) * e; d = t - Q; D = d.length; x = (Lt * Lt - Lj * Lj + D * D) / (2 * D); h = math.sqrt(Lt * Lt - x * x); u = d / D; return t, Q + u * x + Vector((u.y, -u.x)) * h
    t0, j0 = jaw(0)
    B = Node("Body"); W = Node("Flywheel", (*E, .40), B); J = Node("SwingJaw", (*t0, 0), B); TG = Node("Toggle", (*Q, 0), B); PR = Node("ConnectingRod", (E.x + RP, E.y, ZR), B); y_s = E.y - math.sqrt(L * L - RP * RP)
    P = Node("Piston", (E.x, y_s, ZR), B); CH = Node("Chute", (-.3, .3, 0), B); ND = needle("Needle", (.80, .95, .378), .06, B); LA = Node("Lantern", (.93, 1.62, .33), B)
    # girders
    for z in (-.36, .33): B.box((1.86, .12, .13), (0, .06, z), "Iron", "plate", "iron_dark", bevel=.014); rivets(B, (-.85, .06, z + .07), (.85, .06, z + .07), 9) if z > 0 else None
    for x in (-.88, .1, .80): B.box((.12, .09, .60), (x, .055, 0), "Iron", "plate", "iron_dark", bevel=0)
    # rear cheek plate, right column that backs the fixed jaw
    B.extrude([(-.66, .12), (.86, .12), (.86, 1.46), (.62, 1.66), (-.52, 1.66), (-.66, 1.46)], .05, (0, 0, -.33), "Iron", "plate", "mint_dark", bevel=.01)
    for x in (-.45, .05, .5): B.box((.05, 1.36, .05), (x, .86, -.29), "Iron", "plate", "mint", bevel=0, axis=1)
    FJ = [(.70, 1.62), (.34, .56)]
    def teeth(a, b, k, depth, side):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); m = Vector((d.y, -d.x)) * side; out = []
        for i in range(k): out += [a.lerp(b, i / k), a.lerp(b, (i + .5) / k) + m * depth]
        return [tuple(p) for p in out + [b]]
    B.extrude(teeth(*FJ, 9, .045, 1) + [(.44, .50), (.82, 1.62)], .52, (0, 0, -.02), "Iron", "plate", "steel", smooth=False)
    B.extrude([(.46, .50), (.46, .12), (.92, .12), (.92, 1.55), (.84, 1.62)], .46, (0, 0, -.03), "Iron", "plate", "mint", bevel=.012)
    for y in (.32, .68, 1.30): B.box((.50 - .22 * max(0, y - .5), .07, .06), (.70 + .10 * max(0, y - .5), y, .235), "Iron", "steel", "brass", bevel=.012)
    for y in (.32, .68, 1.30): rivets(B, (.62 + .10 * max(0, y - .5), y, .275), (.87, y, .275), 3, tint="iron_dark")
    dial(B, (.80, .95, .345), .095); B.cyl(.07, .14, (.80, .95, .26), n=10, tint="iron_dark", r=(90, 0, 0))
    # shaft pedestal: two raked legs to the girder, bearing at E, on the front and rear planes
    for z in (-.27, .27):
        B.beam((-.60, .10, z), (E.x - .06, E.y - .08, z), .11, .07, mat="Iron", strip="plate", tint="mint"); B.cyl(.13, .09, (*E, z), n=12, tint="brass", strip="plate", r=(90, 0, 0), bevel=.014)
    B.beam((-.55, .50, .27), (-.33, .50, .27), .09, .07, mat="Iron", strip="plate", tint="mint_dark"); B.rod((Q.x, Q.y, -.32), (Q.x, Q.y, .33), .045, 8, tint="iron_dark"); B.cyl(.03, .02, (Q.x, Q.y, .335), n=6, tint="brass", r=(90, 0, 0))
    B.beam((-.56, 1.10, .27), (-.66, .16, .27), .07, .05, mat="Iron", strip="plate", tint="mint_dark")
    # hopper: flared, open front lip, hazard edge
    for z, h in ((-.33, .50), (.27, .30)):
        B.extrude([(.04, 1.62), (.80, 1.62), (.99, 1.62 + h), (-.10, 1.62 + h)], .035, (0, 0, z), "Iron", "plate", "copper", bevel=.008)
        if z > 0: hazard(B, (1.06, .06, .05), (.445, 1.62 + h, z + .006), stripes=9)
    for (a, b), t in ((((.82, 1.60), (1.0, 2.12)), "copper"), (((.02, 1.60), (-.11, 2.12)), "copper_dark")): B.beam((*a, -.03), (*b, -.03), .035, .60, mat="Iron", strip="plate", tint=t)
    for i in range(11): ore_lump(B, (.08 + .064 * i + NOISE.uniform(-.02, .02), 1.93 + NOISE.uniform(-.02, .08), (-.16, .02, .13)[i % 3]), NOISE.uniform(.14, .2), "stone_warm" if i % 2 else "stone", bright=i % 5 == 2)
    # swing jaw
    J.cyl(.12, .36, (*t0, 0), n=12, tint="iron", r=(90, 0, 0), bevel=.014); J.cyl(.075, .40, (*t0, 0), n=10, tint="brass", r=(90, 0, 0))
    top, bot = Vector((t0.x + .17, t0.y - .02)), Vector((j0.x + .085, j0.y - .03))
    J.extrude([(t0.x - .02, t0.y + .11), (t0.x + .12, t0.y + .07)] + [(p[0], p[1]) for p in teeth(top, bot, 8, .045, -1)] + [(j0.x - .03, j0.y - .05), (j0.x - .07, j0.y + .05), (t0.x - .11, t0.y - .02)], .34, (0, 0, -.02), "Iron", "plate", "iron", smooth=False)
    c = (t0 + j0) / 2; ang = math.degrees(math.atan2(j0.y - t0.y, j0.x - t0.x)); J.box((.56, .06, .02), (c.x + .01, c.y, .160), "Iron", "steel", "red", r=(0, 0, ang), bevel=.006)
    J.cyl(.05, .38, (*j0, 0), n=8, tint="brass", r=(90, 0, 0))
    TG.beam((*Q, 0), (*j0, 0), .06, .30, mat="Iron", strip="plate", tint="copper", bevel=.012); TG.cyl(.055, .33, (*Q, 0), n=8, tint="iron", r=(90, 0, 0))
    # flywheel, crank, rod, piston, cylinder
    W.rod((*E, -.34), (*E, .49), .045, 8, tint="iron_dark"); W.ring(.42, .10, .075, (*E, .40), 22, tint="roof_red", strip="plate", r=(90, 0, 0), sharp=40); W.ring(.427, .04, .02, (*E, .40), 22, tint="brass", r=(90, 0, 0))
    for i in range(5):
        a = 72 * i + 36; k = math.radians(a); W.box((.31, .065, .05), (E.x + CO(k) * .20, E.y + S(k) * .20, .40), "Iron", "plate", "roof_red", r=(0, 0, a), bevel=.01)
    k = math.radians(180); W.extrude([(CO(k + q) * R_, S(k + q) * R_) for q, R_ in [(-.75 + .25 * i, .35) for i in range(7)] + [(.75 - .25 * i, .24) for i in range(7)]], .07, (*E, .40), "Iron", "plate", "iron_dark", bevel=.008)
    W.cyl(.10, .13, (*E, .41), n=12, tint="iron", r=(90, 0, 0), bevel=.014); W.beam((E.x - .03, E.y, .475), (E.x + RP + .02, E.y, .475), .08, .025, mat="Iron", strip="steel", tint="steel"); W.cyl(.024, .09, (E.x + RP, E.y, ZR), n=8, tint="brass", r=(90, 0, 0))
    PR.box((.045, L - .06, .026), (E.x + RP, E.y - L / 2, ZR), "Iron", "steel", "steel", axis=1, bevel=.006)
    for y in (E.y, E.y - L): PR.cyl(.045, .034, (E.x + RP, y, ZR), n=10, tint="iron", r=(90, 0, 0))
    P.box((.10, .08, .05), (E.x, y_s, ZR - .02), "Iron", "plate", "iron_dark", bevel=.01); P.cyl(.02, .06, (E.x, y_s, ZR), n=6, tint="brass", r=(90, 0, 0)); P.cyl(.018, .46, (E.x, y_s - .26, ZR), n=8, tint="steel")
    B.cyl(.092, .44, (E.x, .36, .50), n=12, tint="copper", strip="plate", bevel=.012)
    for y in (.17, .36, .55): B.cyl(.105, .035, (E.x, y, .49), n=12, tint="brass")
    B.box((.26, .07, .24), (E.x, .115, .46), "Iron", "plate", "iron_dark", bevel=.012); B.cyl(.035, .05, (E.x, .60, ZR), n=8, tint="iron_dark")
    for s in (-1, 1): B.box((.022, .52, .03), (E.x + s * .072, .83, ZR - .03), "Iron", "steel", "iron", bevel=0, axis=1)
    B.box((.22, .05, .05), (E.x, 1.075, ZR - .055), "Iron", "plate", "iron_dark", bevel=0); B.beam((E.x, 1.09, .26), (E.x, 1.09, .47), .05, mat="Iron", strip="plate", tint="iron_dark", bevel=0)
    # boiler
    bx, bz = -.79, -.33
    B.lathe([(.18, 0), (.19, .06), (.17, .08), (.17, 1.30), (.13, 1.42), (.075, 1.47)], (bx, .02, bz), 14, tint="copper_dark", strip="plate"); B.cyl(.06, .66, (bx, 1.80, bz), n=10, tint="iron_dark", r2=.055); B.lathe([(.06, 0), (.095, .05), (.095, .09), (.07, .09)], (bx, 2.08, bz), 10, tint="copper")
    for y in (.45, .98, 1.28): B.ring(.182, .04, .018, (bx, y, bz), 14, tint="brass")
    B.box((.17, .19, .05), (bx, .73, bz + .165), "Iron", "plate", "iron_dark", bevel=.012); B.box((.12, .13, .02), (bx, .73, bz + .188), "Crystal", "glow", EMBER, bevel=0)
    for x in (-.03, 0, .03): B.box((.013, .15, .015), (bx + x, .73, bz + .20), "Iron", "steel", "iron_dark", bevel=0)
    pipe(B, [(bx + .12, 1.15, bz + .12), (bx + .02, 1.15, .42), (bx + .02, .52, .42), (E.x - .08, .52, .46)], .028, "copper"); valve(B, (bx + .02, .86, .475), .06)
    # shaking discharge chute
    board(CH, (.44, .43), (-.96, .155), .40, z=-.02, lip=.09, front=.25, tint="iron", mat="Iron", strip="plate")
    for i in range(16): k = i / 15; ore_lump(CH, (.22 - 1.10 * k, .45 - .216 * k, -.02 + NOISE.uniform(-.12, .13)), NOISE.uniform(.06, .10), bright=i % 4 == 0)
    B.beam((1.0, 1.66, -.03), (.93, 1.66, .34), .04, mat="Iron", strip="steel", tint="iron_dark", bevel=0); lantern(LA, (.93, 1.48, .33), .8, .05)
    RK = []; keys = [(0, (.40, 1.82), .001, 0), (.05, (.37, 1.66), 1.0, 20), (.30, (.32, 1.28), .92, 60), (.52, (.265, .97), .62, 95), (.68, (.265, .72), .34, 130), (.74, (.24, .47), .30, 260), (.97, (-.80, .255), .28, 700), (1, (-.93, .19), .001, 760)]
    for i in range(3):
        n = Node(f"Rock{i + 1}", (.36, 1.62, .06), B); RK.append(n); ore_lump(n, (.36, 1.62, .06), .27, ("stone_warm", "stone", "stone_warm")[i], bright=i == 1)
    Marker("Ore", (.45, 2.1, 0), B); Marker("Load", (-.95, .2, 0), B); Marker("Lamp", (.93, 1.48, .33), LA); Marker("Smoke", (bx, 2.18, bz), B)

    def anim(o):
        N = 120; TN = 4; hold(o, "Idle", 60, [n.name for n in Node.all if n.name not in ("Body", "Lantern", "Needle") and not n.name.startswith("Rock")])
        swing(o["Lantern"], "Idle", 60, 4); swing(o["Lantern"], "Work", N, 5, 4); move(o["Needle"], "Idle", 60, lambda t: dict(rot=(0, 0, 50 + 5 * S(TAU * t))))
        for i in range(3): pose(o[f"Rock{i + 1}"], "Idle", 60, scale=.001); ride(o[f"Rock{i + 1}"], "Work", N, (.36, 1.62), keys, i / 3, 4)
        strip_last(o["ConnectingRod"]); pose(o["ConnectingRod"], "Idle", 60, rot=(0, 0, -math.degrees(math.asin(RP / L))))
        A = lambda t: -TAU * TN * t
        spin(o["Flywheel"], "Work", N, 2, -TN)
        def fj(t): a, b = jaw(A(t)); return dict(loc=(a.x - t0.x, a.y - t0.y, 0), rot=(0, 0, math.degrees(math.atan2(b.y - a.y, b.x - a.x) - math.atan2(j0.y - t0.y, j0.x - t0.x))))
        def ft(t): _, b = jaw(A(t)); return dict(rot=(0, 0, math.degrees(math.atan2(b.y - Q.y, b.x - Q.x) - math.atan2(j0.y - Q.y, j0.x - Q.x))))
        move(o["SwingJaw"], "Work", N, fj); move(o["Toggle"], "Work", N, ft)
        def pin(t): return RP * CO(A(t)), RP * S(A(t))
        move(o["ConnectingRod"], "Work", N, lambda t: dict(loc=(pin(t)[0] - RP, pin(t)[1], 0), rot=(0, 0, -math.degrees(math.asin(pin(t)[0] / L)))))
        move(o["Piston"], "Work", N, lambda t: dict(loc=(0, E.y + pin(t)[1] - math.sqrt(L * L - pin(t)[0] ** 2) - y_s, 0)))
        shake(o["Chute"], "Work", N, .008, 16, .25); move(o["Needle"], "Work", N, lambda t: dict(rot=(0, 0, -35 + 22 * S(TAU * 4 * t) + 6 * S(TAU * 12 * t))))
    done("machine_crusher2", anim)


# ------------------------------------------------------------------------------------------------ tier 3
def crusher3():
    """Armoured twin-roller crusher: heat-veined toothed drums between two boiler towers, hydraulic rams on the bearings."""
    B = Node("Body"); XR, YR, RR = .262, .98, .235; TX = .76
    YK = [Node("RamLeft", (-XR, YR, .36), B), Node("RamRight", (XR, YR, .36), B)]; RL = [Node("RollerLeft", (-XR, YR, 0), YK[0]), Node("RollerRight", (XR, YR, 0), YK[1])]
    TRAY = Node("Tray", (-.3, .4, 0), B); GOV = Node("Governor", (TX, 1.86, 0), B); PL = Node("Plunger", (-TX, 1.86, 0), B); ND = [needle("NeedleLeft", (-TX, 1.33, .272), .055, B), needle("NeedleRight", (TX, 1.33, .272), .055, B)]
    # stepped plinth
    B.box((1.96, .13, 1.04), (0, .065, 0), "Iron", "plate", "iron_dark", bevel=.025); hazard(B, (1.80, .06, .02), (0, .07, .522), stripes=16)
    B.box((.56, .42, .62), (.66, .33, 0), "Iron", "plate", "mint_dark", bevel=.03)
    for z in (-.27, .27):
        for x in (-.90, -.60): B.box((.09, .44, .09), (x, .34, z), "Iron", "plate", "mint_dark", bevel=.014, axis=1)
    B.box((.46, .07, .64), (-.75, .545, 0), "Iron", "plate", "brass", bevel=.014); B.box((.60, .07, .66), (.68, .545, 0), "Iron", "plate", "brass", bevel=.014)
    # towers
    for sx in (-1, 1):
        B.lathe([(.205, 0), (.22, .03), (.22, .95), (.205, .98)], (sx * TX, .58, 0), 16, tint="mint", strip="plate"); B.lathe([(.235, 0), (.235, .07), (.19, .13), (.10, .20), (.07, .22), (.07, .27)], (sx * TX, 1.55, 0), 16, tint="brass", strip="plate")
        for y in (.68, 1.13, 1.47): B.ring(.236, .05, .022, (sx * TX, y, 0), 16, tint="copper", strip="plate")
        for i in range(5): a = math.radians(20 + 35 * i); B.cyl(.012, .02, (sx * TX + CO(a) * .236, 1.13, S(a) * .236), n=5, tint="brass", r=(0, -math.degrees(a), 90))
        dial(B, (sx * TX, 1.33, .24), .085)
        # heat grille low on each tower
        for i in range(3): B.box((.17, .022, .03), (sx * TX, .76 + .05 * i, .212), "Crystal", "glow", EMBER, bevel=0)
        B.box((.22, .19, .03), (sx * TX, .81, .200), "Iron", "plate", "iron_dark", bevel=.008)
        # stacks lean out behind
        B.rod((sx * .50, 1.35, -.36), (sx * .50, 2.02, -.36), .062, 10, tint="copper_dark"); B.lathe([(.062, 0), (.10, .06), (.10, .11), (.075, .11)], (sx * .50, 2.0, -.36), 10, tint="brass"); B.ring(.074, .04, .02, (sx * .50, 1.72, -.36), 10, tint="brass")
        # ram cylinder on a bracket
        B.rod((sx * .985, YR, .36), (sx * .60, YR, .36), .068, 10, tint="iron"); 
        for x in (.965, .62): B.rod((sx * (x + .018), YR, .36), (sx * (x - .018), YR, .36), .084, 10, tint="brass")
        B.box((.12, .16, .20), (sx * .80, YR, .26), "Iron", "plate", "iron_dark", bevel=.014); pipe(B, [(sx * .88, YR + .05, .36), (sx * .88, 1.20, .33), (sx * .88, 1.20, .15)], .02, "copper", sides=6)
    # roller chamber: furnace-lit back, arch and jambs
    B.box((1.12, 1.10, .06), (0, 1.03, -.33), "Iron", "plate", "iron_dark", bevel=0)
    for i in range(5): x = -.36 + .18 * i; B.box((.035, .60 if i % 2 else .74, .02), (x, .92, -.295), "Crystal", "glow", EMBER, bevel=0)
    for s in (-1, 1): B.box((.06, 1.0, .58), (s * .545, 1.06, -.04), "Iron", "plate", "mint_dark", bevel=0, axis=1)
    arch = [(-.56, 1.60), (.56, 1.60), (.56, 1.30)] + [(.50 * CO(a), 1.24 + .13 * S(a)) for a in [math.pi * i / 10 for i in range(11)]] + [(-.56, 1.30)]
    B.extrude(arch, .06, (0, 0, .27), "Iron", "plate", "mint", bevel=.01); hazard(B, (1.10, .07, .03), (0, 1.52, .305), stripes=10); rivets(B, (-.50, 1.44, .305), (.50, 1.44, .305), 8, .016)
    # crown hopper with cutter teeth
    for s in (-1, 1):
        B.beam((s * .22, 1.50, -.02), (s * .66, 2.02, -.02), .045, .60, mat="Iron", strip="plate", tint="mint"); B.box((.10, .06, .68), (s * .655, 2.03, -.02), "Iron", "steel", "brass", r=(0, 0, s * 20), bevel=.012)
        B.extrude([(-.24, 1.56), (.24, 1.56), (.66, 2.02 - (.12 if s > 0 else 0)), (.45, 1.96 - (.12 if s > 0 else 0)), (.22, 2.04 - (.12 if s > 0 else 0)), (0, 1.96 - (.12 if s > 0 else 0)), (-.22, 2.04 - (.12 if s > 0 else 0)), (-.45, 1.96 - (.12 if s > 0 else 0)), (-.66, 2.02 - (.12 if s > 0 else 0))], .04, (0, 0, s * .29 - .02), "Iron", "plate", "copper" if s > 0 else "copper_dark", bevel=.008)
    for i in range(12): ore_lump(B, (-.40 + .072 * i + NOISE.uniform(-.02, .02), 1.90 + NOISE.uniform(-.02, .07), (-.16, .02, .14)[i % 3]), NOISE.uniform(.15, .22), "stone_warm" if i % 2 else "stone", bright=i % 5 == 1)
    # rollers: 9 tooth rows, the two drums out of step by half a tooth
    for k, (n, s) in enumerate(zip(RL, (-1, 1))):
        c = (s * XR, YR); n.cyl(RR - .045, .50, (*c, -.03), n=18, tint="iron_dark", strip="plate", r=(90, 0, 0)); n.rod((*c, -.30), (*c, .40), .045, 8, tint="iron_dark")
        n.cyl(RR - .075, .02, (*c, .225), n=16, mat="Crystal", strip="glow", tint=EMBER, r=(90, 0, 0)); n.cyl(.10, .06, (*c, .235), n=12, tint="brass", r=(90, 0, 0), bevel=.012)
        for i in range(9):
            a = 40 * i + (20 if k else 0) + (180 if k else 0); q = math.radians(a)
            for j, z in enumerate((-.19, -.03, .13)):
                b = q + math.radians(0 if j != 1 else 9); n.lathe([(.062, -.03), (.052, .02), (.012, .075)], (c[0] + CO(b) * (RR - .055), c[1] + S(b) * (RR - .055), z + .02), 4, tint="steel" if j != 1 else "brass", strip="steel", r=(0, 0, math.degrees(b) - 90), smooth=False)
            n.box((RR - .11, .034, .03), (c[0] + CO(q) * .125, c[1] + S(q) * .125, .238), "Iron", "steel", "iron", r=(0, 0, a), bevel=0)
    for n, s in zip(YK, (-1, 1)):
        n.rod((s * .66, YR, .36), (s * XR, YR, .36), .034, 8, tint="steel"); n.cyl(.082, .10, (s * XR, YR, .36), n=12, tint="red", strip="plate", r=(90, 0, 0), bevel=.014); n.cyl(.04, .03, (s * XR, YR, .42), n=6, tint="brass", r=(90, 0, 0))
    # governor and plunger
    GOV.rod((TX, 1.80, 0), (TX, 2.14, 0), .018, 6, tint="steel"); GOV.cyl(.045, .04, (TX, 2.13, 0), n=8, tint="brass"); GOV.cyl(.05, .04, (TX, 1.91, 0), n=8, tint="copper")
    for s in (-1, 1): GOV.rod((TX + s * .03, 2.12, 0), (TX + s * .135, 2.01, 0), .011, 5, tint="iron"); GOV.rod((TX + s * .135, 2.01, 0), (TX + s * .04, 1.92, 0), .011, 5, tint="iron"); GOV.lathe([(0, -.05), (.036, -.034), (.05, 0), (.036, .034), (0, .05)], (TX + s * .145, 2.01, 0), 8, tint="red", strip="steel", caps=False)
    B.cyl(.085, .06, (-TX, 1.84, 0), n=10, tint="copper"); PL.cyl(.042, .22, (-TX, 1.90, 0), n=8, tint="steel"); PL.cyl(.085, .05, (-TX, 2.03, 0), n=10, tint="red", bevel=.012); PL.cyl(.035, .03, (-TX, 2.065, 0), n=6, tint="brass")
    # discharge tray runs out under the left tower
    board(TRAY, (.36, .50), (-.98, .235), .40, z=0, lip=.08, front=.25, tint="copper_dark", mat="Iron", strip="plate")
    for i in range(18): k = i / 17; ore_lump(TRAY, (.28 - 1.18 * k, .525 - .234 * k, NOISE.uniform(-.12, .13)), NOISE.uniform(.06, .09), bright=i % 3 == 0)
    B.box((.10, .34, .62), (.38, .36, 0), "Iron", "plate", "iron_dark", bevel=0)
    keys = [(0, (.02, 1.82), .001, 0), (.05, (.0, 1.72), .9, 10), (.22, (0, 1.42), 1, 40), (.36, (0, 1.24), .95, 70), (.50, (0, 1.02), .5, 100), (.56, (0, .80), .40, 150), (.62, (-.04, .49), .36, 260), (.97, (-.86, .33), .34, 640), (1, (-.96, .25), .001, 700)]
    for i in range(4): n = Node(f"Rock{i + 1}", (0, 1.42, .05), B); ore_lump(n, (0, 1.42, .05), .23, ("stone_warm", "stone")[i % 2], bright=i % 2 == 1)
    FR = [Node(f"Embers{i + 1}", (0, .72, 0), B) for i in range(2)]
    for n in FR:
        for i in range(6): n.rock((.055, .04, .05), (NOISE.uniform(-.09, .09), .72 + NOISE.uniform(-.07, .07), NOISE.uniform(-.1, .16)), EMBER, n=6, mat="Crystal", strip="glow")
    Marker("Ore", (0, 2.1, 0), B); Marker("Load", (-.97, .3, 0), B); Marker("Smoke", (-.50, 2.13, -.36), B); Marker("Smoke2", (.50, 2.13, -.36), B); Marker("Lamp", (0, .75, .35), B)

    def anim(o):
        N = 120; hold(o, "Idle", 60, ["RamLeft", "RamRight", "RollerLeft", "RollerRight", "Tray"]); spin(o["Governor"], "Idle", 60, 1); spin(o["Governor"], "Work", N, 1, 8)
        move(o["Plunger"], "Idle", 60, lambda t: dict(loc=(0, .015 * S(TAU * t), 0))); move(o["Plunger"], "Work", N, lambda t: dict(loc=(0, .032 + .045 * S(TAU * 4 * t), 0)))
        for x, a, ph in (("NeedleLeft", 40, 0), ("NeedleRight", -10, .3)):
            move(o[x], "Idle", 60, lambda t, a=a, ph=ph: dict(rot=(0, 0, a + 6 * S(TAU * (t + ph))))); move(o[x], "Work", N, lambda t, a=a, ph=ph: dict(rot=(0, 0, a - 40 + 24 * S(TAU * (4 * t + ph)) + 7 * S(TAU * 12 * t))))
        spin(o["RollerLeft"], "Work", N, 2, -2); spin(o["RollerRight"], "Work", N, 2, 2)
        give = lambda t: .020 * max(0, S(TAU * 4 * t + .6)) ** 2 + .003 * S(TAU * 20 * t)
        move(o["RamLeft"], "Work", N, lambda t: dict(loc=(-give(t), 0, 0))); move(o["RamRight"], "Work", N, lambda t: dict(loc=(give(t), 0, 0))); shake(o["Tray"], "Work", N, .006, 16, .2)
        for i in range(4):
            ride(o[f"Rock{i + 1}"], "Work", N, (0, 1.42), keys, i / 4); pose(o[f"Rock{i + 1}"], "Idle", 60, scale=.001)
        fall = [(0, (0, .86), .001, 0), (.10, (0, .84), 1.0, 20), (.75, (0, .52), .8, 120), (1, (-.03, .47), .001, 150)]
        for i in range(2): key_loop(o[f"Embers{i + 1}"], "Work", N, lambda t, i=i: embers(fall, (t * 4 + i * .5) % 1)); pose(o[f"Embers{i + 1}"], "Idle", 60, scale=.001)
    done("machine_crusher3", anim)


def embers(keys, t): (x, y), s, r = path(keys, t); return dict(loc=(x, y - .72, 0), rot=(0, 0, r), scale=(s, s, s))


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] in "123": start(70 + int(sys.argv[1]), GLOW); globals()["crusher" + sys.argv[1]]()
    else:
        for a in "123": subprocess.run([sys.executable, __file__, a], check=True)
