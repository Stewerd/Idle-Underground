"""Five artifacts for the artifact_find effect, in the style of the Ancient Excavation, about .65 m, plus the ring of runes that lights up around them.
python3 build_fxartifacts.py
"""
from fxfacet import *

begin(8100, ambient=(1, 1, 1)); J = NOISE.uniform
SAND, HI, LO, GOLD, JADE, JLO, JHI, DUSK = "d9b080", "f0d3a2", "a3795a", "f2b440", "57e6ae", "1f9a78", "c8ffe8", "7f7a86"
def B(n, s, at, t=SAND, mat="Rock", r=(0, 0, 0), **k): n.box(s, at, mat, "plain", t, r=r, bevel=k.pop("bevel", 0), **k)
def mirror(p, s): return [(x * s, y) for x, y in p][::s]

# 0 ceremonial mask
a = F("Artifact0")
face = [(-.10, -.27), (.10, -.27), (.185, -.13), (.205, .06), (.16, .17), (-.16, .17), (-.205, .06), (-.185, -.13)]
a.dome(face, [(1, 0), (.93, .06), (.62, .105)], (0, 0, 0), "Rock", SAND, back=.03)
B(a, (.40, .055, .07), (0, .125, .085), HI, taper=(.94, .8)); a.box((.055, .19, .075), (0, .015, .125), "Rock", "plain", HI, bevel=0, taper=(.5, .5), r=(-10, 0, 0)); B(a, (.09, .035, .06), (0, -.075, .13), HI)
for s in (-1, 1):
    a.dome(mirror([(.045, .035), (.135, .06), (.145, .095), (.05, .085)], s), [(1, .098), (.8, .118)], (0, 0, 0), "Crystal", JADE); B(a, (.11, .022, .04), (s * .095, .022, .10), LO, r=(0, 0, s * 12))
    for i in range(3): B(a, (.028, .085 - .018 * i, .02), (s * (.085 + .034 * i), -.055 + .012 * i, .098 - .012 * i), "2fae88", "Ore", r=(0, 0, s * 6))
    a.lathe([(.075, -.02), (.075, .015), (.045, .03)], (s * .235, -.02, .03), 10, "Iron", tint=GOLD, r=(90, 0, 0), smooth=False); a.lathe([(.035, 0), (.02, .02)], (s * .235, -.02, .06), 6, "Ore", tint=JADE, r=(90, 0, 0), smooth=False)
    a.gem((s * .235, -.09, .03), (s * .245, -.25, .03), .022, GOLD, "ffe08a", 4, "Iron")
B(a, (.17, .055, .03), (0, -.145, .105), "3a2a30"); [B(a, (.026, .03, .02), (-.054 + .036 * i, -.135, .122), "fff0cc") for i in range(4)]
a.box((.10, .10, .07), (0, -.30, .035), "Iron", "plain", GOLD, bevel=0, taper=(1.5, 1)); a.dome([(0, .165), (.045, .21), (0, .27), (-.045, .21)], [(1, .06), (.5, .10)], (0, 0, 0), "Ore", JADE)
for i in range(7):
    t = (i - 3) / 3; L = .23 - .055 * abs(t); w = .052; an = -t * 47
    with at_base(a, T(math.sin(math.radians(-an)) * .15, .09 + math.cos(math.radians(an)) * .07, .012 - .006 * (i % 2), (0, 0, an))):
        a.dome([(-w * .6, 0), (w * .6, 0), (w, L * .7), (0, L), (-w, L * .7)], [(1, 0), (.62, .035)], (0, 0, 0), "Ore" if i % 2 else "Iron", ("d9583a" if i in (0, 2, 4, 6) else JLO) if i % 2 else GOLD, back=.025)
        a.dome([(-.018, L * .60), (.018, L * .60), (.024, L * .74), (0, L * .84), (-.024, L * .74)], [(1, .036), (.4, .05)], (0, 0, 0), "Ore", JADE if i % 2 == 0 else "ffc24a")

