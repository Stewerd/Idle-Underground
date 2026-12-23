"""Ore storage, three tiers. python3 build_storage.py [1|2|3] (default: all, one process each)

`LoadPile` holds the contents with its pivot at the base: scale it in Y for the fill level. It is never animated by the clips.
Work is one dispensing cycle: gate opens, ore drops out at `Load`, gate shuts. Moving parts share one skinned mesh (see Rig).
"""
import subprocess
from machinekit import *
from build_conveyor import Rig, puffs, turn, swing, arch


def aim(a0, b0, a, b):
    """Transform carrying a part from anchor a0 looking at b0 to anchor a looking at b (XY plane). Length is not changed."""
    a0, b0, a, b = map(Vector, (a0, b0, a, b)); q = math.atan2(b.y - a.y, b.x - a.x) - math.atan2(b0.y - a0.y, b0.x - a0.x)
    return Matrix.Translation(a) @ Matrix.Rotation(q, 4, "Z") @ Matrix.Translation(-a0)


def about(p, deg): return Matrix.Translation(p) @ rot((0, 0, deg)) @ Matrix.Translation(-Vector(p))


def wall(n, rx, rz, y0, y1, segs, mat, strip, tint, holes=(), t=.03, rows=None, jitter=.05):
    """Round shell from flat panels, open where a hole (first seg, seg count, y0, y1) is. Seg 0 starts at the front (+Z) and counts toward +X."""
    ys = sorted({y0, y1, *(rows or ()), *[h[2] for h in holes], *[h[3] for h in holes]}); P = lambda i, k=1: (math.sin(TAU * i / segs) * rx * k, math.cos(TAU * i / segs) * rz * k)
    bm = bmesh.new(); V = {}
    def v(i, y, k): return V.setdefault((i % segs, y, k), None) or V.__setitem__((i % segs, y, k), bm.verts.new((P(i, k)[0], y, P(i, k)[1]))) or V[i % segs, y, k]
    q = 1 - t / rx; solid = lambda i, a, b: not any(any((h[0] + j) % segs == i % segs for j in range(h[1])) and a >= h[2] - 1e-6 and b <= h[3] + 1e-6 for h in holes)
    for i in range(segs):
        for a, b in zip(ys, ys[1:]):
            if not solid(i, a, b): continue
            bm.faces.new((v(i, a, 1), v(i + 1, a, 1), v(i + 1, b, 1), v(i, b, 1)))
            if holes or b == y1: bm.faces.new((v(i, b, q), v(i + 1, b, q), v(i + 1, a, q), v(i, a, q)))
            if b == y1: bm.faces.new((v(i, b, 1), v(i + 1, b, 1), v(i + 1, b, q), v(i, b, q)))
            for d in (0, 1):
                if not solid(i + (1 if d else -1), a, b): j = i + d; bm.faces.new((v(j, a, 1), v(j, a, q), v(j, b, q), v(j, b, 1)))
    n.mesh(bm, mat, strip, tint, sharp=32, axis=0, jitter=jitter, label="shell")


def band(n, rx, rz, y, w, tint, segs=20, t=.03, strip="steel"):
    with at_base(n, Matrix.Translation((0, y, 0)) @ Matrix.Diagonal((1, 1, rz / rx, 1))): n.ring(rx, w, t, (0, 0, 0), segs, tint=tint, strip=strip)


def drops(R, path, windows, sizes, tints, bright=(), spin=140):
    """Lumps that travel path(u) -> point inside their own time window and are tiny outside it."""
    for i, (a, b) in enumerate(windows):
        p0 = Vector(path(.35 + .12 * (i % 3), i)); s = sizes[i % len(sizes)]
        def f(t, a=a, b=b, i=i, p0=p0):
            u = (t - a) / (b - a)
            if not 0 < u < 1: return dict(scale=.001, loc=tuple(Vector(path(0, i)) - p0 + Vector((0, 2e-4 * math.sin(TAU * t), 0))))
            return dict(loc=tuple(Vector(path(u, i)) - p0), rot=(spin * u * (-1) ** i, 0, 60 * u * (-1) ** i), scale=min(1, u * 9, (1 - u) * 14))
        n = R.bone(f"Drop{i}", p0, Work=f, Idle=lambda t: dict(scale=.001, loc=(0, 2e-4 * math.sin(TAU * t), 0))); ore_lump(n, tuple(p0), s, tints[i % len(tints)], bright=i in bright)


def heap(n, rx, rz, y0, y1, s, tints, count=22, crown=.12, bright=(), box=False, mat=None):
    """Top layer and visible sides of a heap, over a plain core. Cheap: only what shows is modelled."""
    for i in range(count):
        r = math.sqrt((i + .5) / count) * .86; a = i * 2.39996; x, z = math.cos(a) * r, math.sin(a) * r
        if box: x, z = max(-.9, min(.9, x * 1.25)), max(-.85, min(.85, z * 1.25))
        k = s * NOISE.uniform(.85, 1.25); ore_lump(n, (x * rx, y1 + crown * (1 - r * r) - .3 * k, z * rz), k, tints[i % len(tints)], bright=i in bright) if not mat else mat(n, (x * rx, y1 + crown * (1 - r * r) - .3 * k, z * rz), k, i)


