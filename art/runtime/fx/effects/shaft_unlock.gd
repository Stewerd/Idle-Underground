# A new depth opens: rock slabs close the shaft, light creeps through their joints, a blow breaks them apart, light and dust roll out, glints sweep the ore.
# Origin is the shaft floor centre (0, -4, 0). Switch the room first, then play; the wall covers the room from the first frame.
extends "res://art/runtime/fx/effect.gd"

signal revealed                                # the slabs break: start music, shake, "Discover" clip here

const Cards := preload("res://art/runtime/fx/crystal_cards.gd")
const BARRIER := preload("res://art/runtime/fx_barrier.glb")
const SLAB := preload("res://art/runtime/fx/shaft_unlock.gdshader")
const STONE := preload("res://art/runtime/textures/rock_albedo.png")
const BLOW := 1.35                             # seconds until the slabs break
const CENTER := Vector3(0, 2, 1.4)             # where the blow lands
# Per depth: gravity, upward kick, sideways kick, kick toward the camera, turning speed, mote rise, glint size.
# Coal, iron and gold crash down; silver and copper scatter; the Ancient slabs part like doors; the Sealed ones lose their weight.
const STYLE := [
	[8.0, .7, 1.5, 2.2, 2.6, .25, 1.0], [9.5, .8, 1.3, 2.0, 2.4, .75, .8], [8.0, .9, 1.8, 2.4, 3.0, .22, 1.0], [10.5, .7, 1.2, 1.8, 2.0, .45, .9],
	[7.5, .9, 2.1, 2.6, 3.2, -.12, 1.2], [9.0, .8, 1.7, 2.2, 2.6, -.22, 1.35], [2.6, .15, 3.6, 1.4, .9, .30, 1.0], [-1.4, .5, 1.1, 1.6, 1.7, .55, 1.2]]
static var merged: ArrayMesh
static var centers: PackedVector4Array

var wall: MeshInstance3D
var skin: ShaderMaterial
var place: PackedVector4Array
var spin: PackedVector4Array
var speed: PackedVector3Array
var axis: PackedVector3Array
var delay: PackedFloat32Array
var rays: Cards
var glints: Cards
var ray_dir: PackedVector3Array
var glint_at: PackedVector3Array
var trickle: CPUParticles3D
var dust: CPUParticles3D
var grit: CPUParticles3D
var motes: CPUParticles3D
var flash: MeshInstance3D
var flood: MeshInstance3D
var ring: MeshInstance3D
var rubble: Chunks
var lamp: OmniLight3D
var broken := false
var hot := Color.WHITE
var pale := Color.WHITE

static func merge() -> void:
	var s := BARRIER.instantiate(); var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var id := PackedVector2Array(); var ix := PackedInt32Array()
	for m: MeshInstance3D in s.find_children("Slab*", "MeshInstance3D", true, false):
		var a := m.mesh.surface_get_arrays(0); var first := v.size(); var who := Vector2(centers.size(), 0)
		v.append_array(a[Mesh.ARRAY_VERTEX]); n.append_array(a[Mesh.ARRAY_NORMAL]); c.append_array(a[Mesh.ARRAY_COLOR]); uv.append_array(a[Mesh.ARRAY_TEX_UV])
		for i in v.size() - first: id.append(who)
		for i in a[Mesh.ARRAY_INDEX]: ix.append(first + i)
		centers.append(Vector4(m.position.x, m.position.y, m.position.z, 1))
	s.free(); var all := []; all.resize(Mesh.ARRAY_MAX)
	all[Mesh.ARRAY_VERTEX] = v; all[Mesh.ARRAY_NORMAL] = n; all[Mesh.ARRAY_COLOR] = c; all[Mesh.ARRAY_TEX_UV] = uv; all[Mesh.ARRAY_TEX_UV2] = id; all[Mesh.ARRAY_INDEX] = ix
	merged = ArrayMesh.new(); merged.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all)