# 1 winged idol
a = F("Artifact1")
B(a, (.34, .06, .22), (0, -.30, 0), LO); B(a, (.27, .05, .18), (0, -.245, 0), SAND); [B(a, (.035, .035, .01), (-.09 + .06 * i, -.30, .113), JADE, "Crystal", r=(0, 0, 45 * (i % 2))) for i in range(4)]
a.box((.17, .24, .13), (0, -.10, 0), "Rock", "plain", SAND, bevel=.015, taper=(1.25, 1)); B(a, (.225, .035, .15), (0, .015, 0), GOLD, "Iron"); B(a, (.20, .03, .145), (0, -.20, 0), GOLD, "Iron")
for s in (-1, 1):
    B(a, (.055, .10, .16), (s * .055, -.17, .03), HI); B(a, (.05, .15, .05), (s * .115, -.05, .055), HI, r=(-28, 0, s * 24))
    for row in range(3):          # three rows of feathers, longest on top
        for i in range(4 - row):
            L = (.30, .23, .15)[row] * (1 - .13 * i); ang = s * -(38 + 25 * i + 5 * row); o = Vector((s * (.10 + .012 * i), .075 - .035 * i, -.035 + .024 * row))
            with at_base(a, T(*o, r=(0, 0, ang))):
                c = ((GOLD, "Iron"), ("20a884", "Ore"), ("d9583a", "Ore"))[row]; a.dome([(-.02, .02), (.02, .02), (.036, L * .78), (0, L), (-.036, L * .78)], [(1, 0), (.45, .024)], (0, 0, 0), c[1], c[0], back=.012)
a.dome([(0, -.135), (.055, -.07), (0, -.005), (-.055, -.07)], [(1, .066), (.55, .105)], (0, 0, 0), "Crystal", JADE)
a.box((.14, .13, .14), (0, .105, .01), "Rock", "plain", HI, bevel=.015); a.gem((0, .10, .06), (0, .065, .165), .035, GOLD, "ffe08a", 4, "Iron", foot=1); B(a, (.17, .028, .16), (0, .165, .01), GOLD, "Iron")
for s in (-1, 1): B(a, (.046, .032, .02), (s * .042, .122, .08), JADE, "Crystal"); a.gem((s * .06, .17, 0), (s * .10, .27, 0), .022, GOLD, "ffe08a", 4, "Iron")
a.lathe([(.062, -.015), (.062, .015), (.035, .026)], (0, .245, .01), 12, "Iron", tint="ffcf5a", r=(90, 0, 0), smooth=False); a.lathe([(.03, 0), (.016, .016)], (0, .245, .036), 6, "Ore", tint="ff7a3a", r=(90, 0, 0), smooth=False)

# 2 ammonite in a stone cradle
a = F("Artifact2"); bm = bmesh.new(); prev = None; N, S = 40, 6; turns = 2.3
for i in range(N + 1):
    t = i / N; th = TAU * turns * t + .35; R0 = .215 * math.exp(-1.75 * t); w = R0 * .46 * (1.10 if i % 2 else .90); c = Vector((math.cos(th) * R0, math.sin(th) * R0, .05 * t))
    ring = [bm.verts.new(c + Vector((math.cos(th), math.sin(th), 0)) * math.cos(TAU * k / S) * w + Vector((0, 0, 1)) * math.sin(TAU * k / S) * w * 1.05) for k in range(S)]
    if prev: [bm.faces.new((prev[k], prev[(k + 1) % S], ring[(k + 1) % S], ring[k])) for k in range(S)]
    else: bm.faces.new(ring)
    prev = ring
bm.faces.new(prev); shell = ["fff0cf", "f2b26a", "e8785a", "b05a8a", "5fb8b0", "8ff0c0"]
a.mesh(bm, "Ore", "plain", "white", at=(0, .055, .03), smooth=False, vfn=lambda p, t: (lambda q: mixc(C3(shell[int(q)]), C3(shell[min(5, int(q) + 1)]), q % 1))(max(0, min(4.99, (1 - math.hypot(p.x, p.y - .055) / .32) * 5.4))))
a.lathe([(.034, 0), (.018, .03)], (0, .055, .10), 6, "Crystal", tint=JHI, r=(90, 0, 0), smooth=False)
B(a, (.42, .07, .24), (0, -.30, 0), LO, bevel=.012); B(a, (.34, .055, .20), (0, -.24, 0), SAND)
for s in (-1, 1):
    a.extrude([(s * x, y) for x, y in ((.07, -.22), (.20, -.22), (.30, -.03), (.33, .13), (.265, .13), (.225, -.02), (.12, -.17))][::s], .15, (0, 0, 0), "Rock", "plain", HI); B(a, (.09, .04, .17), (s * .297, .14, 0), GOLD, "Iron")
    for i in range(3): B(a, (.05, .014, .155), (s * (.215 + .028 * i), -.13 + .055 * i, 0), JLO, "Ore", r=(0, 0, s * 62))
