"""Conveyor modules, three tiers. python3 build_conveyor.py [1|2|3] (default: all, one process each)

A module is exactly 2 m long and tiles end to end; ore rides toward -X with the belt top at y 0.66.
Everything that moves is one skinned mesh (`Moving`), one bone per slat, lump, gear or flap, so a whole machine stays at a few draws.
Work is 4 s: the belt advances 2 m, exactly 20 slats and one module, so belt and ore loop and tile without a seam.
"""
import subprocess
from machinekit import *

I4 = Matrix.Identity(4)


class Rig:
    """Rigid parts on bones, exported as one skinned mesh. rig.bone(...) opens a bone; parts added to rig.n afterwards belong to it."""
    def __init__(self, name="Moving"): self.n = Node(name); self.b = []

    def bone(self, name, pivot=(0, 0, 0), **clips):
        """clips: Idle=fn, Work=fn with fn(t in 0..1) -> dict(loc, rot, scale) about the pivot, or a full game-space Matrix."""
        self.b.append(dict(name=name, pivot=Vector(pivot), clips=clips, first=len(self.n.parts))); return self.n

    def animate(self, o, frames):
        exp = bpy.data.collections["EXPORT"]; body = o[self.n.name]; arm = bpy.data.armatures.new("Rig"); rig = bpy.data.objects.new("Rig", arm); exp.objects.link(rig)
        rig.parent = body.parent; bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
        for b in self.b: e = arm.edit_bones.new(b["name"]); e.head = (C @ b["pivot"].to_4d()).to_3d(); e.tail = e.head + Vector((0, 0, .1))
        bpy.ops.object.mode_set(mode="OBJECT"); i = 0; CI = C.inverted()
        for k, b in enumerate(self.b):
            g = body.vertex_groups.new(name=b["name"]); last = self.b[k + 1]["first"] if k + 1 < len(self.b) else len(self.n.parts)
            c = sum(len(p.data.vertices) for p in self.n.parts[b["first"]:last]); g.add(list(range(i, i + c)), 1.0, "REPLACE"); i += c
        assert i == len(body.data.vertices), "part outside a bone"
        body.parent = rig; body.modifiers.new("Armature", "ARMATURE").object = rig
        for clip, N in frames.items():
            rig.animation_data_create(); act = bpy.data.actions.new(clip); rig.animation_data.action = act
            for b in self.b:
                pb = rig.pose.bones[b["name"]]; pb.rotation_mode = "QUATERNION"; rest = arm.bones[b["name"]].matrix_local; ri = rest.inverted(); prev = None; P = Matrix.Translation(b["pivot"]); fn = b["clips"].get(clip)
                scaled = any("scale" in f(0) for f in b["clips"].values() if not isinstance(f(0), Matrix))
                for f in range(N + 1):
                    d = fn(f / N) if fn else {}
                    if isinstance(d, Matrix): G = d
                    else:
                        d = dict(d); l = Vector(d.get("loc", (0, 0, 0))) + (Vector((0, 0, 0)) if fn else Vector((0, 2e-4 * math.sin(TAU * f / N), 0)))   # never fully constant, so a clip change always resets the bone
                        G = P @ Matrix.Translation(l) @ rot(d.get("rot", (0, 0, 0))) @ P.inverted()
                    B = ri @ C @ G @ CI @ rest; q = B.to_quaternion()
                    if prev and prev.dot(q) < 0: q.negate()
                    prev = q.copy(); pb.location = B.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
                    if scaled:
                        s = d.get("scale", 1.0) if isinstance(d, dict) else 1.0; s = (s, s, s) if isinstance(s, (int, float)) else s
                        s = [max(.001, x) for x in s]; pb.scale = (s[0], s[1], s[2]); pb.keyframe_insert("scale", frame=f)
            push(rig, clip, act)
        for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)


def turn(turns, ph=0): return lambda t: dict(rot=(0, 0, 360 * turns * t))
def swing(amp, beats, ph=0, axis=2):
    def f(t): r = [0, 0, 0]; r[axis] = amp * math.sin(TAU * (beats * t + ph)); return dict(rot=r)
    return f


def puffs(R, name, at, count=3, size=.09, rise=.2, drift=.10, beats=2, tint="cream", idle=False):
    """Steam: soft balls that swell, climb and vanish. Rest pose is spread along the plume."""
    for i in range(count):
        ph = i / count; q = .2 + .6 * ph; p0 = Vector(at) + Vector((drift * q, rise * q, 0))
        def f(t, k, ph=ph, p0=p0):
            u = (t * k + ph) % 1; g = min(1, u * 5) * (1 - ease((u - .45) / .5)); return dict(loc=tuple(Vector(at) + Vector((drift * u * u, rise * u, 0)) - p0), scale=max(.001, g * (.55 + .7 * u)))
        n = R.bone(f"{name}{i}", p0, Work=lambda t, f=f: f(t, beats), Idle=(lambda t, f=f: f(t, 1)) if idle else (lambda t: dict(scale=.001, loc=(0, 2e-4 * math.sin(TAU * t), 0))))
        for d, s in (((0, 0, 0), 1), ((.45, .12, .1), .62), ((-.42, -.05, .05), .66)): n.lathe([(0, -.5 * size * s), (.38 * size * s, -.33 * size * s), (.5 * size * s, 0), (.38 * size * s, .33 * size * s), (0, .5 * size * s)], tuple(p0 + Vector(d) * size), 8, "Timber", "plain", tint, caps=False, sharp=85, jitter=0)


