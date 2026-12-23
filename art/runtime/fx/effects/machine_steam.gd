# White steam from a valve or stack: a hard little jet, then a puff that swells, slows and breaks up. No two puffs are equal.
extends "res://art/runtime/fx/machine_base.gd"
# opts: period (seconds between puffs, 0 steady, -1 only when puff() is called, default 1.6), power (default 1), dir (default up)

var cloud: CPUParticles3D
var wisps: CPUParticles3D
var jet: MeshInstance3D
var period := 1.6
var power := 1.0
var dir := Vector3.UP
var next := 0.0         # time of the next puff
var shut := 0.0         # time the valve closes
var opened := -9.0
var force := 1.0
var count := 0

func build() -> void:
	attack = .25
	cloud = burst(34, 1.5, quad(Vector2.ONE * .5, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": .8, "shade": Color("9fb4d6")})), {"once": false, "explosive": 0.0, "local": false, "box": Vector3.ONE * .025,
		"spread": 13.0, "gravity": Vector3(-.12, .3, 0), "drag": Vector2(2.2, 3.0), "size": Vector2(.55, 1.0), "grow": curve([Vector2(0, .22), Vector2(.2, .75), Vector2(1, 1.35)]), "spin": 35.0, "vary": .3})
	wisps = burst(12, .5, quad(Vector2(.05, .3), sprite(Cell.STREAK, false, {"mode": Face.STREAK})), {"once": false, "explosive": 0.0, "local": false, "spread": 20.0, "gravity": Vector3.ZERO, "drag": Vector2(3, 4), "size": Vector2(.6, 1.1), "streak": true})
	jet = card(Vector2(.26, .55), sprite(Cell.RAY, false))

func tint() -> void:
	var c := Color("f4f8ff").lerp(glow_color(), .07)     # picks up a little of the room
	cloud.color_ramp = ramp([[0.0, Color(c, .0)], [.05, Color(c, .92)], [.4, Color(c, .68)], [1.0, Color(c, 0)]])
	wisps.color_ramp = ramp([[0.0, Color(c, .8)], [1.0, Color(c, 0)]])

func begin(opts: Dictionary) -> void:
	period = opts.get("period", 1.6); power = opts.get("power", 1.0); dir = (opts.get("dir", Vector3.UP) as Vector3).normalized()
	cloud.direction = dir; wisps.direction = dir; jet.position = dir * .27 * power
	next = randf() * .25; shut = 0.0; opened = -9.0; count = 0; force = 1.0; jet.hide()

## One puff now, `strength` 0.5 to 1.5. Use it with period -1 to follow a piston.
func puff(strength := 1.0) -> void:
	if ending or not playing: return
	force = strength * power; opened = time; shut = time + .13 + .1 * strength; count += 1
	_push(force); cloud.emitting = true; wisps.emitting = true

func _push(k: float) -> void:
	cloud.initial_velocity_min = 1.0 * k; cloud.initial_velocity_max = 2.5 * k; cloud.scale_amount_min = .5 * sqrt(k); cloud.scale_amount_max = .95 * sqrt(k)
	wisps.initial_velocity_min = 1.8 * k; wisps.initial_velocity_max = 3.2 * k

func tick(_delta: float) -> void:
	cloud.gravity = Vector3(-.32 + .4 * drift(.7), .3, 0)
	var open := 0.0
	if period == 0.0:
		var k := power * level * (.55 + .55 * drift(1.9)); _push(maxf(k, .15))
		if not ending: cloud.emitting = fmod(time, .1) < .062; wisps.emitting = k > .7 * power
		open = .3 * level * k
	else:
		if not ending and period > 0.0 and time >= next:
			puff(([1.0, .7, 1.2, .8] as Array)[count % 4] * randf_range(.9, 1.1)); next = time + period * ([1.0, .55, 1.35, 1.1] as Array)[count % 4] * randf_range(.94, 1.06)
		if time >= shut: cloud.emitting = false; wisps.emitting = false
		open = (1.0 - span(opened + .1, opened + .3)) * span(opened - .03, opened + .03)
	fade(jet, Color("f4f8ff"), .8 * open, .5 + .5 * open * sqrt(power), -atan2(dir.x, dir.y))