for i in range(5): B(a, (.034, .034 if i % 2 else .015, .01), (-.14 + .07 * i, -.30, .123), JADE, "Crystal", r=(0, 0, 45 if i % 2 else 0))

# 3 astrolabe: three tilted rings about a jade heart
a = F("Artifact3")
def hoop(rad, w, t, n, r, tint, marks=0, mat="Iron"):
    with at_base(a, T(0, 0, 0, r)):
        a.ring(rad, w, t, (0, 0, 0), n, mat, tint=tint, r=(90, 0, 0), smooth=True, sharp=40)
        for i in range(marks):
            q = TAU * i / marks; long = i % 3 == 0
            with at_base(a, T(math.cos(q) * (rad - t / 2), math.sin(q) * (rad - t / 2), 0, (0, 0, math.degrees(q)))): B(a, (.034 if long else .022, .020 if long else .010, w + .012), (0, 0, 0), JADE if long else "7a4a22", "Crystal" if long else "Rock")
hoop(.31, .05, .045, 26, (0, 0, 0), GOLD, 12); hoop(.248, .034, .026, 20, (0, 58, 14), "d98455"); hoop(.202, .03, .022, 18, (62, 12, 0), "e9d7a8")
a.lathe([(0, -.095), (.055, -.07), (.09, 0), (.055, .07), (0, .095)], (0, 0, 0), 7, "Ore", tint=JADE, smooth=False, vfn=lambda p, t: mixc(lin("0f8a68"), lin("a8ffdc"), smooth(-.09, .09, p.y)))
for r in (0, 90): a.rod(Vector((math.cos(math.radians(r + 20)), math.sin(math.radians(r + 20)), 0)) * -.27, Vector((math.cos(math.radians(r + 20)), math.sin(math.radians(r + 20)), 0)) * .27, .009, 4, tint="e9d7a8", caps=False)
a.extrude([(-.02, .06), (.02, .06), (.012, .24), (.04, .24), (0, .30), (-.04, .24), (-.012, .24)], .018, (0, 0, .055), "Iron", "plate", "ffdf8a", r=(0, 0, -34)); a.ring(.045, .025, .014, (0, .35, 0), 10, "Iron", tint=GOLD, r=(90, 0, 0)); B(a, (.05, .04, .05), (0, .312, 0), GOLD, "Iron")
for s in (-1, 1): a.gem((s * .30, 0, 0), (s * .375, 0, 0), .03, GOLD, "ffe9a0", 4, "Iron")
a.gem((0, -.30, 0), (0, -.385, 0), .032, GOLD, "ffe9a0", 4, "Iron")

# 4 an old miner's lantern whose flame turned to jade
a = F("Artifact4"); BR = "e0a04a"
a.lathe([(.15, -.33), (.17, -.30), (.17, -.265), (.125, -.24), (.125, -.21)], (0, 0, 0), 8, "Iron", tint=BR, smooth=False); a.lathe([(.14, .115), (.19, .125), (.18, .155), (.09, .225), (.06, .235), (.06, .265), (.0, .28)], (0, 0, 0), 8, "Iron", tint=BR, smooth=False)
for i in range(6):
    q = TAU * (i + .5) / 6; a.rod((math.cos(q) * .125, -.215, math.sin(q) * .125), (math.cos(q) * .125, .12, math.sin(q) * .125), .011, 4, tint="8a5a30", caps=False); B(a, (.03, .03, .012), (math.cos(q) * .165, -.283, math.sin(q) * .165), JADE, "Crystal", r=(0, 90 - math.degrees(q), 45))
