"""Reusable dressing shared by the headquarters and shaft."""
import math, random
import bpy
from mathutils import Matrix
from kit import *


def lantern(n, at, s=1.0, hook=.12):
    """Hanging lantern; `at` is the glass centre."""
    x, y, z = at
    n.cyl(.055 * s, .13 * s, at, n=6, mat="Lamp", strip="glow", tint="glow", caps=False)
    n.cyl(.075 * s, .03 * s, (x, y - .08 * s, z), n=6, tint="iron_dark")
    n.lathe([(.09 * s, 0), (.03 * s, .07 * s), (.03 * s, .09 * s)], (x, y + .065 * s, z), 6, tint="copper_dark", strip="plate")
    if hook: n.rod((x, y + .14 * s, z), (x, y + .14 * s + hook, z), .008, 4, tint="iron_dark")


def crate(n, at, s=.4, r=0, tint="timber_old"):
    old = n.base; n.base = old @ Matrix.Translation(at) @ rot((0, r, 0)) @ Matrix.Scale(s, 4)
    n.box((.92, .92, .92), (0, .48, 0), strip="planks", tint=tint, bevel=0)
    for x in (-.46, .46):
        n.box((.12, 1, .12), (x, .5, .46), tint="ochre_dark", bevel=0, axis=1)
    for y in (.06, .94): n.box((1.02, .12, .1), (0, y, .47), tint="ochre_dark", bevel=0)
    n.base = old


def barrel(n, at, h=.5, r=(0, 0, 0), tint="timber_old", hoop="rust"):
    q = h * .36
    old = n.base; n.base = old @ Matrix.Translation(at) @ rot(r)
    n.lathe([(q * .82, 0), (q, h * .33), (q, h * .67), (q * .82, h), (q * .72, h), (q * .72, h * .94)], (0, 0, 0), 10, "Timber", "planks", tint, axis=1)
    for y in (.2, .8): n.ring(q * .97, h * .07, .015, (0, h * y, 0), 10, tint=hoop, strip="steel")
    n.base = old


def window(n, at, w=.3, h=.36, r=(0, 0, 0), frame="ochre_dark", lit=True, arch=False):
    """Recessed, lit window. `at` is the pane centre on the wall face, facing +Z."""
    old = n.base; n.base = old @ Matrix.Translation(at) @ rot(r); t = .045
    n.box((w, h, .02), (0, 0, .004), "Lamp" if lit else "Iron", "glow" if lit else "steel", "glow" if lit else "slate_lo", bevel=0)
    for x in (-w / 2, w / 2): n.box((t, h + t, .07), (x, 0, .03), tint=frame, bevel=0, axis=1)
    n.box((w + t * 1.6, t, .07), (0, h / 2, .03), tint=frame, bevel=0)
    n.box((w + t * 2.8, t * 1.1, .12), (0, -h / 2, .05), tint="stone", mat="Timber", strip="plain", bevel=.008)
    n.box((t * .5, h, .03), (0, 0, .022), tint=frame, bevel=0, axis=1); n.box((w, t * .5, .03), (0, h * .1, .022), tint=frame, bevel=0)
    if arch: n.extrude([(-w * .62, 0), (w * .62, 0), (0, h * .32)], .09, (0, h / 2 + t * .4, .035), strip="beam", tint=frame)
    n.base = old


def door(n, at, w=.36, h=.62, r=(0, 0, 0), tint="roof_teal", frame="ochre_dark"):
    """`at` is the threshold centre on the wall face."""
    old = n.base; n.base = old @ Matrix.Translation(at) @ rot(r); t = .06
    n.box((w, h, .04), (0, h / 2, .01), strip="planks", tint=tint, bevel=0, axis=1)
    for x in (-w / 2 - t / 3, w / 2 + t / 3): n.box((t, h + t, .1), (x, h / 2, .03), tint=frame, bevel=.01, axis=1)
    n.box((w + t * 3, t * 1.2, .12), (0, h + t * .3, .035), tint=frame, bevel=.01)
    for y in (.2, .75): n.box((w * .8, .035, .02), (0, h * y, .036), "Iron", "steel", "iron_dark", bevel=0)
    n.cyl(.02, .04, (w * .32, h * .47, .045), n=6, tint="brass", r=(90, 0, 0))
    n.box((w + .2, .05, .16), (0, .02, .08), "Timber", "plain", "stone", bevel=.01)
    n.base = old


