# Rock face gives way: flash, stone chunks that bounce and settle, dust rolling off the face, grit. Use it for a full bin, a combo or a broken boulder.
extends "res://art/runtime/fx/effect.gd"
# opts: floor (y of the ground below the point, default -.9), power (.6 light .. 1.5 heavy, default 1)

var rocks: Chunks
var ore: Chunks
var dust: CPUParticles3D
var grit: CPUParticles3D
var flash: MeshInstance3D
var ring: MeshInstance3D
var lamp: OmniLight3D

func build() -> void:
	length = 2.0
	rocks = chunks(["Rock1", "Rock2", "Rock3"], 18); ore = chunks(["Ore1", "Ore2"], 7)
	dust = burst(16, 1.5, quad(Vector2.ONE * .62, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("8a7d8c")})), {"box": Vector3(.18, .22, .1), "dir": Vector3(-.7, .55, .4), "spread": 60.0,
		"speed": Vector2(.5, 1.9), "gravity": Vector3(0, .12, 0), "drag": Vector2(1.6, 2.4), "size": Vector2(.55, 1.15), "grow": curve([Vector2(0, .35), Vector2(.25, .9), Vector2(1, 1.35)]), "spin": 40.0, "explosive": .92})
	grit = burst(26, .8, quad(Vector2.ONE * .07, sprite(Cell.CHIP, false)), {"box": Vector3(.12, .18, .08), "dir": Vector3(-.7, .8, .3), "spread": 55.0, "speed": Vector2(1.6, 4.6), "gravity": Vector3(0, -9, 0), "spin": 500.0, "size": Vector2(.4, 1.0)})
	flash = card(Vector2.ONE * 1.7, sprite(Cell.STAR, true, {"power": 2.2}), Vector3(0, 0, .3))
	ring = card(Vector2.ONE * 1.8, sprite(Cell.RING, true), Vector3(0, 0, .25))
	lamp = light(Color.WHITE)

func tint() -> void:
	var d := dust_color(); dust.color_ramp = ramp([[0.0, Color(d, .0)], [.06, Color(d, .95)], [.45, Color(d, .75)], [1.0, Color(d, 0)]])
	grit.color_ramp = ramp([[0.0, shine_color()], [.3, rock_color()], [.8, rock_color()], [1.0, Color(rock_color(), 0)]])
	if lamp: lamp.light_color = glow_color()

func begin(opts: Dictionary) -> void:
	var k: float = opts.get("power", 1.0); var ground: float = opts.get("floor", -.9)
	rocks.launch({"dir": Vector3(-.65, .8, .35), "spread": .65, "speed": Vector2(1.6, 3.6) * k, "size": Vector2(.09, .24) * k, "box": Vector3(.2, .28, .1), "floor": ground, "life": 1.1,
		"colors": [rock_color(), rock_color().lightened(.18), rock_color().darkened(.15)]})
	ore.launch({"dir": Vector3(-.6, 1.0, .5), "spread": .6, "speed": Vector2(2.0, 3.8) * k, "size": Vector2(.06, .13) * k, "floor": ground, "life": 1.2, "colors": [ore_color(), shine_color()]})
	dust.restart(); grit.restart()

func tick(_delta: float) -> void:
	fade(flash, spark_color(), 1.0 - span(.0, .13), .6 + .6 * span(0, .13), .4)
	fade(ring, dust_color(), .5 * (1.0 - span(.02, .32)), .35 + 1.1 * ease_out(span(0, .32)))
	glow(lamp, 3.4 * pow(1.0 - span(0, .28), 2))
