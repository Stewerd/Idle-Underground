"""Ore loads for depth index 1 to 7. Each is one mesh that swaps in for the cart's LoadPile (same origin and bounds).

python3 build_loads.py <index>   base 0.86 x 0.62 m, origin at the tub rim, at most 0.24 m high; also used by the lift and the porter.
"""
from areakit import *

N = int(sys.argv[1])
GLOW = {1: ("ff4408", 1.5), 6: ("14d890", 1.1), 7: ("7a2aff", 1.4)}
begin(900 + N, crystal=GLOW.get(N), crystal2=("18d4ff", 1.15) if N == 7 else None, ambient=(1, 1, 1), palette=dict(
    coal="1e212b", coal_hi="343a4b", coal_edge="59627c", cu="ee7630", cu_hi="ffc08a", cu_lo="a8491f", patina="4fb5a2", patina_hi="9be3cc", azure="2f74c8", mag="7d8ca3", mag_h="d5e2f2", rust_r="9a4636",
    sil="dfe7f5", sil_hi="ffffff", sil_lo="93a2c4", rock4="69749a", quartz="efe6ea", quartz_lo="c4a9ae", gold="f7a71c", gold_hi="ffd052", gold_lo="b8690f", sand="d8ae7e", sand_hi="f0d3a2", sand_lo="a67f61", clay6="b4714e", urn="c06a45", canvas="ecdcb6", jade="57e6ae", jade_lo="2f9a78", straw="d9b45c", basalt="5a5676", basalt_hi="827ea2", vio="b98cff", vio_hi="ecdcff", cy="9af0ff"))
L = Node("LoadPile"); J = NOISE.uniform
LOW = [(-.27, .16), (.05, .20), (.31, .15), (-.25, -.16), (.10, -.17), (.32, -.17), (-.10, .02)]      # x, z of the bottom layer
TOP = [(-.12, .02), (.17, .03), (.02, -.10)]                                                         # heaped middle


def lump(at, s, t, mat="Ore", strip="ore", blocky=True, sq=(1.25, .85, 1.05), hi=None, r=None, n=14):
    a = C3(t); b = C3(hi or t)
    L.rock([s * q for q in sq], at, a, n=n, blocky=blocky, mat=mat, strip=strip, r=r or (J(-12, 12), J(0, 360), J(-12, 12)), chamfer=.010 if s > .2 else 0,
           tintfn=lambda c, m: tuple(min(1, v * J(.92, 1.06)) for v in mixc(mixc(a, (0, 0, 0), .25), b, .5 + .5 * m.y)))
def bed(t, mat="Rock", strip="rock"): L.box((.86, .05, .62), (0, -.01, 0), mat, strip, t, bevel=0)
def heap(tints, s=.27, s2=.23, **k):
    for i, (x, z) in enumerate(LOW): lump((x, .045, z), s * J(.88, 1.02), tints[i % len(tints)], **k)
    for i, (x, z) in enumerate(TOP): lump((x, .115, z), s2 * J(.88, 1.0), tints[(i + 1) % len(tints)], **k)


if N == 1:                                                 # black glassy lumps, a few still glowing
    bed("coal"); heap(("coal", "coal_hi", "coal"), hi="coal_edge")
    for x, y, z, s in ((-.18, .135, .20, .11), (.22, .14, .19, .12), (.05, .19, .05, .10), (-.36, .115, .08, .085), (.38, .11, .02, .085), (.02, .13, -.18, .10)): lump((x, y, z), s, "ff7a1c", "Crystal", "glow")
elif N == 2:                                               # raw copper with verdigris bubbles and azurite
    bed("cu_lo", "Ore", "ore"); heap(("cu", "cu_lo", "cu"), blocky=False, hi="cu", n=18)
    for x, y, z, s in ((-.22, .10, .19, .10), (-.15, .09, .25, .07), (.20, .11, .17, .10), (.27, .10, .21, .07), (.02, .17, .02, .09), (-.33, .10, -.08, .08), (.35, .10, -.04, .08)): lump((x, y, z), s, "patina", blocky=False, sq=(1, .9, 1), hi="patina_hi", n=20)
    for x, z in ((.08, .22), (-.05, .12)): cluster(L, (x, .09, z), .10, "azure", hexc("8fd0ff"), 5, slim=.2)
elif N == 3:                                               # magnetite cubes and octahedra
    bed("rust_r")
    for i, (x, z) in enumerate(LOW + TOP):
        top = i >= len(LOW); s = J(.17, .20) if not top else .15; y = .055 if not top else .125
        if i % 3 == 1: lump((x, y, z), s, "rust_r", "Rock", "rock"); continue
        L.box((s, s, s), (x, y, z), "Ore", "plain", "mag" if i % 2 else "mag_h", r=(J(-14, 14), J(0, 90), J(-14, 14)), bevel=.014)
    for x, y, z, s in ((-.14, .12, .22, .075), (.20, .12, .21, .085), (.05, .185, .06, .07), (-.36, .10, -.02, .07)):
        c0 = C3("mag"); L.lathe([(0, -s), (s, 0), (0, s)], (x, y, z), 4, "Ore", "plain", "mag_h", r=(J(-25, 25), J(0, 90), J(-25, 25)), caps=False, smooth=False, tintfn=lambda c, m: mixc(c0, C3("mag_h"), .5 + .5 * m.y))
