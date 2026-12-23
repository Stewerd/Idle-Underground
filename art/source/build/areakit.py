"""Shared builder for the Layer 1 areas (depth index 1 to 7). Extends kit.py without changing it.

An area is a room (area<N>.glb), its ore face (deposit<N>.glb) and a scene (area<N>.tscn) that adds
lights, halos, particles and looping machinery. Rooms use the shaft contract: 10 x 4 x 3 m, floor-centre
pivot, lift well at x -5 to -3, plus a scenic recess behind the back wall (z -1.5 to about -6).
"""
import kit
from props import *

NOISE = random.Random(1)
LIGHTS, HAZE = [], []
AMB = [Vector((.62, .66, .78))]


def lin(h): return hexc(h)
def mixc(a, b, t):
    t = max(0, min(1, t)); return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
def C3(c): return PAL[c] if isinstance(c, str) and c in PAL else (hexc(c) if isinstance(c, str) else c)
def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def n2(x, y, s=0): return (math.sin(x * 1.7 + s) + math.sin(y * 2.3 + s * 1.7 + x * .6) + math.sin(x * 3.9 - y * 1.3 + s * 3)) / 3
def shade(c, n, lo=.74, j=.05):
    k = lo + (1 - lo) * (.5 + .5 * n.y) + NOISE.uniform(-j, j); return tuple(min(1, max(0, v * k)) for v in C3(c))


def begin(seed, crystal=None, crystal2=None, ambient=(.62, .66, .78), palette=None):
    """crystal = (emissive hex, strength): registers the glowing `Crystal` material for this area."""
    for name, c in (("Crystal", crystal), ("Crystal2", crystal2)):
        MATERIALS.pop(name, None)
        if c: MATERIALS[name] = dict(tex="kit", metallicFactor=0.0, roughnessFactor=.55, emissive=list(hexc(c[0])), strength=c[1])
    PAL.update({k: hexc(v) for k, v in (palette or {}).items()})
    reset(seed); NOISE.seed(seed); Node.all.clear(); Marker.all.clear(); LIGHTS.clear(); HAZE.clear(); AMB[0] = Vector(ambient)


def light(at, color, power=1.0, radius=2.0): LIGHTS.append((Vector(at), Vector(C3(color)), power, radius))
def haze(color, z0, z1, amount): HAZE.append((C3(color), z0, z1, amount))


_ao = kit.bake_ao
# Outer front faces end in the rock colours of surround.glb, so no seam shows at x = +-5. Values from build_shaft.py.
EDGE = [hexc(h) for h in ("655a60", "766c74", "766c74", "8e8488", "bd9068", "8e8488", "766c74", "a57352", "7d5a45")]
def bake(objs):
    """Corner AO, then painted light: coloured pools from LIGHTS and depth haze go into vertex colour, so mood costs no draw time."""
    _ao(objs); inv = C.inverted()
    for o in objs:
        me = o.data; M = inv @ o.matrix_world; N = M.to_3x3(); col = me.color_attributes["Col"].data
        for p in me.polygons:
            if me.materials[p.material_index].name.split(".")[0] in ("Lamp", "Crystal", "Crystal2", "Water", "Paint"): continue
            n = (N @ p.normal).normalized()
            for li in p.loop_indices:
                w = M @ me.vertices[me.loops[li].vertex_index].co; acc = AMB[0].copy()
                for at, c, pw, r in LIGHTS:
                    v = at - w; d = v.length
                    if d > r * 3.2: continue
                    acc += c * (pw * (.3 + .7 * max(0, n.dot(v) / max(d, 1e-4))) / (1 + (d / r) ** 2 * 2.2) * (1 - d / (r * 3.2)))
                k = [col[li].color[i] * acc[i] for i in range(3)]
                for h, z0, z1, a in HAZE: k = mixc(k, h, a * smooth(z0, z1, w.z))
                if w.z > 1.25 and abs(w.x) > 4.55 and abs(w.x) < 5.02 and -.01 <= w.y <= 4.01 and n.z > .5:
                    k = mixc(k, [v * .84 for v in EDGE[min(8, int(w.y / 4 * 9))]], smooth(4.6, 4.98, abs(w.x)))
                m = max(k); s = 1 if m <= 1 else 1 / m
                col[li].color = (*[min(1, max(0, x * s * .6 + min(1, x) * .4)) if m > 1 else max(0, x) for x in k], 1)
kit.bake_ao = bake


