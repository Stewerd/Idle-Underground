"""Eight hero gems for the rare_find effect, one per depth index, each around its own centre, about .6 m across, plus the light cracks.
python3 build_fxgems.py
"""
from fxfacet import *

begin(4100, ambient=(1, 1, 1)); J = NOISE.uniform
def V3(a, el, r=1): return Vector((math.cos(a) * math.cos(el) * r, math.sin(el) * r, math.sin(a) * math.cos(el) * r))

# 0 geode half: rough shell, agate bands, a nest of rose crystals. Opens toward +Z.
g = F("Gem0"); wob = [J(.90, 1.10) for _ in range(11)]
prof = [(0, -.25), (.21, -.17), (.31, -.01), (.285, .035), (.245, .035), (.215, .02), (.12, -.08), (0, -.10)]; bands = ["8a6f63", "a98873", "fff1dc", "ff9d62", "fff4e6", "d8488e", "8c1f63"]
bm = bmesh.new(); rings = [[bm.verts.new((0, 0, z))] if r == 0 else [bm.verts.new((math.cos(TAU * i / 11) * r * wob[i], math.sin(TAU * i / 11) * r * wob[i] * .92, z + (J(-.02, .02) if k < 3 else 0))) for i in range(11)] for k, (r, z) in enumerate(prof)]
faces = {}
for k, (A, B) in enumerate(zip(rings, rings[1:])):
    for i in range(11): faces[tuple(round(x, 4) for x in bm.faces.new(list(dict.fromkeys([A[i % len(A)], A[(i + 1) % len(A)], B[(i + 1) % len(B)], B[i % len(B)]]))).calc_center_median())] = k
def gc(c, n): return C3(bands[min(faces.items(), key=lambda q: (Vector(q[0]) - c).length)[1]])
g.mesh(bm, "Ore", "plain", "white", smooth=False, tintfn=gc)
for i in range(8):
    a = i * 2.4; q = 0 if i == 0 else .055 + .012 * i; d = Vector((math.cos(a) * q * 1.6, math.sin(a) * q * 1.6, .30 if i == 0 else J(.17, .23)))
    g.gem((math.cos(a) * q, math.sin(a) * q, -.09), (d.x, d.y, d.z), .058 if i == 0 else J(.038, .05), "c02b86", "ffd2ea", 5, turn=J(0, 70))

# 1 fire amber: a flame-shaped drop held in broken coal.
g = F("Gem1"); bm = bmesh.new(); prof = [(0, -.25, 0, 0), (.13, -.20, 0, 0), (.20, -.07, .3, 0), (.185, .06, .6, .012), (.11, .19, .95, .035), (0, .36, 0, .085)]
rings = [[bm.verts.new((x, y, 0))] if r == 0 else [bm.verts.new((x + math.cos(TAU * i / 8 + tw) * r, y, math.sin(TAU * i / 8 + tw) * r)) for i in range(8)] for r, y, tw, x in prof]
for A, B in zip(rings, rings[1:]):
    for i in range(8):
        a, b, c, d = A[i % len(A)], A[(i + 1) % len(A)], B[(i + 1) % len(B)], B[i % len(B)]
        for t in ((a, b, c), (a, c, d)):
            if len(set(t)) == 3: bm.faces.new(t)
g.mesh(bm, "Ore", "plain", "white", smooth=False, vfn=lambda p, t: mixc(lin("e02c08"), lin("ffc02e"), smooth(-.12, .30, p.y)))
for i in range(5):
    a = TAU * i / 5 + .3; g.rock((J(.17, .22), J(.17, .26), .13), (math.cos(a) * .165, -.215 + J(-.02, .03), math.sin(a) * .165), "2c2a3a", n=8, r=(J(-20, 20), J(0, 90), J(-20, 20)), mat="Iron")
g.rock((.26, .14, .26), (0, -.29, 0), "232130", n=9, mat="Iron")
for a in (.95, 2.3, 4.6): g.gem((math.cos(a) * .17, -.20, math.sin(a) * .17), (math.cos(a) * .27, -.02, math.sin(a) * .27), .032, "ff5a10", "ffd060", 4)

