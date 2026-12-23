# Fresh air from a duct or fan: thin gusts run along curving paths and carry motes. Quiet on purpose, it runs all the time.
extends "res://art/runtime/fx/machine_base.gd"
# opts: dir (default +X; a duct facing the camera fans out to all sides), reach (metres, default 1.8), width (radius of the opening, default .18), power (default 1)

const SHADER := preload("res://art/runtime/fx/machine_air.gdshader")
var streams: MeshInstance3D
var motes: CPUParticles3D
var power := 1.0
var clock := 0.0
var bright := 1.0

func build() -> void:
	attack = 1.2; release = .9
	var m := ShaderMaterial.new(); m.shader = SHADER; streams = MeshInstance3D.new(); streams.mesh = _ribbons(7 if rich else 4, 18); streams.material_override = m
	streams.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; streams.custom_aabb = AABB(Vector3.ONE * -4, Vector3.ONE * 8); add_child(streams)
	motes = burst(16, 1.6, quad(Vector2.ONE * .085, sprite(Cell.CORE, true, {"power": 1.3})), {"once": false, "explosive": 0.0, "local": false, "drag": Vector2(.5, .9), "size": Vector2(.4, 1.0), "grow": curve([Vector2(0, 0), Vector2(.2, 1), Vector2(.6, .7), Vector2(1, 0)])})

func _ribbons(count: int, steps: int) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = 5
	for i in count:
		var pick := Vector2(r.randf(), r.randf()); var k := i * (steps + 1) * 2
		for s in steps + 1:
			for e in 2: st.set_color(Color((i + .5) / count, 0, 0)); st.set_uv(Vector2(float(s) / steps, e)); st.set_uv2(pick); st.add_vertex(Vector3.ZERO)
		for s in steps:
			for v in [0, 1, 2, 2, 1, 3]: st.add_index(k + s * 2 + v)
	return st.commit()

func tint() -> void:
	var c := Color("d8f1ff").lerp(glow_color(), .22); streams.material_override.set_shader_parameter("tint", c); motes.color_ramp = ramp([[0.0, Color(c, .8)], [.7, Color(c, .55)], [1.0, Color(c, 0)]])

func begin(opts: Dictionary) -> void:
	var dir := (opts.get("dir", Vector3.RIGHT) as Vector3).normalized(); var reach: float = opts.get("reach", 1.8); var width: float = opts.get("width", .18); power = opts.get("power", 1.0); clock = phase
	var facing := smoothstep(.6, .95, absf(dir.z)); var m: ShaderMaterial = streams.material_override
	for kv in [["dir", dir], ["reach", reach * lerpf(1.0, .5, facing)], ["width", width], ["fan", lerpf(.12, 1.0, facing)]]: m.set_shader_parameter(kv[0], kv[1])
	bright = lerpf(1.0, .65, facing); motes.direction = dir; motes.spread = lerpf(9.0, 55.0, facing); motes.emission_box_extents = Vector3.ONE * width * .7; motes.initial_velocity_min = reach * .5; motes.initial_velocity_max = reach * 1.05; motes.emitting = true

func tick(delta: float) -> void:
	var gust := drift(1.1); clock += delta * (.65 + .6 * gust) * power
	motes.gravity = Vector3(0, .5 * (drift(2.3) - .5), 0); streams.material_override.set_shader_parameter("clock", clock); streams.material_override.set_shader_parameter("gain", level * power * bright * (.5 + .45 * gust))
