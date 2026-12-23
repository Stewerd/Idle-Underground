# A rare mineral is found: light leaks out of cracks, everything holds its breath, the face bursts and a hero gem floats out, turns, and flies off.
extends "res://art/runtime/fx/rare_find_base.gd"
# opts: kind 0..7 (which gem, default the depth), tier 0 rare, 1 epic, 2 legendary (default 0), to (Vector3 from the origin where it ends, default up and left), floor (ground below the origin, default -.9)
# Moments: burst at .72 s, gem at rest from 1.25 s, arrives at `to` at `arrive` (3.0, 3.3 or 3.6 s by tier).

const CRACKS := preload("res://art/runtime/fx/rare_find_cracks.gdshader")
const BREAK := .72
# Per gem: main colour, hot colour, second ray colour for the legendary tier.
const LOOK := [["ff6fb4", "ffe3f0", "ffc27a"], ["ff6a1c", "ffe08a", "ff2f2f"], ["2f7dff", "b8ecff", "3fe6a0"], ["ff5fae", "ffe9a0", "45d8ff"], ["7fb4ff", "ffffff", "b9a6ff"], ["ff9a1e", "fff0b0", "ff5a2a"], ["35e6a0", "e2fff2", "ffc84a"], ["7a4bff", "9af4ff", "5ce0ff"]]
# How loose sparks behave around it: direction, speed, gravity. Embers rise, silver snows down, void draws upward in a thin stream.
const AIR := [[Vector3(0, 1, .2), .5, -.5], [Vector3(0, 1, 0), .7, 1.3], [Vector3(0, .3, 0), .5, -.35], [Vector3(0, .6, 0), .9, -1.6], [Vector3(0, .8, 0), .5, -.6], [Vector3(0, 1, 0), .8, -1.4], [Vector3(0, .5, 0), .4, .35], [Vector3(0, 1, 0), .2, .9]]
const FACING := [0, 6]             # these have a front, so they sway instead of spinning

var cracks: MeshInstance3D
var leak: ShaderMaterial
var stone: Chunks
var shards: Chunks
var dust: CPUParticles3D
var sparks: CPUParticles3D
var air: CPUParticles3D
var ring: MeshInstance3D
var kind := 0
var tier := 0
var size := 1.0
var broken := false
var ground := -.9

func build() -> void:
	length = 3.9; stage(preload("res://art/runtime/fx_gems.glb"))
	leak = ShaderMaterial.new(); leak.shader = CRACKS; cracks = MeshInstance3D.new(); cracks.mesh = meshes["Cracks"]; cracks.material_override = leak; cracks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(cracks)
	stone = chunks(["Rock1", "Rock3"], 16); shards = chunks(["Shard1"], 8)
	dust = burst(9, 1.2, quad(Vector2.ONE * .55, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("8a7d8c")})), {"box": Vector3(.2, .2, .1), "dir": Vector3(-.5, .3, .4), "spread": 80.0, "speed": Vector2(.7, 2.0), "gravity": Vector3(0, .1, 0),
		"drag": Vector2(1.8, 2.6), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .4), Vector2(.25, .9), Vector2(1, 1.3)]), "spin": 40.0})
	sparks = burst(26, .7, quad(Vector2(.045, .30), sprite(Cell.STREAK, true, {"mode": 1, "power": 2.4})), {"dir": Vector3(-.2, .5, .5), "spread": 85.0, "speed": Vector2(2.2, 5.2), "gravity": Vector3(0, -5, 0), "drag": Vector2(2, 4), "size": Vector2(.5, 1.0), "streak": true, "grow": curve([Vector2(0, 1), Vector2(1, .15)])})
	air = burst(16, 1.5, quad(Vector2.ONE * .11, sprite(Cell.GLINT, true, {"power": 2.0})), {"box": Vector3(.34, .26, .2), "spread": 50.0, "explosive": .1, "vary": .5, "size": Vector2(.4, 1.1), "grow": curve([Vector2(0, 0), Vector2(.2, 1), Vector2(1, 0)])})
	ring = card(Vector2.ONE * 2.2, sprite(Cell.RING, true, {"power": 1.2}))