func build() -> void:
	length = 4.0
	if merged == null: merge()
	skin = ShaderMaterial.new(); skin.shader = SLAB; skin.set_shader_parameter("stone", STONE); skin.set_shader_parameter("noise", NOISE); skin.set_shader_parameter("rest", centers); skin.set_shader_parameter("blow", CENTER)
	wall = MeshInstance3D.new(); wall.mesh = merged; wall.material_override = skin; wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; wall.custom_aabb = AABB(Vector3(-9, -5, -1), Vector3(18, 12, 9)); add_child(wall)
	place = centers.duplicate(); spin = centers.duplicate(); speed.resize(centers.size()); axis.resize(centers.size()); delay.resize(centers.size())
	rays = Cards.new(); rays.prepare(11, Vector2(.5, 1), sprite(Cell.RAY, true, {"mode": 1, "power": 1.5})); add_child(rays)
	for i in 11: ray_dir.append(Vector3.RIGHT.rotated(Vector3.BACK, TAU * (i + .35 * sin(i * 2.4)) / 11.0))
	glints = Cards.new(); glints.prepare(20, Vector2.ONE, sprite(Cell.GLINT, true, {"power": 2.4})); add_child(glints)
	var r := RandomNumberGenerator.new(); r.seed = 5
	for i in 20: glint_at.append(Vector3(r.randf_range(-4.4, 2.2), r.randf_range(.5, 3.0), .9) if i < 5 else Vector3(2.75 + 1.7 * (i - 5) / 14.0, r.randf_range(.35, 2.3 - .5 * absf(i - 12) / 7.0), 1.15))
	trickle = burst(34, .95, quad(Vector2.ONE * .075, sprite(Cell.CHIP, false)), {"box": Vector3(4.6, 1.7, .03), "dir": Vector3(0, -1, .4), "spread": 20.0, "speed": Vector2(.1, .5), "gravity": Vector3(0, -5, 0), "explosive": .15, "spin": 300.0, "size": Vector2(.4, 1.1)})
	trickle.position = Vector3(0, 2.1, 1.85)
	dust = burst(24, 1.3, quad(Vector2.ONE * 1.5, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("7a6d86")})), {"box": Vector3(4.6, .55, .15), "dir": Vector3(0, .15, 1), "spread": 35.0,
		"speed": Vector2(.4, 1.5), "gravity": Vector3(0, .1, 0), "drag": Vector2(1.2, 2.0), "size": Vector2(.55, 1.1), "grow": curve([Vector2(0, .6), Vector2(.3, 1.0), Vector2(1, 1.35)]), "spin": 30.0, "explosive": .9})
	dust.position = Vector3(0, .55, 1.95); dust.radial_accel_min = .6; dust.radial_accel_max = 2.0
	grit = burst(34, .9, quad(Vector2(.045, .30), sprite(Cell.STREAK, true, {"mode": 1, "power": 2.2})), {"box": Vector3(1.6, 1.0, .1), "dir": Vector3(0, .25, .5), "spread": 90.0, "speed": Vector2(2.5, 7.0), "gravity": Vector3(0, -5, 0), "drag": Vector2(1, 3), "streak": true, "size": Vector2(.4, 1.0)})
	grit.position = Vector3(0, 2, 1.9)
	motes = burst(42, 2.3, quad(Vector2.ONE * .17, sprite(Cell.CORE, true, {"power": 1.6})), {"box": Vector3(4.5, 1.5, .5), "dir": Vector3.UP, "spread": 60.0, "speed": Vector2(.05, .3), "gravity": Vector3.ZERO, "size": Vector2(.35, 1.0), "explosive": .75})
	motes.position = Vector3(0, 1.8, .9)
	flash = card(Vector2.ONE * 3.8, sprite(Cell.STAR, true, {"power": 2.6}), Vector3(0, 2, 2.4))
	flood = card(Vector2.ONE * 4.0, sprite(Cell.DOT, true, {"power": 1.6}), Vector3(0, 2, 2.2))
	ring = card(Vector2.ONE * 4.0, sprite(Cell.RING_THIN, true, {"power": 1.4}), Vector3(0, 2, 2.3))
	rubble = chunks(["Rock1", "Rock3"], 26)
	lamp = light(Color.WHITE, 6.5, Vector3(0, 2.0, 1.0))

