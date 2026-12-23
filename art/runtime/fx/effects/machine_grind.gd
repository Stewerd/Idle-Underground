# Crusher or roller mouth: bites of ore make crumbs hop, dust spits out, now and then steel strikes sparks. Rich depths flash glints, coal smoulders.
extends "res://art/runtime/fx/machine_base.gd"
# opts: width (metres of the mouth, default .6), period (seconds per bite, 0 steady rollers, default .7), power (default 1)

var crumbs: CPUParticles3D
var pebbles: CPUParticles3D
var dust: CPUParticles3D
var sparks: CPUParticles3D
var glints: CPUParticles3D
var hit: MeshInstance3D
var period := .7
var power := 1.0
var width := .6
var next := 0.0
var shut := 0.0
var strike := 0.0
var struck := -9.0

func build() -> void:
	attack = .3
	if Chunks.library.is_empty(): var c := Chunks.new(); c.prepare(["Ore1"], 1); c.free()
	var hop := {"once": false, "explosive": 0.0, "spread": 24.0, "gravity": Vector3(0, -8.5, 0), "size": Vector2(.08, .16), "grow": curve([Vector2(0, .4), Vector2(.12, 1), Vector2(.85, 1), Vector2(1, .2)]), "spin": 700.0, "vary": .15}
	crumbs = burst(18, .5, Chunks.library["Ore1"], hop); pebbles = burst(12, .46, Chunks.library["Rock2"], hop)
	crumbs.particle_flag_rotate_y = true; pebbles.particle_flag_rotate_y = true
	dust = burst(16, 1.1, quad(Vector2.ONE * .5, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("8a7d8c")})), {"once": false, "explosive": 0.0, "dir": Vector3(-.25, 1, .5), "spread": 42.0, "speed": Vector2(.5, 1.3),
		"gravity": Vector3(0, -.15, 0), "drag": Vector2(1.4, 2.2), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .3), Vector2(.3, .9), Vector2(1, 1.25)]), "spin": 45.0})
	sparks = burst(12, .5, quad(Vector2(.028, .2), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 2.6})), {"dir": Vector3(-.3, 1, .5), "spread": 55.0, "speed": Vector2(1.6, 3.6), "gravity": Vector3(0, -8, 0), "streak": true, "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, 1), Vector2(1, .2)])})
	glints = burst(6, .7, quad(Vector2.ONE * .26, sprite(Cell.GLINT, true, {"power": 2.0})), {"once": false, "explosive": 0.0, "dir": Vector3(0, 1, .4), "spread": 30.0, "speed": Vector2(.4, 1.1), "gravity": Vector3(0, -.6, 0), "size": Vector2(.4, 1.0), "spin": 90.0,
		"grow": curve([Vector2(0, 0), Vector2(.2, 1), Vector2(.45, .3), Vector2(.65, .9), Vector2(1, 0)])})
	hit = card(Vector2.ONE * .5, sprite(Cell.STAR, true, {"power": 2.0}))

func tint() -> void:
	var o := ore_color(); var d := dust_color(); if depth == 1: d = d.darkened(.35); o = o.lightened(.12)
	crumbs.color = Color.WHITE; crumbs.color_initial_ramp = ramp([[0.0, o], [.6, o.lightened(.1)], [1.0, shine_color()]]); pebbles.color_initial_ramp = ramp([[0.0, rock_color()], [1.0, rock_color().lightened(.25)]])
	dust.color_ramp = ramp([[0.0, Color(d, 0)], [.08, Color(d, .85)], [.5, Color(d, .55)], [1.0, Color(d, 0)]])
	sparks.color_ramp = ramp([[0.0, Color("fff2cf")], [.3, spark_color()], [1.0, Color(spark_color(), 0)]])
	var g := glow_color() if depth in [1, 6, 7] else shine_color(); glints.color_ramp = ramp([[0.0, g], [1.0, Color(g, 0)]])

func begin(opts: Dictionary) -> void:
	width = opts.get("width", .6); period = opts.get("period", .7); power = opts.get("power", 1.0)
	for p in [crumbs, pebbles, dust, glints]: p.emission_box_extents = Vector3(width * .45, .02, .1)
	next = .1; shut = 0.0; strike = .5; struck = -9.0; hit.hide()

func _push(k: float) -> void:
	crumbs.initial_velocity_min = 1.0 * k; crumbs.initial_velocity_max = 2.3 * k; pebbles.initial_velocity_min = .8 * k; pebbles.initial_velocity_max = 1.9 * k
	dust.initial_velocity_min = .4 * k; dust.initial_velocity_max = 1.4 * k

func tick(_delta: float) -> void:
	if not ending:
		if period == 0.0:
			_push(power * (.65 + .5 * drift(4.0))); crumbs.emitting = drift(5.1) > .22; pebbles.emitting = drift(4.3, 3.0) > .3; dust.emitting = drift(3.2, 1.0) > .35
		elif time >= next:
			var k := randf_range(.75, 1.2); _push(power * k); shut = time + minf(.26, period * .5) * k; next = time + period * randf_range(.9, 1.12)
			for p in [crumbs, pebbles, dust]: p.emitting = true
		elif time >= shut:
			for p in [crumbs, pebbles, dust]: p.emitting = false
		glints.emitting = depth >= 4 or (depth == 1 and drift(1.4) > .55)
		if time >= strike:
			struck = time; strike = time + randf_range(.7, 1.9) * (.6 if depth == 3 else 1.0); var at := Vector3(randf_range(-.4, .4) * width, .03, .12)
			sparks.position = at; hit.position = at; sparks.restart()
	fade(hit, spark_color(), 1.0 - span(struck, struck + .13), .5 + .7 * span(struck, struck + .1), struck * 7.0)
