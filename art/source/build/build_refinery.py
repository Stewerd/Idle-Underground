"""Ore refineries, three generations: bottle kiln with bellows and ladle, tilting converter with casting table, refinery tower with coin press.

python3 build_refinery.py [1 | 2 | 3]   (default: all, one process each)
Ore enters at the right (`Ore`), finished bars leave at the lower left (`Load`).
"""
import subprocess
from build_crusher import *


def flame(n, at, s, count=5, spread=.10, tint="ff8a28", core="ffd27a"):
    """Bundle of leaning tongues, brightest in the middle."""
    for i in range(count):
        a = i * 2.4; k = 0 if i == 0 else 1; h = s * (1 - .38 * k) * NOISE.uniform(.85, 1.1); b = Vector(at) + Vector((CO(a) * spread * k, 0, S(a) * spread * k * .7))
        n.lathe([(.0, -.02), (h * .20, h * .16), (h * .22, h * .32), (h * .10, h * .68), (0, h)], b, 6, "Crystal", "glow", hexc(core if i == 0 else tint), r=(0, NOISE.uniform(0, 60), -CO(a) * 13 * k), caps=False, smooth=False)


def bar(n, at, tint="brass", mat="Iron", strip="steel", s=1.0, L=.20): n.box((L * s, .065 * s, .11 * s), (at[0], at[1] + .0325, at[2]), mat, strip, tint, taper=(.84, .72), bevel=.008 if mat == "Iron" else 0)


def flicker(o, clip, frames, level, beats=(7, 11)):
    """level(t) sets the flame height; two uneven beats keep it alive and still loop."""
    def f(t):
        k = max(.001, level(t)); w = S(TAU * beats[0] * t); v = S(TAU * beats[1] * t + 1); return dict(rot=(2.5 * v, 0, 3.5 * w), scale=(max(.001, k ** .6 * (1 + .05 * v)), k * (1 + .13 * w + .07 * v), max(.001, k ** .6 * (1 - .05 * w))))
    key_loop(o, clip, frames, f)


def pour(o, clip, frames, t0, t1):
    """Falling stream: runs down from its top pivot, wobbles, then thins out."""
    def f(t):
        g = ease((t - t0) / .025); w = 1 - ease((t - t1) / .03); k = 1 + .10 * S(TAU * 18 * t); return dict(rot=(0, 0, .3 * S(TAU * 9 * t)), scale=(max(.001, w * k * min(1, g * 2)), max(.001, g if w > .01 else .001), max(.001, w * k * min(1, g * 2))))
    key_loop(o, clip, frames, f)


def gone(o, clip, frames): pose(o, clip, frames, scale=.001)


def stream(name, top, bottom, r, body):
    n = Node(name, top, body); L = top[1] - bottom; n.lathe([(r * 1.5, 0), (r, -L * .15), (r * .8, -L * .9), (r * 1.7, -L)], top, 7, "Crystal", "glow", MELT, caps=False); return n


MELT = hexc("ffa030")