func tint() -> void:
	hot = glow_color().srgb_to_linear(); pale = shine_color().srgb_to_linear()
	var rock := rock_color().srgb_to_linear() * .85; var g := glow_color(); var d := dust_color()
	skin.set_shader_parameter("rock", Vector3(rock.r, rock.g, rock.b)); skin.set_shader_parameter("glow", Vector3(hot.r, hot.g, hot.b))
	trickle.color_ramp = ramp([[0.0, Color(d, 0)], [.1, d], [.8, rock_color()], [1.0, Color(rock_color(), 0)]])
	dust.color_ramp = ramp([[0.0, Color(d.lerp(g, .55).lightened(.25), 0)], [.07, Color(d.lerp(g, .45).lightened(.2), .62)], [.4, Color(d, .40)], [1.0, Color(d.lerp(rock_color(), .4), 0)]])
	grit.color_ramp = ramp([[0.0, spark_color().lightened(.5)], [.3, spark_color()], [1.0, Color(g, 0)]])
	motes.color_ramp = ramp([[0.0, Color(g, 0)], [.15, g.lightened(.4)], [.55, Color(g, .8)], [1.0, Color(spark_color(), 0)]])
	motes.gravity = Vector3(0, STYLE[depth][5], 0)
	if lamp: lamp.light_color = g

func begin(_opts: Dictionary) -> void:
	broken = false; var r := RandomNumberGenerator.new(); r.seed = 11 + depth; var s: Array = STYLE[depth]
	for i in centers.size():
		var out := Vector3(centers[i].x, centers[i].y, 0) - Vector3(0, 2, 0); var far := out.length(); out = out.normalized() if far > .3 else Vector3(.3, .2, 0)
		if depth == 6: out = Vector3(signf(centers[i].x + .01), 0, 0)
		speed[i] = Vector3(out.x * s[2] * r.randf_range(.7, 1.3), s[1] * r.randf_range(.6, 1.4) + minf(out.y, .0) * .7, s[3] * r.randf_range(.7, 1.4))
		axis[i] = Vector3(r.randf_range(.4, 1.0), r.randf_range(-.6, .6), -out.x * .8).normalized() * s[4] * r.randf_range(.7, 1.35); delay[i] = far * .035
		place[i] = centers[i]; spin[i] = Vector4(0, 0, 0, 1)
	wall.show(); rays.clear(); glints.clear(); rubble.hide(); rubble.set_process(false)
	for b in [dust, grit, motes]: b.restart(); b.emitting = false; b.hide()
	trickle.show(); trickle.restart(); tick(0.0)