class at_base:
    """with at_base(node, matrix): parts are placed inside `matrix`."""
    def __init__(self, n, m): self.n, self.m = n, m
    def __enter__(self): self.old = self.n.base; self.n.base = self.old @ self.m; return self.n
    def __exit__(self, *a): self.n.base = self.old


def T(x, y, z, r=(0, 0, 0), s=1.0): return Matrix.Translation((x, y, z)) @ rot(r) @ Matrix.Scale(s, 4)


# ---- shell ---------------------------------------------------------------------------------------
def shell(n, col, lip, back, nu=40, nv=15, floor="clay", floor2="slate_mid", guide=("iron", "copper_dark", "ochre_dark"), top=4.0, floor_x=(-3, 4.7), rough=.07, well=None, blocks=16, ceil_back=None):
    """Cave room. col(x, y, z) gives rock colour, lip(x) the ceiling height, back(x, y) the wall depth."""
    J = NOISE.uniform; ph = nu * 1.0
    def bk(u, v):
        x = -5 + 10 * u; y = 3.7 * v
        if 0 < u < 1: x += J(-.07, .07)
        if 0 < v < 1: y += J(-.05, .05)
        return (x, y, back(x, y) + J(-rough, rough))
    n.grid(bk, nu, nv, lambda c, m: shade(col(c.x, c.y, c.z), m, .66), label="back_wall")
    def fl(u, v):
        x = floor_x[0] + (floor_x[1] - floor_x[0]) * u; z = 1.5 - 3.05 * v
        return (x, (0 if v in (0, 1) else J(-.012, .03)) - .012, z)
    n.grid(fl, 22, 8, lambda c, m: shade(mixc(C3(floor), C3(floor2), .4 + .5 * n2(c.x * 2, c.z * 3)), m), label="floor")
    cb = ceil_back or (lambda x: lip(x) - .12)
    def ce(u, v):
        x = -3 + 7.8 * u; e = 0 < v < 1
        return (x, lip(x) * (1 - v) + cb(x) * v + (J(-.10, .06) if e else 0), 1.5 - 3.1 * v)
    n.grid(lambda u, v: ce(u, 1 - v), 24, 6, lambda c, m: shade(mixc(col(c.x, c.y, c.z), (.05, .05, .08), .25), m, .7), label="ceiling")
    def fc(u, v):
        x = -3 + 8 * u; y0 = lip(x); e = 0 < v < 1
        return (x, y0 + (top - y0) * v + (.05 * n2(x * 2, v * 5) if e else 0), 1.48 - (.07 * (int(v * 6 + .01) % 2) + J(0, .07) if e else 0))
    n.grid(fc, 30, 6, lambda c, m: shade(col(c.x, c.y, 1.5), m, .8), label="cut_face")
    n.grid(lambda u, v: (-3 + J(0, .03), lip(-3) - .1 * (1 - u) + (top - lip(-3) + .1 * (1 - u)) * v, -1.5 + 2.98 * u), 6, 4, lambda c, m: shade(col(-3, c.y, c.z), m), label="shaft_side")
    for i in range(blocks):
        x = min(4.6, -2.7 + i * 7.6 / blocks) + J(-.15, .15); y0 = lip(x); q = (.1, .6, .32, .85)[i % 4]; s = J(.12, .25); y = y0 + (top - .15 - y0) * q
        n.rock((s * 2.4, s, .26), (x, y, 1.36), col(x, y, 1.5), blocky=True, r=(0, 0, J(-7, 7)))
    # right wall, curling in toward the ore face
    def rw(u, v):
        z = -1.5 + 2.98 * u; y = 3.7 * v
        return (min(4.96, 4.52 + .10 * n2(y * 2, z * 2, 2) - .4 * max(0, (y - 1.8) / 1.5) ** 2 + (J(-.06, .06) if 0 < u < 1 else 0)), y, z)
    n.grid(rw, 8, 10, lambda c, m: shade(col(c.x, c.y, c.z), m, .7), label="right_wall")
    n.grid(lambda u, v: (rw(1, v)[0] * (1 - u) + 5 * u, 3.7 * v, 1.48), 2, 10, lambda c, m: shade(col(c.x, c.y, 1.5), m, .8), label="right_face")
    # lift well
    w = well or col
    n.grid(lambda u, v: (-4.86 + (.06 * n2(v * 8, u * 9) if 0 < u < 1 else 0), top * v, 1.48 - 2.98 * u), 5, 10, lambda c, m: shade(w(c.x, c.y, c.z), m), label="lift_left")
    n.grid(lambda u, v: (-5 + .14 * u, top * v, 1.48), 1, 10, lambda c, m: shade(w(c.x, c.y, 1.5), m), label="lift_face")
    n.grid(lambda u, v: (-5 + 2.1 * u, 3.6 + .4 * v, -1.2), 2, 1, lambda c, m: shade(w(c.x, c.y, -1.2), m), label="well_top")
    for x in (-4.62, -3.38):
        n.box((.07, top, .07), (x, top / 2, -.86), "Iron", "steel", guide[0], bevel=.01, axis=1)
        for y in (.5, 1.5, 2.5, 3.5): n.box((.16, .1, .22), (x, y, -.96), "Iron", "plate", guide[1], bevel=.01)
    for y in (.05, 2.0): n.beam((-4.8, y, -1.0), (-3.05, y, -1.0), .11, tint=guide[2])
    n.box((.1, .10, 2.4), (-2.99, 0, 0), tint=guide[2], axis=2, bevel=.015)
    for z in (-.8, -.4, 0, .4, .8): n.box((.5, .03, .36), (-2.7, .012, z), strip="planks", tint=guide[2], bevel=0, axis=2)
    rails(n, -3.12, 2.0)