# ------------------------------------------------------------------------------------------------ tier 1
def refinery1():
    """Brick bottle kiln. Rocker-driven bellows, clay-lined ladle on a hand wheel, sand moulds."""
    KX, KZ = .10, -.06; B = Node("Body"); LD = Node("Ladle", (-.60, .70, .02), B); ML = Node("LadleMelt", (-.60, .78, .02), LD)
    RK = Node("Rocker", (.60, 1.36, .33), B); HX, HY = .56, .36; TB = Node("BellowsTop", (HX, HY + .05, .06), B); LT = Node("BellowsLeather", (HX, HY + .03, .06), B); LK = Node("Link", (.95, 1.36, .33), B)
    FM = Node("FireFront", (KX, .16, .47), B); FT = Node("FireTop", (KX, 1.90, KZ), B); LA = Node("Lantern", (.60, 1.17, .42), B)
    # kiln
    P = [(.50, 0), (.50, .12), (.455, .14), (.462, .45), (.44, .72), (.36, 1.02), (.245, 1.32), (.195, 1.62), (.195, 1.74), (.245, 1.80), (.245, 1.88), (.17, 1.88), (.16, 1.7)]
    B.lathe(P[:3], (KX, 0, KZ), 18, "Timber", "masonry", "stone", caps=False)
    brick = lambda c, n: tuple(q * NOISE.uniform(.80, 1.12) * (1 if c.y < 1.45 else .66) for q in hexc("c4694a"))
    for q in ([(.455, .14), (.466, .30), (.462, .45)], [(.462, .45), (.44, .72)], [(.44, .72), (.36, 1.02)], [(.36, 1.02), (.245, 1.33)], [(.245, 1.33), (.195, 1.62), (.195, 1.74)], [(.195, 1.74), (.245, 1.80), (.245, 1.88), (.17, 1.88), (.16, 1.7)]):
        B.lathe(q, (KX, 0, KZ), 18, "Timber", "masonry", hexc("c4694a"), caps=False, sharp=30, tintfn=brick)
    for i in range(26):       # proud and mismatched bricks break up the outline
        y = .22 + 1.36 * i / 25; a = math.radians((i * 67) % 170 + 5); r = next(u[0] + (v[0] - u[0]) * (y - u[1]) / (v[1] - u[1]) for u, v in zip(P[2:], P[3:]) if u[1] <= y <= v[1])
        if y < .56 and abs(math.degrees(a) - 90) < 45: continue
        B.box((.13, .055, .05), (KX + CO(a) * r, y, KZ + S(a) * r), "Timber", "plain", ("clay", "copper_dark", "stone_warm")[i % 3] if i % 5 == 0 else hexc(("d67a55", "a9543a", "c4694a")[i % 3]), r=(0, 90 - math.degrees(a), 0), bevel=.008)
    for y, r in ((.70, .452), (1.02, .374), (1.33, .256)): B.ring(r, .05, .02, (KX, y, KZ), 18, tint="iron_dark")
    for a in (62, 118): k = math.radians(a); B.cyl(.03, .03, (KX + CO(k) * .455, .70, KZ + S(k) * .455), n=6, tint="brass", r=(90, 90 - a, 0))
    # fire mouth: stone voussoirs around a glowing hearth
    fz = KZ + .50
    B.extrude([(-.17, 0), (.17, 0), (.17, .20)] + [(.17 * CO(math.pi * i / 8), .20 + .17 * S(math.pi * i / 8)) for i in range(1, 8)] + [(-.17, .20)], .05, (KX, .12, fz - .015), "Crystal", "glow", EMBER)
    for i in range(7): a = math.pi * (i + .5) / 7; B.box((.095, .12, .13), (KX + CO(a) * .215, .32 + S(a) * .215, fz), "Timber", "plain", "stone" if i % 2 else "stone_warm", r=(0, 0, math.degrees(a) - 90), bevel=.012)
    for s in (-1, 1):
        for y in (.17, .275): B.box((.12, .10, .13), (KX + s * .215, y, fz), "Timber", "plain", "stone_warm" if y < .2 else "stone", bevel=.012)
    B.box((.56, .07, .20), (KX, .085, fz + .06), "Timber", "plain", "stone_dark", bevel=.014)
    for i in range(4): B.rod((KX - .13 + .06 * i, .15, fz + .05), (KX - .06 + .05 * i, .19 + .02 * (i % 2), fz - .02), .026, 6, mat="Timber", strip="beam", tint="leather_dark")
    flame(FM, (KX, .15, fz + .045), .24, 5, .08); flame(FT, (KX, 1.84, KZ), .26, 5, .07)
    # tap spout
    SP = (-.47, .885); B.beam((KX - .30, .985, KZ + .06), (SP[0] + .015, .90, .02), .05, .13, mat="Timber", strip="plain", tint="stone_dark"); B.beam((KX - .34, 1.012, KZ + .065), (SP[0], .932, .02), .02, .06, mat="Crystal", strip="glow", tint=MELT, bevel=0)
    B.beam((KX - .42, .72, KZ + .06), (SP[0] + .05, .87, .02), .05, tint="ochre_dark")
    ST1 = stream("TapStream", (SP[0], .925, .02), .74, .024, B)
    # ladle on a trestle
    for z in (-.215, .255):
        for s in (-1, 1): B.beam((-.60 + s * .20, .10, z), (-.60 + s * .025, .70, z), .06, .055, tint="ochre")
        B.box((.50, .07, .08), (-.60, .06 + .0, z), tint="ochre_dark"); B.box((.12, .10, .07), (-.60, .70, z), "Iron", "plate", "iron_dark", bevel=.012); B.box((.26, .05, .04), (-.60, .36, z), tint="ochre_dark", bevel=.006)
    LD.lathe([(.10, -.17), (.125, -.15), (.155, .12), (.168, .12), (.168, .155), (.135, .155), (.12, .0)], (-.60, .70, .02), 14, tint="iron_dark", strip="plate", caps=False); LD.cyl(.10, .02, (-.60, .54, .02), n=12, tint="iron_dark"); LD.ring(.156, .04, .016, (-.60, .70, .02), 14, tint="copper")
    LD.box((.10, .03, .09), (-.775, .845, .02), "Iron", "plate", "iron_dark", r=(0, 0, -12), bevel=.006); LD.rod((-.60, .70, -.25), (-.60, .70, -.12), .026, 8, tint="iron"); LD.rod((-.60, .70, .16), (-.60, .70, .345), .026, 8, tint="iron")
    LD.ring(.135, .028, .026, (-.60, .70, .335), 14, tint="red", r=(90, 0, 0)); LD.cyl(.034, .045, (-.60, .70, .335), n=8, tint="brass", r=(90, 0, 0))
    for a in (0, 60, 120): LD.box((.24, .02, .02), (-.60, .70, .335), "Iron", "steel", "red", r=(0, 0, a), bevel=0)
    LD.cyl(.014, .07, (-.60, .82, .37), n=6, mat="Timber", strip="beam", tint="ochre", r=(90, 0, 0))
    ML.lathe([(.136, 0), (.09, .018), (0, .022)], (-.60, .80, .02), 12, "Crystal", "glow", MELT, caps=False)
    # sand bed and moulds
    B.box((.42, .10, .44), (-.77, .05, .02), "Timber", "planks", "timber_old", bevel=0); B.box((.36, .03, .38), (-.77, .10, .02), "Rock", "rock", "stone_warm", bevel=0)
    for z in (-.10, .02, .14):
        for dz in (-.045, .045): B.box((.26, .055, .018), (-.77, .135, z + dz), "Iron", "plate", "iron", bevel=0)
        for dx in (-.13, .13): B.box((.018, .055, .108), (-.77 + dx, .135, z), "Iron", "plate", "iron", bevel=0)
    for z, m in ((-.10, "brass"), (.14, "brass")): bar(B, (-.77, .115, z), m, L=.22, s=.8)
    IG = Node("Ingot", (-.77, .115, .02), B); IG.box((.24, .05, .075), (-.77, .137, .02), "Crystal", "glow", MELT, bevel=0)
    th = math.radians(100); lip = Vector((-.215, .145)); LX = -.60 + lip.x * CO(th) - lip.y * S(th); LY = .70 + lip.x * S(th) + lip.y * CO(th)
    ST2 = stream("LadleStream", (LX, LY, .02), .15, .020, B)
    # finished bars stacked in front
    for x, y in ((-.95, 0), (-.80, 0), (-.65, 0), (-.875, .055), (-.725, .055), (-.80, .11)):
        with at_base(B, T(x, y, .47, (0, 90, 0))): bar(B, (0, 0, 0), "brass", s=.85)
    # bellows on a masonry block
    B.box((.44, .30, .40), (.77, .15, .06), "Timber", "masonry", "stone_dark", bevel=.025); W0 = [(0, -.10), (.10, -.18), (.40, -.19), (.40, .19), (.10, .18), (0, .10)]
    def wedge(n, y, t, tint, k=1.0): n.poly([(HX + x * k, y + e, .06 + z * k) for e in (0, t) for x, z in W0], [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], "Timber", "planks", tint, smooth=False)
    wedge(B, HY - .045, .04, "ochre_dark"); wedge(TB, HY + .05, .04, "roof_red"); TB.box((.10, .05, .08), (.92, HY + .11, .06), "Iron", "plate", "iron_dark", bevel=.01); TB.rod((.92, HY + .125, .02), (.92, HY + .125, .335), .014, 6, tint="brass")
    for x in (.62, .80): TB.box((.03, .012, .36 if x > .7 else .24), (x, HY + .095, .06), "Iron", "steel", "brass", bevel=0)
    V, F = [], []       # pleated leather wedge, height grows with distance from the hinge; scaled in Y while pumping
    for j in range(7):
        q = 1.0 if j % 2 == 0 else .86
        for x, z in W0: V.append((HX + x * (q if x else 1), HY + (.012 + x * .55) * j / 6, .06 + z * q))
        if j: F += [(6 * (j - 1) + i, 6 * (j - 1) + (i + 1) % 6, 6 * j + (i + 1) % 6, 6 * j + i) for i in range(6)]
    LT.poly(V, F, "Timber", "plain", "leather", smooth=False)
    B.rod((HX + .02, HY + .02, .06), (KX + .36, .27, .04), .055, 8, r2=.032, tint="copper"); B.box((.10, .15, .18), (HX, HY + .02, .06), "Timber", "beam", "ochre_dark")
    # rocker: post, beam, counterweight
    B.box((.085, 1.42, .085), (.60, .71, .33), tint="ochre", axis=1); B.box((.24, .08, .20), (.60, .04, .33), tint="ochre_dark"); B.box((.12, .16, .13), (.60, 1.36, .33), "Iron", "plate", "iron_dark", bevel=.014); B.beam((.60, .62, .33), (.74, .28, .24), .055, tint="ochre_dark")
    RK.beam((.16, 1.36, .415), (.99, 1.36, .415), .075, .05, tint="timber_old"); RK.cyl(.035, .10, (.60, 1.36, .42), n=8, tint="brass", r=(90, 0, 0)); RK.cyl(.018, .06, (.95, 1.36, .45), n=6, tint="brass", r=(90, 0, 0))
    RK.box((.16, .15, .14), (.20, 1.36, .415), "Timber", "masonry", "stone_dark", bevel=.025); RK.box((.05, .165, .15), (.20, 1.36, .415), "Iron", "steel", "iron", bevel=0)
    arm, mid, da = .35, 26, 11      # rocker arm; bellows opening angle and stroke, degrees
    LKL = 1.36 - (HY + .125 + .36 * math.tan(math.radians(mid)))
    LK.rod((.95, 1.36, .45), (.95, 1.36 - LKL, .335), .012, 6, tint="iron")
    for y, z in ((1.36, .45), (1.36 - LKL, .335)): LK.cyl(.026, .025, (.95, y, z), n=8, tint="iron_dark", r=(90, 0, 0))
    B.rod((.60, 1.32, .37), (.60, 1.32, .44), .012, 5, tint="iron_dark"); lantern(LA, (.60, 1.12, .42), .75, .10)
    # charging chute from the right
    board(B, (.98, 1.72), (.33, 1.17), .22, z=-.16, lip=.08, front=.4); B.beam((.90, .0, -.26), (.90, 1.66, -.26), .075, tint="ochre"); B.box((.17, .08, .22), (.90, .04, -.26), tint="ochre_dark"); B.box((.16, .16, .28), (.33, 1.17, -.16), "Iron", "plate", "iron_dark", r=(0, 0, 40), bevel=.015)
    keys = [(0, (.98, 1.77), .001, 0), (.04, (.95, 1.76), 1, 10), (.9, (.40, 1.29), 1, 330), (1, (.27, 1.17), .001, 380)]; RS = []
    for i in range(3): n = Node(f"Rock{i + 1}", (.7, 1.5, -.16), B); ore_lump(n, (.7, 1.5, -.16), .14, bright=i == 1)
    SPK = [Node(f"Spark{i + 1}", (KX, 1.95, KZ), B) for i in range(2)]
    for n in SPK:
        for i in range(5): n.rock((.022,) * 3, (KX + NOISE.uniform(-.10, .10), 1.95 + NOISE.uniform(-.08, .08), KZ + NOISE.uniform(-.06, .06)), MELT, n=5, mat="Crystal", strip="glow")
    Marker("Ore", (.95, 1.8, -.16), B); Marker("Load", (-.80, .2, .47), B); Marker("Lamp", (.60, 1.12, .42), LA); Marker("Lamp2", (KX, .3, .50), B); Marker("Smoke", (KX, 1.95, KZ), B)

    def anim(o):
        N = 180; K = 4; hold(o, "Idle", 60, ["Ladle", "BellowsTop", "BellowsLeather", "Rocker", "Link"]); swing(o["Lantern"], "Idle", 60, 4); swing(o["Lantern"], "Work", N, 6, 4)
        for x in ("TapStream", "LadleStream", "Ingot", "LadleMelt", "Spark1", "Spark2"): gone(o[x], "Idle", 60)
        for i in range(3): q = path(keys, .2 + .3 * i); rest_on(o[f"Rock{i + 1}"], 60, (.7, 1.5), q); ride(o[f"Rock{i + 1}"], "Work", N, (.7, 1.5), keys, i / 3)
        op = lambda t: S(TAU * K * t)            # +1 open
        for clip, F_, live in (("Idle", 60, 0), ("Work", N, 1)):
            dg = lambda t, live=live: mid + da * op(t) * live + (1 - live) * .8 * S(TAU * t); ly = lambda t, dg=dg: .36 * (math.tan(math.radians(dg(t))) - math.tan(math.radians(mid)))
            for x, f in (("BellowsTop", lambda t, dg=dg: dict(rot=(0, 0, dg(t)), loc=(0, 0, 0))), ("BellowsLeather", lambda t, dg=dg: dict(loc=(0, 0, 0), scale=(1, math.tan(math.radians(dg(t))) / .55 + .02, 1))),
                         ("Rocker", lambda t, ly=ly: dict(rot=(0, 0, math.degrees(math.asin(ly(t) / arm))))), ("Link", lambda t, ly=ly: dict(loc=(arm * (math.cos(math.asin(ly(t) / arm)) - 1), ly(t), 0), rot=(0, 0, 0)))):
                if not live: strip_last(o[x])
                key_loop(o[x], clip, F_, f)
        gust = lambda t: max(0, -math.cos(TAU * K * t + .5))
        flicker(o["FireFront"], "Idle", 60, lambda t: .75, (2, 3)); flicker(o["FireTop"], "Idle", 60, lambda t: .35, (2, 3)); flicker(o["FireFront"], "Work", N, lambda t: .75 + .55 * gust(t), (13, 19)); flicker(o["FireTop"], "Work", N, lambda t: .45 + .75 * gust(t), (13, 19))
        for i in range(2): key_loop(o[f"Spark{i + 1}"], "Work", N, lambda t, i=i: (lambda p: dict(loc=(.05 * S(TAU * p) + .05 * p, .26 * p, 0), rot=(0, 200 * p, 0), scale=(max(.001, S(math.pi * min(1, p * 1.02)) * (1 + p)),) * 3))((t * K + i * .5) % 1))
        pour(o["TapStream"], "Work", N, .04, .34); pour(o["LadleStream"], "Work", N, .50, .66)
        tilt = [(0, 0), (.38, 0), (.49, 100), (.67, 100), (.80, -4), (.86, 0), (1, 0)]; move(o["Ladle"], "Work", N, lambda t: dict(rot=(0, 0, track(tilt, t))))
        lv = [(0, -.14), (.05, -.14), (.34, .012), (.48, .012), (.60, -.14), (1, -.14)]; key_loop(o["LadleMelt"], "Work", N, lambda t: dict(loc=(0, track(lv, t), 0), scale=((max(.001, track([(0, .001), (.05, .7), (.34, 1), (.52, .9), (.64, .001), (1, .001)], t))),) * 3))
        key_loop(o["Ingot"], "Work", N, lambda t: dict(loc=(0, 0, 0), scale=(1 if .52 < t < .995 else .001, max(.001, track([(0, .001), (.52, .001), (.68, 1), (.86, 1), (.99, .001), (1, .001)], t)), 1 if .52 < t < .995 else .001)))
    done("machine_refinery1", anim)