a.ring(.137, .018, .014, (0, -.04, 0), 12, tint="8a5a30"); a.lathe([(.05, -.21), (.085, -.17), (.06, -.15)], (0, 0, 0), 8, "Rock", tint=LO, smooth=False)
for dx, dz, h, q, l, c in ((0, 0, .27, .062, 6, JADE), (-.036, .02, .17, .042, 14, "2fd89c"), (.038, .012, .19, .044, -12, "2fd89c"), (0, .032, .13, .034, 0, JHI)):
    a.lathe([(q * .5, 0), (q, h * .26), (q * .68, h * .52), (q * .25, h * .8), (0, h)], (dx, -.155, dz), 6, "Crystal", tint=c, r=(0, 0, l), smooth=False, caps=False)
P = [(math.cos(q) * .15, .15 + math.sin(q) * .20, 0) for q in [math.pi * i / 9 for i in range(10)]]
for p, q in zip(P, P[1:]): a.rod(p, q, .013, 5, tint="7f8590", caps=False)
for s in (-1, 1): a.lathe([(.026, -.012), (.026, .012)], (s * .152, .15, 0), 6, "Iron", tint=GOLD, r=(0, 0, 90), smooth=False)
a.rod((-.05, .35, 0), (.05, .35, 0), .024, 6, mat="Timber", tint="9a5a34")

# Ten signs and two dial rings. U = order in which they light (0..1), V = 0 sign, 1 ring line. Facing +Z, radius about .78.
c = F("Runes"); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); col = bm.loops.layers.float_color.new("Col")
def quad(P, us, v):
    f = bm.faces.new([bm.verts.new((*p, 0)) for p in P])
    for l, u in zip(f.loops, us): l[uv].uv = (u, 1 - v); l[col] = (1, 1, 1, 1)
STROKES = [
    [(.24, .13, -.26, -.26, 0), (.24, .13, -.02, -.06, 0), (.24, .13, .22, .14, 0), (.2, .2, -.22, .24, 45)], [(.72, .12, 0, .32, 0), (.12, .72, .32, 0, 0), (.60, .12, .02, -.32, 0), (.12, .42, -.24, -.12, 0), (.32, .12, -.08, .06, 0)],
    [(.66, .12, 0, -.3, 0), (.50, .12, 0, -.1, 0), (.34, .12, 0, .1, 0), (.16, .16, -.17, .32, 45), (.16, .16, .17, .32, 45)], [(.11, .42, -.24, .16, 0), (.11, .42, 0, .16, 0), (.11, .42, .24, .16, 0), (.7, .12, 0, -.12, 0), (.42, .12, 0, -.3, 0)],
    [(.12, .7, 0, 0, 0), (.11, .42, -.2, .16, 32), (.11, .42, .2, .16, -32), (.6, .11, 0, -.34, 0)], [(.66, .12, 0, .3, 0), (.12, .66, -.3, 0, 0), (.36, .12, .08, .06, 0), (.12, .36, -.08, -.1, 0), (.15, .15, .2, -.24, 45)]]
for i in range(10):
    th = math.pi / 2 - TAU * i / 10
    for w, h, x, y, r in STROKES[(i * 5 + i // 6) % 6]:
        m = rot((0, 0, math.degrees(th) - 90)) @ Matrix.Translation((0, .78, 0)) @ Matrix.Scale(.235, 4) @ Matrix.Translation((x, y, 0)) @ rot((0, 0, r)); quad([(m @ Vector((sx * (w + .035) / 2, sy * (h + .035) / 2, 0))).to_2d() for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [i / 10] * 4, 0)
for rad, w, n in ((.62, .012, 50), (.945, .022, 50)):
    for i in range(n):
        if rad > .7 and i % 5 == 2: continue
        A, Z = (math.pi / 2 - TAU * (i + k) / n for k in (-2.5, -1.5)); P = [((rad + e) * math.cos(q), (rad + e) * math.sin(q)) for q, e in ((A, -w / 2), (A, w / 2), (Z, w / 2), (Z, -w / 2))]; quad(P, [i / n, i / n, (i + 1) / n, (i + 1) / n], 1)
c._commit(bm, "Paint", "runes")
write("fx_artifacts", ao=.5)