# ---- tier 1 ----------------------------------------------------------------------------------------------
def tier1():
    """Patched timber ore bin. A rope and counterweight lift the gate, and a crow supervises."""
    B = Node("Frame"); R = Rig(); L = Node("LoadPile", (0, .56, -.14)); J = NOISE.uniform; zf, zb = .215, -.50; F = lambda y: .70 + .085 * (y - .5)
    for sx in (-1, 1):
        for z, s in ((zf - .02, 1), (zb + .02, -1)): B.beam((sx * .70, 0, z + s * .02), (sx * .81, 1.50, z + s * .05), .10, tint="ochre_dark", bevel=.014 if s > 0 else 0); B.box((.17, .05, .17), (sx * .70, .025, z + s * .02), "Rock", "rock", "stone_dark", bevel=.01)
        B.beam((sx * .73, .33, zf), (sx * .73, .33, zb), .075, tint="ochre_dark", bevel=0)
        for y in (.62, .80, .98, 1.16, 1.34): B.box((.045, .165, zf - zb), (sx * (F(y) + .02), y, (zf + zb) / 2), strip="planks", tint=("ochre", "timber_old")[int(y * 10) % 2], axis=2, bevel=0, r=(0, 0, -sx * 5), jitter=.1)
        for y in (.70, 1.27): B.box((.15, .05, .135), (sx * (.735 + .073 * (y - .33) / 1.1 + .02), y, zf + .02), "Iron", "steel", "iron_dark", bevel=.006)
    B.box((1.52, .07, zf - zb), (0, .505, (zf + zb) / 2), strip="planks", tint="timber_old", bevel=0)
    B.box((1.62, .10, .09), (0, .43, zf), tint="ochre_dark", bevel=.014); B.box((1.62, .10, .09), (0, .43, zb), tint="ochre_dark", bevel=0)
    for i, y in enumerate((.625, .795, .965, 1.135, 1.305)):      # gapped boards show the load behind them
        t = ("timber_old", "ochre", "ochre_dark", "ochre", "timber_old")[i]; h = .138
        if i < 2:
            for sx in (-1, 1): B.box((F(y) - .19, h, .045), (sx * (F(y) + .19) / 2, y, zf + J(-.004, .004)), strip="planks", tint=t, bevel=.010, r=(0, 0, J(-.8, .8)), jitter=.1)
        else: B.box((F(y) * 2, h, .045), (0, y, zf + J(-.004, .004)), strip="planks", tint=t, bevel=.010, r=(0, 0, J(-.7, .7)), jitter=.1)
        B.box((F(y) * 2, .16, .04), (0, y, zb), strip="planks", tint=t, bevel=0)
    B.box((1.72, .06, .08), (0, 1.425, zf + .005), tint="ochre_dark", bevel=.012); B.box((1.72, .06, .08), (0, 1.425, zb), tint="ochre_dark", bevel=0)
    for sx in (-1, 1): B.box((.08, .06, zf - zb), (sx * .81, 1.425, (zf + zb) / 2), tint="ochre_dark", axis=2, bevel=0)
    for x in (-.235, .235): B.box((.075, .98, .05), (x, .955, zf + .042), tint="ochre_dark", axis=1, bevel=.010); rivets(B, (x, .62, zf + .07), (x, 1.31, zf + .07), 5, .013, "iron")
    # patches
    B.beam((-.72, .86, zf + .036), (-.33, 1.03, zf + .036), .085, .022, tint="ochre", bevel=.005); B.box((.22, .17, .016), (.50, 1.21, zf + .032), "Iron", "plate", "rust", r=(0, 0, -6), bevel=.005)
    for dx in (-.08, .08):
        for dy in (-.055, .055): B.cyl(.012, .018, (.50 + dx + dy * .1, 1.21 + dy - dx * .1, zf + .045), n=5, tint="iron_dark", r=(90, 0, 0))
    B.box((.20, .12, .014), (-.55, .66, zf + .032), "Iron", "plate", "copper_dark", r=(0, 0, 4), bevel=.005); rivets(B, (-.62, .655, zf + .044), (-.48, .665, zf + .044), 2, .012, "iron_dark")
    # chute
    a = Vector((0, .565, zf - .02)); b = Vector((0, .385, .43)); ang = math.degrees(math.atan2(a.y - b.y, b.z - a.z)); ln = (b - a).length
    with at_base(B, T(*((a + b) / 2), r=(ang, 0, 0))):
        B.box((.36, .03, ln), (0, -.015, 0), "Iron", "steel", "iron", axis=2, bevel=.005)
        for x in (-.185, .185): B.box((.035, .13, ln), (x, .045, 0), strip="beam", tint="ochre", axis=2, bevel=.008)
    for x in (-.17, .17): B.beam((x, .08, zf + .02), (x, .42, .385), .045, tint="ochre_dark", bevel=0)
    # tub
    B.lathe([(.150, 0), (.185, .235), (.160, .235), (.150, .17)], (0, 0, .395), 12, "Timber", "planks", "timber_old", axis=1, caps=False); B.cyl(.155, .02, (0, .165, .395), n=12, mat="Rock", strip="rock", tint="stone_dark")
    for y, q in ((.06, .163), (.185, .182)): B.ring(q, .028, .016, (0, y, .395), 12, tint="rust")
    for i in range(6): t = TAU * i / 6; ore_lump(B, (math.cos(t) * .085, .20, .395 + math.sin(t) * .085), .10, ("stone", "stone_warm")[i % 2], bright=i == 1)
    for p, s, br in (((.33, .045, .40), .09, 0), ((-.27, .038, .47), .07, 1), ((.45, .032, .31), .06, 0)): ore_lump(B, p, s, "stone_warm", bool(br))
    # gallows with two pulleys, gate rope and counterweight
    gy, gz, wx = 1.66, .305, .575
    for x in (-.235, .235): B.beam((x, 1.40, zf + .045), (x, gy + .02, zf + .045), .06, tint="ochre_dark", bevel=.008)
    B.box((1.20, .075, .075), (.20, gy + .05, zf + .045), tint="ochre", bevel=.014); B.beam((.235, 1.45, zf + .045), (.50, gy + .02, zf + .045), .045, tint="ochre_dark", bevel=0)
    for x in (0, wx): B.box((.02, .12, .05), (x, gy, gz + .035), "Iron", "steel", "iron_dark", bevel=0); B.cyl(.012, .10, (x, gy - .02, gz), n=6, tint="iron_dark", r=(90, 0, 0))
    r = .05; py = gy - .02; B.rod((0, py + r, gz), (wx, py + r, gz), .009, 5, mat="Timber", strip="cloth", tint="cloth_cream", caps=False)
    LIFT = .20; op = lambda t: track(((0, 0), (.10, -.03), (.24, 1), (.54, 1), (.60, 0), (.64, .10), (.68, 0), (1, 0)), t)
    n = R.bone("Gate", (0, .70, zf + .045), Work=lambda t: dict(loc=(0, LIFT * op(t), 0)))
    for i, x in enumerate((-.125, 0, .125)): n.box((.122, .30, .03), (x, .705, zf + .042), strip="planks", tint=("ochre", "roof_teal", "ochre")[i], axis=1, bevel=.006)
    for y in (.62, .79): n.box((.37, .04, .014), (0, y, zf + .064), "Iron", "steel", "iron_dark", bevel=.004)
    n.ring(.035, .016, .012, (0, .87, gz), 8, tint="iron", r=(90, 0, 0)); n.beam((0, .80, zf + .06), (0, .85, gz), .02, mat="Iron", strip="steel", tint="iron", bevel=0)
    for x, sg in ((0, 1), (wx, 1)):
        n = R.bone(f"Pulley{'AB'[x > 0]}", (x, py, gz), Work=lambda t: dict(rot=(0, 0, -math.degrees(LIFT * op(t) / r))))
        n.ring(r + .008, .034, .02, (x, py, gz), 12, mat="Timber", strip="beam", tint="red", r=(90, 0, 0)); [n.box((.09, .018, .02), (x, py, gz), "Iron", "steel", "iron_dark", r=(0, 0, a), bevel=0) for a in (0, 60, 120)]
    top0, bot0 = py, .90; R.bone("RopeGate", (0, top0, gz), Work=lambda t: dict(scale=(1, (top0 - bot0 - LIFT * op(t)) / (top0 - bot0), 1))).rod((r * 0 + .0, bot0, gz), (0, top0 + r, gz), .009, 5, mat="Timber", strip="cloth", tint="cloth_cream", caps=False)
    cw = 1.36; R.bone("RopeWeight", (wx + r, top0, gz), Work=lambda t: dict(scale=(1, (top0 - cw + LIFT * op(t)) / (top0 - cw), 1))).rod((wx + r, cw, gz), (wx + r, top0, gz), .009, 5, mat="Timber", strip="cloth", tint="cloth_cream", caps=False)
    n = R.bone("Weight", (wx + r, cw + .02, gz), Work=lambda t: dict(loc=(0, -LIFT * op(t), 0), rot=(0, 0, 5 * math.sin(TAU * 3 * t))), Idle=swing(2, 1))
    n.rock((.17, .20, .13), (wx + r, cw - .11, gz + .015), "slate_hi", blocky=True, chamfer=.01); n.box((.022, .215, .145), (wx + r, cw - .11, gz + .015), "Timber", "cloth", "cloth_cream", bevel=0); n.box((.185, .022, .145), (wx + r, cw - .11, gz + .015), "Timber", "cloth", "cloth_cream", bevel=0)
    # lantern on the free end of the gallows
    P = Vector((-.36, gy + .01, gz - .045)); n = R.bone("Lantern", P, Work=lambda t: dict(rot=(0, 0, 7 * math.sin(TAU * 2 * t))), Idle=swing(3, 1)); lantern(n, (P.x, P.y - .155, P.z), 1.0, .03)
    ladder(B, (-.60, 0, .40), 1.52, .27, r=(-6.5, 0, 0))
    # falling ore and dust
    def path(u, i):
        x = (-.07, .06, 0, .09, -.04)[i % 5]; g = .52
        if u < g: k = (u / g) ** 1.6; return (x, .625 - .16 * k, zf - .03 + .22 * k)
        k = (u - g) / (1 - g); return (x * (1 - .3 * k), .465 + .04 * k - .27 * k * k, zf + .19 + .02 * k)
    drops(R, path, [(.16 + .05 * i, .36 + .05 * i) for i in range(7)], (.115, .10, .13, .09), ("stone", "stone_warm"), (2, 5))
    for i in range(3):
        a0 = .34 + .10 * i; p = Vector(((-.11, .12, .0)[i], .29, .47)); n = R.bone(f"Dust{i}", p, Work=lambda t, a0=a0, i=i: (lambda u: dict(scale=max(.001, math.sin(math.pi * u) if 0 < u < 1 else 0), loc=((i - 1) * .05 * u, .10 * max(0, min(1, u)), 0)))((t - a0) / .22), Idle=lambda t: dict(scale=.001))
        for d, s in (((0, 0, 0), .10), ((.05, .015, 0), .07), ((-.045, -.01, .01), .06)): n.lathe([(0, -.5 * s), (.4 * s, -.3 * s), (.5 * s, 0), (.4 * s, .3 * s), (0, .5 * s)], tuple(p + Vector(d)), 7, "Timber", "plain", "stone_warm", caps=False, sharp=85, jitter=0)
    # crow on the rim: pecks, then hops and flaps when the gate slams
    c = Vector((-.60, 1.455, zf + .0)); crow, sh = hexc("3a3f58"), hexc("4b5474"); up = lambda t: track(((0, 0), (.58, 0), (.64, 1), (.72, .75), (.80, 0), (1, 0)), t)
    body = lambda t: dict(loc=(0, .10 * up(t), 0), rot=(0, 0, 8 * up(t)))
    def blob(n, p, sz, tint, r=(0, 0, 0), k=8):
        with at_base(n, T(*p, r=r) @ Matrix.Diagonal((*sz, 1))): n.lathe([(0, -.5), (.36, -.34), (.5, 0), (.34, .36), (0, .5)], (0, 0, 0), k, "Timber", "plain", tint, caps=False, sharp=80, jitter=0)
    n = R.bone("Crow", c, Work=body, Idle=lambda t: dict(rot=(0, 0, 2 * math.sin(TAU * 2 * t))))
    blob(n, c + Vector((0, .095, 0)), (.115, .19, .11), crow, (0, 0, -38)); n.box((.13, .014, .055), c + Vector((-.105, .035, 0)), "Timber", "plain", crow, r=(0, 0, 32), bevel=0)
    for z in (-.022, .022): n.rod(c + Vector((.0, -.002, z)), c + Vector((-.005, .05, z)), .006, 4, tint="brass")
    hp = c + Vector((.045, .155, 0)); peck = lambda t: track(((0, 0), (.08, 0), (.11, 1), (.14, .2), (.17, 1), (.21, 0), (.40, 0), (.44, -.5), (.54, -.5), (.60, 0), (.86, 0), (.89, 1), (.93, 0), (1, 0)), t)
    n = R.bone("CrowHead", hp, Work=lambda t: about(c, 0) @ Matrix.Translation(body(t)["loc"]) @ about(c, body(t)["rot"][2]) @ about(hp, -48 * peck(t)), Idle=lambda t: dict(rot=(0, 14 * track(((0, 0), (.3, 0), (.36, 1), (.6, 1), (.66, -1), (.9, -1), (1, 0)), t), 0)))
    blob(n, hp + Vector((.018, .032, 0)), (.088, .082, .080), crow); n.rod(hp + Vector((.050, .030, 0)), hp + Vector((.115, .014, 0)), .017, 5, r2=.002, tint="brass")
    for z in (-.034, .034): blob(n, hp + Vector((.036, .044, z)), (.016, .016, .012), "cream", k=5)
    for z, nm in ((.05, "WingR"), (-.05, "WingL")):
        w = c + Vector((.01, .135, z)); s = 1 if z > 0 else -1
        n = R.bone(nm, w, Work=lambda t, w=w, s=s: Matrix.Translation(body(t)["loc"]) @ about(c, body(t)["rot"][2]) @ Matrix.Translation(w) @ rot((s * -(62 + 48 * math.sin(TAU * 14 * t)) * up(t), 0, 0)) @ Matrix.Translation(-w)); n.extrude([(.03, .015), (-.02, .02), (-.135, -.075), (-.06, -.075), (.02, -.05)], .014, w + Vector((0, 0, s * .004)), "Timber", "plain", sh, bevel=0)
    # contents
    L.box((1.36, .76, .60), (0, .94, -.15), "Rock", "rock", "stone_dark", bevel=0)
    for row, y in enumerate((.63, .78, .93, 1.08, 1.23)):
        for i in range(6): ore_lump(L, (-.58 + i * .232 + (row % 2) * .05, y + J(-.02, .02), .105), .155, ("stone", "stone_warm", "stone_dark")[(i + row) % 3], bright=(i * 5 + row * 3) % 11 == 4)
    with at_base(L, T(0, 0, -.145)): heap(L, .70, .24, 0, 1.40, .22, ("stone", "stone_warm", "stone", "stone_dark"), 24, .14, (3, 9, 14, 18), box=True)
    Marker("Ore", (0, 1.75, -.14)); Marker("Load", (0, .40, .42)); Marker("Lamp", (P.x, P.y - .15, P.z + .07))
    done("machine_storage1", lambda o: R.animate(o, dict(Idle=90, Work=135)))


