# Small cheap puff at a point on the ground: cart stops, lift landing, dropped sacks, footsteps. Two draws, no light.
extends "res://art/runtime/fx/effect.gd"
# opts: dir (-1 or 1 kicks it that way, 0 spreads both ways like a landing, default 0), size (.4 footstep, 1 cart or sack, 1.6 lift, default 1)

const Stone := preload("res://art/runtime/fx/effects/rock_break.gd")
var puffs: CPUParticles3D
var grit: CPUParticles3D

func build() -> void:
	length = 1.0
	puffs = burst(9, .9, quad(Vector2.ONE * .4, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0})), {"box": Vector3(.12, .02, .08), "gravity": Vector3(0, .1, 0), "drag": Vector2(2.6, 3.6), "vary": .4,
		"size": Vector2(.45, 1.0), "grow": curve([Vector2(0, .35), Vector2(.25, .95), Vector2(1, 1.3)]), "spin": 40.0, "explosive": .95})
	grit = burst(7, .45, quad(Vector2.ONE * .045, sprite(Cell.CHIP, false)), {"box": Vector3(.12, .01, .06), "spread": 35.0, "speed": Vector2(.8, 2.0), "gravity": Vector3(0, -8, 0), "spin": 400.0, "size": Vector2(.5, 1.0)})

func tint() -> void:
	Stone.paint(puffs, depth, .9); var s: Array = Stone.stones(depth); grit.color_ramp = ramp([[0.0, s[0]], [.8, s[1]], [1.0, Color(s[1], 0)]])

func begin(opts: Dictionary) -> void:
	var way := signf(opts.get("dir", 0)); scale = Vector3.ONE * float(opts.get("size", 1.0)); puffs.position.y = .1
	# A landing pushes a flat ring outwards; a kick throws a low tail to one side.
	puffs.direction = Vector3(way, .3, .1) if way else Vector3.UP; puffs.spread = 22.0 if way else 180.0; puffs.flatness = 0.0
	puffs.gravity = Vector3(0, .1, 0); puffs.initial_velocity_min = .3; puffs.initial_velocity_max = 2.0 if way else 1.6
	grit.direction = Vector3(way * .8, 1, .2); puffs.restart(); grit.restart()
