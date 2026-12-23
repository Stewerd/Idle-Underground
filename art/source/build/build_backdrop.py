"""Sunset vista behind the headquarters (z -4 to -21). Unlit: light, shade and haze are painted into vertices.

Ranges are laid out in SCREEN space for the fixed orthographic camera (pitch -0.15, yaw 0.06), so peaks sit
exactly between the rooflines. V(sx, sy, z) converts a screen position at a depth to world space.
"""
from props import *

reset(3)
rnd = random.Random(12); B = Node("Backdrop")
SUN = (1.55, 3.75)      # screen position of the sun in sky.gdshader


def V(sx, sy, z): return Vector((sx + .06 * z, (sy + .1494 * z) / .9888, z))
def mix(a, b, t):
    t = max(0, min(1, t)); return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
def sm(a, b, x): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)


class Noise:
    def __init__(self, seed): r = random.Random(seed); self.g = [[r.random() for _ in range(64)] for _ in range(64)]
    def at(self, x, y):
        xi, yi = math.floor(x), math.floor(y); fx, fy = x - xi, y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); g = lambda a, b: self.g[a % 64][b % 64]
        return (g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy
    def ridged(self, x, y, o=3):
        s = 0; a = .5
        for _ in range(o): s += a * (1 - abs(self.at(x, y) * 2 - 1)); x *= 2.1; y *= 2.1; a *= .5
        return s


def paint(verts, faces, colour, label):
    """Unlit mesh. colour(face centre, normal) -> base, veil(vertex) -> (haze colour, amount) blends smoothly per corner."""
    fn, veil = colour; bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
    uv = bm.loops.layers.uv.new("UVMap"); col = bm.loops.layers.float_color.new("Col")
    for f in faces:
        try: q = bm.faces.new([vs[i] for i in f])
        except ValueError: continue
        q.normal_update(); q.smooth = False; base = fn(q.calc_center_median(), q.normal)
        for l in q.loops:
            c, a = veil(l.vert.co); l[uv].uv = (.5, .156); l[col] = (*mix(base, c, a), 1)
    B._commit(bm, "Paint", label)


def screen(p): return p.x - .06 * p.z, p.y * .9888 - .1494 * p.z


def mountains(z, depth, peaks, floor, lit, shade, haze, veil, seed, snow=None, nx=120, nz=8, rough=.34, half=27):
    """Heightfield range. peaks: (screen x, screen height, half width at the base, skew)."""
    N = Noise(seed); xs = []
    for i in range(nx + 1):       # twice the detail inside the phone view
        t = i / nx * 2 - 1; xs.append(half * (.30 * t + .70 * t ** 3) + (rnd.uniform(-.05, .05) if 0 < i < nx else 0))
    def top(x):
        h = floor + .25 * N.at(x * .5, 9)
        for c, p, w, k in peaks:
            d = (x - c) / (w * (1 + k * (1 if x > c else -1)))
            h = max(h, floor + (p - floor) * max(0, 1 - abs(d)) ** 1.18)
        return h
    verts = []; faces = []
    for j in range(nz + 1):
        v = j / nz                 # 0 crest .. 1 foot, coming toward the camera
        for x in xs:
            t = top(x); r = N.ridged(x * 1.05 + 3 * v, v * 1.6 + seed); fine = N.ridged(x * 2.6, v * 3 + 7, 2)
            sy = t - (t - floor + .5) * v ** .92
            amp = rough * max(.12, (t - floor)) * (.30 if j == 0 else 1) * (1 - v * .4)
            sy += amp * (r - .45) * .75 + amp * (fine - .4) * .35
            verts.append(V(x + (rnd.uniform(-.06, .06) if j else 0), sy, z + depth * v + (r - .4) * depth * .55 * (1 if j else 0)))
    w = nx + 1
    for j in range(nz):
        for i in range(nx):
            a, b, c, d = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i
            faces += [(a, d, c), (a, c, b)] if (i + j) % 2 else [(a, d, b), (d, c, b)]
    def colour(c, n):
        sx, sy = screen(c); L = Vector((max(-1, min(1, (SUN[0] - sx) * .45)), .42, .30)).normalized(); k = n.dot(L)
        k = sm(.18, .72, k); base = mix(shade, lit, k)
        if snow and sy > snow + .35 * math.sin(sx * 3.1) + .5 * (N.at(sx * 2.2, sy * 2) - .5) and n.y > .12: base = mix(hexc("9a86c9"), hexc("ffe3d2"), k)
        s = 1 + rnd.uniform(-.045, .045); return tuple(min(1, q * s) for q in base)
    def haze_at(p):
        sx, sy = screen(p); near = math.exp(-abs(sx - SUN[0]) * .22)
        return mix(haze, hexc("ffb48c"), near * .7), min(.96, veil[0] + veil[1] * sm(veil[3], veil[2], sy))
    paint(verts, faces, (colour, haze_at), "range")


H = {k: hexc(v) for k, v in dict(far="e79aa0", mid="c57f9c", near="8d6596", dusk="5a4a7c").items()}
# far, pale and tall: hero peak over the lodge, twin over the warehouse, a pass left open for the sun
mountains(-21, 2.6, [(-2.35, 4.32, 2.7, .12), (-3.9, 3.45, 1.8, -.1), (-6.6, 4.05, 2.6, .1), (-10.5, 4.7, 3.6, .15), (-15.5, 4.0, 3.2, 0), (-21, 4.6, 4, 0),
                     (4.1, 4.02, 2.0, -.18), (5.5, 3.5, 1.6, .1), (8.0, 4.45, 3.0, -.12), (12.4, 4.0, 3.0, .1), (17.2, 4.75, 3.8, -.1), (23, 4.2, 4, 0)],
          2.15, hexc("ffb48e"), hexc("7a63ad"), H["far"], (.02, .80, 3.35, 2.0), 5, snow=3.55, nx=150, nz=8)
# middle: darker shoulders framing the pass
mountains(-15.5, 2.8, [(-4.4, 3.05, 2.2, .1), (-7.8, 3.35, 2.6, -.1), (-12.4, 3.6, 3.2, 0), (-18, 3.2, 3.4, .1), (-.5, 2.5, 2.0, 0), (2.9, 2.75, 1.7, .1), (6.3, 3.2, 2.4, -.1), (10.2, 3.4, 2.8, .1), (15, 3.3, 3.2, 0), (20.5, 3.6, 3.6, 0)],
          1.75, hexc("f08d84"), hexc("5d4d92"), H["mid"], (.10, .72, 2.7, 1.6), 17, nx=130, nz=7)
# near: forested foothills
mountains(-9.5, 3.4, [(-4.0, 1.95, 2.6, 0), (-7.4, 2.5, 3, 0), (-11.5, 2.2, 3.4, 0), (-16.8, 2.7, 4, 0), (0, 1.75, 4, 0), (4.6, 2.15, 2.8, 0), (7.6, 2.45, 3, 0), (12, 2.2, 4, 0), (17.5, 2.8, 4, 0)],
          1.05, hexc("9a6a80"), hexc("51497c"), H["near"], (.10, .70, 1.9, .9), 29, nx=90, nz=6, rough=.16)


def pine(sx, sy, z, h, base, veil, sides=6):
    """Layered silhouette pine, rim-lit on the sun side."""
    p = V(sx, sy, z); verts = []; faces = []; tiers = 4 if h > .55 else 3
    for t in range(tiers):
        y0 = h * (.10 + .70 * t / tiers); y1 = h * (.10 + .70 * (t + 1) / tiers + .22) if t < tiers - 1 else h; q = h * (.23 * (1 - t / tiers) + .035); a0 = rnd.uniform(0, 6); k = len(verts)
        verts.append(p + Vector((rnd.uniform(-.01, .01) * h, y1, 0)))
        for i in range(sides):
            a = a0 + math.tau * i / sides; e = q * (1.12 if i % 2 else .80); verts.append(p + Vector((math.cos(a) * e, y0 - h * .03 * (i % 2), math.sin(a) * e)))
        faces += [(k, k + 1 + (i + 1) % sides, k + 1 + i) for i in range(sides)]
    side = 1 if SUN[0] > sx else -1
    def colour(c, n):
        k = sm(.15, .95, n.x * side * .9 + n.y * .35); return mix(base, hexc("ff9f7a"), k * .62)
    paint(verts, faces, (colour, lambda q: (H["near"], veil * sm(h, 0, (q - p).y))), "pine")


def crest(x, table):   # screen height of the foothill line, matches the near range closely enough to root trees in it
    h = 1.05
    for c, p, w in table: h = max(h, 1.05 + (p - 1.05) * max(0, 1 - abs(x - c) / w) ** 1.18)
    return h
FOOT = [(-4.0, 1.95, 2.6), (-7.4, 2.5, 3), (-11.5, 2.2, 3.4), (-16.8, 2.7, 4), (0, 1.75, 4), (4.6, 2.15, 2.8), (7.6, 2.45, 3), (12, 2.2, 4), (17.5, 2.8, 4)]
# groves: dense clusters with clearings, never an even comb. Behind the town they stay below the rooflines.
x = -20.0
while x < 20:
    grove = .5 + .5 * math.sin(x * 1.15 + 1.3 * math.sin(x * .43))
    if grove > .34:
        for k in range(2 if abs(x) < 9 else 1):
            sx = x + rnd.uniform(-.16, .16); down = rnd.uniform(.05, .75); h = rnd.uniform(.42, .85) * (.7 + .5 * grove)
            pine(sx, crest(sx, FOOT) - down, -9.6 + down * 3.2, h, mix(hexc("2f3a66"), hexc("2c4a5e"), rnd.random()), .5)
    x += rnd.uniform(.20, .46)
# --- Far stories: aqueduct in the pass, observatory on the shoulder, a watchtower with lit windows ---------------
def slab(x0, y0, x1, y1, z, c, veil=.35):
    a = [V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)]; paint(a, [(0, 1, 2, 3)], (lambda p, n: c, lambda q: (H["mid"], veil)), "far")