# 2 malachite pillows with a spray of azurite.
g = F("Gem2"); green = ["0a4f3e", "4fe0a0", "0f7a5c", "34c98c", "0b5f49", "2fb882"]
def pillow(at, s, up):
    P = [(math.sin(q), math.cos(q)) for q in (0, .30, .60, .92, 1.27, 2.0)]; cut = [(a[1] + b[1]) / 2 for a, b in zip(P, P[1:])]
    g._oriented(Vector((0, 1, 0)).rotation_difference(Vector(up)), at, lambda m: m.lathe([(a * s, b * s) for a, b in P], (0, 0, 0), 8, "Iron", caps=False, smooth=True, sharp=70, hard=99, jitter=0, tintfn=lambda c, n: C3(green[min(range(5), key=lambda k: abs(cut[k] - (c - Vector(at)).dot(Vector(up).normalized()) / s))])))
pillow((-.13, -.13, .06), .165, (-.5, .5, .7)); pillow((.13, -.15, .04), .15, (.5, .3, .8)); pillow((0, -.14, -.12), .17, (0, .5, -.8))
for i, (x, z, L, r) in enumerate(((0, 0, .50, .070), (-.62, .15, .36, .052), (.60, .10, .40, .056), (.22, .62, .30, .045), (-.25, -.6, .36, .05))):
    d = Vector((x, 1, z)).normalized(); g.gem(Vector((0, -.12, 0)) + d * .04, Vector((0, -.12, 0)) + d * L, r, "1233c8", "6fc4ff", 5, turn=J(0, 60))

# 3 bismuth: stepped hopper towers, each terrace another oxide colour.
g = F("Gem3"); iri = ["ffd24a", "ff9a4c", "ff4f8e", "c04ae0", "5a5cff", "2fb4ee", "38e0b0", "b8f070"]
def hopper(at, w, r, steps, h, k0):
    with at_base(g, T(*at, r=r)):
        for i in range(steps):
            q = w * (1 - .80 * i / steps); s = w * .10 * i / steps * 1.6
            g.box((q, h, q), (s * (1 if i % 4 in (1, 2) else -1) * .7, h * (i + .5), s * (1 if i % 4 in (2, 3) else -1) * .7), "Iron", "plain", iri[(i + k0) % 8], bevel=0, jitter=0)
hopper((0, -.06, 0), .31, (0, 0, 0), 6, .055, 0); hopper((0, -.06, 0), .31, (180, 0, 0), 4, .052, 1); hopper((-.13, -.05, .03), .23, (10, 0, 74), 4, .050, 2); hopper((.13, -.07, 0), .22, (-8, 20, -66), 4, .048, 1); hopper((0, -.03, .13), .18, (82, 0, 14), 3, .045, 0)

# 4 silver star: long and short points around a moonstone heart.
g = F("Gem4")
for v in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]:
    n = sum(map(abs, v)); d = Vector(v).normalized(); L, r = {1: (.36, .085), 2: (.235, .062), 3: (.165, .05)}[n]
    g._oriented(Vector((0, 1, 0)).rotation_difference(d), (0, 0, 0), lambda m: m.lathe([(r, .055), (0, L)], (0, 0, 0), 4, "Ore", caps=False, smooth=False, jitter=0, r=(0, 45, 0), vfn=lambda p, t: mixc(lin("5f86e8"), lin("f4fbff"), smooth(.08, .22, p.length))))

# 5 sunstone: an emerald-cut stone breaking out of a gold nugget.
g = F("Gem5")
for s, at, n in (((.50, .30, .40), (0, -.16, 0), 15), ((.22, .20, .2), (-.20, -.04, .06), 9), ((.20, .18, .2), (.21, -.09, .05), 9), ((.16, .14, .16), (.05, -.13, .19), 8), ((.18, .20, .16), (.03, -.05, -.16), 8)):
    g.rock(s, at, "ffb21e", n=n, mat="Iron", r=(J(-9, 9), J(0, 90), 0))
with at_base(g, T(.0, .12, .02, r=(0, 0, 8))):
    g.lathe([(.09, -.24), (.185, -.02), (.185, .035), (.125, .13)], (0, 0, 0), 8, "Ore", smooth=False, r=(0, 22.5, 0), squash=(1, .82), jitter=0, vfn=lambda p, t: mixc(lin("e8330a"), lin("ffae3a"), smooth(-.05, .24, p.y)))
    for a in range(4): g.box((.045, .10, .03), (math.cos(TAU * (a + .5) / 4) * .165, .035, math.sin(TAU * (a + .5) / 4) * .135), "Iron", "plate", "ffd257", r=(0, -90 * a + 45, 0), bevel=0)
g.gem((-.15, -.04, .05), (-.27, .15, .10), .045, "f04a10", "ffc860", 5); g.gem((.17, -.08, .05), (.29, .09, .08), .038, "f04a10", "ffc860", 5)