def mesh_phase(big, small, phi):
    """Extra rotation of a pinion (degrees) so its teeth fall into the gaps of the big gear. phi: direction from gear to pinion."""
    g = (phi / (360 / big) - .36) % 1; return phi + 180 - (360 / small) * (.5 - g + .36)


# ------------------------------------------------------------------------------------------------ tier 2
def refinery2():
    """Tilting converter: roars upright, tips on its trunnion gear and pours into a four-station casting table."""
    TX, TY = .40, 1.20; B = Node("Body"); CV = Node("Converter", (TX, TY, 0), B); FL = Node("Flame", (TX, TY + .60, 0), CV); CX, CY = -.40, .40; TB = Node("CastingTable", (CX, CY, 0), B)
    PN = Node("Pinion", (0, 0, 0), B); PU = Node("Pusher", (CX, CY + .09, 0), B); LA = Node("Lantern", (-.86, 1.32, .12), B); ND = needle("Needle", (.86, .93, .575), .055, B)
    B.box((1.96, .12, 1.10), (0, .06, 0), "Iron", "plate", "iron_dark", bevel=.02); rivets(B, (-.90, .06, .555), (.90, .06, .555), 12); 
    # trunnion stands, front and rear
    for z in (-.47, .47):
        for s in (-1, 1): ibeam(B, (TX + s * .27, .12, z), (TX + s * .05, TY - .04, z), .10, "roof_red")
        B.box((.42, .07, .06), (TX, .52, z), "Iron", "plate", "roof_red", bevel=.01); B.cyl(.12, .10, (TX, TY, z), n=12, tint="iron_dark", strip="plate", r=(90, 0, 0), bevel=.014)
        B.box((.72, .06, .14), (TX, .15, z), "Iron", "plate", "iron", bevel=.012)
    # converter shell
    pr = [(.17, -.47), (.29, -.44), (.375, -.32), (.40, -.12), (.40, .16), (.355, .32), (.24, .47), (.185, .55), (.20, .57), (.20, .62), (.145, .62), (.13, .45)]
    CV.lathe(pr, (TX, TY, 0), 20, tint="iron", strip="plate", caps=False, sharp=40, tintfn=lambda c, n: mixc(PAL["steel"], hexc("e06a2c"), smooth(TY + .22, TY + .60, c.y)) if c.y > TY - .3 else PAL["mint_dark"]); CV.cyl(.20, .05, (TX, TY - .48, 0), n=14, tint="brass", bevel=.01)
    for y, r, t in ((-.21, .402, "copper"), (.0, .418, "iron_dark"), (.20, .402, "copper"), (.385, .325, "brass")): CV.ring(r, .055, .03, (TX, TY + y, 0), 20, tint=t, strip="plate")
    for i in range(9): a = math.radians(20 * i + 10); CV.lathe([(.016, 0), (.010, .018), (0, .02)], (TX + CO(a) * .416, TY + 0, S(a) * .416), 5, tint="brass", r=(90, 90 - math.degrees(a), 0), caps=False)
    CV.lathe([(.14, 0), (.07, .02), (0, .025)], (TX, TY + .53, 0), 12, "Crystal", "glow", MELT, caps=False); CV.box((.11, .03, .16), (TX - .205, TY + .625, 0), "Iron", "plate", "iron_dark", r=(0, 0, -18), bevel=.008)
    for i in range(5): a = math.radians(30 + 30 * i); CV.box((.05, .13, .018), (TX + CO(a) * .398, TY - .105, S(a) * .398), "Crystal", "glow", EMBER, r=(0, 90 - math.degrees(a), 0), bevel=0)
    CV.rod((TX, TY, .38), (TX, TY, .56), .06, 10, tint="steel"); CV.rod((TX, TY, -.55), (TX, TY, -.38), .06, 10, tint="steel")
    CV.gear(.255, .045, (TX, TY, .555), 24, "brass", hub="iron_dark", spokes=6, tooth=.13)
    phi = -52; d = .255 * .935 + .085 * .92; px, py = TX + CO(math.radians(phi)) * d, TY + S(math.radians(phi)) * d; PN.pivot = Vector((px, py, .555))
    with at_base(PN, T(px, py, .555, (0, 0, mesh_phase(24, 8, phi)))): PN.gear(.088, .05, (0, 0, 0), 8, "copper", tooth=.28); PN.rod((0, 0, -.16), (0, 0, 0), .025, 8, tint="steel")
    B.box((.20, .20, .13), (px + .015, py - .01, .41), "Iron", "plate", "mint", bevel=.018); B.beam((px + .02, .12, .41), (px + .02, py - .08, .41), .10, .08, mat="Iron", strip="plate", tint="mint_dark")
    flame(FL, (TX, TY + .56, 0), .42, 7, .10)
    # pour point
    th = math.radians(108); lp = (-.225, .615); LX, LY = TX + lp[0] * CO(th) - lp[1] * S(th), TY + lp[0] * S(th) + lp[1] * CO(th); R = LX - CX
    ST = stream("Stream", (LX, LY + .03, 0), CY + .10, .030, B)
    SPL = Node("Splash", (LX, CY + .11, 0), B)
    for i in range(8): a = i * 2.4; q = .03 + .05 * (i % 3) / 2; SPL.rock((.022,) * 3, (LX + CO(a) * q, CY + .13 + .035 * (i % 3), S(a) * q), MELT, n=5, mat="Crystal", strip="glow")
    # casting table: bars sit radially, open to the rim
    B.cyl(.13, .25, (CX, .24, 0), n=12, tint="iron_dark", strip="plate"); B.ring(.27, .05, .06, (CX, .145, 0), 16, tint="iron")
    TB.cyl(R + .125, .05, (CX, CY, 0), n=20, tint="mint", strip="plate", bevel=.01); TB.ring(R + .135, .05, .02, (CX, CY - .015, 0), 20, tint="brass"); TB.cyl(.095, .14, (CX, CY + .08, 0), n=10, tint="copper", strip="plate", bevel=.014); TB.cyl(.04, .04, (CX, CY + .16, 0), n=6, tint="brass")
    slot = lambda k: T(CX, CY + .025, 0, (0, -90 * k, 0))
    for k in range(4):
        with at_base(TB, slot(k)):
            for z in (-.075, .075): TB.box((.225, .075, .026), (R, .037, z), "Iron", "plate", "iron_dark", bevel=0)
            TB.box((.026, .075, .15), (R - .115, .037, 0), "Iron", "plate", "iron_dark", bevel=0)
    H0 = Node("MeltBar", (LX, CY + .03, 0), TB); H1 = Node("HotBar", (CX, CY + .03, R), TB); K1 = Node("CoolingBar", (CX, CY + .06, R), TB); G2 = Node("FinishedBar", (CX - R, CY + .03, 0), TB)
    with at_base(H0, slot(0)): bar(H0, (R, .008, 0), MELT, "Crystal", "glow", .97)
    with at_base(H1, slot(1)): bar(H1, (R, .008, 0), MELT, "Crystal", "glow", .97)
    with at_base(K1, slot(1)): bar(K1, (R, .008, 0))
    with at_base(G2, slot(2)): bar(G2, (R, .008, 0))
    PU.box((.03, .05, .07), (CX - .08, CY + .075, 0), "Iron", "steel", "steel", bevel=.006)
    # bar rack and stack at the left
    B.beam((-.80, .40, 0), (-.985, .30, 0), .025, .20, mat="Iron", strip="steel", tint="steel", bevel=0); crate_x = -.90
    B.box((.18, .20, .34), (-.89, .20, 0), "Timber", "planks", "timber_old", bevel=0)
    for z in (-.17, .17): B.box((.19, .24, .025), (-.89, .22, z), "Iron", "plate", "iron_dark", bevel=0)
    for i, (x, y) in enumerate(((-.90, 0), (-.76, 0), (-.62, 0), (-.83, .062), (-.69, .062), (-.76, .124))):
        with at_base(B, T(x, .12 + y, .43, (0, 90, 0))): bar(B, (0, 0, 0), s=.92)
    # lamp gantry behind the table with a warning bell
    B.box((.08, 1.30, .08), (-.90, .77, -.36), "Iron", "plate", "mint_dark", axis=1, bevel=.012); B.beam((-.90, 1.42, -.40), (-.90, 1.42, .16), .06, mat="Iron", strip="plate", tint="mint_dark"); B.beam((-.90, 1.15, -.36), (-.90, 1.40, -.10), .045, mat="Iron", strip="plate", tint="mint_dark"); lantern(LA, (-.86 - .04, 1.22, .12), 1.0, .09)
    # blast main and stack
    pipe(B, [(.86, .12, -.42), (.86, .80, -.42), (.86, TY, -.42), (TX + .10, TY, -.50)], .06, "copper", sides=8); B.rod((.84, 1.25, -.42), (.84, 2.05, -.42), .075, 10, tint="iron_dark"); B.lathe([(.075, 0), (.115, .07), (.115, .12), (.08, .12)], (.84, 2.03, -.42), 10, tint="copper"); B.ring(.09, .045, .02, (.84, 1.62, -.42), 10, tint="brass")
    # operator pulpit
    B.box((.24, .74, .22), (.86, .49, .43), "Iron", "plate", "mint", bevel=.02); B.box((.28, .05, .26), (.86, .125 + .02, .43), "Iron", "plate", "brass", bevel=.01); B.box((.27, .05, .25), (.86, .86, .43), "Iron", "plate", "brass", bevel=.01); dial(B, (.86, .93, .545), .085); B.cyl(.05, .12, (.86, .93, .47), n=8, tint="iron_dark", r=(90, 0, 0))
    valve(B, (.86, .60, .565), .07); 
    for x, a in ((.79, 14), (.93, -10)): B.rod((x, .88, .36), (x + S(math.radians(-a)) * .2, 1.09, .36), .011, 5, tint="steel"); B.rock((.045,) * 3, (x + S(math.radians(-a)) * .2, 1.10, .36), "red", n=8, mat="Timber", strip="plain")
    # charging chute
    board(B, (1.0, 2.14), (.62, 1.915), .24, z=0, lip=.09, front=.4, tint="copper_dark", mat="Iron", strip="plate"); B.beam((.93, 1.20, -.36), (.93, 2.06, -.10), .06, mat="Iron", strip="plate", tint="mint_dark"); B.beam((.86, 1.0, -.40), (.93, 1.24, -.36), .07, mat="Iron", strip="plate", tint="mint_dark")
    keys = [(0, (.99, 2.18), .001, 0), (.10, (.95, 2.17), 1, 10), (.72, (.60, 1.96), 1, 200), (.88, (.45, 1.88), .9, 260), (1, (TX, 1.74), .001, 330)]; hid = (.001,) * 3
    for i in range(3): n = Node(f"Rock{i + 1}", (.8, 2.06, 0), B); ore_lump(n, (.8, 2.06, .03 * (i - 1)), .13, bright=i == 1)
    Marker("Ore", (.97, 2.2, 0), B); Marker("Load", (-.92, .38, 0), B); Marker("Lamp", (-.90, 1.22, .12), LA); Marker("Lamp2", (TX, TY + .75, .1), B); Marker("Smoke", (.84, 2.16, -.42), B)

    def anim(o):
        N = 180; hold(o, "Idle", 60, ["Converter", "Pinion", "CastingTable", "HotBar", "CoolingBar", "FinishedBar", "Pusher"]); swing(o["Lantern"], "Idle", 60, 4); swing(o["Lantern"], "Work", N, 5, 4)
        for x in ("MeltBar", "Stream", "Splash", "Rock1", "Rock2", "Rock3"): gone(o[x], "Idle", 60)
        flicker(o["Flame"], "Idle", 60, lambda t: .35, (2, 3)); move(o["Needle"], "Idle", 60, lambda t: dict(rot=(0, 0, 60 + 5 * S(TAU * t))))
        tilt = [(0, 0), (.28, 0), (.42, 108), (.59, 108), (.72, 0), (1, 0)]; A = lambda t: track(tilt, t)
        roar = lambda t: track([(0, .75), (.12, 1.1), (.26, 1.05), (.34, .25), (.60, .18), (.72, .4), (.86, .5), (1, .75)], t)
        shk = lambda t: roar(t) * (1 if t < .28 else 0) * min(1, t * 20, max(0, (.28 - t) * 20))
        move(o["Converter"], "Work", N, lambda t: dict(loc=(0, .004 * shk(t) * S(TAU * 60 * t), 0), rot=(0, 0, A(t) + .35 * shk(t) * S(TAU * 45 * t)))); move(o["Pinion"], "Work", N, lambda t: dict(rot=(0, 0, -3 * A(t))))
        flicker(o["Flame"], "Work", N, roar, (13, 19)); move(o["Needle"], "Work", N, lambda t: dict(rot=(0, 0, 60 - 115 * min(1, roar(t)) + 5 * S(TAU * 14 * t))))
        pour(o["Stream"], "Work", N, .42, .57); key_loop(o["Splash"], "Work", N, lambda t: dict(rot=(0, 720 * t, 0), scale=(max(.001, (.6 + .6 * abs(S(TAU * 15 * t))) if .445 < t < .585 else .001),) * 3))
        turn = lambda t: -90 * track([(0, 0), (.74, 0), (.92, 1), (1, 1)], t); move(o["CastingTable"], "Work", N, lambda t: dict(rot=(0, turn(t), 0)))
        key_loop(o["MeltBar"], "Work", N, lambda t: dict(scale=(1 if t > .44 else .001, max(.001, track([(0, .001), (.44, .001), (.58, 1), (1, 1)], t)), 1 if t > .44 else .001)))
        key_loop(o["HotBar"], "Work", N, lambda t: dict(loc=(0, 0, 0), scale=((1 if t < .6 else .9),) * 3)); key_loop(o["CoolingBar"], "Work", N, lambda t: dict(scale=(track([(0, .88), (.12, .88), (.55, 1.0), (1, 1.0)], t),) * 3))
        def fin(t): x = track([(0, 0), (.36, 0), (.56, 1), (1, 1)], t); return dict(loc=(-.27 * x, -.02 * x - .12 * max(0, x - .7), 0), rot=(0, 0, 22 * max(0, x - .5) * 2), scale=((1 if t < .55 else max(.001, 1 - (t - .55) * 25)),) * 3)
        key_loop(o["FinishedBar"], "Work", N, fin); move(o["Pusher"], "Work", N, lambda t: dict(loc=(-.27 * track([(0, 0), (.34, 0), (.55, 1), (.68, 0), (1, 0)], t), 0, 0)))
        def charge(t, i):
            p = (t - .73 - .05 * i) / .20 % 5 if t > .5 else (t + .27 - .05 * i) / .20
            if not 0 <= p <= 1: return dict(loc=(0, .1, 0), rot=(0, 0, 0), scale=hid)
            (x, y), s, r = path(keys, p); return dict(loc=(x - .8, y - 2.06, 0), rot=(0, 0, r), scale=(max(.001, s),) * 3)
        for i in range(3): key_loop(o[f"Rock{i + 1}"], "Work", N, lambda t, i=i: charge(t, i))
    done("machine_refinery2", anim)