def rubble(n, tints, count=16, x=(-2.3, 2.9), s=(.035, .09), mat="Rock", strip="rock"):
    for i in range(count):
        a = NOISE.uniform(*s); z = NOISE.choice((NOISE.uniform(1.25, 1.42), NOISE.uniform(-1.2, -.58)))
        n.rock((a, a * .7, a), (NOISE.uniform(*x), a * .2, z), C3(NOISE.choice(tints)), n=7, mat=mat, strip=strip)


def boulder(n, at, s, tint, blocky=False, mat="Rock", strip="rock", n_=14, sq=(1.25, 1, 1), r=None, chamfer=0):
    n.rock((s * sq[0], s * sq[1], s * sq[2]), at, C3(tint), n=n_, blocky=blocky, mat=mat, strip=strip, chamfer=chamfer, r=r or (NOISE.uniform(-10, 10), NOISE.uniform(0, 360), NOISE.uniform(-10, 10)))


def spike(n, at, L, rad, tint, tip=None, up=False, sides=7, mat="Rock", strip="rock", lean=0):
    """Stalactite (default, hangs from `at`) or stalagmite, with a lumpy tapering profile."""
    s = 1 if up else -1; prof = [(rad * 1.25, 0), (rad * .82, L * .16), (rad * .7, L * .36), (rad * .42, L * .62), (rad * .24, L * .84), (0, L)]
    prof = [(r * NOISE.uniform(.85, 1.12), y * s) for r, y in prof]; a, b = C3(tint), C3(tip or tint); y0 = at[1]
    n.lathe(prof, at, sides, mat, strip, tint=a, r=(NOISE.uniform(-3, 3), NOISE.uniform(0, 90), lean + NOISE.uniform(-3, 3)), caps=False, smooth=False,
            tintfn=lambda c, m: shade(mixc(a, b, abs(c.y - y0) / L), m, .8))


def crystal(n, base, tip, rad, tint, tipc=None, sides=6, mat="Ore", strip="ore", point=.24, sharp=20, twist=0):
    """Prismatic crystal from base to tip; colour runs from tint to tipc."""
    a, b = Vector(base), Vector(tip); v = b - a; L = v.length; q = Vector((0, 1, 0)).rotation_difference(v); c0, c1 = C3(tint), C3(tipc or tint); u = v.normalized()
    def go(m):
        m.lathe([(rad * .82, -L / 2), (rad, L * (.5 - point * 1.5)), (rad * .92, L * (.5 - point)), (rad * .12, L * .49), (0, L * .5)], (0, 0, 0), sides, mat, strip, tint=c0,
                r=(0, NOISE.uniform(0, 60) + twist, 0), caps=False, smooth=False, axis=1, squash=(1, NOISE.uniform(.7, 1)),
                tintfn=lambda c, nn: tuple(min(1, x * NOISE.uniform(.8, 1.18)) for x in mixc(c0, c1, (c - a).dot(u) / L)))
    n._oriented(q, (a + b) / 2, go)


def cluster(n, at, s, tint, tipc=None, count=7, up=(0, 1, 0), spread=.75, mat="Ore", strip="ore", sides=6, slim=.13):
    """Fan of crystals growing from one point along `up`."""
    U = Vector(up).normalized(); q = Vector((0, 1, 0)).rotation_difference(U)
    for i in range(count):
        a = i * 2.39996 + NOISE.uniform(-.3, .3); k = spread * math.sqrt(i / max(1, count - 1)); L = s * (1 - .55 * k / max(spread, 1e-3)) * NOISE.uniform(.8, 1.15)
        d = q @ Vector((math.cos(a) * k, 1, math.sin(a) * k)).normalized(); b = Vector(at) + q @ Vector((math.cos(a) * k * s * .15, -.04 * s, math.sin(a) * k * s * .15))
        crystal(n, b, b + d * L, s * slim * NOISE.uniform(.75, 1.25), tint, tipc, sides, mat, strip)