# 6 jade scarab, facing +Z, carrying a small sun.
g = F("Gem6")
for s in (-1, 1):
    m = lambda pts: [(x * s, y) for x, y in pts][::s]
    g.dome(m([(.008, .075), (.10, .085), (.185, .03), (.20, -.08), (.15, -.20), (.06, -.275), (.008, -.27)]), [(1, 0), (.94, .055), (.55, .115)], (0, 0, 0), "Ore", "18b080", vfn=lambda p, t: mixc(lin("0b8a68"), lin("5cf0b4"), smooth(-.25, .1, p.y)))
    for (x0, y0), (x1, y1), (x2, y2) in (((.15, .09), (.27, .17), (.23, .29)), ((.19, -.02), (.32, .0), (.34, -.10)), ((.16, -.14), (.28, -.20), (.25, -.31))):
        g.rod((x0 * s, y0, .015), (x1 * s, y1, .04), .024, 3, mat="Iron", tint="f2b84a", caps=False, smooth=False); g.rod((x1 * s, y1, .04), (x2 * s, y2, .01), .022, 3, r2=.003, mat="Iron", tint="ffd270", caps=False, smooth=False)
g.dome([(-.165, .09), (.165, .09), (.15, .16), (.08, .205), (-.08, .205), (-.15, .16)], [(1, 0), (.9, .07), (.5, .10)], (0, 0, 0), "Ore", "2ccf98"); g.dome([(-.075, .21), (.075, .21), (.05, .275), (-.05, .275)], [(1, 0), (.7, .055)], (0, 0, 0), "Iron", "f2b84a")
g.lathe([(.072, -.02), (.072, .015), (.05, .03)], (0, .325, .03), 9, "Iron", tint="f2b84a", r=(90, 0, 0), smooth=False); g.lathe([(.046, .0), (.02, .03)], (0, .325, .05), 7, "Crystal", tint="ff8a2a", r=(90, 0, 0), smooth=False)

# 7 void crystal: dark splinters floating around a cyan core.
g = F("Gem7"); g.lathe([(0, -.25), (.092, -.03), (.092, .05), (0, .28)], (0, 0, 0), 5, "Crystal", tint="7af2ff", smooth=False, jitter=0)
for i in range(7):
    a = TAU * i / 7; up = 1 if i % 2 else -1; c = Vector((math.cos(a) * .165, up * .045, math.sin(a) * .165)); d = Vector((math.cos(a) * .10, up * .30 * J(.85, 1.1), math.sin(a) * .10)); o = Vector((math.cos(a), 0, math.sin(a)))
    g.gem(c - d * .62, c + d, .062, "1c0a52", "7a30f0", 4, turn=J(0, 40), foot=.35, point=.55)
for i in range(6):
    a = TAU * i / 6 + .4; c = Vector((math.cos(a) * .30, .10 * math.sin(a * 2 + 1), math.sin(a) * .30)); g.lathe([(0, -.045), (.022, 0), (0, .05)], c, 4, "Ore", tint="6a35d8", smooth=False, r=(J(-30, 30), 0, J(-30, 30)))

# Light cracks on the rock: U = way out from the centre, V = across. Flat, facing +Z.
c = F("Cracks"); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); col = bm.loops.layers.float_color.new("Col")
def arm(p, a, L, w, d0, fork):
    n = max(3, int(L / .085)); prev = None
    for i in range(n + 1):
        t = i / n; q = Vector((-math.sin(a), math.cos(a))) * w * (1 - t * .92) * J(.7, 1.3); row = (p + q, p - q, d0 + (1 - d0) * t)
        if prev:
            f = bm.faces.new([bm.verts.new((*v, 0)) for v in (prev[0], prev[1], row[1], row[0])])
            for l, (u, v) in zip(f.loops, ((prev[2], 0), (prev[2], 1), (row[2], 1), (row[2], 0))): l[uv].uv = (u, 1 - v); l[col] = (1, 1, 1, 1)
        prev = row
        if fork and i in (n // 3 + 1, 2 * n // 3 + 1) and i < n: arm(p, a + J(.5, .95) * (1 if i % 2 else -1), L * J(.28, .42), w * .6, row[2], False)
        a += J(-.55, .55) * (1 if i % 2 else -1) * .9; p = p + Vector((math.cos(a), math.sin(a))) * (L / n)
for i in range(7): arm(Vector((0, 0)), TAU * i / 7 + J(-.25, .25), J(.42, .72), .021, 0, True)
c._commit(bm, "Paint", "cracks")
write("fx_gems")