# ---- belt ------------------------------------------------------------------------------------------------
TOP, PITCH, K_, M_ = .66, .1, 8, 17
R_ = K_ * PITCH / TAU; TH = 2 - PITCH * (M_ + K_ / math.pi); XT = M_ * PITCH / 2; AY = TOP - TH / 2 - R_; NS = 2 * M_ + K_
TURNS = 2.0 / (K_ * PITCH)          # belt drum turns per Work clip


def belt_at(s):
    """Slat centre and tilt at path distance s, starting over the right drum and running toward -X."""
    run = M_ * PITCH; arc = math.pi * R_; s %= 2 * (run + arc)
    if s < run: return T(XT - s, AY + R_, 0)
    if s < run + arc: a = (s - run) / R_; return T(-XT - R_ * math.sin(a), AY + R_ * math.cos(a), 0, (0, 0, math.degrees(a)))
    if s < 2 * run + arc: return T(-XT + s - run - arc, AY - R_, 0, (0, 0, 180))
    a = math.pi + (s - 2 * run - arc) / R_; return T(XT - R_ * math.sin(a), AY + R_ * math.cos(a), 0, (0, 0, math.degrees(a)))


def belt(R, slat):
    for i in range(NS):
        g0 = belt_at(i * PITCH); n = R.bone(f"Slat{i:02d}", g0.to_translation(), Work=lambda t, i=i, inv=g0.inverted(): belt_at(i * PITCH + 2.0 * t) @ inv)
        with at_base(n, g0): slat(n, i)


def cargo(R, z=.13, sizes=(.15, .12, .17, .11, .14, .13), tints=("stone_warm", "stone", "stone_warm"), count=12, bright=3):
    """Lumps that cross the whole module; they swap ends while tiny, under the end hoods."""
    for i in range(count):
        ph = (i + .5) / count; s = sizes[i % len(sizes)]; x0 = 1 - 2 * ph; zz = z * (-1, .75, -.1, 1, -.6, .3)[i % 6]; y0 = TOP + s * .36
        def f(t, ph=ph, x0=x0, i=i):
            x = 1 - 2 * ((ph + t) % 1); return dict(loc=(x - x0, .006 * abs(math.sin(TAU * (6 * t + i * .37))), 0), rot=(0, 0, 2.5 * math.sin(TAU * (3 * t + i * .29))), scale=min(1, max(.001, (.97 - abs(x)) / .07)))
        n = R.bone(f"Lump{i:02d}", (x0, y0, zz), Work=f, Idle=lambda t, f=f: dict(scale=f(0)["scale"], loc=(0, 2e-4 * math.sin(TAU * t), 0)))
        ore_lump(n, (x0, y0, zz), s, tints[i % len(tints)], bright=i % bright == 1)


