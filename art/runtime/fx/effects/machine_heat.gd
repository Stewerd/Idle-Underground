# Furnace door, ladle or pour: the glow breathes, small flames lick, heat motes climb and the metal spits now and then.
extends "res://art/runtime/fx/machine_base.gd"
# opts: size (radius in metres, default .3), power (default 1), flames (0 none for liquid metal .. 1, default 1), spit (seconds between spits, 0 never, default 1.8)

var halo: MeshInstance3D
var core: MeshInstance3D
var flames: CPUParticles3D
var motes: CPUParticles3D
var spit: CPUParticles3D
var pop: MeshInstance3D
var lamp: OmniLight3D
var size := .3
var power := 1.0
var licks := 1.0
var gap := 1.8
var next := 0.0
var spat := -9.0
var hot := Color.WHITE
var deep := Color.WHITE

func build() -> void:
	attack = 1.0; release = .9
	halo = card(Vector2.ONE * 5.0, sprite(Cell.DOT, true)); core = card(Vector2(2.6, 2.0), sprite(Cell.CORE, true, {"power": 1.5}), Vector3(0, 0, .03))
	flames = burst(14, .6, quad(Vector2.ONE, sprite(Cell.PUFF, true, {"cells": 4, "dissolve": 1.0, "power": 1.3, "shade": Color("ff5a1e")})), {"once": false, "explosive": 0.0, "spread": 12.0, "gravity": Vector3(0, 1.2, 0), "grow": curve([Vector2(0, .5), Vector2(.25, 1), Vector2(1, .3)]), "spin": 60.0})
	motes = burst(12, 1.7, quad(Vector2.ONE * .085, sprite(Cell.CORE, true, {"power": 2.2})), {"once": false, "explosive": 0.0, "local": false, "spread": 18.0, "speed": Vector2(.25, .8), "size": Vector2(.4, 1.0), "grow": curve([Vector2(0, 0), Vector2(.15, 1), Vector2(.45, .5), Vector2(.6, 1), Vector2(1, .1)])})
	spit = burst(12, .75, quad(Vector2(.035, .16), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 3.0})), {"dir": Vector3(-.2, 1, .5), "spread": 38.0, "speed": Vector2(1.6, 3.4), "gravity": Vector3(0, -7.5, 0), "streak": true, "size": Vector2(.6, 1.2), "explosive": .8, "grow": curve([Vector2(0, 1), Vector2(.7, .8), Vector2(1, .1)])})
	pop = card(Vector2.ONE * 1.1, sprite(Cell.STAR, true, {"power": 2.0}), Vector3(0, .03, .06)); lamp = light(Color.WHITE, 2.4, Vector3(0, .1, .6))

func tint() -> void:
	# Metals melt in their own light: silver runs pale, gold yellow, the deep ones carry their crystal colour.
	var own: float = [0.0, 0.0, .2, .1, .45, .35, .35, .5][depth]; hot = Color("ffc35a").lerp(shine_color(), own); deep = Color("ff6a22").lerp(glow_color(), own)
	flames.color_ramp = ramp([[0.0, Color(hot, 0)], [.12, Color(hot, .75)], [.5, Color(deep, .6)], [1.0, Color(deep.darkened(.3), 0)]])
	motes.color_ramp = ramp([[0.0, hot], [.6, deep], [1.0, Color(deep, 0)]]); spit.color_ramp = ramp([[0.0, Color("fff6dc")], [.35, hot], [.8, deep], [1.0, Color(deep, 0)]])
	if lamp: lamp.light_color = deep.lerp(hot, .4)

func begin(opts: Dictionary) -> void:
	size = opts.get("size", .3); power = opts.get("power", 1.0); licks = opts.get("flames", 1.0); gap = opts.get("spit", 1.8); next = .8; spat = -9.0
	flames.scale_amount_min = size * .55; flames.scale_amount_max = size * 1.05; flames.initial_velocity_min = size * .8; flames.initial_velocity_max = size * 2.4
	flames.emission_box_extents = Vector3(size * .55, size * .1, .02); motes.emission_box_extents = Vector3(size * .8, size * .2, .05); motes.emitting = true; flames.emitting = licks > 0.0; pop.hide()

func tick(_delta: float) -> void:
	var breath := drift(2.2); var flicker := drift(11.0) * .5 + drift(17.0) * .5; var k := level * power
	if gap > 0.0 and not ending and time >= next:
		spat = time; next = time + gap * randf_range(.6, 1.5); spit.position = Vector3(randf_range(-.4, .4) * size, 0, .06); pop.position.x = spit.position.x; spit.restart()
	var kick := 1.0 - span(spat, spat + .35)
	fade(halo, deep, k * (.2 + .1 * breath + .04 * flicker + .12 * kick), size * (.92 + .16 * breath)); fade(core, hot, k * (.32 + .16 * breath + .1 * flicker + .25 * kick), size * (.95 + .1 * breath + .1 * kick))
	fade(pop, hot, 1.0 - span(spat, spat + .14), size * (.8 + span(spat, spat + .12)), spat * 5.0)
	motes.gravity = Vector3(.9 * (drift(1.7) - .5), .35, 0); glow(lamp, k * (.9 + .5 * breath + .25 * flicker + 1.2 * kick))
