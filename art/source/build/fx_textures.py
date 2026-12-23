"""Sprite atlas for the effects: 4 x 4 cells of 128 px. RGB is light-to-shade for smoke cells and white elsewhere; alpha is the shape.

python3 fx_textures.py   writes runtime/textures/fx_atlas.png
Cells: 0 dot, 1 hot core, 2-5 smoke puffs, 6 streak, 7 four-point glint, 8 starburst, 9 soft ring, 10 thin ring, 11 crescent, 12 stone chip, 13 ray, 14 swirl, 15 gem facet
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

N = 128
OUT = Path(__file__).resolve().parents[2] / "runtime" / "textures" / "fx_atlas.png"
y, x = np.mgrid[0:N, 0:N].astype(np.float32)
x = (x + .5) / N * 2 - 1; y = (y + .5) / N * 2 - 1
r = np.hypot(x, y); a = np.arctan2(y, x)
clamp = lambda v: np.clip(v, 0, 1)
def smooth(lo, hi, v): t = clamp((v - lo) / (hi - lo)); return t * t * (3 - 2 * t)
EDGE = smooth(1.0, .86, r)          # nothing touches the cell border, so mipmaps cannot bleed
WHITE = np.ones((N, N), np.float32)


def puff(seed):
    """Cluster of lit balls: a painted cartoon cloud, bright on its upper left."""
    g = np.random.default_rng(seed); height = np.zeros((N, N), np.float32)
    balls = [(0, 0, .52)] + [(math.cos(t) * .38, math.sin(t) * .36, g.uniform(.24, .40)) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False) + g.uniform(-.3, .3, 9)]
    for bx, by, br in balls:
        height = np.maximum(height, np.sqrt(np.clip(br * br - (x - bx) ** 2 - (y - by) ** 2, 0, None)))
    gy, gx = np.gradient(height, 2 / N); n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    shade = clamp(.52 + .48 * (gx * .55 + gy * .75 + .35) * n * 1.25)       # height rises away from the light side
    wob = .05 * np.sin(x * 9 + seed) * np.sin(y * 8 - seed)
    shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255   # no hard creases
    return shade, smooth(.02, .30, height + wob * (height > 0)) * EDGE


def points(k, thin, reach=1.0):
    rays = np.zeros((N, N), np.float32)
    for i in range(k):
        t = math.pi * i / k; u = x * math.cos(t) + y * math.sin(t); v = -x * math.sin(t) + y * math.cos(t)
        length = reach if i % 2 == 0 else reach * .62
        rays = np.maximum(rays, clamp(1 - np.abs(u) / length) ** 1.6 * np.exp(-(v / (thin * clamp(1 - np.abs(u) / length) + 1e-3)) ** 2))
    return clamp(rays + np.exp(-(r / .13) ** 2))


def polygon(pts):
    d = np.full((N, N), 9.0, np.float32)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        ex, ey = bx - ax, by - ay; d = np.minimum(d, (ex * (y - ay) - ey * (x - ax)) / math.hypot(ex, ey))
    return d


def cells():
    yield WHITE, clamp(1 - r) ** 2
    yield WHITE, clamp(np.exp(-(r / .30) ** 2) + .35 * clamp(1 - r) ** 2) * EDGE
    for s in (3, 8, 14, 21): yield puff(s)
    taper = clamp(1 - np.abs(y)) ** .8 * np.where(y < 0, 1, .75)
    yield WHITE, np.exp(-(x / (.16 * taper + .01)) ** 2) * smooth(0, .25, taper)
    yield WHITE, points(2, .075) * EDGE
    yield WHITE, points(8, .055) * EDGE
    yield WHITE, np.exp(-((r - .68) / .13) ** 2) * EDGE
    yield WHITE, np.exp(-((r - .82) / .035) ** 2) * EDGE
    yield WHITE, np.exp(-((r - .74) / .10) ** 2) * smooth(.1, .95, np.cos(a + math.pi / 2)) * EDGE
    d = polygon([(-.62, -.30), (-.05, -.66), (.58, -.38), (.70, .22), (.12, .66), (-.50, .42)]); lit = np.where(x * .5 + y < -.05, 1, np.where(x - y * .4 > .1, .52, .76)).astype(np.float32)
    yield lit, smooth(0, .05, d)
    up = clamp((1 - y) / 2); yield WHITE, np.exp(-(x / (.10 + .62 * up)) ** 2 * 2.4) * smooth(0, .12, 1 - up) * clamp(1 - up) ** .7 * smooth(1, .8, np.abs(x))
    yield WHITE, clamp(np.cos(a * 2 + r * 7)) ** 3 * smooth(1, .5, r) * smooth(.05, .3, r)
    d = polygon([(-.34, -.74), (.34, -.74), (.62, -.20), (0, .80), (-.62, -.20)]); gem = np.where(y < -.2, .92, np.where(x < -.18, .62, np.where(x < .2, 1.0, .75))).astype(np.float32)
    yield gem, smooth(0, .05, d)


sheet = np.zeros((N * 4, N * 4, 4), np.uint8)
for i, (shade, alpha) in enumerate(cells()):
    cy, cx = divmod(i, 4); c = sheet[cy * N:cy * N + N, cx * N:cx * N + N]
    c[..., :3] = (clamp(shade) * 255)[..., None]; c[..., 3] = clamp(alpha) * 255
Image.fromarray(sheet).save(OUT); print(OUT, i + 1, "cells")
