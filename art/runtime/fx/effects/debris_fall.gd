# Ceiling trickle: thin falling dust, pebbles that bounce, a small puff where they land. Quiet ambience at amount .2, a tremor with several fall points at 1.
extends "res://art/runtime/fx/effect.gd"
# at: a point on the ceiling. opts: amount (0 .. 1, default .3), width (metres the fall points spread over, default 4), floor (y of the ground below the point, default -3.2)

const Stone := preload("res://art/runtime/fx/effects/rock_break.gd")
const POINTS := 5
const DROP := 8.0            # gravity of the dust streams

var stream: CPUParticles3D
var grit: CPUParticles3D
var puff: CPUParticles3D
var pebbles: Chunks
var waiting: Array[Dictionary] = []
var landing := 1.0

func build() -> void:
	length = 3.2
	stream = burst(72, 1.0, quad(Vector2(.17, .85), sprite(Cell.STREAK, false, {"mode": Face.STREAK})), {"dir": Vector3.DOWN, "spread": 2.5, "speed": Vector2(.3, .8), "gravity": Vector3(0, -DROP, 0), "size": Vector2(.5, 1.2), "explosive": .0, "vary": .1, "streak": true})
	grit = burst(16, 1.0, quad(Vector2.ONE * .06, sprite(Cell.CHIP, false)), {"dir": Vector3.DOWN, "spread": 14.0, "speed": Vector2(.2, .9), "gravity": Vector3(0, -DROP, 0), "size": Vector2(.5, 1.1), "explosive": .1, "vary": .1, "spin": 300.0})
	puff = burst(28, 1.1, quad(Vector2.ONE * .6, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0})), {"dir": Vector3.UP, "spread": 85.0, "speed": Vector2(.2, .9), "gravity": Vector3.ZERO, "drag": Vector2(1.2, 1.8), "size": Vector2(.4, 1.0),
		"grow": curve([Vector2(0, .3), Vector2(.3, .9), Vector2(1, 1.4)]), "spin": 30.0, "explosive": .35})
	for p in [stream, grit, puff]: p.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	pebbles = chunks(["Rock1", "Rock3"], 22)

func tint() -> void:
	Stone.paint(puff, depth, .85); var s: Array = Stone.stones(depth); var d := Stone.lit_dust(depth)
	stream.color_ramp = ramp([[0.0, Color(d, 0)], [.12, Color(d, .85)], [.75, Color(d, .65)], [1.0, Color(d, 0)]])
	grit.color_ramp = ramp([[0.0, s[0]], [.9, s[1]], [1.0, Color(s[1], 0)]])

func begin(opts: Dictionary) -> void:
	var amount := clampf(opts.get("amount", .3), 0.0, 1.0); var width: float = opts.get("width", 4.0); var ground: float = opts.get("floor", -3.2)
	var n := 1 + roundi(amount * amount * (POINTS - 1)); var top := PackedVector3Array(); var low := PackedVector3Array()
	for i in n:
		var x := 0.0 if n == 1 else (float(i) + randf_range(.15, .85)) / n * width - width * .5
		var z := randf_range(-.5, .5) if n > 1 else 0.0
		for j in 3: top.append(Vector3(x + randf_range(-.05, .05), randf_range(-.05, 0), z)); low.append(Vector3(x + randf_range(-.08, .08), ground + .14, z + .1))
	landing = sqrt(2.0 * absf(ground) / DROP) * .85
	var share := .5 if not rich else 1.0
	set_burst(stream, top, int((8 + 64 * amount) * share), landing + .1); set_burst(grit, top, int((4 + 12 * amount) * share), landing + .1); set_burst(puff, low, int((3 + 25 * amount) * share), 1.1)
	stream.scale_amount_max = 1.0 + .8 * amount; puff.scale_amount_max = .8 + .5 * amount
	stream.restart(); grit.restart(); puff.emitting = false; puff.hide()
	# Let the debris set itself up, then feed pieces in one by one.
	pebbles.launch({"dir": Vector3.DOWN, "spread": .25, "speed": Vector2(.1, .5), "size": Vector2(.05, .12 + .13 * amount), "floor": ground, "life": 1.3 + landing, "bounce": .45, "colors": Stone.stones(depth)})
	waiting.assign(pebbles.body); pebbles.body.clear(); waiting.shuffle()
	for b in waiting: pebbles.parts[b.p].set_instance_transform(b.i, Transform3D(Basis.from_scale(Vector3.ONE * .0001), Vector3.ZERO))
	waiting.resize(mini(waiting.size(), 2 + int(20 * amount)))
	for i in waiting.size():
		var b := waiting[i]; b.at = top[(i % n) * 3 + i % 3]; b.v.x += randf_range(-.3, .3); b.wait = .05 + randf() * (.35 + .55 * amount)

func set_burst(p: CPUParticles3D, points: PackedVector3Array, count: int, life: float) -> void:
	p.emission_points = points; p.lifetime = life; count = maxi(2, count)
	if p.amount != count: p.amount = count

func tick(_delta: float) -> void:
	for i in range(waiting.size() - 1, -1, -1):
		var b := waiting[i]
		if time >= b.wait: b.life += pebbles.age; pebbles.body.append(b); waiting.remove_at(i); pebbles.show(); pebbles.set_process(true)
	if not puff.visible and time >= landing: puff.show(); puff.restart()
