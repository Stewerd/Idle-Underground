# A whole deposit or boulder gives way. Glowing cracks race over it while grit trickles (0 to .3 s), then it bursts: big pieces toward the camera and left,
# small ones after, a dust wave along the floor, settling grit and lit motes. Remove or swap the deposit model at BURST seconds, behind the flash.
extends "res://art/runtime/fx/effect.gd"
# opts: floor (y of the ground below the point, default -.9), power (.7 boulder .. 1.2 whole deposit, default 1), dir (-1 bursts left (default), 1 right)

const Stone := preload("res://art/runtime/fx/effects/rock_break.gd")
const CRACK := preload("res://art/runtime/fx/rock_shatter_crack.gdshader")
const BURST := .32

var cracks: MeshInstance3D
var big: Chunks
var small: Chunks
var lumps: Chunks
var shards: Chunks
var trickle: CPUParticles3D
var dust: CPUParticles3D
var wave: CPUParticles3D
var grit: CPUParticles3D
var motes: CPUParticles3D
var flash: MeshInstance3D
var core: MeshInstance3D
var lamp: OmniLight3D
var glass: StandardMaterial3D
var stage := 0
var k := 1.0
var ground := -.9
var side := -1.0

func build() -> void:
	length = 2.9
	var m := ShaderMaterial.new(); m.shader = CRACK; cracks = MeshInstance3D.new(); cracks.mesh = crack_mesh(); cracks.material_override = m
	cracks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(cracks)
	big = chunks(["Rock1", "Rock2"], 9); small = chunks(["Rock3"], 20); lumps = chunks(["Ore1"], 10); shards = chunks(["Shard2"], 10); glass = Stone.glassy(shards)
	trickle = burst(14, .5, quad(Vector2.ONE * .06, sprite(Cell.CHIP, false)), {"box": Vector3(.45, .35, .1), "dir": Vector3.DOWN, "spread": 30.0, "speed": Vector2(.1, .6), "gravity": Vector3(0, -7, 0), "spin": 300.0, "size": Vector2(.5, 1.1), "explosive": .15})
	var puff := {"cells": 4, "dissolve": 1.0}
	dust = burst(18, 1.7, quad(Vector2.ONE * .85, sprite(Cell.PUFF, false, puff)), {"box": Vector3(.45, .4, .15), "dir": Vector3(-.2, .6, .2), "spread": 80.0, "speed": Vector2(.5, 2.5),
		"gravity": Vector3(0, -.3, 0), "drag": Vector2(2.0, 3.0), "size": Vector2(.5, 1.15), "grow": curve([Vector2(0, .3), Vector2(.18, .95), Vector2(1, 1.4)]), "spin": 30.0, "explosive": .96})
	dust.position = Vector3(.1, 0, -.4)     # mostly behind the miner, so his face stays clear
	wave = burst(22, 2.1, quad(Vector2.ONE * .8, sprite(Cell.PUFF, false, puff)), {"box": Vector3(.3, .06, .5), "dir": Vector3.LEFT, "spread": 9.0, "speed": Vector2(1.3, 5.6),
		"gravity": Vector3(0, .13, 0), "drag": Vector2(1.9, 2.4), "size": Vector2(.5, 1.05), "grow": curve([Vector2(0, .35), Vector2(.25, .85), Vector2(1, 1.3)]), "explosive": .9})
	grit = burst(34, 1.5, quad(Vector2.ONE * .065, sprite(Cell.CHIP, false)), {"box": Vector3(.35, .35, .1), "dir": Vector3(-.4, 1, .3), "spread": 60.0, "speed": Vector2(1.5, 5.5),
		"gravity": Vector3(0, -5.5, 0), "drag": Vector2(.4, 1.2), "spin": 400.0, "size": Vector2(.4, 1.2)})
	motes = burst(14, 1.9, quad(Vector2.ONE * .085, sprite(Cell.DOT, true, {"power": 2.4})), {"box": Vector3(.7, .4, .3), "dir": Vector3(-.4, 1, 0), "spread": 70.0, "speed": Vector2(.15, .9),
		"gravity": Vector3(0, .16, 0), "drag": Vector2(.4, .8), "size": Vector2(.35, 1.0), "explosive": .6})
	flash = card(Vector2.ONE * 3.2, sprite(Cell.STAR, true, {"power": 2.4}), Vector3(0, 0, .75))
	core = card(Vector2.ONE * 2.9, sprite(Cell.CORE, true, {"power": 1.4}), Vector3(0, 0, .7))
	lamp = light(Color.WHITE, 4.5, Vector3(-.2, .2, 1.0))

## Jagged forked ribbons from the heart outwards, one mesh. They bend back with distance to follow a rounded deposit.
func crack_mesh() -> ArrayMesh:
	var r := RandomNumberGenerator.new(); r.seed = 12; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var arms := 7
	for i in arms: branch(st, r, Vector2.ZERO, i * TAU / arms + r.randf_range(-.25, .25), 0.0, r.randf_range(.75, 1.0), .085, 1)
	return st.commit()