def vein(n, pts, back, w=.16, tint="ore", mat="Ore", strip="ore", step=.16, out=.02, fork=None, alt=None):
    """Mineral vein: angular nuggets following a polyline over the back wall."""
    P = [Vector((*p, 0)) for p in pts]; total = sum((b - a).length for a, b in zip(P, P[1:])); done = 0
    for a, b in zip(P, P[1:]):
        L = (b - a).length; ang = math.degrees(math.atan2(b.y - a.y, b.x - a.x)); k = max(1, int(L / step))
        for i in range(k):
            t = (i + .5) / k; p = a.lerp(b, t); f = 1 - .6 * abs((done + L * t) / total * 2 - 1); s = w * f * NOISE.uniform(.75, 1.25)
            x, y = p.x + NOISE.uniform(-.02, .02), p.y + NOISE.uniform(-.03, .03); c = C3(alt) if alt and NOISE.random() < .3 else C3(tint)
            n.rock((step * 1.65, s, s * 1.1 + .1), (x, y, back(x, y) + out), c, r=(NOISE.uniform(-15, 15), NOISE.uniform(-15, 15), ang + NOISE.uniform(-14, 14)), blocky=True, mat=mat, strip=strip)
        done += L


class Surface:
    """Front face of everything built so far in the given nodes, for laying cracks, veins and carvings exactly on it."""
    def __init__(self, *nodes):
        V, F, inv = [], [], C.inverted()
        for n in nodes:
            m = Matrix.Translation(n.pivot) @ inv
            for o in n.parts:
                b = len(V); V += [m @ v.co for v in o.data.vertices]; F += [[b + i for i in f.vertices] for f in o.data.polygons]
        self.t = BVHTree.FromPolygons(V, F)
    def z(self, x, y, start=3.0, default=-1.2):
        h = self.t.ray_cast(Vector((x, y, start)), Vector((0, 0, -1)), 12)[0]; return h.z if h else default


def crack(n, surf, pts, w=.05, tint="white", mat="Crystal", strip="glow", lift=.012, step=.07, wob=.045, start=3.0, branch=.25):
    """Jagged glowing (or mineral) fissure that hugs `surf`: a tapering ribbon with side branches."""
    P = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); k = max(1, int((b - a).length / step)); d = (b - a).normalized(); s = Vector((-d.y, d.x))
        P += [a.lerp(b, i / k) + s * (NOISE.uniform(-wob, wob) if P or i else 0) for i in range(k)]
    P.append(Vector(pts[-1])); m = len(P) - 1; vs, fs = [], []
    for i, p in enumerate(P):
        d = (P[min(m, i + 1)] - P[max(0, i - 1)]).normalized(); s = Vector((-d.y, d.x)); h = w * .5 * (math.sin(math.pi * (.08 + .92 * i / m)) ** .7 if i < m else .05) * NOISE.uniform(.55, 1.35)
        for q in (p + s * h, p - s * h): vs.append((q.x, q.y, max(surf.z(q.x, q.y, start), surf.z(p.x, p.y, start) - .05) + lift))
        if i: j = 2 * i; fs.append((j - 1, j + 1, j, j - 2))
        if branch and 0 < i < m and NOISE.random() < branch: a = NOISE.choice((-1, 1)) * NOISE.uniform(.6, 1.2); e = p + (d * math.cos(a) + s * math.sin(a)) * NOISE.uniform(.10, .30); crack(n, surf, [p, e], w * .55, tint, mat, strip, lift, step * .8, wob * .5, start, 0)
    n.poly(vs, fs, mat, strip, tint, smooth=False, jitter=.02)


# ---- industrial parts ---------------------------------------------------------------------------------
def pipe(n, pts, r=.07, tint="copper", flange="iron_dark", sides=8, mat="Iron", strip="plate"):
    for a, b in zip(pts, pts[1:]):
        n.rod(a, b, r, sides, tint=tint, mat=mat, strip=strip); a, b = Vector(a), Vector(b); d = (b - a).normalized(); L = (b - a).length
        for t in ([.5] if L < .8 else [.12, .88]):
            c = a + d * L * t; n.rod(c - d * .025, c + d * .025, r * 1.32, sides, tint=flange)
    for p in pts[1:-1]: n.rock((r * 2.5,) * 3, p, C3(tint), n=16, mat=mat, strip=strip)


