"""Hero pieces for the ore and sale effects: one lump of each depth's mineral (Piece0 to Piece7, matching load1.glb to load7.glb) and a stamped Coin.

Each is its own node about 1 m across around its centre; effects scale them to 0.1 to 0.2 m. python3 build_fxpieces.py
"""
from areakit import *

for name, c, k in (("Ember", "ff4a08", 1.7), ("Jade", "14d890", 1.1), ("Violet", "7a2aff", 1.2), ("Cyan", "18d4ff", 1.1)):
    MATERIALS[name] = dict(tex="kit", metallicFactor=0.0, roughnessFactor=.55, emissive=list(hexc(c)), strength=k)
begin(4242, ambient=(1, 1, 1))
J = NOISE.uniform


def lump(L, at, size, lo, hi, n=11, mat="Ore", strip="ore", r=(0, 0, 0)):
    """Faceted stone, lit from above in vertex colour so it still reads at 12 pixels."""
    a, b = C3(lo), C3(hi)
    L.rock(size, at, a, n=n, mat=mat, strip=strip, r=r, jitter=0, tintfn=lambda c, m: tuple(min(1, v * J(.90, 1.08)) for v in mixc(a, b, .5 + .5 * m.y)))


P = [Node(f"Piece{i}") for i in range(8)]
lump(P[0], (0, 0, 0), (.95, .76, .84), "b8a98c", "fff0d0", 12); lump(P[0], (.24, .22, .22), (.46, .42, .42), "d9cfba", "fff6e0", 9)
# coal: black glassy lump with embers in its cracks
lump(P[1], (0, 0, 0), (1.0, .74, .86), "161922", "4b5470", 12); lump(P[1], (-.30, .20, .18), (.48, .44, .46), "1e212b", "6a7594", 9)
for at, s, r in (((.26, .16, .30), (.32, .16, .24), (20, 10, 30)), ((-.06, -.14, .40), (.36, .13, .16), (0, 0, -24)), ((.10, .34, -.04), (.30, .12, .26), (0, 40, 8))): lump(P[1], at, s, "ff5a10", "ffb040", 6, "Ember", "glow", r)
# copper: knobbly nugget with verdigris
lump(P[2], (0, 0, 0), (.86, .74, .78), "a8491f", "ff9a58", 13); lump(P[2], (.30, .14, .10), (.50, .52, .50), "c8602a", "ffb888", 10)
for at, s in (((-.26, .22, .22), .30), ((.06, .34, .20), .20), ((.20, -.16, .36), .22)): lump(P[2], at, (s, s * .9, s), "3f9c8c", "9be3cc", 8)
# iron: grown-together magnetite cubes, one octahedron
def cube(s, at, r, lo, hi):
    a, b = C3(lo), C3(hi); P[3].box((s, s, s), at, "Ore", "plain", a, r=r, bevel=.05, jitter=0, tintfn=lambda c, m: mixc(a, b, .5 + .5 * m.y + .15 * m.x))
cube(.62, (-.12, -.04, 0), (18, 32, 12), "56647e", "dfe9f6"); cube(.36, (.28, .20, .14), (-14, 12, 38), "6a7892", "f2f7ff")
P[3].lathe([(0, -.27), (.25, 0), (0, .27)], (.16, -.22, .26), 4, "Ore", "plain", C3("8b9ab2"), r=(20, 14, -28), caps=False, smooth=False, jitter=0, tintfn=lambda c, m: mixc(C3("7c4a42"), C3("e0a592"), .5 + .5 * m.y))
# silver: bright blades on a scrap of blue rock
lump(P[4], (0, -.26, 0), (.62, .40, .54), "56608a", "8d9cc6", 9, "Rock", "rock")
for tip, w in (((0, .56, .06), .15), ((-.40, .30, .12), .12), ((.40, .34, .02), .12), ((.14, .22, .40), .10)): crystal(P[4], (tip[0] * .15, -.24, tip[2] * .15), tip, w, "aebcdc", "ffffff", 5, "Ore", "plain")
# gold: fat nugget
for at, s, n in (((-.08, -.04, 0), (.80, .70, .70), 13), ((.30, .10, .10), (.50, .48, .48), 10), ((-.16, .28, .14), (.42, .36, .40), 9)): lump(P[5], at, s, "c8740c", "ffd860", n)
# ancient: broken jade tablet, a glowing glyph on both faces
def tab(z, pts, d, lo, hi, mat, strip): P[6].extrude(pts, d, (0, 0, z), mat, strip, C3(lo), jitter=0, sharp=20, smooth=False, tintfn=lambda c, m: mixc(C3(lo), C3(hi), .5 + .4 * m.y + .2 * m.z))
tab(0, [(-.32, -.34), (.06, -.50), (.34, -.28), (.32, .38), (.18, .50), (-.20, .50), (-.34, .36)], .20, "1d6c54", "45b58b", "Ore", "plain")
for s in (-1, 1):
    for x, y, w, h in ((0, .28, .40, .07), (0, .02, .08, .48), (-.15, -.08, .22, .07), (.16, .10, .07, .22)): P[6].box((w, h, .03), (x, y, s * .11), "Jade", "glow", C3("a8ffdc"), bevel=0, jitter=0)
# sealed: violet crystals with one cyan
for tip, w, m, a, b in (((.04, .56, 0), .19, "Violet", "9a63ff", "ecdcff"), ((-.40, .26, .14), .14, "Violet", "8a50f0", "d9c6ff"), ((.38, .24, .16), .14, "Cyan", "5ce0ff", "e0fbff"), ((.06, -.52, .06), .16, "Violet", "7a40e0", "b98cff")): crystal(P[7], (-tip[0] * .3, -tip[1] * .34, 0), tip, w, a, b, 5, m, "glow")
# coin: raised bright rim, orange field, a diamond stamp. Faces look along Y.
K = Node("Coin"); n = 9; rim, field, mark = C3("ffb92a"), C3("c96f0c"), C3("ffe07a")
v = [(math.cos(i / n * math.tau) * .5, 0, math.sin(i / n * math.tau) * .5) for i in range(n)]; f = []
for s in (1, -1):
    b = len(v); v += [(math.cos(i / n * math.tau) * .39, s * .075, math.sin(i / n * math.tau) * .39) for i in range(n)]
    f += [(i, (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)] + [tuple(range(b, b + n))]
K.poly(v, f, "Ore", "plain", rim, smooth=False, jitter=0, tintfn=lambda c, m: field if abs(m.y) > .95 else mixc(rim, mark, .5 + .5 * m.x))
for s in (1, -1): K.poly([(-.18, s * .076, 0), (0, s * .076, -.25), (.18, s * .076, 0), (0, s * .076, .25), (0, s * .13, 0)], [(i, (i + 1) % 4, 4) for i in range(4)], "Ore", "plain", mark, smooth=False, jitter=0)
finalize("fx_pieces", ao=False)