func branch(st: SurfaceTool, r: RandomNumberGenerator, from: Vector2, angle: float, start: float, end: float, width: float, forks: int) -> void:
	var steps := maxi(3, int((end - start) * 6)); var p := from; var pts := [p]; var fork_at := r.randi_range(1, steps - 1); var zig := signf(r.randf() - .5)
	for i in steps:
		var a := angle + zig * r.randf_range(.25, .75); zig = -zig; p += Vector2(cos(a), sin(a)) * (end - start) / steps * .78; pts.append(p)
		if forks > 0 and i + 1 == fork_at:
			for turn in [-.75, .8]: branch(st, r, p, angle + turn, lerpf(start, end, float(i + 1) / steps), lerpf(start, end, minf(1.0, float(i + 1) / steps + .4)), width * .65, forks - 1)
	for i in steps:
		var a: Vector2 = pts[i]; var b: Vector2 = pts[i + 1]; var n := (b - a).normalized().orthogonal(); var wa := width * (1.0 - float(i) / steps) + .012; var wb := width * (1.0 - float(i + 1) / steps) + .012
		var ua := lerpf(start, end, float(i) / steps); var ub := lerpf(start, end, float(i + 1) / steps)
		for v in [[a + n * wa, ua, 0.0], [b + n * wb, ub, 0.0], [b - n * wb, ub, 1.0], [a + n * wa, ua, 0.0], [b - n * wb, ub, 1.0], [a - n * wa, ua, 1.0]]:
			var q: Vector2 = v[0]; st.set_uv(Vector2(v[1], v[2])); st.add_vertex(Vector3(q.x, q.y, -.3 * q.length_squared()))

func tint() -> void:
	glass.emission = ore_color(); Stone.paint(dust, depth); Stone.paint(wave, depth, .9); var s: Array = Stone.stones(depth)
	trickle.color_ramp = ramp([[0.0, s[0]], [.8, s[1]], [1.0, Color(s[1], 0)]])
	grit.color_ramp = ramp([[0.0, shine_color()], [.2, s[0]], [.8, s[1]], [1.0, Color(s[1], 0)]])
	motes.color_ramp = ramp([[0.0, Color(glow_color(), 0)], [.15, spark_color()], [.6, glow_color()], [1.0, Color(glow_color(), 0)]])
	cracks.material_override.set_shader_parameter("hot", shine_color()); cracks.material_override.set_shader_parameter("halo", glow_color())
	if lamp: lamp.light_color = glow_color()

func begin(opts: Dictionary) -> void:
	k = opts.get("power", 1.0); ground = opts.get("floor", -.9); side = signf(opts.get("dir", -1)); stage = 0
	for c in [big, small, lumps, shards]: c.hide(); c.set_process(false)
	for b in [dust, wave, grit, motes]: b.emitting = false; b.hide()
	trickle.show(); trickle.restart(); cracks.scale = Vector3.ONE * k * .9; cracks.position = Vector3(-.48 * side, -.02, .6)
	wave.position = Vector3(0, ground + .37, .5); wave.direction = Vector3(side, 0, .06); dust.direction = Vector3(.15 * side, .6, .2); grit.direction = Vector3(.4 * side, 1, .3)
	wave.angular_velocity_min = -side * -30.0; wave.angular_velocity_max = -side * -75.0

func tick(_delta: float) -> void:
	if stage == 0 and time >= BURST:
		stage = 1; trickle.hide(); var s: Array = Stone.stones(depth); var gem: bool = depth in Stone.CRYSTAL
		big.launch({"dir": Vector3(.75 * side, .95, .38), "spread": .45, "speed": Vector2(2.6, 4.4) * sqrt(k), "size": Vector2(.26, .50) * k, "box": Vector3(.35, .35, .15) * k, "floor": ground, "life": 1.7, "bounce": .3, "colors": s})
		var ore := shards if gem else lumps
		ore.launch({"dir": Vector3(.55 * side, 1.2, .3), "spread": .7, "speed": Vector2(2.4, 5.0), "size": Vector2(.2, .42) if gem else Vector2(.12, .24), "box": Vector3(.3, .3, .1), "floor": ground, "life": 1.8, "colors": [ore_color(), ore_color().lerp(shine_color(), .5 if gem else 1.0), ore_color()]}); Stone.rein(big); Stone.rein(ore)
		for b in [dust, grit]: b.show(); b.restart()
	if stage == 1 and time >= BURST + .07:
		stage = 2; wave.show(); wave.restart()
		small.launch({"dir": Vector3(.5 * side, 1.1, .3), "spread": .75, "speed": Vector2(2.0, 5.4) * sqrt(k), "size": Vector2(.08, .2) * k, "box": Vector3(.4, .4, .15), "floor": ground, "life": 1.6, "colors": Stone.stones(depth)}); Stone.rein(small)
	if stage == 2 and time >= BURST + .25: stage = 3; motes.show(); motes.restart()
	# Two pushes, so the crack seems to resist before it runs through.
	var reach := .42 * ease_out(span(0, .12)) + .75 * ease_in(span(.12, BURST)); var m: ShaderMaterial = cracks.material_override
	cracks.visible = time < BURST + .06; m.set_shader_parameter("reach", reach); m.set_shader_parameter("heat", .75 + .6 * ease_in(span(.1, BURST)))
	fade(flash, spark_color(), 1.0 - span(BURST, BURST + .14) if time >= BURST else 0.0, (.6 + .55 * span(BURST, BURST + .14)) * k, .3)
	fade(core, glow_color(), (.6 * (1.0 - span(BURST, BURST + .26))) if time >= BURST else 0.0, (.5 + .6 * ease_out(span(BURST, BURST + .3))) * k)
	glow(lamp, 1.6 * ease_in(span(0, BURST)) if time < BURST else 5.0 * pow(1.0 - span(BURST, BURST + .45), 2))
