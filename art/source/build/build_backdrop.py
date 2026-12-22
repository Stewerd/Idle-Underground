"""Mountain backdrop behind the headquarters (z -5 to -16). Optional extra beyond contract v1."""
from props import *

reset(3)
rnd = random.Random(8); B = Node("Backdrop")
HAZE = hexc("b4d2d8")


def mix(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def ridge(z, half, base, peaks, rock, haze, snow=None, nu=40):
    """Faceted range: peaks are (x, height, half width)."""
    def h(x): return max([base] + [p * max(0, 1 - abs(x - c) / w) ** .9 for c, p, w in peaks]) + .22 * math.sin(x * 2.3) * .5
    def f(u, v):
        x = -half + 2 * half * u; t = h(x)
        j = rnd.uniform(-.28, .28) if 0 < v < 1 else 0
        return (x + j, -2 + (t + 2) * v, z + (1 - v) * 1.8 + j * 1.3)
    def tint(c, n):
        k = .74 + .34 * max(0, n.x * -.75 + n.y * .5) + rnd.uniform(-.03, .03); col = PAL[rock]
        hz = haze
        if snow and c.y > snow + .5 * math.sin(c.x * 2.1): col = PAL["white"]; k = .86 + .3 * max(0, -n.x); hz = haze * .45
        return mix(tuple(min(1, a * k) for a in col), HAZE, hz)
    B.grid(f, nu, 7, tint, label="ridge", mat="Timber", strip="plain", tile=900)   # near-constant texel: distance hides surface detail


ridge(-15, 16, 3.0, [(-6.4, 8.6, 5.5), (-1.2, 6.6, 4.2), (3.4, 9.8, 6.0), (9.5, 7.4, 5)], "slate", .52, 4.9, 46)
ridge(-11, 12, 2.2, [(-8, 5.4, 4), (-3.3, 5.9, 3.6), (1.2, 4.3, 3), (6.8, 6.3, 4.4)], "slate_mid", .30, None, 42)
ridge(-7.5, 10, 1.7, [(-6, 3.6, 4), (0, 2.6, 5), (6, 3.4, 4.5)], "leaf", .20, None, 36)
for i in range(26):
    x = -7.5 + i * .6 + rnd.uniform(-.2, .2); hh = rnd.uniform(1.2, 2.0)
    base = max(1.7, 3.6 * max(0, 1 - abs(x + 6) / 4), 2.6 * max(0, 1 - abs(x) / 5), 3.4 * max(0, 1 - abs(x - 6) / 4.5)) - .55
    for q, y in ((.24, 0), (.17, .30)):
        t = mix(PAL["leaf_dark"], HAZE, .16 + rnd.uniform(0, .10)); B.lathe([(hh * q, 0), (0, hh * .62)], (x, base + hh * y, -7.0), 5, "Timber", "plain", t, r=(0, rnd.uniform(0, 70), 0), smooth=False, caps=False)
finalize("backdrop", ao=False)
