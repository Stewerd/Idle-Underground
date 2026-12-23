"""Procedural trim sheet and tiling rock set. Neutral values: hue comes from vertex tints.

Trim strips tile along U only. Run: python3 textures.py <output dir>
"""
import sys, os
import numpy as np
from PIL import Image

# name: (first pixel row, height, metallic, base roughness)
STRIPS = {
    "beam": (0, 96, 0, .82), "planks": (96, 160, 0, .8), "shingle": (256, 160, 0, .75),
    "masonry": (416, 160, 0, .9), "plate": (576, 96, .35, .5), "steel": (672, 64, .75, .38),
    "cloth": (736, 96, 0, .92), "plain": (832, 64, 0, .8), "ore": (896, 96, .1, .55),
    "glow": (992, 32, 0, .5),
}
SIZE = 1024


def noise(h, w, fx, fy, rng, octaves=4):
    """Periodic value noise in both axes, 0..1."""
    out = np.zeros((h, w)); amp = 1; total = 0
    for _ in range(octaves):
        fx_, fy_ = max(1, int(fx)), max(1, int(fy))
        g = rng.random((fy_, fx_))
        y = np.arange(h) / h * fy_; x = np.arange(w) / w * fx_
        yi, xi = y.astype(int), x.astype(int)
        ty, tx = y - yi, x - xi
        ty = (ty * ty * (3 - 2 * ty))[:, None]; tx = (tx * tx * (3 - 2 * tx))[None]
        a = g[np.ix_(yi % fy_, xi % fx_)]; b = g[np.ix_(yi % fy_, (xi + 1) % fx_)]
        c = g[np.ix_((yi + 1) % fy_, xi % fx_)]; d = g[np.ix_((yi + 1) % fy_, (xi + 1) % fx_)]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
        total += amp; amp *= .5; fx *= 2; fy *= 2
    return out / total


def cells(h, w, n, rng):
    """Periodic Worley: distance to border and cell id value."""
    p = rng.random((n, 2)) * [h, w]; v = rng.random(n)
    yy, xx = np.mgrid[0:h, 0:w]
    d1 = np.full((h, w), 1e9); d2 = d1.copy(); cid = np.zeros((h, w))
    for (py, px), val in zip(p, v):
        dy = np.abs(yy - py); dy = np.minimum(dy, h - dy)
        dx = np.abs(xx - px); dx = np.minimum(dx, w - dx)
        d = np.hypot(dx, dy); near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d)); cid = np.where(near, val, cid)
        d1 = np.minimum(d1, d)
    return d2 - d1, cid


