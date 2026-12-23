# Slow billow that rolls about 5 m along a tunnel after a blast, low to the floor. A tall bank passes behind the miner and a knee-high one in front, so he wades through it.
extends "res://art/runtime/fx/effect.gd"
# at: a point on the tunnel floor, z 0, where the blast was. opts: dir (-1 rolls left, default, or 1), power (.6 .. 1.2 thickness and reach, default 1)

const Stone := preload("res://art/runtime/fx/effects/rock_break.gd")
var back: CPUParticles3D
var front: CPUParticles3D
var haze: CPUParticles3D
var motes: CPUParticles3D

func build() -> void:
	length = 4.0
	var puff := {"cells": 4, "dissolve": 1.0}; var grow := curve([Vector2(0, .3), Vector2(.2, .85), Vector2(1, 1.4)])
	back = burst(20, 3.6, quad(Vector2.ONE * 1.45, sprite(Cell.PUFF, false, puff)), {"box": Vector3(.3, .22, .3), "spread": 7.0, "gravity": Vector3(0, .05, 0), "drag": Vector2(.3, .45), "size": Vector2(.6, 1.15), "grow": grow, "explosive": .85, "vary": .15})
	front = burst(16, 3.4, quad(Vector2.ONE * .92, sprite(Cell.PUFF, false, puff)), {"box": Vector3(.3, .05, .15), "spread": 5.0, "gravity": Vector3(0, .02, 0), "drag": Vector2(.3, .45), "size": Vector2(.55, 1.1), "grow": grow, "explosive": .85, "vary": .15})
	# Soft flat veils between the two banks tie the round puffs into one body.
	haze = burst(12, 3.5, quad(Vector2(2.6, 1.25), sprite(Cell.DOT, false)), {"box": Vector3(.3, .08, .1), "spread": 3.0, "gravity": Vector3.ZERO, "drag": Vector2(.3, .45), "size": Vector2(.8, 1.2), "grow": grow, "explosive": .85, "vary": .15})
	motes = burst(18, 3.0, quad(Vector2.ONE * .06, sprite(Cell.DOT, true, {"power": 2.0})), {"box": Vector3(.4, .5, .5), "spread": 14.0, "gravity": Vector3(0, .04, 0), "drag": Vector2(.3, .5), "size": Vector2(.4, 1.0), "explosive": .6})
	for b in [back, haze, front]: b.mesh.material.render_priority = 1      # after the rooms' own mist cards, whose edges would cut through it
	back.position = Vector3(0, .5, -.8); haze.position = Vector3(0, .42, -.45); front.position = Vector3(0, .17, .95); motes.position = Vector3(0, .8, .3)

func tint() -> void:
	Stone.paint(back, depth, .72, .55); Stone.paint(front, depth, .62, .45); var d := Stone.lit_dust(depth)
	haze.color_ramp = ramp([[0.0, Color(d, 0)], [.15, Color(d, .6)], [.6, Color(d, .42)], [1.0, Color(d, 0)]])
	motes.color_ramp = ramp([[0.0, Color(glow_color(), 0)], [.2, Color(spark_color(), .9)], [.7, Color(glow_color(), .7)], [1.0, Color(glow_color(), 0)]])

func begin(opts: Dictionary) -> void:
	var side := signf(opts.get("dir", -1)); var k: float = opts.get("power", 1.0)
	for b in [back, front, haze, motes]:
		b.direction = Vector3(side, .03, 0); b.initial_velocity_min = .25; b.initial_velocity_max = 2.5 * sqrt(k)
		if b == back or b == front: b.angular_velocity_min = side * 14.0; b.angular_velocity_max = side * 38.0; b.scale_amount_min = .6 * k; b.scale_amount_max = 1.15 * k
		b.restart()
