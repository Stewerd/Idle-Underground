# A drill bit biting into the face: a steady fountain of streak sparks that surges and flickers, stone powder pouring down, a heat glow at the tip.
extends "res://art/runtime/fx/effect.gd"
# opts: tier (0 mechanical, 1 industrial). Use fx.run() at the bit's tip while the drill is held on the rock.
# stop() lets the last sparks and powder fall for half a second; call it twice to cut at once.

const WIND_DOWN := .55
var sparks: CPUParticles3D
var grit: CPUParticles3D
var powder: CPUParticles3D
var heat: MeshInstance3D
var core: MeshInstance3D
var lamp: OmniLight3D
var tier := 0
var ended := -1.0
var level := 0.0

func build() -> void:
	length = INF
	sparks = burst(44, .46, quad(Vector2(.044, .38), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 2.4})), {"once": false, "explosive": 0.0, "box": Vector3(.03, .04, .03), "spread": 24.0, "gravity": Vector3(0, -8.5, 0),
		"drag": Vector2(1, 3), "size": Vector2(.4, 1.1), "grow": curve([Vector2(0, .4), Vector2(.15, 1.0), Vector2(1, .2)]), "streak": true, "vary": .5})
	grit = burst(14, .6, quad(Vector2.ONE * .06, sprite(Cell.CHIP, false)), {"once": false, "explosive": 0.0, "box": Vector3(.05, .06, .04), "dir": Vector3(-.8, .35, .4), "spread": 40.0, "speed": Vector2(.8, 2.3), "gravity": Vector3(0, -9, 0), "spin": 500.0, "size": Vector2(.4, 1.0)})
	powder = burst(16, 1.0, quad(Vector2.ONE * .42, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("8a7d8c")})), {"once": false, "explosive": 0.0, "box": Vector3(.07, .05, .05), "dir": Vector3(-.75, -.1, .25), "spread": 28.0,
		"speed": Vector2(.4, 1.0), "gravity": Vector3(0, -1.1, 0), "drag": Vector2(.6, 1.2), "size": Vector2(.45, 1.0), "grow": curve([Vector2(0, .3), Vector2(.4, .9), Vector2(1, 1.45)]), "spin": 45.0})
	heat = card(Vector2.ONE * 1.1, sprite(Cell.DOT, true, {"power": 1.4}), Vector3(-.02, 0, .12)); core = card(Vector2.ONE * .42, sprite(Cell.STAR, true, {"power": 3.0}), Vector3(-.03, 0, .2))
	lamp = light(Color.WHITE, 2.4, Vector3(-.25, .15, .6))

func tint() -> void:
	var s := spark_color(); sparks.color_ramp = ramp([[0.0, Color("fff8e8")], [.2, s.lerp(Color("fff0c0"), .4)], [.65, s], [1.0, Color(s.darkened(.4), 0)]])
	var d := dust_color(); powder.color_ramp = ramp([[0.0, Color(d, 0)], [.12, Color(d, .75)], [.5, Color(d, .5)], [1.0, Color(d, 0)]])
	grit.color_ramp = ramp([[0.0, shine_color()], [.3, rock_color().lightened(.15)], [1.0, rock_color()]])
	if lamp: lamp.light_color = s

func begin(opts: Dictionary) -> void:
	tier = clampi(opts.get("tier", 0), 0, 1); ended = -1.0; level = 0.0
	var n := 74 if tier else 42; if not rich: n /= 2
	if sparks.amount != n: sparks.amount = n
	for b in bursts: b.restart()

func stop() -> void:
	if not playing or ended >= 0.0: ended = -1.0; super(); return
	ended = time
	for b in bursts: b.emitting = false

func tick(delta: float) -> void:
	if ended >= 0.0 and time - ended > WIND_DOWN + .5: super.stop(); return
	level = move_toward(level, 0.0 if ended >= 0.0 else 1.0, delta * (6.0 if ended >= 0.0 else 5.0))
	# Three unrelated waves make the bit catch and slip instead of buzzing evenly.
	var t := time * (1.35 if tier else 1.0); var surge := .5 + .5 * sin(t * 9.0 + 1.7 * sin(t * 3.7)); var flick := .72 + .28 * sin(t * 71.0) * sin(t * 43.0)
	var v := (3.4 if tier else 2.6) * (.75 + .45 * surge); sparks.initial_velocity_min = v * .55; sparks.initial_velocity_max = v * 1.35
	sparks.direction = Vector3(-.8, .75 + .45 * sin(t * 5.3), .3)
	var s := spark_color(); var k := level * flick * (.8 + .3 * surge)
	fade(heat, glow_color().lerp(s, .5), .42 * k, 1.15 if tier else .9)
	fade(core, s.lerp(Color.WHITE, .45), .95 * k, (.95 if tier else .7) * (.8 + .35 * surge), time * 23.0)
	glow(lamp, (1.7 if tier else 1.2) * k)
