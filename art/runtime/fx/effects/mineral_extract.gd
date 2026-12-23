# Ore comes free: a glint runs up the seam, 3 to 6 pieces of this depth's mineral pop out, hang and catch the light one by one, then drop, bounce and shrink.
extends "res://art/runtime/fx/effect.gd"
# opts: count (3..6, default 5), floor (y of the ground below the point, default -.87)

const PIECES := preload("res://art/runtime/fx_pieces.glb")
const MOST := 6
const POP := .30                   # when the seam lets go
# Per depth: hang seconds, gravity, bounce, spin, size. Coal and metal are heavy, crystals float.
const FEEL := [[.42, 9.0, .36, 3.0, .26], [.30, 11.0, .22, 2.2, .27], [.40, 10.0, .34, 3.0, .26], [.32, 12.0, .28, 2.4, .26], [.52, 7.5, .48, 3.4, .30], [.50, 10.5, .30, 2.2, .26], [.58, 8.0, .34, 1.8, .28], [.72, 6.0, .52, 2.6, .30]]
var ore: MultiMesh
var twinkle: MultiMesh
var halos: MultiMesh
var dust: CPUParticles3D
var motes: CPUParticles3D
var seam: MeshInstance3D
var runner: MeshInstance3D
var flash: MeshInstance3D
var lamp: OmniLight3D
var count := 5
var ground := -.87
var at := PackedVector3Array()
var vel := PackedVector3Array()
var home := PackedVector3Array()
var angle := PackedFloat32Array()

static func pieces() -> Dictionary:
	var out := {}; var s := PIECES.instantiate()
	for m in s.find_children("*", "MeshInstance3D", true, false): out[String(m.name)] = m.mesh
	s.free(); return out

func swarm(mesh: Mesh, n: int, custom := false) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = custom; mm.mesh = mesh; mm.instance_count = n
	mm.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8)); var node := MultiMeshInstance3D.new(); node.multimesh = mm; node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(node); return mm

var library := {}
func build() -> void:
	length = 2.3; library = pieces(); ore = swarm(library.Piece0, MOST)
	halos = swarm(quad(Vector2.ONE, sprite(Cell.DOT, true, {"power": 1.2})), MOST)          # soft light behind each piece, so it reads against dark rock
	twinkle = swarm(quad(Vector2.ONE * .62, sprite(Cell.GLINT, true, {"power": 2.6})), MOST, true)
	at.resize(MOST); vel.resize(MOST); home.resize(MOST); angle.resize(MOST)
	dust = burst(8, .9, quad(Vector2.ONE * .42, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("8a7d8c")})), {"box": Vector3(.14, .25, .05), "dir": Vector3(-.5, .7, .3), "spread": 60.0,
		"speed": Vector2(.3, 1.0), "gravity": Vector3(0, -.15, 0), "drag": Vector2(1.2, 2.0), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .35), Vector2(.3, .9), Vector2(1, 1.3)]), "spin": 40.0})
	motes = burst(16, 1.2, quad(Vector2.ONE * .085, sprite(Cell.CORE, true, {"power": 2.0})), {"box": Vector3(.15, .25, .08), "dir": Vector3(-.2, 1, .3), "spread": 55.0, "speed": Vector2(.5, 2.0),
		"drag": Vector2(1.0, 2.0), "size": Vector2(.4, 1.0), "grow": curve([Vector2(0, .3), Vector2(.1, 1), Vector2(.6, .7), Vector2(1, 0)])})
	seam = card(Vector2(.16, 1.15), sprite(Cell.STREAK, true, {"power": 2.0}), Vector3(-.05, 0, .22)); runner = card(Vector2.ONE * .8, sprite(Cell.GLINT, true, {"power": 3.0}))
	flash = card(Vector2.ONE * 1.5, sprite(Cell.STAR, true, {"power": 2.0}), Vector3(-.05, .05, .25)); lamp = light(Color.WHITE, 2.8, Vector3(-.1, .3, .7))