def valve(n, at, s=.11, tint="red", r=(90, 0, 0)):
    with at_base(n, T(*at, r=r)):
        n.ring(s, .025, .022, (0, 0, 0), 12, tint=tint); n.cyl(s * .22, .07, (0, -.02, 0), n=6, tint="brass")
        for a in (0, 60, 120): n.box((s * 1.8, .016, .02), (0, 0, 0), "Iron", "steel", tint, r=(0, a, 0), bevel=0)


def gauge(n, at, s=.08):
    n.cyl(s, .05, at, n=12, tint="brass", r=(90, 0, 0)); n.cyl(s * .8, .012, (at[0], at[1], at[2] + .028), n=12, mat="Timber", strip="plain", tint="cream", r=(90, 0, 0))
    n.box((s * .1, s * .7, .01), (at[0] + s * .15, at[1] + s * .15, at[2] + .037), "Iron", "steel", "red", r=(0, 0, -40), bevel=0)


def bolts(n, pts, s=.02, tint="brass"):
    for p in pts: n.cyl(s, .025, p, n=5, tint=tint, r=(90, 0, 0))


def ibeam(n, a, b, w=.18, tint="iron", face=(0, 0, 1)):
    """Rolled steel joist between two points."""
    a, b = Vector(a), Vector(b); v = b - a; L = v.length; q = Vector((0, 1, 0)).rotation_difference(v)
    def go(m):
        m.box((w * .25, L, w * .8), (0, 0, 0), "Iron", "plate", tint, bevel=0, axis=1)
        for z in (-1, 1): m.box((w, L, w * .2), (0, 0, z * w * .45), "Iron", "plate", tint, bevel=.008, axis=1)
    n._oriented(q, (a + b) / 2, go)


def cage_lamp(n, at, s=1.0, tint="mint_dark", drop=.15):
    x, y, z = at
    n.lathe([(.17 * s, 0), (.13 * s, .05 * s), (.05 * s, .10 * s), (.04 * s, .16 * s)], (x, y, z), 10, tint=tint, strip="plate")
    n.rock((.13 * s, .14 * s, .13 * s), (x, y - .03 * s, z), C3("glow"), n=14, mat="Lamp", strip="glow")
    n.rod((x, y + .15 * s, z), (x, y + .15 * s + drop, z), .012, 4, tint="iron_dark")


def rope(n, a, b, sag=.2, r=.014, k=6, tint="cloth_cream", mat="Timber", strip="cloth"):
    P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t) for t in [i / k for i in range(k + 1)]]
    for p, q in zip(P, P[1:]): n.rod(p, q, r, 4, mat=mat, strip=strip, tint=tint, caps=False)
    return P


def ladder(n, base, h, w=.34, tint="ochre_dark", r=(0, 0, 0), step=.24):
    with at_base(n, T(*base, r=r)):
        for x in (-w / 2, w / 2): n.box((.045, h, .045), (x, h / 2, 0), tint=tint, bevel=0, axis=1)
        for i in range(int(h / step)): n.box((w, .035, .035), (0, .14 + i * step, .01), tint="ochre", bevel=0)


def fringe(n, col, tint, mat="Ore", strip="ore", count=30, depth=1.7):
    """Ore bleeding out of the cut face into the rock around the module."""
    for i in range(count):
        side = i % 3
        if side == 2: x, y = NOISE.uniform(-4.5, 6), -NOISE.uniform(.12, depth)
        else: x, y = (5.05 + NOISE.random() ** 1.6 * 2.6) * (1 if side else -1), NOISE.uniform(.1, 3.5)
        s = NOISE.uniform(.08, .2) * (1.15 - .5 * min(1, (abs(x) - 5) / 2.6 if side < 2 else -y / depth))
        n.rock((s * 2.0, s, .22), (x, y, 1.42), C3(tint) if i % 4 else col(x, max(0, y), 1.5), r=(0, 0, 18 * math.sin(x) + NOISE.uniform(-10, 10)), blocky=True, mat=mat if i % 4 else "Rock", strip=strip if i % 4 else "rock")