# ------------------------------------------------------------------------------------------------ tier 3
def refinery3():
    """Refinery tower: molten core in a brass cage, teal acid columns, steam engine, orrery crown and a bar press."""
    B = Node("Body"); X, Z = .22, -.06; PX, PY = -.56, .50
    B.box((2.36, .10, 1.12), (0, .05, 0), "Iron", "plate", "iron_dark", bevel=.02); B.box((1.42, .10, .98), (.44, .15, -.02), "Iron", "plate", "mint_dark", bevel=.02); hazard(B, (2.2, .055, .02), (0, .055, .562), stripes=20)
    at0 = (X, 0, Z)
    # lower drum, waist, upper drum, dome
    B.lathe([(.42, .20), (.42, .26), (.385, .28), (.385, .80), (.41, .82), (.41, .87), (.30, .92)], at0, 20, tint="mint", strip="plate", sharp=35)
    B.lathe([(.30, 1.66), (.40, 1.71), (.40, 1.76), (.37, 1.78), (.37, 1.94), (.39, 1.95), (.39, 2.0), (.34, 2.03)], at0, 20, tint="mint", strip="plate", sharp=35); B.lathe([(.35, 2.0), (.325, 2.10), (.25, 2.19), (.13, 2.25), (.06, 2.265), (.06, 2.30)], at0, 20, tint="brass", strip="plate", caps=False)
    for y, r, t in ((.32, .392, "brass"), (.765, .392, "brass"), (1.80, .378, "copper"), (1.92, .378, "copper"), (.845, .418, "copper"), (1.735, .408, "copper")): B.ring(r, .04, .02, (X, y, Z), 20, tint=t, strip="plate")
    for i in range(7): a = math.radians(-20 + 36.6 * i); B.box((.06, .10, .02), (X + CO(a) * .372, 1.86, Z + S(a) * .372), "Crystal", "glow", EMBER, r=(0, 90 - math.degrees(a), 0), bevel=0)
    # glowing core and cage
    B.cyl(.205, .80, (X, 1.29, Z), n=16, mat="Crystal", strip="glow", tint=EMBER, caps=False)
    for i in range(6): a = math.radians(60 * i + 30); B.rod((X + CO(a) * .30, .88, Z + S(a) * .30), (X + CO(a) * .30, 1.70, Z + S(a) * .30), .022, 6, tint="brass")
    for y in (1.10, 1.48): B.ring(.325, .035, .035, (X, y, Z), 18, tint="brass")
    def helix(name, x, z, y0, y1, r, turns, mat, tint, w, body=B, strands=2):
        """Barber-pole ribbon: spinning it reads as liquid climbing the column."""
        n = Node(name, (x, (y0 + y1) / 2, z), body); k = int(turns * 12)
        for s in range(strands):
            V, F = [], []
            for i in range(k + 1):
                a = TAU * (turns * i / k + s / strands); y = y0 + (y1 - y0 - w) * i / k; V += [(x + CO(a) * r, y, z + S(a) * r), (x + CO(a) * r, y + w, z + S(a) * r)]
                if i: b = 2 * i; F.append((b - 2, b, b + 1, b - 1))
            n.poly(V, F, mat, "glow", tint)
        return n
    HX = helix("CoreFlow", X, Z, .90, 1.68, .214, 2.0, "Crystal", hexc("ffc860"), .085)
    # acid columns, right rear
    CL = [(.76, -.24, .20, 1.62, .115), (1.04, -.24, .20, 1.28, .095)]; HL = []
    for i, (x, z, y0, y1, r) in enumerate(CL):
        B.lathe([(r * 1.5, 0), (r * 1.5, .07), (r * 1.25, .10), (r * 1.25, .20)], (x, y0, z), 14, tint="brass", strip="plate"); B.lathe([(r * 1.25, 0), (r * 1.4, .03), (r * 1.4, .08), (r * .95, .16), (r * .4, .20), (r * .4, .25)], (x, y1, z), 14, tint="brass", strip="plate")
        B.cyl(r, y1 - y0 - .18, (x, (y0 + y1) / 2 + .09, z), n=12, mat="Crystal2", strip="glow", tint=hexc("1f9c94"), caps=False); HL.append(helix(f"AcidFlow{i + 1}", x, z, y0 + .20, y1, r * 1.05, 2.0 + i * .0, "Crystal2", hexc("a8fff0"), .06))
        for k in range(4): a = math.radians(90 * k + 45); B.rod((x + CO(a) * r * 1.32, y0 + .15, z + S(a) * r * 1.32), (x + CO(a) * r * 1.32, y1 + .03, z + S(a) * r * 1.32), .011, 5, tint="copper")
        B.ring(r * 1.42, .03, .025, (x, (y0 + y1) / 2 + .10, z), 14, tint="copper")
    pipe(B, [(.76, 1.82, -.24), (.76, 1.89, -.24), (.54, 1.89, -.16)], .04, "copper"); pipe(B, [(1.04, 1.48, -.24), (1.04, 1.56, -.24), (.88, 1.56, -.24)], .034, "copper"); pipe(B, [(.60, .52, -.22), (.76, .52, -.24)], .04, "copper")
    # porthole furnace with a spinning damper
    PZ = Z + .385; B.cyl(.20, .06, (X, .54, PZ), n=18, tint="brass", strip="plate", r=(90, 0, 0), bevel=.014); B.cyl(.155, .02, (X, .54, PZ + .028), n=18, mat="Crystal", strip="glow", tint=hexc("ff8a30"), r=(90, 0, 0)); TU = Node("Damper", (X, .54, PZ + .05), B); TU.cyl(.04, .04, (X, .54, PZ + .055), n=8, tint="brass", r=(90, 0, 0))
    for i in range(6):
        a = 60 * i; k = math.radians(a); TU.extrude([(.03, -.012), (.14, -.045), (.145, .02), (.03, .012)], .012, (X, .54, PZ + .048), "Iron", "steel", "iron_dark", r=(0, 0, a))
    for i in range(8): a = TAU * (i + .5) / 8; B.cyl(.014, .02, (X + CO(a) * .178, .54 + S(a) * .178, PZ + .036), n=5, tint="iron_dark", r=(90, 0, 0))
    # orrery crown
    OR = Node("Orrery", (X, 2.42, Z), B); O2 = Node("OrreryRing", (X, 2.42, Z), OR); B.rod((X, 2.28, Z), (X, 2.36, Z), .02, 6, tint="iron_dark")
    OR.ring(.155, .025, .016, (X, 2.42, Z), 20, tint="brass", r=(72, 0, 0)); O2.ring(.12, .022, .016, (X, 2.42, Z), 18, tint="mint", r=(0, 0, 60)); OR.rock((.10, .10, .10), (X, 2.42, Z), hexc("a8fff0"), n=14, mat="Crystal2", strip="glow"); OR.rock((.045,) * 3, (X + .155, 2.42, Z), "red", n=8, mat="Iron", strip="steel")
    # stacks behind
    for x, h in ((-.14, 2.05), (.56, 2.18)): B.rod((x, .2, -.42), (x, h, -.42), .05, 9, tint="copper_dark"); B.lathe([(.05, 0), (.082, .06), (.082, .10), (.06, .10)], (x, h - .01, -.42), 9, tint="brass"); B.ring(.062, .035, .018, (x, 1.5, -.42), 9, tint="brass")
    # vertical engine, right front
    EX, EY, EZ, r, L = .88, .50, .44, .10, .36; FW = Node("EngineWheel", (EX, EY, .36), B); RD = Node("EngineRod", (EX + r, EY, EZ), B); ys = EY + math.sqrt(L * L - r * r); PS = Node("EnginePiston", (EX, ys, EZ), B)
    for s in (-1, 1): B.beam((EX + s * .22, .20, .27), (EX + s * .10, 1.12, .27), .07, .06, mat="Iron", strip="plate", tint="mint")
    B.box((.56, .06, .22), (EX + .0, .215, .33), "Iron", "plate", "iron_dark", bevel=.012); B.box((.34, .07, .07), (EX, EY, .265), "Iron", "plate", "mint_dark", bevel=.01); B.box((.30, .06, .20), (EX, 1.10, .34), "Iron", "plate", "brass", bevel=.012)
    B.cyl(.095, .27, (EX, 1.26, EZ - .06), n=12, tint="copper", strip="plate", bevel=.012); B.ring(.105, .035, .02, (EX, 1.19, EZ - .06), 12, tint="brass"); B.lathe([(.105, 0), (.09, .04), (.03, .07), (.03, .10)], (EX, 1.38, EZ - .06), 12, tint="brass", strip="plate"); B.cyl(.03, .06, (EX, 1.09, EZ), n=8, tint="iron_dark")
    FW.ring(.245, .06, .05, (EX, EY, .36), 20, tint="roof_red", strip="plate", r=(90, 0, 0), sharp=40); FW.cyl(.055, .14, (EX, EY, .36), n=10, tint="brass", r=(90, 0, 0))
    for i in range(5): a = math.radians(72 * i); FW.box((.17, .035, .03), (EX + CO(a) * .12, EY + S(a) * .12, .36), "Iron", "plate", "roof_red", r=(0, 0, 72 * i), bevel=0)
    FW.beam((EX, EY, .415), (EX + r, EY, .415), .05, .02, mat="Iron", strip="steel", tint="steel", bevel=0); FW.cyl(.016, .07, (EX + r, EY, EZ), n=6, tint="brass", r=(90, 0, 0))
    RD.box((.034, L - .04, .022), (EX + r, EY + L / 2, EZ), "Iron", "steel", "steel", axis=1, bevel=.005)
    for y in (EY, EY + L): RD.cyl(.034, .03, (EX + r, y, EZ), n=9, tint="iron", r=(90, 0, 0))
    PS.box((.09, .06, .04), (EX, ys, EZ - .025), "Iron", "plate", "iron_dark", bevel=.008); PS.cyl(.015, .05, (EX, ys, EZ), n=6, tint="brass", r=(90, 0, 0)); PS.cyl(.016, .36, (EX, ys + .19, EZ - .0), n=8, tint="steel")
    pipe(B, [(EX - .10, 1.30, .36), (.60, 1.30, .36), (.60, .70, .26), (.56, .62, .18)], .026, "copper", sides=6); dial(B, (EX, 1.27, EZ + .055), .062); ND = needle("Needle", (EX, 1.27, EZ + .088), .04, B)
    # roller bed out of the tower to the left
    B.box((.16, .22, .30), (-.20, PY + .05, .06), "Iron", "plate", "copper", bevel=.016); B.box((.02, .13, .19), (-.285, PY + .055, .06), "Crystal", "glow", EMBER, bevel=0)
    for z in (-.075, .195): B.box((.92, .06, .035), (-.70, PY - .035, z), "Iron", "plate", "mint", bevel=.008)
    for i in range(9): B.cyl(.026, .26, (-.31 - .10 * i, PY - .028, .06), n=7, tint="steel", r=(90, 0, 0))
    for x in (-.34, -.80, -1.10):
        for z in (-.075, .195): B.box((.05, PY - .15, .04), (x, .10 + (PY - .15) / 2, z), "Iron", "plate", "mint_dark", bevel=0, axis=1)
    # press
    PH = Node("PressHead", (PX, .98, .06), B); B.box((.30, .10, .36), (PX, PY - .07, .06), "Iron", "plate", "iron_dark", bevel=.012)
    for sx in (-1, 1): 
        for z in (-.13, .25): B.rod((PX + sx * .15, .10, z), (PX + sx * .15, 1.22, z), .024, 7, tint="steel")
    B.box((.44, .11, .50), (PX, 1.25, .06), "Iron", "plate", "mint", bevel=.02); hazard(B, (.40, .05, .02), (PX, 1.25, .315), stripes=7)
    B.cyl(.115, .34, (PX, 1.47, .06), n=14, tint="copper", strip="plate", bevel=.014); B.lathe([(.13, 0), (.13, .04), (.08, .10), (.03, .12), (.03, .17)], (PX, 1.63, .06), 14, tint="brass", strip="plate"); B.ring(.125, .04, .02, (PX, 1.36, .06), 14, tint="brass"); pipe(B, [(PX + .11, 1.52, .0), (-.24, 1.52, -.05), (-.16, 1.80, -.06)], .03, "copper", sides=7)
    PH.cyl(.05, .42, (PX, 1.13, .06), n=10, tint="steel"); PH.box((.37, .09, .44), (PX, .90, .06), "Iron", "plate", "red", bevel=.016); PH.box((.25, .10, .17), (PX, .815, .06), "Iron", "steel", "iron", bevel=.012); drop = .765 - (PY + .066)
    BH = Node("HotBar", (.0, PY, .06), B); bar(BH, (0, PY, .06), hexc("ff9a34"), "Crystal", "glow", 1.0, .23); BG = Node("GoldBar", (PX, PY, .06), B); bar(BG, (PX, PY, .06), "brass", L=.235, s=1.02); BG.box((.10, .012, .05), (PX, PY + .070, .06), "Iron", "steel", "ore_hi", bevel=0)
    SK = Node("Sparks", (PX, PY + .07, .10), B)
    for i in range(12): a = TAU * i / 12; q = .15 + .05 * (i % 3); SK.rock((.05, .014, .014), (PX + CO(a) * q, PY + .07 + .03 * (i % 2), .10 + S(a) * q * .8), MELT, n=5, mat="Crystal", strip="glow", r=(0, -math.degrees(a), 15))
    # bar cart at the end of the bed
    B.box((.10, .16, .36), (-1.12, .18, .06), "Timber", "planks", "timber_old", bevel=0)
    for i, (x, y) in enumerate([(-1.08 + .13 * k, 0) for k in range(5)] + [(-1.015 + .13 * k, .062) for k in range(4)] + [(-.95 + .13 * k, .124) for k in range(3)]):
        with at_base(B, T(x, .10 + y, .42, (0, 90, 0))): bar(B, (0, 0, 0), s=.9)
    # charge hoist: chute into the upper drum from the right
    board(B, (1.16, 2.16), (.58, 1.90), .24, z=.04, lip=.09, front=.4, tint="copper_dark", mat="Iron", strip="plate"); B.box((.10, .20, .28), (.565, 1.93, .04), "Iron", "plate", "iron_dark", r=(0, 0, 24), bevel=.012); B.beam((1.08, .20, -.40), (1.08, 2.08, -.08), .06, mat="Iron", strip="plate", tint="mint_dark")
    keys = [(0, (1.15, 2.21), .001, 0), (.05, (1.12, 2.21), 1, 10), (.92, (.62, 1.985), 1, 330), (1, (.54, 1.94), .001, 370)]
    for i in range(3): n = Node(f"Rock{i + 1}", (.9, 2.1, .04), B); ore_lump(n, (.9, 2.1, .04), .14, bright=i == 1)
    LA = Node("Lantern", (-1.0, 1.16, .10), B); B.beam((PX - .20, 1.27, .10), (-1.02, 1.27, .10), .045, mat="Iron", strip="plate", tint="mint_dark"); lantern(LA, (-1.0, 1.02, .10), .95, .05)
    Marker("Ore", (1.12, 2.25, .04), B); Marker("Load", (-1.05, .55, .06), B); Marker("Lamp", (X, 1.3, .35), B); Marker("Lamp2", (-1.0, 1.02, .10), LA); Marker("Lamp3", (.80, 1.0, .1), B); Marker("Smoke", (-.14, 2.16, -.42), B); Marker("Smoke2", (.56, 2.29, -.42), B)

    def anim(o):
        N = 120; TN = 4; hold(o, "Idle", 60, ["EngineWheel", "EngineRod", "EnginePiston", "PressHead", "GoldBar"]); swing(o["Lantern"], "Idle", 60, 4); swing(o["Lantern"], "Work", N, 5, 2)
        for x in ("Sparks", "HotBar", "Rock1", "Rock2", "Rock3"): gone(o[x], "Idle", 60)
        for x, a, b, ax in (("CoreFlow", -1, -4, 1), ("AcidFlow1", 1, 3, 1), ("AcidFlow2", 1, 4, 1), ("Damper", 1, 5, 2), ("Orrery", 1, 2, 1), ("OrreryRing", 1, 3, 0)): spin(o[x], "Idle", 120, ax, a); spin(o[x], "Work", N, ax, b)
        A = lambda t: -TAU * TN * t; pin = lambda t: (r * CO(A(t)), r * S(A(t)))
        strip_last(o["EngineRod"]); pose(o["EngineRod"], "Idle", 60, rot=(0, 0, math.degrees(math.asin(r / L))))
        spin(o["EngineWheel"], "Work", N, 2, -TN); move(o["EngineRod"], "Work", N, lambda t: dict(loc=(pin(t)[0] - r, pin(t)[1], 0), rot=(0, 0, math.degrees(math.asin(pin(t)[0] / L)))))
        move(o["EnginePiston"], "Work", N, lambda t: dict(loc=(0, EY + pin(t)[1] + math.sqrt(L * L - pin(t)[0] ** 2) - ys, 0)))
        move(o["Needle"], "Idle", 60, lambda t: dict(rot=(0, 0, 50 + 5 * S(TAU * t)))); move(o["Needle"], "Work", N, lambda t: dict(rot=(0, 0, -20 + 30 * S(TAU * 4 * t) + 6 * S(TAU * 12 * t))))
        def head(t): return -drop * (((t - .36) / .07) ** 2.2 if .36 <= t < .43 else 1 if .43 <= t < .52 else 1 - ease((t - .52) / .16) if t >= .52 else 0)
        move(o["PressHead"], "Work", N, lambda t: dict(loc=(0, head(t), 0)))
        go = lambda t: track([(0, 0), (.30, 1), (1, 1)], t); hx0 = -.02
        key_loop(o["HotBar"], "Work", N, lambda t: dict(loc=(hx0 + (PX - hx0) * go(t) if t < .46 else hx0, 0, 0), scale=(1 if t < .455 or t > .95 else .001,) * 3))
        def gold(t):
            if t > .44: return dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1))
            k = go(t); f = max(0, (t - .27) / .13); return dict(loc=(-.50 * k - .10 * min(1, f), -.22 * min(1, f) ** 2, 0), rot=(0, 0, 60 * min(1, f)), scale=(max(.001, 1 - max(0, f - .6) * 2.5),) * 3)
        key_loop(o["GoldBar"], "Work", N, gold); key_loop(o["Sparks"], "Work", N, lambda t: (lambda p: dict(loc=(0, .10 * p * (1 - p) * 2, 0), scale=(max(.001, .4 + 1.3 * p) if 0 < p < 1 else .001, max(.001, 1 - p) if 0 < p < 1 else .001, max(.001, .4 + 1.3 * p) if 0 < p < 1 else .001)))((t - .43) / .12))
        for i in range(3): ride(o[f"Rock{i + 1}"], "Work", N, (.9, 2.1), keys, i / 3)
    done("machine_refinery3", anim)


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] in "123": start(80 + int(sys.argv[1]), GLOW, ("2fd8c0", 1.1) if sys.argv[1] == "3" else None); globals()["refinery" + sys.argv[1]]()
    else:
        for a in "123": subprocess.run([sys.executable, __file__, a], check=True)