# ---- tier 1 ----------------------------------------------------------------------------------------------
def tier1():
    """Timber slat conveyor. A mouse in a treadwheel turns the head pulley through a rope."""
    B = Node("Frame"); R = Rig(); J = NOISE.uniform
    for s in (-1, 1):
        B.box((1.72, .105, .065), (0, AY, s * .215), tint="ochre_dark" if s < 0 else "ochre", bevel=.012 if s > 0 else 0)
        for x in (-.60, .60):      # splayed trestle legs on sills
            B.beam((x + (.07 if x > 0 else -.07), .05, s * .345), (x, AY + .02, s * .262), .078, tint="timber_old", bevel=.01 if s > 0 else 0)
            B.cyl(.022, .02, (x, AY, s * .308), n=6, tint="iron_dark", r=(90, 0, 0))
    for x in (-.60, .60):
        k = .07 if x > 0 else -.07
        B.box((.12, .07, .84), (x + k, .035, 0), tint="ochre_dark", axis=2, bevel=.014); B.beam((x + k * .7, .17, -.32), (x + k * .7, .17, .32), .06, tint="ochre_dark", bevel=0)
    B.box((1.15, .055, .05), (0, .20, -.30), tint="timber_old", bevel=0); B.beam((-.60, .09, -.33), (.58, .34, -.33), .045, tint="ochre_dark", bevel=0)
    for sx in (-1, 1):             # end hoods: two neighbours meet as one little gable
        for z in (-.335, .335):
            B.box((.055, .62, .05), (sx * .80, .72, z), tint="ochre_dark", axis=1, bevel=.008 if z > 0 else 0)
            for i, (y, t) in enumerate(((.755, "ochre"), (.865, "timber_old"), (.975, "ochre"))): B.box((.222, .102, .035), (sx * .884, y, z), tint=t, bevel=.008 if z > 0 else 0, jitter=.12, strip="planks", r=(0, 0, J(-1, 1) if z > 0 else 0))
        a = math.degrees(math.atan2(.135, .30))
        B.box((.315, .035, .84), (sx * .833, 1.085, 0), strip="shingle", tint="roof_teal", r=(0, 0, sx * a), bevel=.008, axis=2, label="roof")
        B.box((.315, .05, .035), (sx * .833, 1.068, .42), tint="ochre_dark", r=(0, 0, sx * a), bevel=.006)
        B.extrude([(-.13, 0), (.10, 0), (.10, .105)] if sx > 0 else [(-.10, 0), (.13, 0), (-.10, .105)], .03, (sx * .895, 1.02, .335), strip="planks", tint="ochre")
        # bearing plates of the drums
        for z in (-.262, .262): B.box((.13, .15, .03), (sx * XT, AY, z), "Iron", "plate", "iron_dark", bevel=.01 if z > 0 else 0)
        B.beam((sx * .80, .46, .335), (sx * .62, .46, .30), .05, tint="ochre_dark", bevel=0); B.beam((sx * .80, .46, -.335), (sx * .62, .46, -.30), .05, tint="ochre_dark", bevel=0)
    # repairs and odds and ends
    B.box((.17, .12, .012), (.33, AY, .253), "Iron", "plate", "rust", r=(0, 0, 5), bevel=.004); rivets(B, (.265, AY + .035, .262), (.395, AY + .045, .262), 2, .011); rivets(B, (.268, AY - .045, .262), (.398, AY - .035, .262), 2, .011)
    for i in range(3): B.ring(.066, .02, .026, (.40, .125 + i * .0, .365 + i * .021), 9, tint="cloth_cream", mat="Timber", strip="cloth", r=(90, 0, 0))
    B.rod((.40, .19, .30), (.40, .19, .425), .014, 5, tint="iron_dark"); B.beam((.40, .03, .33), (.40, .21, .33), .045, tint="ochre_dark", bevel=0); B.box((.16, .03, .10), (.40, .015, .36), tint="ochre_dark", bevel=.006)
    ore_lump(B, (.22, .035, .30), .08); ore_lump(B, (-.42, .03, .33), .065, bright=True)
    # treadwheel stand
    W = Vector((-.10, .272, .385)); wr = .235
    for s in (-1, 1): B.beam((W.x + s * .17, .03, .30), (W.x, W.y + .01, .30), .038, tint="ochre_dark", bevel=0)
    B.box((.46, .03, .20), (W.x, .012, .345), tint="timber_old", bevel=.008); B.cyl(.035, .03, (W.x, W.y, .305), n=8, tint="brass", r=(90, 0, 0))
    # rope from treadwheel hub to head pulley
    H = Vector((-XT, AY, .345)); d = Vector((H.x - W.x, H.y - W.y)); L = d.length; u = d / L; nrm = Vector((-u.y, u.x)); r1, r2 = .062, .088
    for s in (-1, 1):
        p = Vector((W.x, W.y)) + nrm * s * r1; q = Vector((H.x, H.y)) + nrm * s * r2; B.rod((p.x, p.y, .338), (q.x, q.y, .338), .011, 5, mat="Timber", strip="cloth", tint="cloth_cream", caps=False)

    def slat(n, i):
        t = ("ochre", "timber_old", "ochre", "ochre_dark", "timber_old", "ochre")[(i % 2) * 3 + (i // 2) % 1]
        n.box((.086, TH, .56), (0, 0, 0), strip="beam", tint=("ochre", "timber_old")[i % 2], axis=2, bevel=0, jitter=.10)
        for z in (.225, -.225) if i % 2 == 0 else (.225,): n.box((.05, .012, .06), (0, TH / 2 + .003, z), "Iron", "steel", "iron_dark", bevel=0)
        n.box((.106, .022, .02), (0, -.004, .287), "Iron", "steel", "iron", bevel=0)
    belt(R, slat)
    for nm, x in (("Head", -XT), ("Tail", XT)):
        n = R.bone(nm, (x, AY, 0), Work=turn(TURNS)); n.cyl(R_ - TH / 2 - .012, .36, (x, AY, 0), n=8, mat="Timber", strip="planks", tint="timber_old", r=(90, 0, 0)); n.cyl(.024, .64, (x, AY, .02), n=6, tint="iron_dark", r=(90, 0, 0))
        for z in (.19,): n.ring(R_ - TH / 2 - .004, .03, .025, (x, AY, z), 8, tint="rust", r=(90, 0, 0))
        if nm == "Head":
            n.ring(.085, .03, .022, (x, AY, .338), 12, mat="Timber", strip="beam", tint="ochre_dark", r=(90, 0, 0))
            for s in (-.02, .02): n.ring(.10, .012, .034, (x, AY, .338 + s), 12, mat="Timber", strip="beam", tint="ochre", r=(90, 0, 0))
            for a in (0, 90): n.box((.15, .03, .026), (x, AY, .345), tint="ochre_dark", r=(0, 0, a), bevel=0)
            n.cyl(.03, .03, (x, AY, .372), n=6, tint="brass", r=(90, 0, 0))
        else: n.box((.10, .03, .03), (x, AY, .325), "Iron", "steel", "rust", bevel=0); n.cyl(.03, .03, (x, AY, .325), n=6, tint="brass", r=(90, 0, 0))
    # treadwheel, 3 turns a loop
    n = R.bone("Wheel", W, Work=turn(3), Idle=swing(5, 1))
    for z in (.352, .445): n.ring(wr, .014, .022, (W.x, W.y, z), 18, mat="Timber", strip="beam", tint="red", r=(90, 0, 0))
    for i in range(18):
        a = TAU * i / 18; n.box((.03, .010, .092), (W.x + math.cos(a) * (wr - .012), W.y + math.sin(a) * (wr - .012), .397), tint="timber_old" if i % 2 else "ochre_dark", r=(0, 0, math.degrees(a) + 90), bevel=0, axis=2)
    for i in range(3): n.box((wr * 2 - .03, .024, .014), (W.x, W.y, .352), tint="ochre_dark", r=(0, 0, 60 * i), bevel=0)
    n.cyl(r1 - .008, .05, (W.x, W.y, .335), n=10, mat="Timber", strip="beam", tint="ochre", r=(90, 0, 0)); n.cyl(.02, .09, (W.x, W.y, .345), n=6, tint="brass", r=(90, 0, 0))
    # the mouse, running toward -X
    F = Vector((W.x - .01, W.y - wr + .026, .40)); fur, ear = hexc("b9a48c"), hexc("eeaf9e")
    run = lambda t: dict(loc=(.006 * math.sin(TAU * 6 * t), .010 * abs(math.sin(TAU * 6 * t)), 0), rot=(0, 0, 5 * math.sin(TAU * 12 * t)))
    n = R.bone("Mouse", F, Work=run, Idle=lambda t: dict(loc=(0, .002 * math.sin(TAU * 2 * t), 0), rot=(0, 0, -7 * track(((0, 0), (.3, 0), (.38, 1), (.6, 1), (.7, 0), (1, 0)), t))))
    def blob(at, sz, tint, r=(0, 0, 0), k=8):
        with at_base(n, T(*at, r=r) @ Matrix.Diagonal((*sz, 1))): n.lathe([(0, -.5), (.35, -.36), (.5, 0), (.35, .36), (0, .5)], (0, 0, 0), k, "Timber", "plain", tint, caps=False, sharp=80, jitter=0)
    blob(F + Vector((.02, .052, 0)), (.125, .080, .072), fur, (0, 0, -8)); blob(F + Vector((-.055, .078, 0)), (.075, .062, .060), fur); blob(F + Vector((-.094, .070, 0)), (.036, .026, .026), ear, k=6)
    for z in (-.024, .024): blob(F + Vector((-.040, .115, z)), (.020, .046, .042), ear, (0, z * 900, 0), 7); blob(F + Vector((-.076, .088, z * .95)), (.012, .014, .010), hexc("241c22"), k=5)
    n.rod(F + Vector((.075, .05, 0)), F + Vector((.13, .075, 0)), .008, 5, mat="Timber", strip="plain", tint=ear); n.rod(F + Vector((.128, .073, 0)), F + Vector((.165, .125, 0)), .007, 5, r2=.002, mat="Timber", strip="plain", tint=ear)
    n.lathe([(.040, 0), (.026, .022), (0, .030)], F + Vector((-.030, .108, 0)), 7, tint="copper", strip="plate", r=(0, 0, 12), caps=False)
    for nm, ph in (("PawsA", 0), ("PawsB", .5)):
        n = R.bone(nm, F + Vector((0, .032, 0)), Work=swing(38, 8, ph))
        for x, z in ((-.04, .02 if ph else -.02), (.045, -.02 if ph else .02)): n.box((.016, .036, .014), F + Vector((x, .016, z)), "Timber", "plain", ear, bevel=0, jitter=0)
    for nm, sx in (("FlapIn", 1), ("FlapOut", -1)):     # leather strips the ore pushes through
        n = R.bone(nm, (sx * .79, .945, 0), Work=lambda t: dict(rot=(0, 0, -9 - 8 * math.sin(TAU * 6 * t))), Idle=swing(1.2, 1, .2))
        for i in range(6): n.box((.012, .205 + .02 * (i % 2), .078), (sx * .79, .842 - .01 * (i % 2), -.215 + i * .086), "Timber", "plain", "leather" if i % 2 else "leather_dark", bevel=0, axis=1)
    B.beam((.79, .955, -.33), (.79, .955, .33), .035, tint="ochre_dark", bevel=0); B.beam((-.79, .955, -.33), (-.79, .955, .33), .035, tint="ochre_dark", bevel=0)
    P = Vector((.70, .945, .39)); B.beam((.80, .97, .375), (.69, .97, .39), .025, tint="iron_dark", mat="Iron", strip="steel", bevel=0)
    n = R.bone("Lantern", P, Work=lambda t: dict(rot=(3 * math.sin(TAU * 4 * t), 0, 6 * math.sin(TAU * 2 * t))), Idle=swing(3, 1)); lantern(n, (P.x, P.y - .135, P.z), .8, .02)
    cargo(R)
    Marker("Ore", (.97, TOP, 0)); Marker("Load", (-.97, TOP, 0)); Marker("Lamp", (P.x, P.y - .13, P.z + .06))
    done("machine_conveyor1", lambda o: R.animate(o, dict(Idle=60, Work=120)))


# ---- shared steel parts ----------------------------------------------------------------------------------
def arch(n, x0, x1, hw, y0, y1, tint, t=.02, seg=8, cy=None, mat="Iron", strip="plate", power=2.0):
    """Barrel cover running along X: springs at y0 (z = +-hw), crown at y1."""
    pts = []
    for i in range(seg + 1):
        a = math.pi * i / seg; c, s = math.cos(a), math.sin(a); k = (abs(c) ** power + abs(s) ** power) ** (-1 / power); pts.append((c * k * hw, y0 + s * k * (y1 - y0)))
    m = [(z * (1 - t / hw), y0 + (y - y0) * (1 - t / (y1 - y0))) for z, y in pts]; V = [(x, y, z) for x in (x0, x1) for z, y in pts + m]; q = len(pts); w = 2 * q; F = []
    for i in range(seg):
        a, b = i, i + 1; F += [(a, b, w + b, w + a), (q + b, q + a, w + q + a, w + q + b), (b, a, q + a, q + b), (w + a, w + b, w + q + b, w + q + a)]
    for e in (0, seg): F.append((e, w + e, w + q + e, q + e) if e else (q, w + q, w, 0))
    n.poly(V, F, mat, strip, tint, sharp=40, axis=0, label="arch")


def rot_gear(R, name, at, teeth, turns, tint, w=.034, module=.0095, spokes=4, hub="iron_dark", ph=0, idle=0.):
    n = R.bone(name, at, Work=lambda t: dict(rot=(0, 0, 360 * turns * t)), Idle=swing(idle, 2) if idle else None) if idle else R.bone(name, at, Work=turn(turns))
    with at_base(n, T(*at, r=(0, 0, ph))): n.gear(teeth * module / .91, w, (0, 0, 0), teeth, tint, r=(90, 0, 0), hub=hub, spokes=spokes)
    return n


def mesh_phase(teeth, toward, tooth=True):
    """Rotation (degrees) that puts a tooth, or a gap, on the line toward a neighbour at angle `toward`."""
    return toward - 360 / teeth * (.36 if tooth else .86)


def slider(R, name, crank, r, L, turns, sx, length, z, tint="steel"):
    """Crank-driven crosshead and rod along X. sx=+1: the cylinder lies to the right of the crank."""
    cx, cy = crank; q = TAU * turns; X = lambda a: r * math.cos(a) + math.sqrt(L * L - (r * math.sin(a)) ** 2) * sx
    x0 = cx + X(0); pin = lambda t: Vector((cx + r * math.cos(q * t), cy + r * math.sin(q * t), z))
    n = R.bone(name + "Head", (x0, cy, z), Work=lambda t: dict(loc=(X(q * t) - X(0), 0, 0)))
    n.box((.05, .055, .04), (x0, cy, z), "Iron", "steel", "brass", bevel=.008); n.rod((x0, cy, z), (x0 + sx * length, cy, z), .012, 6, tint=tint)
    p0 = pin(0); e0 = Vector((x0, cy, z)); a0 = math.atan2(e0.y - p0.y, e0.x - p0.x); zz = z + .026
    def rodm(t):
        p = pin(t); e = Vector((cx + X(q * t), cy, z)); a = math.atan2(e.y - p.y, e.x - p.x); a = (a - a0 + math.pi) % TAU - math.pi; return dict(loc=tuple(p - p0), rot=(0, 0, math.degrees(a)))
    n = R.bone(name + "Rod", p0, Work=rodm); n.beam((p0.x, p0.y, zz), (e0.x, e0.y, zz), .024, .014, mat="Iron", strip="steel", tint="red", bevel=0)
    for c in (p0, e0): n.cyl(.022, .022, (c.x, c.y, zz), n=8, tint="brass", r=(90, 0, 0))


# ---- tier 2 ----------------------------------------------------------------------------------------------
def tier2():
    """Riveted steel apron conveyor with its own boiler, flywheel engine and open gear train."""
    B = Node("Frame"); R = Rig(); m = .0095
    for s in (-1, 1):
        ibeam(B, (-.80, AY, s * .225), (.80, AY, s * .225), .105, "mint" if s > 0 else "mint_dark")
        for x in (-.72, .72):      # plate legs with feet and braces
            B.extrude([(-.085, 0), (.085, 0), (.045, .47), (-.045, .47)], .022, (x, .02, s * .285), "Iron", "plate", "mint_dark", bevel=.005); B.box((.22, .03, .12), (x, .015, s * .30), "Iron", "steel", "iron_dark", bevel=.006)
            if s > 0: B.cyl(.026, .012, (x, .30, .30), n=8, tint="iron_dark", r=(90, 0, 0)); rivets(B, (x - .025, .44, .30), (x + .025, .44, .30), 2, .011); rivets(B, (x - .05, .07, .30), (x + .05, .07, .30), 2, .011)
        B.box((1.44, .045, .03), (0, .09, s * .272), "Iron", "steel", "iron", bevel=.005 if s > 0 else 0)
    for x in (-.72, .72): B.box((.05, .05, .56), (x, .11, 0), "Iron", "steel", "iron_dark", bevel=0)
    for i in range(6): x = -.62 + i * .248; B.beam((x, .10, -.272), (x + .124, .34, -.272), .026, mat="Iron", strip="steel", tint="iron", bevel=0); B.beam((x + .124, .34, -.272), (x + .248 if i < 5 else .72, .10, -.272), .026, mat="Iron", strip="steel", tint="iron", bevel=0)
    B.box((1.44, .035, .03), (0, .335, -.272), "Iron", "steel", "iron", bevel=0)
    for sx in (-1, 1):     # riveted end guards
        for z in (-.315, .315):
            B.box((.205, .24, .022), (sx * .8925, .795, z), "Iron", "plate", "copper", bevel=.004 if z > 0 else 0)
            B.beam((sx * .81, .90, z * 1.02), (sx * .76, .53, z * .86), .035, mat="Iron", strip="steel", tint="iron_dark", bevel=0)
            B.box((.14, .16, .03), (sx * XT, AY, z * .87), "Iron", "plate", "iron_dark", bevel=.01 if z > 0 else 0)
        arch(B, sx * .8925 - .1025, sx * .8925 + .1025, .326, .905, 1.075, "copper", seg=8)
        arch(B, sx * .80 - .013, sx * .80 + .013, .342, .905, 1.095, "brass", t=.05, seg=8, strip="steel"); B.box((.026, .24, .03), (sx * .80, .79, .326), "Iron", "steel", "brass", bevel=.005); B.box((.026, .24, .03), (sx * .80, .79, -.326), "Iron", "steel", "brass", bevel=0)
        hazard(B, (.172, .05, .012), (sx * .90, .715, .332), stripes=6); rivets(B, (sx * .84, .885, .33), (sx * .97, .885, .33), 4, .010); rivets(B, (sx * .84, .77, .33), (sx * .97, .77, .33), 4, .010)
    # boiler slung under the belt, firebox glowing at the front
    B.cyl(.115, .62, (.27, .185, .08), n=12, tint="copper_dark", strip="plate", r=(0, 0, 90))
    for x in (.0, .2, .4): B.ring(.122, .028, .02, (x, .185, .08), 12, tint="brass", r=(0, 0, 90))
    B.box((.25, .26, .34), (.52, .15, .155), "Iron", "plate", "iron_dark", bevel=.014); B.box((.17, .13, .012), (.52, .155, .328), "Crystal", "glow", "white", bevel=0)
    for i in range(5): B.box((.012, .14, .014), (.45 + i * .035, .155, .337), "Iron", "steel", "iron_dark", bevel=0)
    B.box((.205, .024, .026), (.52, .235, .334), "Iron", "steel", "iron", bevel=.004); B.box((.205, .024, .026), (.52, .077, .334), "Iron", "steel", "iron", bevel=.004); hazard(B, (.21, .02, .012), (.52, .262, .328), stripes=7)
    # stack rises behind the belt
    pipe(B, [(.38, .19, -.02), (.38, .19, -.345), (.38, .70, -.345)], .042, "copper_dark"); B.cyl(.044, .34, (.38, .86, -.345), n=9, tint="copper", strip="plate"); B.lathe([(.05, 0), (.075, .045), (.07, .06), (.045, .06)], (.38, 1.01, -.345), 9, tint="brass"); B.ring(.053, .025, .02, (.38, .80, -.345), 9, tint="brass")
    puffs(R, "Puff", (.38, 1.10, -.345), 3, .14, .22, -.12, 4, idle=True)
    # engine: cylinder, flywheel, three gears to the head drum
    th = math.asin(.62); D3 = (3 * 14 + 7) * m; H = Vector((-XT, AY)); u = Vector((math.cos(th), -math.sin(th))); I = H + u * 28 * m; K = H + u * D3 * 1.0; zg = .325
    x1 = K.x + .052 + .25
    B.box((.60, .05, .10), (-.16, .055, .365), "Iron", "plate", "iron_dark", bevel=.008); B.cyl(.056, .21, (.10, K.y, .385), n=10, tint="mint", strip="plate", r=(0, 0, 90))
    for x in (.0, .20): B.cyl(.066, .024, (x, K.y, .385), n=10, tint="brass", r=(0, 0, 90))
    B.box((.10, .09, .07), (.10, .115, .38), "Iron", "steel", "iron", bevel=0); pipe(B, [(.12, K.y + .04, .385), (.12, .315, .385), (.30, .315, .30), (.30, .27, .15)], .016, "copper", sides=6)
    for p in (I, K): B.box((.05, max(.05, p.y - .04), .03), (p.x, (p.y) / 2 + .02, .288), "Iron", "steel", "iron_dark", bevel=0)
    gauge(B, (.03, .335, .30), .040); B.rod((.03, .335, .29), (.03, .335, .235), .012, 5, tint="brass")
    valve(B, (.30, .345, .345), .042)
    dg = -math.degrees(th); rot_gear(R, "HeadGear", (H.x, H.y, zg), 14, 2.5, "copper", spokes=4, ph=mesh_phase(14, dg)); rot_gear(R, "IdlerGear", (I.x, I.y, zg), 14, -2.5, "brass", spokes=4, ph=mesh_phase(14, dg + 180, False))
    n = rot_gear(R, "Flywheel", (K.x, K.y, zg), 7, 5, "steel", spokes=0, ph=mesh_phase(7, dg + 180, True))
    n.ring(.165, .034, .030, (K.x, K.y, .375), 18, tint="red", strip="plate", r=(90, 0, 0)); n.cyl(.022, .11, (K.x, K.y, .36), n=6, tint="iron_dark", r=(90, 0, 0))
    for i in range(3): n.box((.29, .024, .016), (K.x, K.y, .372), "Iron", "steel", "red", r=(0, 0, 60 * i), bevel=0)
    n.cyl(.012, .04, (K.x + .052, K.y, .40), n=6, tint="brass", r=(90, 0, 0)); n.box((.09, .05, .012), (K.x + .02, K.y, .387), "Iron", "steel", "iron_dark", bevel=0)
    slider(R, "Engine", (K.x, K.y), .052, .24, 5, 1, .24, .385)

    def slat(n, i):
        n.box((.096, .024, .50), (0, .004, 0), "Iron", "steel", ("steel", "iron")[i % 2], bevel=0, axis=2)
        for s in (-1, 1): n.extrude([(-.049, -.012), (.049, -.012), (.043, .030), (-.043, .030)], .014, (0, 0, s * .256), "Iron", "steel", ("iron", "brass")[i % 2], bevel=0)
        if i % 2 == 0: n.box((.014, .03, .44), (0, .028, 0), "Iron", "steel", "iron_dark", bevel=0)
        n.cyl(.017, .045, (0, -.022, .277), n=6, tint="iron_dark", r=(90, 0, 0))
    belt(R, slat)
    for nm, x in (("Head", -XT), ("Tail", XT)):
        n = R.bone(nm, (x, AY, 0), Work=turn(TURNS)); n.cyl(R_ - TH / 2 - .012, .42, (x, AY, 0), n=8, tint="iron_dark", r=(90, 0, 0)); n.cyl(.026, .64, (x, AY, .02), n=8, tint="steel", r=(90, 0, 0))
        if nm == "Tail": n.ring(.10, .03, .022, (x, AY, .322), 14, tint="red", r=(90, 0, 0)); [n.box((.16, .022, .02), (x, AY, .322), "Iron", "steel", "red", r=(0, 0, a), bevel=0) for a in (0, 90)]
    # beacon turning on the discharge guard
    b = Vector((-.885, 1.09, .10)); B.cyl(.05, .03, b, n=10, tint="iron_dark")
    n = R.bone("Beacon", b, Work=lambda t: dict(rot=(0, 360 * 4 * t, 0)), Idle=lambda t: dict(rot=(0, 360 * t, 0)))
    n.cyl(.034, .065, b + Vector((0, .045, 0)), n=8, r2=.026, mat="Lamp", strip="glow", tint="glow"); n.box((.05, .055, .012), b + Vector((0, .045, .030)), "Iron", "steel", "brass", bevel=0)
    n.cyl(.036, .012, b + Vector((0, .083, 0)), n=8, tint="brass")
    cargo(R, z=.12, tints=("stone", "stone_warm", "slate_hi"), bright=1)
    Marker("Ore", (.97, TOP, 0)); Marker("Load", (-.97, TOP, 0)); Marker("Lamp", (-.885, 1.13, .16)); Marker("Lamp2", (.52, .16, .42))
    done("machine_conveyor2", lambda o: R.animate(o, dict(Idle=60, Work=120)))


# ---- tier 3 ----------------------------------------------------------------------------------------------
def tier3():
    """Armoured gallery: lit windows over a cleated belt, twin piston drives fed by a crystal core."""
    B = Node("Frame"); R = Rig(); m = .0095; ZF = .345
    # plinth
    B.box((1.94, .06, .78), (0, .03, 0), "Iron", "steel", "iron_dark", bevel=.014); B.box((1.88, .17, .68), (0, .135, 0), "Iron", "plate", "mint_dark", bevel=.02); B.box((1.998, .022, .70), (0, .226, 0), "Iron", "plate", "iron", bevel=0); B.box((2.0, .026, .03), (0, .226, .345), "Iron", "steel", "brass", bevel=0)
    for x in (-.80, -.40, .40, .80):
        B.box((.30, .10, .016), (x, .135, .345), "Iron", "plate", "mint", bevel=.006)
        for i in range(4): B.box((.045, .018, .012), (x - .09 + i * .06, .135, .354), "Crystal", "glow", "white", bevel=0)
    for x in (-.985, -.60, -.20, .20, .60, .985): B.box((.05 if abs(x) < .9 else .03, .19, .05), (x, .135, .345), "Iron", "steel", "brass", bevel=.006); rivets(B, (x, .08, .372), (x, .19, .372), 2, .010, "iron_dark")
    B.box((.30, .12, .03), (0, .135, .352), "Iron", "plate", "iron_dark", bevel=.01)
    for x in (-.09, 0, .09): gauge(B, (x, .137, .375), .038)
    # belt bearers through the open bay
    for s in (-1, 1): B.box((1.86, .07, .04), (0, AY, s * .225), "Iron", "steel", "iron_dark", bevel=0)
    for sx in (-1, 1):
        for z in (-.30, .27): B.box((.09, .34, .04), (sx * .85, .40, z), "Iron", "steel", "iron_dark", bevel=0)
    # gallery: back wall with light panels, front wall with three framed openings
    B.box((2.0, .46, .025), (0, .79, -.325), "Iron", "plate", "mint_dark", bevel=0)
    W = (-.56, 0, .56); hw, y0, y1, c = .205, .625, .935, .07
    for x in W:
        B.box((.36, .20, .012), (x, .82, -.306), "Lamp", "glow", "glow", bevel=0)
        for dx in (-.06, .06): B.box((.014, .21, .016), (x + dx, .82, -.298), "Iron", "steel", "brass", bevel=0)
    B.box((2.0, .075, .03), (0, .5875, ZF), "Timber", "plain", "mint", bevel=0, jitter=0); B.box((2.0, .085, .03), (0, .9775, ZF), "Timber", "plain", "mint", bevel=0, jitter=0)
    for a, b in ((-1, -.765), (-.355, -.205), (.205, .355), (.765, 1)): B.box((b - a, y1 - y0, .03), ((a + b) / 2, (y0 + y1) / 2, ZF), "Timber", "plain", "mint", bevel=0, jitter=0)
    for x in W:
        ring = [(hw - c, y0), (hw, y0 + c), (hw, y1 - c), (hw - c, y1), (c - hw, y1), (-hw, y1 - c), (-hw, y0 + c), (c - hw, y0)]
        for i in range(0, 8, 2): (ax, ay), (bx, by) = ring[i], ring[i + 1]; k = (hw if ax + bx > 0 else -hw, y1 if i in (2, 4) else y0); B.extrude([(ax, ay), k, (bx, by)] if i in (2, 6) and 0 else sorted([(ax, ay), k, (bx, by)], key=lambda p: math.atan2(p[1] - (ay + by + k[1]) / 3, p[0] - (ax + bx + k[0]) / 3)), .03, (x, 0, ZF), "Timber", "plain", "mint", bevel=0, jitter=0)
        for i in range(8): (ax, ay), (bx, by) = ring[i], ring[(i + 1) % 8]; B.beam((x + ax * 1.02, ay, ZF + .018), (x + bx * 1.02, by, ZF + .018), .030, .026, mat="Iron", strip="steel", tint="brass", bevel=.005)
        B.box((.014, y1 - y0, .012), (x, (y0 + y1) / 2, ZF + .012), "Iron", "steel", "brass", bevel=0)
        rivets(B, (x - .15, .972, ZF + .02), (x + .15, .972, ZF + .02), 5, .010)
    arch(B, -1, 1, .362, 1.015, 1.115, "mint", seg=8, t=.025, power=2.6)
    B.box((2.0, .022, .05), (0, 1.017, ZF + .008), "Iron", "steel", "brass", bevel=0); B.box((2.0, .022, .05), (0, .545, ZF + .006), "Iron", "steel", "brass", bevel=0)
    for x in (-.985, -.28, .28, .985):
        w = .03 if abs(x) > .9 else .05; arch(B, x - w / 2, x + w / 2, .378, 1.015, 1.132, "brass", t=.03, seg=8, strip="steel", power=2.6); B.box((w, .47, .03), (x, .785, ZF + .010), "Iron", "steel", "brass", bevel=.005); rivets(B, (x, .60, ZF + .03), (x, .96, ZF + .03), 4, .010, "iron_dark")
    # crystal core
    Z = .355; teal = ("aef6e6")
    B.cyl(.085, .05, (0, .262, Z - .02), n=12, tint="brass", bevel=.01); B.cyl(.085, .04, (0, .515, Z - .02), n=12, tint="brass", bevel=.01); B.box((.20, .30, .03), (0, .39, .24), "Iron", "plate", "iron_dark", bevel=0)
    for a in (40, 140, 220, 320): x, z = .072 * math.cos(math.radians(a)), .072 * math.sin(math.radians(a)); B.rod((x, .28, Z - .02 + z), (x, .50, Z - .02 + z), .008, 5, tint="brass")
    n = R.bone("Core", (0, .39, Z - .02), Work=lambda t: dict(rot=(0, 360 * 2 * t, 0), loc=(0, .010 * math.sin(TAU * 2 * t), 0)), Idle=lambda t: dict(rot=(0, 120 * t, 0), loc=(0, .006 * math.sin(TAU * t), 0)))
    n.lathe([(0, -.095), (.046, -.025), (.046, .03), (0, .095)], (0, .39, Z - .02), 6, "Crystal2", "glow", "white", smooth=False, caps=False)
    # twin drives, mirrored
    for sx, nm in ((-1, "A"), (1, "B")):
        H = Vector((sx * XT, AY)); P = H + Vector((-sx * .160, -.1192)) * 1.0; zg = .315; dg = math.degrees(math.atan2(P.y - H.y, P.x - H.x))
        rot_gear(R, "Gear" + nm, (H.x, H.y, zg), 14, 2.5, "brass", spokes=4, ph=mesh_phase(14, dg))
        n = rot_gear(R, "Crank" + nm, (P.x, P.y, zg), 7, -5, "steel", spokes=0, ph=mesh_phase(7, dg + 180, False)); n.cyl(.058, .022, (P.x, P.y, .352), n=12, tint="red", strip="plate", r=(90, 0, 0)); n.cyl(.011, .05, (P.x + .038, P.y, .372), n=6, tint="brass", r=(90, 0, 0))
        slider(R, "Drive" + nm, (P.x, P.y), .038, .17, -5, -sx, .17, .366)
        x0 = P.x - sx * .37; B.cyl(.050, .20, (sx * .215, P.y, .355), n=10, tint="copper", strip="plate", r=(0, 0, 90))
        for x in (.125, .19, .25, .312): B.cyl(.059, .016, (sx * x, P.y, .355), n=10, tint="brass", r=(0, 0, 90))
        B.box((.12, .12, .06), (sx * .215, .29, .325), "Iron", "steel", "iron_dark", bevel=0); pipe(B, [(sx * .27, P.y + .04, .34), (sx * .27, .50, .33), (sx * .08, .50, .33)], .014, "copper", sides=6)
        pipe(B, [(sx * .34, .262, .335), (sx * .93, .262, .335)], .020, "copper", sides=7)
        # relief valves on the crown
        v = Vector((sx * .56, 1.115, .05)); B.cyl(.050, .04, v, n=10, tint="iron_dark"); B.cyl(.022, .06, v + Vector((0, .04, 0)), n=8, tint="copper")
        n = R.bone("Cap" + nm, v + Vector((-.03, .075, 0)), Work=lambda t, k=(0 if sx < 0 else .5): dict(rot=(0, 0, 32 * max(0, math.sin(TAU * (2 * t + k))) ** 2))); n.cyl(.036, .014, v + Vector((0, .078, 0)), n=8, tint="brass")
        for i in range(2): pass
        puffs(R, "Puff" + nm, tuple(v + Vector((.01, .10, 0))), 2, .12, .18, .07 * sx, 2)
    for x in (-.28, .28): B.box((.10, .035, .16), (x, 1.135, .0), "Iron", "plate", "brass", bevel=.008)
    B.cyl(.022, .50, (0, 1.142, .0), n=8, tint="copper", strip="plate", r=(0, 0, 90))

    def slat(n, i):
        n.box((.101, TH * .7, .50), (0, 0, 0), "Timber", "plain", "slate_lo" if i % 2 else "slate_deep", bevel=0, axis=2)
        if i % 2 == 0: n.box((.022, .024, .50), (0, TH / 2 - .004, 0), "Iron", "steel", "brass", bevel=0)
        n.box((.055, TH, .022), (0, -.004, .262), "Iron", "steel", "brass" if i % 2 else "steel", bevel=0)
    belt(R, slat)
    for nm, x in (("Head", -XT), ("Tail", XT)):
        n = R.bone(nm, (x, AY, 0), Work=turn(TURNS)); n.cyl(R_ - TH / 2 - .012, .42, (x, AY, 0), n=12, tint="iron", r=(90, 0, 0)); n.cyl(.024, .62, (x, AY, .01), n=8, tint="steel", r=(90, 0, 0))
    cargo(R, z=.12, sizes=(.16, .13, .18, .12, .15, .14), tints=("stone_warm", "stone", "ore"), bright=1)
    Marker("Ore", (.97, TOP, 0)); Marker("Load", (-.97, TOP, 0)); Marker("Lamp", (0, .82, 0)); Marker("Lamp2", (0, .39, .45))
    done("machine_conveyor3", lambda o: R.animate(o, dict(Idle=60, Work=120)))


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in "123"]
    if len(want) == 1: start(610 + int(want[0]), HOT, ("4fe0c8", 1.8) if want[0] == "3" else None); globals()["tier" + want[0]]()
    else:
        for a in want or "123": subprocess.run([sys.executable, __file__, a], check=True)