func tick(_delta: float) -> void:
	var u := time - BLOW
	if u >= 0 and not broken: _break()
	# Light: two heartbeats while it creeps outward, a held breath, the blow.
	var beat := exp(-pow((time - .38) * 7.0, 2)) + exp(-pow((time - .82) * 7.0, 2)); var hold := 1.0 - .55 * pulse(1.08, BLOW, .12, .05)
	var heat := (.25 + .75 * span(.05, 1.1) + .8 * beat) * hold if u < 0 else 2.4 * pow(1.0 - span(BLOW, BLOW + .5), 2)
	skin.set_shader_parameter("heat", heat); skin.set_shader_parameter("reach", 6.6 * smoothstep(0.0, 1.15, time) + (6.0 if u >= 0 else 0.0)); skin.set_shader_parameter("flood", 0.0 if u < 0 else 1.6 * pow(1.0 - span(BLOW, BLOW + 1.0), 1.5))
	if u < 1.3: _slabs(u)
	elif wall.visible: wall.hide()
	# Shafts of light through the joints: thin before the blow, flung wide by it.
	var lean := span(.55, 1.1) * hold; var fling := ease_out(span(BLOW, BLOW + .4)); var gone := 1.0 - span(BLOW + .04, BLOW + .40)
	for i in ray_dir.size():
		var own := .65 + .35 * sin(i * 1.9 + time * 5.0); var d := ray_dir[i]
		rays.ray(i, Vector3(0, 2, 2.05) + d * (.30 + .5 * (i % 3) * (1.0 - fling) + .3 * fling), d, hot.lerp(pale, .25), (.42 * lean * own) if u < 0 else .75 * own * gone, .7 + 1.5 * fling, (.5 + 1.0 * lean) * own + 2.0 * fling)
	fade(flash, shine_color(), 0.0 if u < 0 else 1.0 - span(BLOW, BLOW + .20), .5 + .55 * ease_out(span(BLOW, BLOW + .20)), .2)
	fade(flood, glow_color(), .12 * span(.5, 1.1) * hold * (.8 + .5 * beat) if u < 0 else 1.0 - span(BLOW + .04, BLOW + .48), .35 + .25 * lean + .45 * fling)
	fade(ring, glow_color().lightened(.3), 0.0 if u < 0 else .8 * (1.0 - span(BLOW, BLOW + .42)), .15 + 1.0 * ease_out(span(BLOW, BLOW + .42)))
	glow(lamp, 0.0 if u < 0 else 6.5 * pow(1.0 - span(BLOW + .1, BLOW + 1.8), 2) + .9 * pulse(BLOW + .5, 3.8, .5, 1.0))
	# A last glint runs over the room and up the ore.
	glints.visible = u > .8; rays.visible = u < .45
	for i in glint_at.size():
		var at := BLOW + .85 + 1.0 * (glint_at[i].x + 4.5) / 9.0 + (.09 * glint_at[i].y if i >= 5 else 0.0); var p := pulse(at, at + .55, .10, .42) if time > at else 0.0
		glints.put(i, glint_at[i], pale, p, (.30 + .10 * (i * 7 % 5)) * STYLE[depth][6] * (.6 + .4 * p) * (2.1 if i >= 5 else 1.2), .5 * (time - at))

func _break() -> void:
	broken = true; trickle.hide(); var s: Array = STYLE[depth]
	for b in [dust, grit, motes]: b.show(); b.restart()
	rubble.launch({"at": Vector3(0, 1.9, 1.9), "box": Vector3(4.2, 1.5, .1), "dir": Vector3(0, .5, .6), "spread": .8, "speed": Vector2(1.0, 3.2), "size": Vector2(.10, .34), "floor": .02, "life": .55, "bounce": .3, "gravity": maxf(1.0, s[0]),
		"colors": [rock_color(), rock_color().darkened(.25), rock_color().lerp(glow_color(), .25)], "seed": 3})
	revealed.emit()

func _slabs(u: float) -> void:
	var g: float = STYLE[depth][0]; var shake := .004 + .012 * span(.3, 1.1) + .02 * exp(-pow((time - .82) * 9.0, 2))
	for i in centers.size():
		var c := centers[i]; var t := u - delay[i]
		if t < 0:     # trembling; pressed back just before the blow, then pushed out by it
			var push := -.05 * pulse(1.12, BLOW, .12, .02) + (.10 * span(BLOW, BLOW + .1) if u >= 0 else 0.0)
			place[i] = Vector4(c.x + sin(time * 71.0 + i * 1.7) * shake * .5, c.y + sin(time * 83.0 + i * 2.9) * shake * .5, c.z + push * (1.0 - .12 * absf(c.x)), 1); spin[i] = Vector4(0, 0, 0, 1)
		else:
			var p := t + .10 * (1.0 - exp(-t * 18.0))      # thrown hard, then slowed by the air
			var v := speed[i]; var w := axis[i].length() * t; var q := axis[i].normalized() * sin(w * .5); var k := 1.0 - smoothstep(.25, .88, t)
			place[i] = Vector4(c.x + v.x * p, c.y + v.y * p - .5 * g * t * t, c.z + .1 + v.z * p, k); spin[i] = Vector4(q.x, q.y, q.z, cos(w * .5))
	skin.set_shader_parameter("place", place); skin.set_shader_parameter("spin", spin)
