# Chimney plume: smoke rolls out in uneven gulps, leans with the draught and breaks up. Furnaces add embers and an underlit base.
extends "res://art/runtime/fx/machine_base.gd"
# opts: tone (0 light coal smoke .. 1 dark, default .5), embers (0 none .. 1 furnace, default 0), power (default 1)

var plume: CPUParticles3D
var embers: CPUParticles3D
var mouth: MeshInstance3D
var tone := .5
var heat := 0.0
var power := 1.0

func build() -> void:
	plume = burst(34, 2.4, quad(Vector2.ONE * .64, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": .85, "shade": Color("6d6580")})), {"once": false, "explosive": 0.0, "local": false, "box": Vector3(.05, .01, .03),
		"spread": 9.0, "speed": Vector2(.7, 1.05), "drag": Vector2(.3, .5), "size": Vector2(.6, 1.0), "grow": curve([Vector2(0, .3), Vector2(.25, .75), Vector2(1, 1.45)]), "spin": 28.0, "vary": .25})
	embers = burst(12, 1.5, quad(Vector2.ONE * .075, sprite(Cell.CORE, true, {"power": 2.4})), {"once": false, "explosive": 0.0, "local": false, "box": Vector3(.05, .01, .03), "spread": 16.0,
		"speed": Vector2(.8, 1.7), "drag": Vector2(.4, .9), "size": Vector2(.4, 1.0), "grow": curve([Vector2(0, 1.0), Vector2(.35, .55), Vector2(.5, 1.0), Vector2(.7, .4), Vector2(1, .15)]), "vary": .5})
	mouth = card(Vector2.ONE * .55, sprite(Cell.DOT, true, {"power": 1.5}), Vector3(0, .03, .06))

func tint() -> void:
	var c := Color("b9b2b4").lerp(Color("4a4354"), tone).lerp(dust_color(), .16); var a := lerpf(.72, .95, tone); var low := c.lerp(Color("ff9a4c"), .75 * heat)
	plume.color_ramp = ramp([[0.0, Color(low, 0)], [.05, Color(low, a)], [.24, Color(c.lerp(low, .25), a)], [.55, Color(c, a * .72)], [1.0, Color(c.lightened(.1), 0)]])
	embers.color_ramp = ramp([[0.0, Color("ffd890")], [.4, Color("ff8a32")], [1.0, Color(Color("e0431c"), 0)]])

func begin(opts: Dictionary) -> void:
	tone = opts.get("tone", .5); heat = opts.get("embers", 0.0); power = opts.get("power", 1.0); tint()
	plume.scale_amount_min = .6 * sqrt(power); plume.scale_amount_max = sqrt(power); plume.emitting = true; embers.emitting = heat > 0.0

func tick(_delta: float) -> void:
	var gulp := drift(2.6); var lean := drift(.55, 2.0) - .5
	plume.initial_velocity_min = (.45 + .5 * gulp) * power; plume.initial_velocity_max = (.75 + .7 * gulp) * power
	plume.gravity = Vector3(-.16 + .55 * lean, .1, 0); embers.gravity = Vector3(-.2 + 1.6 * (drift(3.1) - .5), .35, 0)
	fade(mouth, Color("ff8a3c"), heat * level * (.35 + .5 * gulp), .85 + .3 * gulp)
