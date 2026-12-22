"""Rock mass around one shaft module: flanks at x beyond +-5 and bedrock below the floor. Same origin as the shaft."""
from props import *

reset(21)
rnd = random.Random(6); R = Node("Surround")
BANDS = ["slate_lo", "slate_mid", "slate", "slate_mid", "seam", "slate", "slate_mid", "slate_lo"]


def shade(c, n, k=1.0): q = (.80 + .2 * (.5 + .5 * n.y) + rnd.uniform(-.045, .045)) * k; return tuple(min(1, max(0, v * q)) for v in c)
def wave(x): return .10 * math.sin(x * .8) + .05 * math.sin(x * 2.3)


for x0, x1 in ((-9, -4.98), (4.98, 9)):             # flanks, topped with turf level with the headquarters ground
    def f(u, v, x0=x0, x1=x1):
        x = x0 + (x1 - x0) * u; edge = v in (0, 1) or u in (0, 1)
        return (x, 4 * v + (0 if v in (0, 1) else wave(x)), 1.47 - (0 if edge else rnd.uniform(0, .14)))
    R.grid(f, 9, 8, lambda c, n, u, v: shade(PAL[BANDS[int(v * 8)]], n), label="flank")
    R.grid(lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, 4.0, 1.5 - 9 * v), 6, 5, lambda c, n: shade(PAL["grass"], n), label="turf")
    R.grid(lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, 4.0 - (0 if v == 1 else .13 + .06 * math.sin(u * 19)), 1.52), 14, 1, lambda c, n: shade(PAL["grass_dark"], n), label="turf_lip")
def deep(u, v):                                       # bedrock fades darker with depth
    x = -9 + 18 * u; y = -10 * (1 - v)
    return (x, y + (0 if v == 1 else wave(x)), 1.47 - (0 if v in (0, 1) else rnd.uniform(0, .16)))
R.grid(deep, 36, 16, lambda c, n, u, v: shade(PAL[BANDS[int(v * 16) % 8]], n, .42 + .5 * v), label="bedrock")
for i in range(26):
    x = -8.4 + i * .67; y = -rnd.uniform(.35, 7); s = rnd.uniform(.2, .45); k = .42 + .5 * (1 + y / 10)
    R.rock((s * 2.2, s, .3), (x, y, 1.34), tuple(v * k for v in PAL["slate_mid"]), blocky=True, r=(0, 0, rnd.uniform(-8, 8)))
for x, y in ((-7.1, 1.1), (-6.0, 2.7), (6.1, 1.2), (7.4, 2.9), (-7.9, 3.1), (6.6, 2.2)):
    R.rock((.8, .36, .3), (x, y, 1.34), "slate_mid", blocky=True, r=(0, 0, rnd.uniform(-8, 8)))
# pit floor closes the lift well under the lowest module
R.grid(lambda u, v: (-5 + 2.1 * u, -.14, 1.47 - 2.97 * v), 4, 4, lambda c, n: shade(PAL["slate_lo"], n, .8), label="pit")
finalize("surround")
