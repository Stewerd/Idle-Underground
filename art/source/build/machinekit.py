"""Shared builder for upgradeable machines and hand tools. Extends kit.py, props.py and areakit.py without changing them.

Machines: machine_<family><tier>.glb, floor-centre pivot, front toward +Z, ore travels right to left (-X).
Tools: tool_<name>.glb, authored in the miner's rest space so they drop into the miner's `Pickaxe` node.
Clips: every machine has a looping `Idle` (powered, waiting) and `Work` (one or more full machine cycles).
"""
import kit, areakit
from areakit import *

kit.bake_ao = areakit._ao       # machines move between rooms, so no room light is painted into them
HOT = ("ff7a1e", 2.2)           # default `Crystal`: molten metal, embers, heat


def start(seed, crystal=HOT, crystal2=None): begin(seed, crystal, crystal2)


def still(o, clip, frames):
    """Hold a node at rest for a whole clip. The exporter drops constant tracks, which would leave the part wherever the
    previous clip stopped, so every channel carries an invisible tremor (0.2 mm, 0.02 degrees)."""
    key_loop(o, clip, frames, lambda t: dict(loc=(0, .0002 * math.sin(TAU * t), 0), rot=(0, 0, .02 * math.sin(TAU * t))))


def move(o, clip, frames, fn): key_loop(o, clip, frames, fn)


def shake(o, clip, frames, amp=.004, beats=4, tilt=.15):
    """Engine shiver: whole number of beats, so it loops."""
    key_loop(o, clip, frames, lambda t: dict(loc=(amp * .5 * math.sin(TAU * beats * t + 1), amp * abs(math.sin(TAU * beats * t)), 0), rot=(0, 0, tilt * math.sin(TAU * beats * t))))


def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)


def track(keys, t):
    """keys: (time, value) pairs, eased; the first and last value must match for a clean loop."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b: return x + (y - x) * ease((t - a) / max(1e-6, b - a))
    return keys[-1][1]


def rod_angle(crank, r, L, axis_y=True):
    """Slider-crank. crank angle in radians -> (slider distance from crank centre, rod tilt in degrees). Slider runs along +Y (or +X)."""
    s, c = math.sin(crank), math.cos(crank)
    along, off = (s, c) if axis_y else (c, s)
    return r * along + math.sqrt(L * L - (r * off) ** 2), math.degrees(math.asin(r * off / L))


def rivets(n, a, b, count, s=.014, tint="brass", r=(90, 0, 0)):
    a, b = Vector(a), Vector(b)
    for i in range(count): n.cyl(s, .02, a.lerp(b, i / max(1, count - 1)), n=5, tint=tint, r=r, r2=s * .6)


def hazard(n, size, at, r=(0, 0, 0), stripes=6, a="glowstripe", b="iron_dark"):
    """Ochre and iron warning stripe along X."""
    with at_base(n, T(*at, r=r)):
        w = size[0] / stripes
        for i in range(stripes): n.box((w, size[1], size[2]), (-size[0] / 2 + w * (i + .5), 0, 0), "Iron", "plate", "brass" if i % 2 else "iron_dark", bevel=0)


def ore_lump(n, at, s, tint="stone", bright=False):
    n.rock((s * 1.25, s, s), at, "ore_hi" if bright else tint, r=(NOISE.uniform(-20, 20), NOISE.uniform(0, 180), NOISE.uniform(-20, 20)), blocky=True,
           mat="Ore" if bright else "Rock", strip="ore" if bright else "rock")


def done(asset, animate=None):
    """finalize() plus a check of floor contact and of the rest-pose size."""
    lo, hi = Vector((9, 9, 9)), Vector((-9, -9, -9)); inv = C.inverted()
    for nd in Node.all:
        for p in nd.parts:
            for v in p.data.vertices:
                q = inv @ v.co + nd.pivot; lo = Vector(map(min, lo, q)); hi = Vector(map(max, hi, q))
    print(f"SIZE {asset} {hi.x - lo.x:.2f} x {hi.y - lo.y:.2f} x {hi.z - lo.z:.2f} lowest y {lo.y:.3f} x {lo.x:.2f}..{hi.x:.2f} z {lo.z:.2f}..{hi.z:.2f}")
    finalize(asset, animate)