func tint() -> void:
	var d := dust_color(); dust.color_ramp = ramp([[0.0, Color(d, 0)], [.06, Color(d, .9)], [.45, Color(d, .65)], [1.0, Color(d, 0)]])

func begin(opts: Dictionary) -> void:
	kind = clampi(opts.get("kind", depth), 0, 7); tier = clampi(opts.get("tier", 0), 0, 2); size = 1.1 + .13 * tier
	main = Color(LOOK[kind][0]); hot = Color(LOOK[kind][1]); hero.mesh = meshes["Gem%d" % kind]; leave = 2.45 + .3 * tier; arrive = leave + .55; length = arrive + .3
	aim(Vector3(-.12, .86, 1.0), opts)
	skin.set_shader_parameter("rim", hot); skin.set_shader_parameter("rainbow", .85 if kind == 3 else 0.0); skin.set_shader_parameter("glow", 2.4 if kind == 7 else 1.6)
	beam.set_shader_parameter("count", [9.0, 12.0, 16.0][tier]); beam.set_shader_parameter("soft", 0.0); if lamp: lamp.light_color = main.lerp(hot, .25); lamp.position = Vector3(-.2, .35, 1.0)
	var glow_ramp := ramp([[0.0, hot], [.4, main], [1.0, Color(main, 0)]]); sparks.color_ramp = glow_ramp; air.color_ramp = glow_ramp
	var a: Array = AIR[kind]; air.direction = a[0]; air.initial_velocity_min = a[1] * .4; air.initial_velocity_max = a[1]; air.gravity = Vector3(0, a[2], 0); air.position = rest + near * 3.1
	cracks.rotation.z = kind * .8; for b in bursts: b.hide()      # until the burst: a copy stopped halfway may still hold old particles
	stone.hide(); shards.hide(); stone.set_process(false); shards.set_process(false); broken = false; ground = opts.get("floor", -.9); tick(0.0)

func burst_open() -> void:
	broken = true; var k := 1.0 + .12 * tier
	stone.launch({"dir": Vector3(-.45, .75, .5), "spread": .9, "speed": Vector2(1.8, 4.2) * k, "size": Vector2(.07, .19) * k, "box": Vector3(.22, .22, .1), "floor": ground, "life": 1.0, "colors": [rock_color(), rock_color().lightened(.2), rock_color().darkened(.15)]})
	shards.launch({"dir": Vector3(-.35, 1.0, .5), "spread": .9, "speed": Vector2(2.2, 4.0) * k, "size": Vector2(.08, .16), "floor": ground, "life": 1.4, "colors": [main.darkened(.25), main]})
	for b in bursts: b.show(); b.restart()