def gable(n, w, d, h, at, tint, over=.1, t=.05, r=(0, 0, 0), ridge="ochre_dark", wall=None, strip="shingle"):
    """Pitched roof: ridge along local Z. at = eave centre. wall fills the gable ends."""
    old = n.base; n.base = old @ Matrix.Translation(at) @ rot(r)
    L = math.hypot(w / 2, h); a = math.degrees(math.atan2(h, w / 2)); e = over
    for s in (-1, 1):
        cx = s * (w / 4 + e / 2 * math.cos(math.radians(a))); cy = h / 2 - e / 2 * math.sin(math.radians(a))
        n.box((L + e, t, d + over * 2), (cx, cy + t / 2, 0), strip=strip, tint=tint, r=(0, 0, -s * a), bevel=.012, axis=2, label="roof")
        for z in (d / 2 + over, -d / 2 - over)[:1]:   # front bargeboards
            n.box((L + e + .02, .075, .045), (cx, cy + .005, z), tint=ridge, r=(0, 0, -s * a), bevel=.008)
    n.box((.09, .07, d + over * 2 + .05), (0, h + t, 0), tint=ridge, bevel=.015)
    if wall: n.extrude([(-w / 2, 0), (w / 2, 0), (0, h)], d, (0, 0, 0), strip=wall[0], tint=wall[1])
    n.base = old


def pine(n, at, h=1.2, tint="leaf"):
    x, y, z = at
    n.cyl(h * .05, h * .3, (x, y + h * .13, z), n=5, mat="Timber", strip="beam", tint="leather", r2=h * .035)
    for i, (q, yy) in enumerate(((.27, .18), (.215, .42), (.145, .66))):
        n.lathe([(h * q * .5, h * .03), (h * q, 0), (h * q * .55, h * .16), (0, h * .36)], (x, y + h * yy, z), 7, "Timber", "plain",
                "leaf_dark" if i == 0 else tint, r=(random.uniform(-4, 4), random.uniform(0, 50), random.uniform(-4, 4)), smooth=False, caps=False)


def bush(n, at, s=.25, tint="grass_dark"):
    n.rock((s * 1.3, s, s), (at[0], at[1] + s * .35, at[2]), tint, n=11, mat="Timber", strip="plain")


def tuft(n, at, h=.12, tint="grass"):
    for i in range(3):
        a = random.uniform(-25, 25); n.poly([(-.018, 0, 0), (.018, 0, 0), (0, h * random.uniform(.7, 1.2), 0), (0, 0, -.018)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], "Timber", "plain", tint,
                                            r=(random.uniform(-15, 15), random.uniform(-40, 40), a), at=(at[0] + (i - 1) * .025, at[1], at[2]), smooth=False)


def rails(n, x0, x1, y=0, z=0, gauge=.62, step=.42):
    x = x0 + .12
    while x < x1:
        n.box((.15, .05, gauge + .34), (x, y + .025, z), tint="timber_old", bevel=.01, r=(0, random.uniform(-4, 4), 0)); x += step
    for s in (-1, 1):
        zz = z + s * gauge / 2
        n.box((x1 - x0, .035, .035), ((x0 + x1) / 2, y + .068, zz), "Iron", "steel", "iron", bevel=0)
        n.box((x1 - x0, .02, .06), ((x0 + x1) / 2, y + .094, zz), "Iron", "steel", "steel", bevel=.006)