elif N == 4:                                               # bright silver blades on dark rock
    bed("rock4"); heap(("rock4", "sil_lo", "rock4"), .25, .19, hi="sil")
    for x, y, z, s, u in ((-.24, .095, .18, .20, (-.5, 1, .3)), (.14, .095, .20, .20, (.2, 1, .5)), (.33, .095, .04, .20, (.5, 1, 0)), (-.02, .130, .0, .20, (0, 1, .1)), (-.30, .095, -.12, .20, (-.4, 1, -.2)), (.20, .095, -.15, .20, (.2, 1, -.3))): cluster(L, (x, y, z), s, "sil", "sil_hi", 6, u, slim=.17, sides=5, strip="plain")
elif N == 5:                                               # nuggets heaped on white quartz
    bed("gold_lo", "Ore", "ore"); heap(("gold", "quartz", "gold", "gold"), .24, .21, blocky=False, hi="gold_hi", n=16)
    for i in range(16): a = i * 2.4; q = math.sqrt((i + .5) / 16); lump((.34 * q * math.cos(a), .15 - .055 * q * q + J(-.01, .01), .22 * q * math.sin(a)), J(.065, .10), "gold" if i % 4 else "gold_hi", blocky=False, sq=(1.1, .9, 1), hi="gold_hi", n=11)
elif N == 6:                                               # finds packed in straw: a carved block, an urn, jade tablets
    bed("straw", "Timber", "cloth")
    for i in range(34):
        x, z = J(-.39, .39), J(-.27, .27); a = J(0, 180); L.box((J(.10, .17), .009, .012), (x, .025 + J(0, .03), z), "Timber", "plain", "straw" if i % 3 else "canvas", r=(0, a, J(-14, 14)), bevel=0)
    L.box((.28, .19, .20), (-.24, .085, .02), "Rock", "rock", "sand", r=(4, 16, 7), bevel=.016)
    with at_base(L, T(-.24, .085, .02, (4, 16, 7))):
        for q in ((-.06, .035, .10, .016), (-.06, -.035, .10, .016), (-.105, 0, .016, .086), (.055, 0, .016, .09), (.085, .035, .05, .016)): L.box((q[2], q[3], .012), (q[0], q[1], .102), "Ore", "plain", "sand_lo", bevel=0)
    L.lathe([(.03, 0), (.075, .05), (.082, .10), (.042, .165), (.055, .19), (.038, .19)], (.05, .02, .02), 12, "Timber", "plain", "urn", r=(6, 0, -10))
    L.lathe([(.082, .085), (.086, .10), (.080, .115)], (.05, .02, .02), 12, "Timber", "plain", "canvas", r=(6, 0, -10), caps=False)
    for x, y, z, r in ((.29, .085, .06, (-28, -14, 8)), (.24, .06, -.17, (-60, 20, 0))):
        L.box((.15, .19, .035), (x, y, z), "Ore", "plain", "jade_lo", r=r, bevel=.010)
        with at_base(L, T(x, y, z, r)):
            for q in ((0, .045, .08, .014), (0, 0, .014, .09), (-.033, -.04, .014, .04), (.033, -.04, .014, .04)): L.box((q[2], q[3], .010), (q[0], q[1], .021), "Crystal", "glow", "jade", bevel=0)
    L.lathe([(.028, 0), (.055, .03), (.05, .07), (.03, .10), (.035, .115)], (-.02, .055, -.20), 10, "Timber", "plain", "clay6", r=(0, 0, 80))
else:                                                      # violet and cyan crystals nested in basalt chips
    bed("basalt"); heap(("basalt", "basalt_hi", "basalt"), .24, .17, mat="Rock", strip="rock", hi="basalt_hi")
    for x, y, z, s, u, c in ((-.23, .085, .17, .21, (-.5, 1, .4), 0), (.09, .085, .20, .21, (.1, 1, .6), 1), (.31, .085, .08, .21, (.6, 1, .2), 0), (0, .110, -.01, .21, (0, 1, .1), 0), (-.31, .085, -.11, .21, (-.5, 1, -.2), 1), (.18, .085, -.16, .21, (.2, 1, -.3), 0)): cluster(L, (x, y, z), s, "cy" if c else "vio", "vio_hi", 5, u, mat="Crystal2" if c else "Crystal", strip="glow", slim=.21)
if N == 6:
    for o in L.parts[1:]:
        for v in o.data.vertices: v.co.z += .035
for o in L.parts:                                          # nothing may poke through the tub boards or reach the lift canopy
    for v in o.data.vertices: v.co = (max(-.455, min(.455, v.co.x)), max(-.335, min(.335, v.co.y)), max(-.05, min(.236, v.co.z)))
finalize(f"load{N}")