func tint() -> void:
	ore.mesh = library["Piece%d" % depth]
	var d := dust_color(); dust.color_ramp = ramp([[0.0, Color(d, 0)], [.1, Color(d, .8)], [.5, Color(d, .5)], [1.0, Color(d, 0)]])
	var g := glow_color(); motes.color_ramp = ramp([[0.0, shine_color().lerp(g, .4)], [.4, g], [1.0, Color(g, 0)]])
	motes.gravity = Vector3(0, .5 if depth in [1, 6, 7] else -2.5, 0)          # embers and old magic rise, metal dust falls
	if lamp: lamp.light_color = g

func begin(opts: Dictionary) -> void:
	count = clampi(opts.get("count", 5), 3, MOST); ground = opts.get("floor", -.87); dust.emitting = false; motes.emitting = false
	for i in MOST:
		var f := (i + .5) / count; var a := lerpf(2.45, .35, f); var far := .54 + (.14 if i % 2 else 0.0)
		home[i] = Vector3(cos(a) * far * 1.1 + .02, sin(a) * far * .9 + .24, .52 + (.12 if i % 2 else 0.0)); at[i] = _seam(f); vel[i] = Vector3(cos(a) * .5 - .15, .5, .25); angle[i] = randf() * TAU
		ore.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * .0001), at[i])); ore.set_instance_color(i, Color.WHITE * randf_range(.92, 1.1))
		for mm in [twinkle, halos]: mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * .0001), at[i]))

func _seam(f: float) -> Vector3: return Vector3(lerpf(-.24, .16, f), lerpf(-.42, .42, f), .16)

func tick(delta: float) -> void:
	if time >= POP and time - delta < POP: dust.restart(); motes.restart()
	var shine := shine_color().lerp(Color("fff4ea"), .6); var run := span(0, POP); var s: Array = FEEL[depth]
	fade(seam, glow_color(), pulse(0, POP + .22, .16, .2), .35 + .65 * run, -.44)
	runner.position = _seam(run) + Vector3(0, 0, .1); fade(runner, shine, pulse(0, POP + .04, .06, .05), .55 + .45 * sin(run * PI), run * 1.2)
	fade(flash, glow_color().lerp(shine, .5), 1.0 - span(POP, POP + .16) if time >= POP else 0.0, .7 + .4 * span(POP, POP + .16), .3)
	glow(lamp, 1.0 * run if time < POP else 2.6 * pow(1.0 - span(POP, POP + .9), 2))
	var c := shine.srgb_to_linear(); var h := glow_color().lerp(ore_color(), .4 if depth > 1 else 0.0).srgb_to_linear()
	for i in count:
		var born := POP + i * .045; var drop: float = born + .30 + s[0] + i * .05; var size: float = s[4] * (1.0 if i % 2 else .82)
		if time < born: continue
		if time < drop:
			var u := ease_back(span(born, born + .30)); at[i] = _seam((i + .5) / count).lerp(home[i], u) + Vector3(0, .025 * sin((time - born) * 6.0), 0); angle[i] += delta * lerpf(s[3] * 4.0, s[3], minf(u, 1.0))
		else:
			vel[i].y -= s[1] * delta; at[i] += vel[i] * delta; angle[i] += delta * (s[3] * 1.6 if vel[i].length() > .4 else 0.0)
			if at[i].y < ground + size * .36:
				at[i].y = ground + size * .36; vel[i] = Vector3(vel[i].x * .6, -vel[i].y * s[2] if vel[i].y < -.6 else 0.0, vel[i].z * .6)
		size *= minf(1.0, .3 + 3.5 * span(born, born + .2)) * (1.0 - ease_in(span(length - .4 + i * .02, length - .08 + i * .01)))
		ore.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(.35 * sin(angle[i]), angle[i], .5 * cos(angle[i] * .7))).scaled(Vector3.ONE * maxf(size, .0001)), at[i]))
		h.a = .34 * minf(1.0, (time - born) * 5.0) * (1.0 - .75 * span(drop, drop + .35)); halos.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(size * 2.5, .0001)), at[i] - Vector3(0, 0, .16))); halos.set_instance_color(i, h)
		var g := sin(PI * span(born + .16 + i * .05, born + .46 + i * .05))
		twinkle.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(g * (1.1 if i % 2 else .8), .0001)), at[i] + Vector3(.04, .05, .2)))
		c.a = g; twinkle.set_instance_color(i, c); twinkle.set_instance_custom_data(i, Color((time - born) * 1.6, 0, 0, 0))