def pool(n, at, rx, rz, tint, sides=18, mat="Water", scale=1.0):
    """Flat water disc for the shared water shader: UVs run across it, v toward the back."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); cl = bm.loops.layers.float_color.new("Col"); c0 = C3(tint)
    c = bm.verts.new((0, 0, 0)); V = [bm.verts.new((math.cos(TAU * i / sides) * rx, 0, -math.sin(TAU * i / sides) * rz)) for i in range(sides)]
    for i in range(sides):
        f = bm.faces.new((c, V[i], V[(i + 1) % sides])); f.smooth = True
        for l in f.loops: p = l.vert.co; l[uv].uv = (.5 + p.x / rx * .5 * scale, .5 - p.z / rz * .5 * scale * .4); k = .7 if l.vert is c else 1.1; l[cl] = (*[min(1, x * k) for x in c0], 1)
    bm.transform(n.base @ Matrix.Translation(at)); n._commit(bm, mat, "pool")


TAU = 2 * math.pi
def spin(o, clip, frames, axis=2, turns=1):
    def f(t): r = [0, 0, 0]; r[axis] = 360 * turns * t; return dict(rot=r)
    key_loop(o, clip, frames, f)
def orbit(o, clip, frames, cx, cy, r, base, turns=1, ph=0):
    """Crank-pin motion: rest position `base` is replaced by a circle around (cx, cy)."""
    key_loop(o, clip, frames, lambda t: dict(loc=(cx + r * math.cos(TAU * turns * t + ph) - base[0], cy + r * math.sin(TAU * turns * t + ph) - base[1], 0)))


def split(index, room_nodes, dep, anim=None):
    """`python3 build_areaN.py deposit` writes depositN, otherwise areaN."""
    if "deposit" in sys.argv:
        Node.all[:] = [dep]; Marker.all[:] = [m for m in Marker.all if m.parent is dep]; finalize(f"deposit{index}")
    else:
        Node.all[:] = room_nodes; Marker.all[:] = [m for m in Marker.all if m.parent is not dep]; finalize(f"area{index}", anim)


# ---- Godot scene -------------------------------------------------------------------------------------------
def col4(h, a=1.0):
    h = h if isinstance(h, str) else "ffffff"; return "Color(%.4g, %.4g, %.4g, %.4g)" % (*[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], a)
def v3(v): return "Vector3(%.4g, %.4g, %.4g)" % tuple(v)


class Scene:
    """Writes area<N>.tscn: the room model with autoplaying machinery, lights, halos, light shafts and particles. No scripts."""
    def __init__(self, index, name, clip=None):
        self.i, self.name, self.clip, self.sub, self.nodes, self.tracks, self.key = index, name, clip, [], [], [], {}
        self.exts, self.spots, self.over = {}, [], []

    def res(self, kind, id, **p):
        if id not in self.key: self.key[id] = 1; self.sub.append(f'[sub_resource type="{kind}" id="{id}"]\n' + "".join(f"{k} = {v}\n" for k, v in p.items()))
        return f'SubResource("{id}")'

    def dot(self):
        g = self.res("Gradient", "FadeOut", interpolation_mode=2, offsets="PackedFloat32Array(0, 0.35, 1)", colors="PackedColorArray(1, 1, 1, 1, 1, 1, 1, 0.35, 1, 1, 1, 0)")
        return self.res("GradientTexture2D", "Dot", gradient=g, width=64, height=64, fill=1, fill_from="Vector2(0.5, 0.5)", fill_to="Vector2(1, 0.5)")

    def node(self, name, kind, **p): self.nodes.append(f'[node name="{name}" type="{kind}" parent="."]\n' + "".join(f"{k} = {v}\n" for k, v in p.items()))

    @staticmethod
    def xf(at, b=(1, 0, 0, 0, 1, 0, 0, 0, 1)): return "Transform3D(%s)" % ", ".join("%.4g" % x for x in (*b, *at))

    def light(self, name, at, color, energy=1.6, rng=3.5, pulse=None):
        self.node(name, "OmniLight3D", transform=self.xf(at), light_color=col4(color), light_energy=energy, light_cull_mask=2, omni_range=rng, omni_attenuation=1.2, light_specular=.7)
        if pulse: self.pulse(f"{name}:light_energy", energy, *pulse)

    def pulse(self, path, value, amount=.15, period=3.0, kind="sine"): self.tracks.append((path, value, amount, period, kind))

    def quadmat(self, id, add=True, billboard=True, tex=None):
        p = dict(transparency=1, shading_mode=0, vertex_color_use_as_albedo="true", albedo_texture=tex or self.dot(), disable_receive_shadows="true")
        if add: p["blend_mode"] = 1
        if billboard: p["billboard_mode"] = 3 if billboard == "particle" else 1; p["billboard_keep_scale"] = "true"
        else: p["cull_mode"] = 2
        return p

    def ext(self, path, kind):
        k = f"e{len(self.exts) + 2}"
        for q, (pp, _) in self.exts.items():
            if pp == path: return f'ExtResource("{q}")'
        self.exts[k] = (path, kind); return f'ExtResource("{k}")'

    def fx(self, id, shader, **params):
        """Material on one of the shared atmosphere shaders."""
        p = {f"shader_parameter/{k}": v for k, v in params.items()}
        if shader != "glow": p["shader_parameter/noise"] = self.ext("res://art/runtime/textures/fx_noise.png", "Texture2D")
        return self.res("ShaderMaterial", id, shader=self.ext(f"res://art/runtime/atmosphere/{shader}.gdshader", "Shader"), **p)

    def halo(self, at, color, size=1.2, a=.35, flicker=.1): self.spots.append((at, color, size, a, flicker))

    def card(self, name, at, w, h, material, roll=0):
        """Quad turned to the fixed gameplay camera."""
        q = self.res("QuadMesh", f"Q{name}", size=f"Vector2({w}, {h})", material=material)
        m = Euler((-.15, .06, 0), "XYZ").to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")
        self.node(name, "MeshInstance3D", transform=self.xf(at, [x for r in m for x in r]), cast_shadow=0, mesh=q)

    def beam(self, name, at, w, h, color, power=.5, roll=0): self.card(name, at, w, h, self.fx(f"M{name}", "beam", tint=col4(color), power=power), roll)
    def mist(self, name, at, w, h, color, a=.5, drift=.006): self.card(name, at, w, h, self.fx(f"M{name}", "haze", tint=col4(color, a), drift=drift))
    def override(self, node, material): self.over.append((node, material))   # single-material model node

    def motes(self, name, at, box, color, count=30, size=.05, life=6.0, vel=(0, .05, 0), spread=30, speed=(.02, .1), gravity=(0, 0, 0), add=True, a=.8, grow=None, once=False, color2=None, turb=0, chunk=None, warm=True):
        """GPU particles: soft billboards, or lit rock chips when chunk is a colour."""
        g = self.res("Gradient", f"G{name}", offsets="PackedFloat32Array(0, 0.2, 0.7, 1)", colors="PackedColorArray(%s)" % ", ".join(x[6:-1] for x in (col4(color, 0 if not once else a), col4(color, a), col4(color2 or color, a * .7), col4(color2 or color, 0))))
        t = self.res("GradientTexture1D", f"GT{name}", gradient=g, width=32)
        V = Vector(vel); d = V.normalized() if V.length else Vector((0, 1, 0))
        p = dict(emission_shape=3, emission_box_extents=v3(box), direction=v3(d), spread=spread, initial_velocity_min=V.length + speed[0], initial_velocity_max=V.length + speed[1], gravity=v3(gravity), scale_min=.5, scale_max=1.3)
        if not chunk: p["color_ramp"] = t
        if grow or chunk:
            c = self.res("Curve", f"C{name}", _data="[Vector2(0, %g), 0.0, 0.0, 0, 0, Vector2(1, %g), 0.0, 0.0, 0, 0]" % ((1, .1) if chunk else (grow, 1)), point_count=2); p["scale_curve"] = self.res("CurveTexture", f"CT{name}", curve=c, width=32)
        if chunk: p.update(angle_min=-180, angle_max=180, angular_velocity_min=-400, angular_velocity_max=400)
        if turb: p.update(turbulence_enabled="true", turbulence_noise_strength=turb, turbulence_noise_scale=2.0, turbulence_influence_min=.05, turbulence_influence_max=.15)
        pm = self.res("ParticleProcessMaterial", f"P{name}", **p)
        if chunk:
            m = self.res("StandardMaterial3D", f"K{name}", albedo_color=col4(chunk), roughness=.35, metallic=.2); q = self.res("PrismMesh", f"Q{name}", material=m, size=f"Vector3({size}, {size * .8:.3g}, {size * .8:.3g})")
        else:
            k = "PartAdd" if add else "PartMix"; m = self.res("StandardMaterial3D", k, **self.quadmat(k, add, "particle")); q = self.res("QuadMesh", f"Q{name}", material=m, size=f"Vector2({size}, {size})")
        kw = dict(emitting="false", one_shot="true", explosiveness=.92) if once else dict(preprocess=life if warm else 0)
        self.node(name, "GPUParticles3D", transform=self.xf(at), cast_shadow=0, amount=count, lifetime=life, visibility_aabb="AABB(-6, -4, -7, 12, 9, 10)", process_material=pm, draw_pass_1=q, **kw)

    def burst(self, chip, spark, spark2=None, at=(2.86, .92, .3), count=16):
        """One-shot hit effect at the pick contact point. Gameplay calls restart() on both nodes at 0.60 s of Mine."""
        self.motes("HitChips", at, (.05, .08, .05), chip, count, .075, .75, (-1.3, 1.6, .5), 38, (0, 1.4), (0, -6.5, 0), once=True, chunk=chip)
        self.motes("HitSparks", at, (.03, .05, .03), spark, count + 6, .085, .5, (-1.2, 1.1, .4), 65, (0, 2.2), (0, -3, 0), once=True, a=1, color2=spark2 or spark)

    def write(self):
        L = 12.0; anim = ""
        if self.spots:   # every halo in one draw
            F = Euler((-.15, .06, 0), "XYZ").to_matrix(); buf = []
            for i, (at, c, size, a, fl) in enumerate(self.spots):
                o = Vector(at) + F @ Vector((0, 0, .12)); rgb = [int(c[j:j + 2], 16) / 255 * a for j in (0, 2, 4)]
                for r in range(3): buf += [F[r][0] * size, F[r][1] * size, F[r][2] * size, o[r]]
                buf += [*rgb, 1, (i * .37) % 1, fl, 0, 0]
            m = self.fx("HaloMat", "glow"); q = self.res("QuadMesh", "HaloQuad", material=m)
            mm = self.res("MultiMesh", "Halos", transform_format=1, use_colors="true", use_custom_data="true", instance_count=len(self.spots), mesh=q, buffer="PackedFloat32Array(%s)" % ", ".join("%.4g" % x for x in buf))
            self.node("Halos", "MultiMeshInstance3D", cast_shadow=0, multimesh=mm)
        if self.tracks:
            tr = []
            for k, (path, v, amt, per, kind) in enumerate(self.tracks):
                per = L / round(L / per); steps = int(round(L / .25)); ts = [i * .25 for i in range(steps + 1)]
                f = (lambda t: 1 + amt * math.sin(TAU * t / per + k)) if kind == "sine" else (lambda t: 1 + amt * (.6 * math.sin(TAU * t / per + k) * math.sin(TAU * round(L / per * 2.3) * t / L) + .4 * math.sin(TAU * round(L / per * 3.7) * t / L + k)))
                val = [v * f(t) for t in ts]; vs = ", ".join(("Vector3(%.3f, %.3f, %.3f)" % (x, x, x)) if path.endswith("scale") else "%.3f" % x for x in val)
                tr.append(f'tracks/{k}/type = "value"\ntracks/{k}/imported = false\ntracks/{k}/enabled = true\ntracks/{k}/path = NodePath("{path}")\ntracks/{k}/interp = 1\ntracks/{k}/loop_wrap = true\n'
                          f'tracks/{k}/keys = {{\n"times": PackedFloat32Array({", ".join("%.2f" % t for t in ts)}),\n"transitions": PackedFloat32Array({", ".join("1" for _ in ts)}),\n"update": 0,\n"values": [{vs}]\n}}\n')
            self.sub.append(f'[sub_resource type="Animation" id="Ambience"]\nresource_name = "Ambience"\nlength = {L}\nloop_mode = 1\n' + "".join(tr))
            self.sub.append('[sub_resource type="AnimationLibrary" id="Lib"]\n_data = {\n&"Ambience": SubResource("Ambience")\n}\n')
            anim = '[node name="Ambience" type="AnimationPlayer" parent="."]\nlibraries = {\n&"": SubResource("Lib")\n}\nautoplay = "Ambience"\n\n'
        out = f'[gd_scene format=3]\n\n[ext_resource type="PackedScene" path="res://art/runtime/area{self.i}.glb" id="1"]\n' + "".join(f'[ext_resource type="{k}" path="{p}" id="{i}"]\n' for i, (p, k) in self.exts.items()) + "\n" + "\n".join(self.sub) + f'\n[node name="{self.name}" type="Node3D"]\n\n[node name="Model" parent="." instance=ExtResource("1")]\n\n'
        if self.clip: out += f'[node name="AnimationPlayer" parent="Model"]\nautoplay = "{self.clip}"\n\n'
        for nd, m in self.over: out += f'[node name="{nd}" parent="Model/Area{self.i}"]\nsurface_material_override/0 = {m}\n\n'
        out += "\n".join(self.nodes) + "\n" + anim + ('[editable path="Model"]\n' if self.clip or self.over else "")
        open(f"{RUNTIME}/area{self.i}.tscn", "w").write(out)