def lamp(x, y, z, s=.035): slab(x - s / 2, y - s * .7, x + s / 2, y + s * .7, z + .06, hexc("ffe2a0"), 0)
STONE, DARK = hexc("a8708f"), hexc("6a5594")
z = -15.9                                              # aqueduct bridging the pass, right of the town
for i in range(9):
    x = 7.75 + i * .30; slab(x - .035, 2.35, x + .045, 3.02, z, DARK if i % 2 else STONE)
slab(7.6, 3.02, 10.3, 3.11, z, STONE); slab(7.6, 3.11, 10.3, 3.135, z + .02, hexc("ffc0a0"), .1)
for i in range(8):
    x = 7.75 + i * .30; paint([V(x, 3.03, z)] + [V(x + .15 - .15 * math.cos(a), 3.02 - .13 * (1 - math.sin(a)), z + .01) for a in (0, .5, 1.0)] + [V(x, 3.03, z)], [(0, 1, 2), (0, 2, 3)], (lambda p, n: STONE, lambda q: (H["mid"], .35)), "far")
def tower(x, y, w, h, z, dome=False):
    slab(x - w / 2, y, x, y + h, z, DARK if x < SUN[0] else mix(DARK, hexc("ff9f86"), .65)); slab(x, y, x + w / 2, y + h, z, mix(DARK, hexc("ff9f86"), .65) if x < SUN[0] else DARK)
    slab(x - w * .66, y + h, x + w * .66, y + h + w * .22, z + .02, STONE)
    if dome:
        pts = [V(x + w * .56 * math.cos(a), y + h + w * .22 + w * .56 * math.sin(a), z) for a in [math.pi * i / 6 for i in range(7)]]; paint(pts, [(0, i, i + 1) for i in range(1, 6)], (lambda p, n: hexc("e2939a"), lambda q: (H["mid"], .2)), "far")
    else: paint([V(x - w * .74, y + h + w * .2, z + .03), V(x + w * .74, y + h + w * .2, z + .03), V(x, y + h + w * 1.6, z + .03)], [(0, 1, 2)], (lambda p, n: DARK, lambda q: (H["mid"], .2)), "far")
    for k in range(2): lamp(x + rnd.uniform(-.15, .15) * w, y + h * (.35 + .4 * k), z, w * .28)
tower(-7.55, 3.15, .17, .36, -15.2, True); tower(-7.95, 3.1, .10, .24, -15.2); tower(6.1, 2.98, .13, .40, -15.2); tower(6.4, 2.95, .10, .28, -15.2); tower(-12.3, 3.38, .18, .5, -15.2); tower(14.8, 3.08, .2, .45, -15.2, True)
for x, y in ((-8.7, 1.9), (-8.5, 1.84), (-8.9, 1.80), (9.3, 1.95), (9.55, 1.88), (9.1, 1.84), (-15.2, 1.95), (15.6, 2.0), (15.9, 1.95)): lamp(x, y, -6.2, .06)

finalize("backdrop", ao=False)