# ---- tier 2 ----------------------------------------------------------------------------------------------
def tier2():
    """Riveted steel hopper on tall legs: sight glass, level dial and a steam-driven clamshell gate over a skip."""
    B = Node("Frame"); R = Rig(); L = Node("LoadPile", (0, 1.13, 0)); rx, rz = .64, .47; SG = 16
    holes = [(-1, 2, 1.20, 1.72)]; wall(B, rx, rz, 1.08, 1.84, SG, "Iron", "plate", "mint", holes)
    with at_base(B, Matrix.Diagonal((1, 1, rz / rx, 1))): B.lathe([(.20, .60), (.21, .68), (rx, 1.085)], (0, 0, 0), SG, tint="mint_dark", strip="plate", caps=False, r=(0, 0, 0))
    band(B, rx + .025, rz + .025, 1.08, .07, "brass", SG); band(B, rx + .035, rz + .035, 1.85, .055, "brass", SG, .06); band(B, rx + .012, rz + .012, 1.76, .03, "copper", SG)
    for i in range(SG):          # vertical seams with rivets on the visible half
        a = TAU * i / SG; x, z = math.sin(a), math.cos(a)
        if z > -.2 and i not in (0,): B.box((.035, .60, .02), (x * (rx + .004), 1.42, z * (rz + .004)), "Iron", "steel", "mint_dark", r=(0, math.degrees(math.atan2(x * rz, z * rx)), 0), bevel=0, axis=1)
        if z > .1: B.rod((x * .23, .70, z * .23 * rz / rx), (x * (rx - .02), 1.06, z * (rz - .02)), .014, 4, tint="mint", strip="plate")
        if z > .1:
            for y in (1.17, 1.67): B.cyl(.014, .02, ((rx + .016) * math.sin(a + .1), y, (rz + .016) * math.cos(a + .1)), n=5, tint="brass", r=(90, 0, 0))
    # legs
    for sx in (-1, 1):
        for sz in (-1, 1): ibeam(B, (sx * .66, .03, sz * .40), (sx * .50, 1.10, sz * .31), .095, "iron" if sz > 0 else "iron_dark"); B.box((.20, .05, .20), (sx * .66, .025, sz * .42), "Iron", "steel", "iron_dark", bevel=.01); rivets(B, (sx * .66 - .06, .055, sz * .42 + .06), (sx * .66 + .06, .055, sz * .42 + .06), 2, .013, r=(0, 0, 0))
        for y in (.30, .82): B.beam((sx * (.66 - .15 * y), y, -.36), (sx * (.66 - .15 * y), y, .36), .05, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
        B.beam((sx * .615, .32, -.36), (sx * .54, .80, .33), .035, mat="Iron", strip="steel", tint="copper_dark", bevel=0)
    hz = .335; ibeam(B, (-.53, .88, hz), (.53, .88, hz), .075, "iron"); ibeam(B, (-.53, .88, -hz), (.53, .88, -hz), .075, "iron_dark"); hazard(B, (.50, .045, .014), (0, .88, hz + .037), stripes=10)
    # sight glass
    zf = rz * math.cos(TAU / SG) + .012
    B.box((.045, .60, .06), (-.262, 1.46, zf - .01), "Iron", "steel", "brass", bevel=.010, axis=1); B.box((.045, .60, .06), (.262, 1.46, zf - .01), "Iron", "steel", "brass", bevel=.010, axis=1)
    for y in (1.18, 1.74): B.box((.57, .045, .06), (0, y, zf + .006), "Iron", "steel", "brass", bevel=.010)
    for x in (-.085, .085): B.box((.016, .53, .016), (x, 1.46, zf + .012), "Iron", "steel", "iron_dark", bevel=0, axis=1)
    for i in range(5): B.box((.07 if i % 2 == 0 else .04, .014, .012), (-.262 + .0, 1.26 + i * .1, zf + .026), "Iron", "steel", "red", bevel=0)
    # level dial with ticking needle
    D = Vector((.42, 1.93, .30)); B.cyl(.135, .07, D, n=16, tint="brass", r=(90, 0, 0), bevel=.012); B.cyl(.112, .012, D + Vector((0, 0, .036)), n=16, mat="Lamp", strip="glow", tint="cream", r=(90, 0, 0)); B.box((.05, .16, .05), D + Vector((0, -.15, -.01)), "Iron", "steel", "iron_dark", bevel=0)
    for i in range(7): a = math.radians(210 - 40 * i); B.box((.022, .010, .008), D + Vector((math.cos(a) * .092, math.sin(a) * .092, .044)), "Iron", "steel", "red" if i > 4 else "iron_dark", r=(0, 0, math.degrees(a)), bevel=0)
    op = lambda t: track(((0, 0), (.08, 0), (.17, 1), (.48, 1), (.56, 0), (1, 0)), t)
    n = R.bone("Needle", D, Work=lambda t: dict(rot=(0, 0, 38 * op(t) + 4 * math.sin(TAU * 9 * t) * op(t) + 2 * math.sin(TAU * 2 * t))), Idle=swing(5, 1)); n.box((.015, .095, .008), D + Vector((.022, .026, .050)), "Iron", "steel", "red", r=(0, 0, -40), bevel=0); n.cyl(.016, .02, D + Vector((0, 0, .048)), n=8, tint="iron_dark", r=(90, 0, 0))
    # ladder with safety hoops, up the right side
    lx = .80; ladder(B, (lx, 0, .10), 1.95, .25, tint="iron", r=(0, 0, 3))
    for y in (1.15, 1.45, 1.75):
        for i in range(5): a, b = math.pi * i / 5, math.pi * (i + 1) / 5; q = lambda a: (lx - .06 + (.125 * -math.cos(a)), y, .11 + .17 * math.sin(a)); B.rod(q(a), q(b), .009, 4, tint="brass", caps=False)
    for y in (1.10, 1.80): B.beam((lx - .10, y, .10), (.55, y, .06), .025, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
    # clamshell gate: two jaws, each worked by a steam cylinder on the cross beam
    pv = [Vector((sx * .13, .64, 0)) for sx in (-1, 1)]
    for sx, nm in ((-1, "L"), (1, "R")):
        v = pv[(sx + 1) // 2]; pin = v + Vector((sx * .10, -.02, .26)); base = Vector((sx * .44, .80, .26)); jaw = lambda t, sx=sx: sx * 52 * op(t); pp = lambda t, v=v, pin=pin, jaw=jaw: about(v, jaw(t)) @ pin
        n = R.bone("Jaw" + nm, v, Work=lambda t, v=v, jaw=jaw: about(v, jaw(t)))
        pts = [(sx * .03, .035), (sx * .08, .0), (sx * .085, -.09), (sx * -.02, -.185), (sx * -.128, -.205), (sx * -.128, -.02)]
        if sx < 0: pts = pts[::-1]
        pts = pts[::-1]
        for z in (-.195, .195): n.extrude(pts, .02, (v.x, v.y, z), "Iron", "plate", "copper", bevel=.004 if z > 0 else 0)
        for (ax, ay), (bx, by) in (((sx * .083, -.0), (sx * .083, -.095)), ((sx * .083, -.09), (sx * -.02, -.185)), ((sx * -.02, -.185), (sx * -.128, -.205))): n.beam((v.x + ax, v.y + ay, 0), (v.x + bx, v.y + by, 0), .016, .39, mat="Iron", strip="plate", tint="copper_dark", bevel=0)
        n.cyl(.030, .46, v, n=8, tint="brass", r=(90, 0, 0)); n.beam((v.x, v.y, .235), (pin.x, pin.y, .235), .045, .018, mat="Iron", strip="steel", tint="iron", bevel=.004); n.cyl(.02, .06, pin, n=6, tint="brass", r=(90, 0, 0))
        u = (pin - base).normalized(); n = R.bone("Cyl" + nm, base, Work=lambda t, b=base, pin=pin, pp=pp: aim(b, pin, b, pp(t))); n.rod(base - u * .02, base + u * .15, .038, 9, tint="mint", strip="plate"); n.rod(base + u * .135, base + u * .165, .046, 9, tint="brass"); n.rod(base - u * .035, base - u * .01, .046, 9, tint="brass")
        n = R.bone("Rod" + nm, pin, Work=lambda t, b=base, pin=pin, pp=pp: aim(pin, b, pp(t), b)); n.rod(pin, pin - u * .20, .013, 6, tint="steel")
        B.box((.07, .12, .05), (base.x, base.y + .02, .29), "Iron", "steel", "iron_dark", bevel=.006); pipe(B, [tuple(base + Vector((0, .05, .03))), (base.x, 1.02, .355)], .012, "copper", sides=5)
    B.box((.40, .06, .40), (0, .655, 0), "Iron", "steel", "iron_dark", bevel=.01)
    # shaker motor on the cone
    m = Vector((-.40, .93, .235)); B.box((.13, .13, .10), m + Vector((0, 0, -.03)), "Iron", "steel", "iron_dark", bevel=.01, r=(0, 0, -42)); n = R.bone("Shaker", m + Vector((0, 0, .06)), Work=turn(8)); n.cyl(.058, .05, m + Vector((0, 0, .045)), n=12, tint="red", strip="plate", r=(90, 0, 0)); n.box((.05, .04, .03), m + Vector((.028, 0, .080)), "Iron", "steel", "brass", bevel=.004)
    # skip under the gate
    S = lambda h: .245 + .06 * h / .30
    with at_base(B, T(0, .06, 0)):
        for sz in (-1, 1): B.extrude([(-.245, 0), (.245, 0), (.305, .28), (-.305, .28)], .022, (0, .0, sz * .225), "Iron", "plate", "rust", bevel=.004 if sz > 0 else 0)
        for sx in (-1, 1): B.beam((sx * .245, 0, 0), (sx * .305, .28, 0), .022, .45, mat="Iron", strip="plate", tint="rust", bevel=0)
        for sz in (-1, 1): B.box((.66, .035, .035), (0, .285, sz * .23), "Iron", "steel", "iron", bevel=.006 if sz > 0 else 0)
        for sx in (-1, 1): B.box((.035, .035, .49), (sx * .31, .285, 0), "Iron", "steel", "iron", bevel=0); B.box((.05, .27, .02), (sx * .15, .14, .243), "Iron", "steel", "iron_dark", bevel=0, r=(0, 0, -sx * 5)); rivets(B, (sx * .143, .06, .257), (sx * .163, .22, .257), 3, .012)
        B.box((.55, .16, .40), (0, .12, 0), "Rock", "rock", "stone_dark", bevel=0)
    for x in (-.17, .17): B.box((.09, .06, .52), (x, .03, 0), tint="ochre_dark", axis=2, bevel=.01)
    for i in range(9): a = i * 2.4; r = .22 * math.sqrt(i / 9); ore_lump(B, (math.cos(a) * r, .30 + .03 * (1 - i / 9), math.sin(a) * r * .75), .14, ("stone", "stone_warm")[i % 2], bright=i in (2, 6))
    def path(u, i): x = (-.05, .06, .0, .08, -.08, .03)[i % 6]; return (x, .60 - .24 * u ** 1.8, (.05, -.04, .09, 0, .06)[i % 5])
    drops(R, path, [(.13 + .035 * i, .25 + .035 * i) for i in range(9)], (.13, .11, .15, .10), ("stone", "stone_warm"), (2, 6))
    puffs(R, "PuffL", (-.46, .90, .32), 2, .13, .20, -.10, 2); puffs(R, "PuffR", (.46, .90, .32), 2, .13, .20, .10, 2)
    # lamp on a bracket
    P = Vector((-.62, 1.95, .28)); B.beam((-.50, 1.84, .28), (-.50, 2.04, .28), .03, mat="Iron", strip="steel", tint="iron_dark", bevel=0); B.beam((-.49, 2.03, .28), (-.68, 2.03, .28), .025, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
    n = R.bone("Hang", (-.64, 2.02, .28), Work=swing(6, 2), Idle=swing(3, 1)); cage_lamp(n, (-.64, 1.80, .28), .85, "red", .08)
    # contents
    with at_base(L, Matrix.Diagonal((1, 1, .70, 1))): L.cyl(.55, .62, (0, 1.44, 0), n=12, mat="Rock", strip="rock", tint="stone_dark")
    for row in range(4):
        for i in range(4): ore_lump(L, (-.20 + i * .125 + (row % 2) * .03, 1.225 + row * .135, .352), .135, ("stone", "stone_warm", "stone_dark")[(i + row) % 3], bright=(i + row * 3) % 7 == 3)
    heap(L, .56, .35, 0, 1.80, .21, ("stone", "stone_warm", "stone_dark"), 24, .25, (2, 8, 13, 19))
    Marker("Ore", (0, 2.1, 0)); Marker("Load", (0, .42, 0)); Marker("Lamp", (-.64, 1.78, .36)); Marker("Lamp2", (.42, 1.93, .42))
    done("machine_storage2", lambda o: R.animate(o, dict(Idle=90, Work=150)))


# ---- tier 3 ----------------------------------------------------------------------------------------------
def tier3():
    """Vault silo: ship's-wheel lock, retracting bolts and an iris door that spills gold; armillary beacon on the dome."""
    B = Node("Frame"); R = Rig(); L = Node("LoadPile", (0, 1.17, 0)); r = .47; SG = 24; gold = hexc("ffc64a")
    # stepped plinth
    B.lathe([(.60, 0), (.60, .05), (.56, .08), (.56, .12), (.50, .14)], (0, 0, 0), SG, tint="iron_dark", strip="steel", caps=False); band(B, .575, .575, .10, .025, "brass", SG)
    wall(B, r, r, .12, 1.14, SG, "Timber", "plain", "mint", [(-2, 4, .45, .87)], jitter=0); wall(B, r, r, 1.14, 1.80, SG, "Timber", "plain", "mint", [(-1, 2, 1.23, 1.70), (-4, 2, 1.23, 1.70), (2, 2, 1.23, 1.70)], jitter=0)
    for y, w in ((.16, .05), (1.14, .075), (1.80, .06)): band(B, r + .025, r + .025, y, w, "brass", SG, .04)
    for i in range(16): a = TAU * (i - 5.5) / 24 * 1.3; [B.cyl(.012, .02, ((r + .026) * math.sin(a), y, (r + .026) * math.cos(a)), n=5, tint="iron_dark", r=(90, 0, 0)) for y in (1.14,)] if math.cos(a) > 0 else None
    # window frames follow the shell
    for s0 in (-4, -1, 2):
        A = [TAU * (s0 + k) / SG for k in (0, 1, 2)]; P = lambda a, y, o=.008: Vector(((r + o) * math.sin(a), y, (r + o) * math.cos(a)))
        for y in (1.225, 1.705): [B.beam(P(a, y), P(b, y), .036, .04, mat="Iron", strip="steel", tint="brass", bevel=0) for a, b in zip(A, A[1:])]
        for a in (A[0], A[2]): B.beam(P(a, 1.21), P(a, 1.72), .036, .04, mat="Iron", strip="steel", tint="brass", bevel=0)
        for y in (1.385, 1.545): [B.beam(P(a, y, 0), P(b, y, 0), .012, .012, mat="Iron", strip="steel", tint="brass", bevel=0) for a, b in zip(A, A[1:])]
    B.cyl(.17, .60, (0, 1.47, 0), n=10, mat="Lamp", strip="glow", tint="glow", caps=False); B.cyl(r - .02, .02, (0, 1.15, 0), n=SG, tint="iron_dark")
    # dome and crown
    B.lathe([(r + .01, 1.81), (r - .01, 1.86), (.40, 1.93), (.28, 1.985), (.15, 2.01), (.15, 2.035), (.10, 2.04), (.06, 2.055)], (0, 0, 0), SG, tint="copper", strip="plate", caps=False)
    prof = [(r + .012, 1.825), (r + .002, 1.865), (.408, 1.935), (.285, 1.992), (.15, 2.018)]
    for i in (-2, -1, 0, 1, 2):  # ribs follow the dome
        a = TAU * i / 8
        for (r0, a0), (r1, a1) in zip(prof, prof[1:]): B.beam((math.sin(a) * r0, a0, math.cos(a) * r0), (math.sin(a) * r1, a1, math.cos(a) * r1), .034, .034, mat="Iron", strip="steel", tint="brass", bevel=0)
    A = Vector((0, 2.165, 0)); B.cyl(.018, .06, (0, 2.065, 0), n=6, tint="brass")
    n = R.bone("Crystal", A, Work=lambda t: dict(rot=(0, 360 * 2 * t, 0)), Idle=lambda t: dict(rot=(0, 120 * t, 0))); n.lathe([(0, -.075), (.04, -.015), (.04, .02), (0, .075)], A, 6, "Crystal2", "glow", "white", smooth=False, caps=False)
    n = R.bone("RingA", A, Work=lambda t: dict(rot=(0, 360 * 2 * t, 0)), Idle=lambda t: dict(rot=(0, 360 * t, 0))); n.ring(.105, .016, .012, A, 16, tint="brass", r=(90, 0, 0))
    n = R.bone("RingB", A, Work=lambda t: dict(rot=(360 * t, 0, 25)), Idle=lambda t: dict(rot=(360 * t, 0, 25))); n.ring(.086, .014, .010, A, 14, tint="steel")
    # side accumulators
    for sx in (-1, 1):
        x = sx * .70; B.lathe([(.05, .10), (.125, .15), (.14, .22), (.14, .95), (.12, 1.03), (.05, 1.08)], (x, 0, -.02), 12, tint="mint_dark", strip="plate"); B.cyl(.15, .10, (x, .05, -.02), n=12, tint="iron_dark", bevel=.015)
        for y in (.24, .60, .93): B.ring(.150, .035, .02, (x, y, -.02), 12, tint="brass")
        pipe(B, [(x, 1.06, -.02), (x, 1.30, -.02), (sx * .44, 1.30, -.10)], .032, "copper"); pipe(B, [(x - sx * .02, .36, .10), (sx * .34, .36, .20)], .026, "copper"); gauge(B, (x, .77, .125), .058); valve(B, (x, .42, .145), .062)
        n = R.bone("Tick" + "LR"[sx > 0], (x, .77, .165), Work=lambda t, sx=sx: dict(rot=(0, 0, 25 * math.sin(TAU * 2 * t + sx) + 6 * math.sin(TAU * 11 * t))), Idle=swing(6, 1, sx * .2)); n.box((.010, .044, .008), (x, .785, .166), "Iron", "steel", "red", bevel=0)
    # vault door housing
    c = Vector((0, .66, 0)); q = (90, 0, 0); ap = .185
    B.lathe([(ap, .20), (ap, .505), (.215, .520), (.385, .520), (.405, .500), (.405, .22)], c, 24, tint="iron", strip="plate", r=q, caps=False, sharp=30)
    B.lathe([(.405, .40), (.425, .41), (.425, .47), (.405, .48)], c, 24, tint="brass", strip="steel", r=q, caps=False); B.lathe([(ap - .004, .500), (ap - .004, .528), (ap + .03, .528), (ap + .034, .515)], c, 24, tint="brass", strip="steel", r=q, caps=False)
    B.cyl(ap + .01, .02, c + Vector((0, 0, .375)), n=12, mat="Crystal", strip="glow", tint="white", r=q)
    nug = lambda n, p, s, i=0: n.rock((s * 1.2, s, s), p, gold, r=(NOISE.uniform(-20, 20), NOISE.uniform(0, 180), NOISE.uniform(-20, 20)), blocky=True, mat="Ore", strip="ore")
    for i, (x, y) in enumerate(((-.10, -.10), (0, -.12), (.10, -.10), (-.055, -.03), (.055, -.035), (0, .03))): nug(B, (x, c.y + y, .412), .085, i)
    for i in range(8): a = TAU * (i + .5) / 8; B.cyl(.014, .02, (math.cos(a) * .235, c.y + math.sin(a) * .235, .528), n=6, tint="brass", r=q)
    B.beam((0, 1.09, .47), (0, 1.17, .47), .10, .06, mat="Iron", strip="steel", tint="brass", bevel=.008); B.cyl(.034, .03, (0, 1.115, .505), n=8, mat="Crystal", strip="glow", tint="white", r=q)
    unlock = lambda t: track(((0, 0), (.04, -.04), (.20, 1), (.62, 1), (.76, 0), (1, 0)), t); bolt = lambda t: track(((0, 0), (.14, 0), (.21, 1), (.63, 1), (.69, 0), (1, 0)), t); iris = lambda t: track(((0, 0), (.20, 0), (.31, 1), (.52, 1), (.62, 0), (1, 0)), t)
    for i in range(8):           # iris blades slide out behind the door ring as they twist
        a0 = TAU * i / 8; d = Vector((math.cos(a0), math.sin(a0), 0)); z = .487 + .0035 * (i % 2)
        def f(t, d=d, i=i): k = iris(t); return about(c, 40 * k) @ Matrix.Translation(d * .20 * k)
        n = R.bone(f"Blade{i}", c, Work=f)
        pts = [(0, 0), (ap * 1.08 * math.cos(a0 - .42), ap * 1.08 * math.sin(a0 - .42)), (ap * 1.08 * math.cos(a0 + .42), ap * 1.08 * math.sin(a0 + .42))]
        n.extrude(pts, .008, (0, c.y, z), "Iron", "steel", "steel" if i % 2 else "iron", bevel=0, jitter=.02); b = d * .13; n.cyl(.012, .012, (b.x, c.y + b.y, z + .007), n=5, tint="brass", r=q)
    for i in range(4):           # locking bolts
        a0 = math.radians(45 + 90 * i); d = Vector((math.cos(a0), math.sin(a0), 0)); n = R.bone(f"Bolt{i}", c, Work=lambda t, d=d: dict(loc=tuple(d * .055 * bolt(t)))); n.rod(c + d * .33 + Vector((0, 0, .44)), c + d * .455 + Vector((0, 0, .44)), .034, 8, tint="steel"); n.rod(c + d * .43 + Vector((0, 0, .44)), c + d * .465 + Vector((0, 0, .44)), .040, 8, tint="red")
    n = R.bone("LockWheel", c, Work=lambda t: dict(rot=(0, 0, 270 * unlock(t))), Idle=swing(1.5, 1))
    n.ring(.315, .030, .034, c + Vector((0, 0, .562)), 24, tint="copper", r=q); n.ring(.325, .012, .054, c + Vector((0, 0, .562)), 24, tint="brass", r=q)
    for i in range(8): a = TAU * i / 8; d = Vector((math.cos(a), math.sin(a), 0)); n.rod(c + d * .305 + Vector((0, 0, .562)), c + d * .385 + Vector((0, 0, .562)), .014, 6, r2=.021, mat="Timber", strip="beam", tint="red" if i == 2 else "ochre")
    for i in range(4): d = Vector((math.cos(TAU * i / 4), math.sin(TAU * i / 4), 0)); n.rod(c + d * .285 + Vector((0, 0, .515)), c + d * .285 + Vector((0, 0, .56)), .013, 6, tint="iron_dark")
    # tray
    B.box((.50, .035, .16), (0, .135, .52), "Iron", "steel", "brass", bevel=.006)
    for z in (.598,): B.extrude([(-.25, 0), (.25, 0), (.29, .11), (-.29, .11)], .018, (0, .13, z), "Iron", "plate", "copper", bevel=.004)
    for sx in (-1, 1): B.beam((sx * .25, .13, .53), (sx * .29, .24, .53), .018, .15, mat="Iron", strip="plate", tint="copper", bevel=0); B.box((.05, .12, .05), (sx * .20, .06, .55), "Iron", "steel", "iron_dark", bevel=0)
    for i in range(11): nug(B, (-.21 + .042 * i, .195 + .03 * math.sin(i * 1.9), .52 + .03 * math.cos(i * 2.7)), .085, i)
    def path(u, i): x = (-.05, .06, .0, .10, -.10, .03, -.07, .08)[i % 8]; return (x * (1 + .5 * u), c.y - .10 + .05 * math.sin(math.pi * min(1, u * 2.2)) - .36 * max(0, u - .2) ** 1.6 / .8 ** 1.6, .49 + .10 * min(1, u * 3) - .05 * u)
    w0 = [(.27 + .024 * i, .38 + .024 * i) for i in range(10)];
    for i, (a, b) in enumerate(w0):
        p0 = Vector(path(.45, i))
        def f(t, a=a, b=b, i=i, p0=p0):
            u = (t - a) / (b - a)
            if not 0 < u < 1: return dict(scale=.001, loc=tuple(Vector(path(0, i)) - p0 + Vector((0, 2e-4 * math.sin(TAU * t), 0))))
            return dict(loc=tuple(Vector(path(u, i)) - p0), rot=(200 * u, 0, 90 * u * (-1) ** i), scale=min(1, u * 9, (1 - u) * 14))
        n = R.bone(f"Drop{i}", p0, Work=f, Idle=lambda t: dict(scale=.001, loc=(0, 2e-4 * math.sin(TAU * t), 0))); nug(n, tuple(p0), (.09, .075, .10)[i % 3], i)
    for sx, nm in ((-1, "L"), (1, "R")): puffs(R, "Puff" + nm, (sx * .70, 1.36, .02), 2, .14, .22, sx * .10, 2, idle=True); B.cyl(.026, .06, (sx * .70, 1.335, -.02), n=8, tint="brass", r2=.034)
    # contents: gold
    L.cyl(.405, .48, (0, 1.41, 0), n=16, mat="Ore", strip="ore", tint=hexc("c98a2c"))
    for row in range(3):         # only behind the three windows
        for k, a0 in enumerate((-45, 0, 45)):
            for i in range(3): a = math.radians(a0 + (i - 1) * 13 + (row % 2) * 5 - 2); nug(L, (.365 * math.sin(a), 1.26 + row * .15, .365 * math.cos(a)), .14, i + row + k)
    heap(L, .36, .36, 0, 1.65, .15, (gold,), 8, .05, mat=lambda n, p, s, i: nug(n, p, s, i))
    Marker("Ore", (0, 2.2, 0)); Marker("Load", (0, .24, .52)); Marker("Lamp", (0, 1.47, .58)); Marker("Lamp2", (0, .66, .62))
    done("machine_storage3", lambda o: R.animate(o, dict(Idle=90, Work=165)))


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in "123"]
    if len(want) == 1: start(710 + int(want[0]), HOT, ("4fe0c8", 1.8) if want[0] == "3" else None); globals()["tier" + want[0]]()
    else:
        for a in want or "123": subprocess.run([sys.executable, __file__, a], check=True)
