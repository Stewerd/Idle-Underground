# Every pickaxe contact: hot flash, streak sparks thrown back off the face, a few chips, a wisp of dust. Plays every 1.4 s, so it stays short and never repeats exactly.
extends "res://art/runtime/fx/effect.gd"
# opts: tier (0 rusty, 1 iron, 2 steel), crit (true for a lucky hit)
# Fire at contact (0.60 s of Mine). Replaces atmosphere.strike; the rooms' HitChips and HitSparks can stay.

const HOT := [Color("ff9a3c"), Color("ffc25a"), Color("c8fff2")]     # flash and spark core per pickaxe
const SPARKS := [9, 15, 22]
const KICK := [.85, 1.0, 1.18]
var sparks: CPUParticles3D
var chips: CPUParticles3D
var dust: CPUParticles3D
var flash: MeshInstance3D
var ring: MeshInstance3D
var lamp: OmniLight3D
var ramps := []
var tier := 0
var crit := false
var roll := 0.0
var kick := 1.0

func build() -> void:
	length = .66
	sparks = burst(SPARKS[0], .42, quad(Vector2(.058, .46), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 2.6})), {"box": Vector3(.03, .05, .03), "spread": 40.0, "gravity": Vector3(0, -7.5, 0),
		"drag": Vector2(1.5, 4), "size": Vector2(.5, 1.15), "grow": curve([Vector2(0, .5), Vector2(.12, 1.0), Vector2(1, .15)]), "streak": true, "vary": .4})
	chips = burst(7, .58, quad(Vector2.ONE * .12, sprite(Cell.CHIP, false)), {"box": Vector3(.05, .08, .03), "dir": Vector3(-.75, .9, .4), "spread": 34.0, "speed": Vector2(1.3, 2.9),
		"gravity": Vector3(0, -9.5, 0), "spin": 620.0, "size": Vector2(.45, 1.1), "grow": curve([Vector2(0, 1), Vector2(.75, 1), Vector2(1, .1)])})
	dust = burst(4, .62, quad(Vector2.ONE * .42, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("9a8d98")})), {"box": Vector3(.05, .07, .03), "dir": Vector3(-.5, .8, .2), "spread": 40.0,
		"speed": Vector2(.35, .9), "gravity": Vector3(0, .2, 0), "drag": Vector2(1.5, 2.2), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .4), Vector2(.3, .9), Vector2(1, 1.3)]), "spin": 50.0})
	flash = card(Vector2.ONE * .82, sprite(Cell.STAR, true, {"power": 3.0}), Vector3(-.03, 0, .22))
	ring = card(Vector2.ONE * 1.3, sprite(Cell.RING_THIN, true, {"power": 1.8}), Vector3(0, 0, .2))
	lamp = light(Color.WHITE, 2.2, Vector3(-.2, .2, .6))

func tint() -> void:
	var s := spark_color(); ramps.clear()
	for i in 3:                                      # white-hot birth, the pick's own heat, then the depth's spark colour
		var h: Color = HOT[i].lerp(s, .3); ramps.append(ramp([[0.0, Color("fffaf0").lerp(HOT[i], .25 if i < 2 else .4)], [.25, h], [.7, s if i < 2 else s.lerp(HOT[2], .45)], [1.0, Color(s.darkened(.35), 0)]]))
	var d := dust_color(); dust.color_ramp = ramp([[0.0, Color(d, 0)], [.1, Color(d, .9)], [.5, Color(d, .65)], [1.0, Color(d, 0)]])
	var r := rock_color(); chips.color_ramp = ramp([[0.0, shine_color()], [.25, r.lightened(.25)], [1.0, r]])

func begin(opts: Dictionary) -> void:
	tier = clampi(opts.get("tier", 0), 0, 2); crit = opts.get("crit", false); roll = randf() * TAU; kick = KICK[tier] * randf_range(.88, 1.12) * (1.25 if crit else 1.0)
	_count(sparks, int(SPARKS[tier] * (1.8 if crit else 1.0))); _count(chips, 12 if crit else 6 + tier)
	sparks.color_ramp = ramps[tier]; sparks.direction = Vector3(-.85, randf_range(.35, 1.0), .35); sparks.spread = 52.0 if crit else 38.0
	sparks.initial_velocity_min = 2.0 * kick; sparks.initial_velocity_max = 5.4 * kick
	if lamp: lamp.light_color = HOT[tier].lerp(spark_color(), .4)
	sparks.restart(); chips.restart(); dust.restart()

func _count(p: CPUParticles3D, n: int) -> void:
	if not rich: n = maxi(3, n / 2)
	if p.amount != n: p.amount = n                   # changing it reallocates, so only when pick or luck changes

func tick(_delta: float) -> void:
	var big := (1.75 if crit else 1.0) * (.72 + .16 * tier); var h: Color = HOT[tier]; var out := .19 if crit else .11
	fade(flash, h, 1.0 - ease_in(span(0, out)), big * (1.0 - .45 * span(0, out)), roll)
	fade(ring, h, .55 * (1.0 - span(.03, .24)) if crit else 0.0, .2 + .85 * ease_out(span(0, .30)))
	glow(lamp, (2.6 if crit else 1.3 + .35 * tier) * pow(1.0 - span(0, .30 if crit else .18), 2))