def boards(h, w, rows, length, gap, rng, stagger):
    """Rows of rectangular units. Returns edge distance in pixels and a unit value."""
    edge = np.zeros((h, w)); val = np.zeros((h, w)); rh = h / rows; n = w // length
    yy, xx = np.mgrid[0:h, 0:w]
    r = (yy / rh).astype(int); ids = rng.random((rows, n))
    off = np.array([(i * stagger) % 1 * length for i in range(rows)])[r]
    xs = (xx + off) % w; c = (xs // length).astype(int) % n
    ex = np.minimum(xs % length, length - xs % length); ey = np.minimum(yy % rh, rh - yy % rh)
    edge = np.minimum(ex, ey) - gap
    return edge, ids[r, c], (yy % rh) / rh


def build_strip(name, h, rng):
    w = SIZE
    fine = noise(h, w, 128, max(2, h // 8), rng, 3)
    broad = noise(h, w, 10, 2, rng, 4)
    warm = np.zeros((h, w)); height = fine * .15; ao = np.ones((h, w)); rough = (fine - .5) * .2
    if name in ("beam", "planks"):
        warp = noise(h, w, 6, 2, rng, 3) * 26
        rows = np.arange(h)[:, None] + warp
        grain = .5 + .5 * np.sin(rows * (.62 if name == "beam" else .9) + noise(h, w, 8, 6, rng) * 9)
        grain = grain * .6 + noise(h, w, 24, h // 3, rng, 2) * .4
        a = .72 + .24 * grain + .1 * (broad - .5); height = grain * .45
        warm = (1 - grain) * .10
        if name == "planks":
            e, v, _ = boards(h, w, 4, 512, 1.5, rng, .37)
            m = np.clip(e / 3, 0, 1); a = a * (.35 + .65 * m) * (.82 + .24 * v); height += m; ao = .5 + .5 * m
    elif name == "shingle":
        e, v, t = boards(h, w, 8, 32, .5, rng, .5)
        m = np.clip(e / 2, 0, 1); a = (.62 + .34 * v) * (.4 + .6 * m) * (1.0 - .22 * (1 - t)) + .1 * (fine - .5)
        height = m * .6 + t * 1.1; ao = .45 + .55 * m
    elif name == "masonry":
        e, v, _ = boards(h, w, 3, 128, 2, rng, .43)
        e = e + (noise(h, w, 60, 9, rng) - .5) * 7
        m = np.clip(e / 6, 0, 1); a = (.62 + .3 * v) * (.5 + .5 * m) + .22 * (fine - .5)
        height = m * 1.4 + fine * .4; ao = .5 + .5 * m; warm = v * .06
    elif name == "plate":
        chips = noise(h, w, 40, 6, rng, 5) > .66
        a = .86 + .12 * (broad - .5) + .05 * (fine - .5); a = np.where(chips, a * .62, a)
        height += np.where(chips, 0, .3)
        yy, xx = np.mgrid[0:h, 0:w]
        for ry in (9, h - 10):
            d = np.hypot((xx % 32) - 16, yy - ry); m = np.clip((4.5 - d) / 2, 0, 1)
            height += m * 1.2; a = a * (1 - .25 * np.clip(1 - np.abs(d - 5) / 1.5, 0, 1)) + .08 * m
        rough += np.where(chips, .3, 0)
    elif name == "steel":
        streak = noise(h, w, 8, h // 2, rng, 2)
        a = .74 + .22 * streak + .1 * (broad - .5); rough += (broad - .5) * .5; height = streak * .1
    elif name == "cloth":
        yy, xx = np.mgrid[0:h, 0:w]
        weave = .5 + .25 * np.sin(xx * np.pi / 2) + .25 * np.sin(yy * np.pi / 2)
        a = .8 + .08 * weave + .14 * (broad - .5); height = weave * .25
    elif name == "ore":
        e, v = cells(h, w, 150, rng); m = np.clip(e / 5, 0, 1)
        a = .62 + .34 * v + .12 * (1 - m); height = v * 1.2 + m * .5; rough += (v - .5) * .5
    elif name == "glow":
        a = np.full((h, w), .97); height = np.zeros((h, w)); rough = np.zeros((h, w))
    else:
        a = .9 + .08 * (broad - .5) + .05 * (fine - .5)
    return a, height, ao, rough, warm


def normal_map(height, strength, wrap_y):
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    if not wrap_y: dy[0] = dy[-1] = 0
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(height)])   # OpenGL (+Y up)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5


def rgb(a, warm):
    return np.dstack([a * (1 + warm * .5), a * (1 - warm * .2), a * (1 - warm)])


def save(path, arr):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8)).save(path)


def main(out):
    os.makedirs(out, exist_ok=True); rng = np.random.default_rng(41)
    alb, orm, nrm = [], [], []
    for name, (_, h, metal, r) in STRIPS.items():
        a, hgt, ao, dr, warm = build_strip(name, h, rng)
        alb.append(rgb(a, warm)); nrm.append(normal_map(hgt, 1.1, False))
        orm.append(np.dstack([ao, np.clip(r + dr, .15, 1), np.full_like(a, metal)]))
    for n, s in (("kit_albedo", alb), ("kit_normal", nrm), ("kit_orm", orm)):
        save(f"{out}/{n}.png", np.vstack(s))
    s = 512
    # Chiselled planes: soft value steps between cells, only a few broken hairline cracks.
    e1, v1 = cells(s, s, 34, rng); e2, v2 = cells(s, s, 150, rng)
    f = noise(s, s, 12, 12, rng, 6); strata = noise(s, s, 3, 26, rng, 3); mask = noise(s, s, 5, 5, rng, 3)
    crack = 1 - (1 - np.clip(e1 / 3.5, 0, 1)) * np.clip((mask - .5) * 7, 0, 1)
    a = .74 + .07 * (v1 - .5) + .06 * (v2 - .5) + .26 * (f - .5) + .16 * (strata - .5)
    a *= .72 + .28 * crack
    hgt = crack * 1.0 + v2 * .55 + f * 3.0 + strata * 1.2
    save(f"{out}/rock_albedo.png", rgb(a * 1.1, (strata - .5) * .12))
    save(f"{out}/rock_normal.png", normal_map(hgt, .9, True))
    save(f"{out}/rock_orm.png", np.dstack([.55 + .45 * crack, .8 + .25 * (f - .5), np.zeros_like(a)]))
    # Effects noise: R soft clouds, G finer streak noise, B ridged. Tiles both ways.
    n = 256; r = noise(n, n, 4, 4, rng, 5); g_ = noise(n, n, 16, 3, rng, 4); b = 1 - np.abs(noise(n, n, 5, 5, rng, 4) * 2 - 1)
    st = lambda q: (q - q.min()) / (q.max() - q.min())
    save(f"{out}/fx_noise.png", np.dstack([st(r), st(g_), st(b)]))


if __name__ == "__main__":
    main(sys.argv[1])