func tick(_delta: float) -> void:
	if time >= BREAK and not broken: burst_open()
	# Cracks run out in three jerks, then the light is swallowed: one beat of dark before the burst.
	var grow := .42 * ease_out(span(0, .12)) + .28 * ease_out(span(.16, .28)) + .45 * ease_out(span(.32, .46)); var hush := 1.0 - span(.50, .58); var open := span(BREAK - .02, BREAK + .02)
	var c := main.srgb_to_linear(); c.a = maxf(hush, .10) * (1.0 - span(BREAK, BREAK + .12)); var h := hot.srgb_to_linear(); cracks.visible = c.a > .01
	cracks.position = near * 1.6; cracks.scale = Vector3.ONE * (1.0 + .06 * size + .12 * open); leak.set_shader_parameter("tint", c); leak.set_shader_parameter("heart", Vector3(h.r, h.g, h.b)); leak.set_shader_parameter("grow", grow * 1.05)
	var t := time - BREAK; var up := ease_back(span(BREAK, BREAK + .55)); var out := going(time); var away := span(leave, arrive)
	var there := flight(out) if out > 0 else Vector3(0, 0, .2).lerp(rest, up) + Vector3(0, .035 * sin(t * 2.6) * span(BREAK + .5, BREAK + .9), 0)
	var live := 1.0 - span(leave, leave + .25)
	# Backdrop, rays, halo.
	dim.position = rest * .9 + near * 1.9; fade(dim, rock_color().darkened(.86), (.50 * span(.30, .60) + .20 * span(BREAK, BREAK + .35)) * live)
	var turn := time * .35; var grown := ease_out(span(BREAK + .08, BREAK + .75)); var pre := span(.08, .46) * hush
	if time < BREAK: shine(main, hot, .95 * pre, near * 1.7, 1.5 + .7 * pre, turn * 2.0, pre)
	else: shine(main.lerp(Color(LOOK[kind][2]), (.5 + .5 * sin(t * 3.0)) * .55 if tier == 2 else 0.0), hot, (.92 + .04 * tier) * grown * live, there + near * 2.4, (3.0 + .42 * tier) * (1.0 + .04 * sin(t * 5.0)), turn, grown)
	halo.position = there + near * 2.5; fade(halo, main, (.42 * grown + .5 * (1.0 - span(0, .3))) * (1.0 - .5 * away) * open, size * (1.0 - .55 * away))
	# The burst.
	ring.position = near * 2.0; fade(ring, main, .6 * open * (1.0 - span(BREAK, BREAK + .38)), .3 + (.75 + .15 * tier) * ease_out(span(BREAK, BREAK + .38)))
	twinkle.position = there + near * 3.4
	var s := maxf(pulse(BREAK + .78, BREAK + 1.13, .12, .2), pulse(leave - .30, leave + .05, .12, .2)); twinkle.position += Vector3(.13, .16, 0) * size; fade(twinkle, Color.WHITE, s, (.35 + .45 * s) * size, time * 1.2)      # a star rides on the sweeping reflection
	# The gem.
	hero.visible = time >= BREAK and time < arrive; hero.position = there + near * 3.0
	var pinch := 1.0 + .10 * pulse(leave - .16, leave + .10, .10, .14); hero.scale = Vector3.ONE * maxf(.01, size * pinch * lerpf(.25, 1.0, ease_back(span(BREAK, BREAK + .42))) * (1.0 - .78 * pow(away, 1.6)))
	if kind in FACING: hero.rotation = Vector3(.12, -TAU * (1.0 - ease_out(span(BREAK, BREAK + .9))) + .55 * sin(t * 1.7 - .6) + 5.0 * away * away, .06 * sin(t * 1.3))
	else: hero.rotation = Vector3(.16, 1.35 * t - 5.0 * (1.0 - ease_out(span(BREAK, BREAK + .9))) + 6.0 * away * away, .10 + .05 * sin(t * 1.5))
	var sweep := maxf(span(BREAK + .66, BREAK + 1.2), 0.0); var second := span(leave - .42, leave + .1)
	skin.set_shader_parameter("glint", -.55 + 1.1 * second if second > 0 else (-.55 + 1.1 * sweep if sweep > 0 and sweep < 1 else -2.0)); skin.set_shader_parameter("flash", pow(1.0 - span(BREAK, BREAK + .22), 2.0))
	circle(there + near * 3.0, .52 * size * (1.0 - .6 * away), span(BREAK + .3, BREAK + .7) * (1.0 - span(leave + .1, leave + .4)))
	glow(lamp, (1.0 * pre * (.7 + .3 * sin(time * 40.0)) if t < 0 else 4.5 * (1.0 - span(BREAK, BREAK + .4)) + (1.9 + .4 * tier + .25 * sin(t * 5.0)) * live))
	fly_off(size)
	if t < .3: pop.position = near * 2.6; fade(pop, main.lerp(hot, .4), open * pow(1.0 - span(BREAK + .02, BREAK + .24), 1.5), 1.0 + .7 * ease_out(span(BREAK, BREAK + .24)), kind * .5)      # the arrival star doubles as the burst flash
