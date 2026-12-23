# A machine becomes the next tier: dust kicks out, riveting sparks race round its outline, a blueprint curtain of light climbs and covers it,
# the model changes behind it, the curtain lifts off, then flash, steam and settling glints. Origin: floor centre of the machine.
extends "res://art/runtime/fx/effect.gd"
# opts: size (Vector2 width and height in metres, default 2 x 2.2), color (default the depth's glow), z (front of the machine, default .7)
## The curtain hides the whole machine now: change the model. Always fires exactly once per play, also when stopped early.
signal swap

const SHADER := preload("res://art/runtime/fx/upgrade_machine.gdshader")
const TRACE := .72          # both spark runners meet at the top
const COVERED := 1.22       # curtain has reached the top
var dust: Array[CPUParticles3D] = []
var rivets: Array[CPUParticles3D] = []
var heads: Array[MeshInstance3D] = []
var spray: CPUParticles3D
var steam: CPUParticles3D
var glints: CPUParticles3D
var outline: MeshInstance3D
var curtain: MeshInstance3D
var star: MeshInstance3D
var ring: MeshInstance3D
var lamp: OmniLight3D
var size := Vector2(2, 2.2)
var front := .7
var color := Color.WHITE
var swapped := true
var ended := false

func build() -> void:
	length = 2.6
	var smoke := quad(Vector2.ONE * .55, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("8a7d8c")})); var streaks := quad(Vector2(.03, .2), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 2.6}))
	for s in [-1, 1]:
		dust.append(burst(10, 1.1, smoke, {"dir": Vector3(s, .28, .2), "spread": 22.0, "speed": Vector2(.7, 2.4), "gravity": Vector3(0, .1, 0), "drag": Vector2(1.8, 2.8), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .3), Vector2(.25, .9), Vector2(1, 1.3)]), "spin": 45.0, "explosive": .85}))
		rivets.append(burst(20, .45, streaks, {"once": false, "explosive": 0.0, "local": false, "streak": true, "dir": Vector3(s, .4, .4), "spread": 60.0, "speed": Vector2(.8, 2.6), "gravity": Vector3(0, -7, 0), "size": Vector2(.4, 1.0), "box": Vector3.ONE * .02}))
		heads.append(card(Vector2.ONE * .7, sprite(Cell.GLINT, true, {"power": 2.6})))
	spray = burst(26, .75, streaks, {"streak": true, "dir": Vector3(0, 1, .2), "spread": 75.0, "speed": Vector2(1.6, 4.4), "gravity": Vector3(0, -6, 0), "drag": Vector2(.6, 1.4), "size": Vector2(.5, 1.3)})
	steam = burst(18, 1.15, quad(Vector2.ONE * .6, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": .8, "shade": Color("b4c6e2")})), {"dir": Vector3(0, 1, .1), "spread": 32.0, "speed": Vector2(.7, 2.3), "gravity": Vector3(0, .25, 0), "drag": Vector2(1.6, 2.4), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .25), Vector2(.25, .8), Vector2(1, 1.35)]), "spin": 40.0, "explosive": .8})
	glints = burst(12, .75, quad(Vector2.ONE * .36, sprite(Cell.GLINT, true, {"power": 1.9})), {"spread": 180.0, "speed": Vector2(.02, .1), "gravity": Vector3(0, -.12, 0), "explosive": .45, "size": Vector2(.35, 1.0), "grow": curve([Vector2(0, 0), Vector2(.2, 1), Vector2(.4, .25), Vector2(.62, .85), Vector2(1, 0)])})
	outline = _panel(1, 2.0); curtain = _panel(0, 1.0); outline.mesh = _loop()
	star = card(Vector2.ONE * 2.6, sprite(Cell.STAR, true, {"power": 2.0})); ring = card(Vector2.ONE * 3.0, sprite(Cell.RING_THIN, true, {"power": 1.5})); lamp = light(Color.WHITE, 4.0)

func _panel(part: int, power: float) -> MeshInstance3D:
	var m := ShaderMaterial.new(); m.shader = SHADER; m.set_shader_parameter("part", part); m.set_shader_parameter("noise", NOISE); m.set_shader_parameter("power", power)
	return card(Vector2.ONE, m)

# Two mirrored ribbons from the middle of the base, up the sides, to the middle of the top, in a unit square standing on y 0. UV.x is the way run so far.
func _loop() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-1.0, 1.0]:
		for i in 49:
			var at := _way(i / 48.0, s); var along := (_way(minf(i / 48.0 + .01, 1), s) - _way(maxf(i / 48.0 - .01, 0), s)).normalized(); var wide := Vector3(-along.y, along.x, 0) * .02
			var a := at - wide; var b := at + wide
			st.set_uv(Vector2(i / 48.0, 0)); st.add_vertex(a); st.set_uv(Vector2(i / 48.0, 1)); st.add_vertex(b)
		var k := 0 if s < 0 else 98
		for i in 48:
			for v in [0, 1, 2, 2, 1, 3]: st.add_index(k + i * 2 + v)
	return st.commit()

func _way(t: float, s: float) -> Vector3:
	const R := .1; var d := t
	if d < .2: return Vector3(s * d / .2 * (.5 - R), 0, 0)
	if d < .26: var a := (d - .2) / .06 * PI / 2; return Vector3(s * (.5 - R + R * sin(a)), R - R * cos(a), 0)
	if d < .74: return Vector3(s * .5, R + (d - .26) / .48 * (1.0 - 2 * R), 0)
	if d < .8: var a := (d - .74) / .06 * PI / 2; return Vector3(s * (.5 - R + R * cos(a)), 1.0 - R + R * sin(a), 0)
	return Vector3(s * (1.0 - (d - .8) / .2) * (.5 - R), 1.0, 0)

func tint() -> void:
	var d := dust_color(); for p in dust: p.color_ramp = ramp([[0.0, Color(d, 0)], [.06, Color(d, .9)], [.45, Color(d, .65)], [1.0, Color(d, 0)]])
	steam.color_ramp = ramp([[0.0, Color(Color("f4f8ff"), 0)], [.06, Color(Color("f4f8ff"), .85)], [.45, Color(Color("f4f8ff"), .6)], [1.0, Color(Color("f4f8ff"), 0)]])

func begin(opts: Dictionary) -> void:
	_change()     # refired before the swap: the earlier one still has to happen
	size = opts.get("size", Vector2(2, 2.2)); color = opts.get("color", glow_color()); front = opts.get("z", .7); swapped = false; ended = false; var pale := color.lerp(Color.WHITE, .65)
	for i in 2:
		dust[i].position = Vector3((i * 2 - 1) * size.x * .3, .1, front * .7); dust[i].emission_box_extents = Vector3(size.x * .2, .05, .15); dust[i].restart()
		rivets[i].restart(); rivets[i].emitting = false; rivets[i].color_ramp = ramp([[0.0, Color("fff4d8")], [.4, color], [1.0, Color(color, 0)]])
	for p in [spray, steam, glints]: p.restart(); p.emitting = false
	spray.color_ramp = ramp([[0.0, Color("fff4d8")], [.4, color], [1.0, Color(color, 0)]]); spray.position = Vector3(0, size.y * .9, front); spray.emission_box_extents = Vector3(size.x * .4, .05, .05)
	steam.position = Vector3(0, size.y * .92, 0); steam.emission_box_extents = Vector3(size.x * .38, .05, .1); glints.color_ramp = ramp([[0.0, pale], [1.0, Color(pale, 0)]]); glints.position = Vector3(0, size.y * .55, front); glints.emission_box_extents = Vector3(size.x * .48, size.y * .42, .05)
	outline.position = Vector3(0, .03, front); outline.scale = Vector3(size.x * 1.08, size.y * 1.03, 1); curtain.position = Vector3(0, size.y * .55, front + .02); curtain.scale = Vector3(size.x * 1.34, size.y * 1.2, 1)
	for m in [outline.material_override, curtain.material_override]: m.set_shader_parameter("tint", color); m.set_shader_parameter("pale", pale)
	curtain.material_override.set_shader_parameter("size", Vector2(size.x * 1.34, size.y * 1.2))
	var cam := get_viewport().get_camera_3d(); var ahead := cam.global_basis.z * 1.5 if cam else Vector3(0, 0, front)      # in front of the floor edge
	star.position = Vector3(0, size.y * .5, 0) + ahead; ring.position = star.position
	if lamp: lamp.light_color = color; lamp.position = Vector3(0, size.y * .5, front + .5)

func stop() -> void:
	if playing: _change()
	super()

func _change() -> void:
	if not swapped: swapped = true; swap.emit()

func tick(_delta: float) -> void:
	var run := span(.1, TRACE); run = run * run * (3.0 - 2.0 * run); var run_on := time > .08 and time < TRACE
	for i in 2:
		var w := _way(run, i * 2 - 1); var at := Vector3(w.x * size.x * 1.08, w.y * size.y * 1.03 + .03, front + .03); rivets[i].position = at; rivets[i].emitting = run_on; heads[i].position = at
		fade(heads[i], color.lerp(Color.WHITE, .5), pulse(.08, TRACE + .1, .06, .12), .7 + .3 * sin(time * 70.0 + i), time * 6.0)
	var om: ShaderMaterial = outline.material_override; om.set_shader_parameter("hi", run * 1.02); om.set_shader_parameter("cover", 1.0 - span(TRACE + .1, COVERED)); outline.visible = time < COVERED
	var up := span(TRACE - .04, COVERED - .05); var off := span(COVERED + .05, 1.7); var cm: ShaderMaterial = curtain.material_override
	cm.set_shader_parameter("clock", time); cm.set_shader_parameter("hi", 1.06 * (up * up * (3.0 - 2.0 * up))); cm.set_shader_parameter("lo", 1.1 * off * off - .03); cm.set_shader_parameter("cover", span(COVERED - .2, COVERED - .04)); curtain.visible = up > 0.0 and off < 1.0
	if time >= COVERED: _change()
	if time >= 1.62 and not ended: ended = true; spray.restart(); steam.restart(); glints.restart()
	fade(star, color.lerp(Color.WHITE, .4), 1.0 - span(1.62, 1.84) if time >= 1.6 else 0.0, size.y * .3 + .5 * span(1.62, 1.84), .3)
	fade(ring, color, .8 * (1.0 - span(1.64, 2.0)) if time >= 1.62 else 0.0, size.y * .45 * (.3 + .8 * ease_out(span(1.62, 2.0))))
	glow(lamp, 1.5 * up * (1.0 - off) + (3.2 * pow(1.0 - span(1.62, 2.1), 2) if time >= 1.62 else 0.0))
