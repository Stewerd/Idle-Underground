# An artifact is uncovered: sand runs off the face, a crusted shape floats up in lamplight, ten signs light around it one by one, the crust falls away, it turns once and flies off.
extends "res://art/runtime/fx/rare_find_base.gd"
# opts: kind 0 mask, 1 winged idol, 2 ammonite in a cradle, 3 astrolabe, 4 jade lantern (default 0), to (as in rare_find), floor (default -.9)
# Moments: first sign at .75 s, revealed at 1.75 s, arrives at `to` at 3.65 s.

const RUNES := preload("res://art/runtime/fx/artifact_find_runes.gdshader")
const SHOW := 1.75
const GOLD := Color("ffb85a")
const JADE := Color("2fe8bc")

var runes: MeshInstance3D
var script_mat: ShaderMaterial
var crumbs: Chunks
var sand: CPUParticles3D
var shed: CPUParticles3D
var dust: CPUParticles3D
var motes: CPUParticles3D
var ring: MeshInstance3D
var kind := 0
var revealed := false
var shape := Vector3.ZERO

func build() -> void:
	length = 3.95; stage(preload("res://art/runtime/fx_artifacts.glb")); leave = 3.05; arrive = 3.65; main = GOLD; hot = Color("fff0c8")
	script_mat = ShaderMaterial.new(); script_mat.shader = RUNES; runes = MeshInstance3D.new(); runes.mesh = meshes["Runes"]; runes.material_override = script_mat; runes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(runes)
	crumbs = chunks(["Rock1", "Rock2"], 12); var grain := quad(Vector2.ONE * .055, sprite(Cell.CHIP, false))
	sand = burst(34, .75, grain, {"box": Vector3(.26, .10, .08), "dir": Vector3(-.1, -.4, .4), "spread": 25.0, "speed": Vector2(.1, .7), "gravity": Vector3(0, -5.5, 0), "explosive": .0, "size": Vector2(.4, 1.1), "spin": 300.0, "vary": .2})
	shed = burst(34, .9, grain, {"box": Vector3(.20, .30, .10), "dir": Vector3(0, .35, .4), "spread": 80.0, "speed": Vector2(.3, 1.9), "gravity": Vector3(0, -5.0, 0), "explosive": .9, "size": Vector2(.4, 1.25), "spin": 400.0})
	dust = burst(12, 1.9, quad(Vector2.ONE * .62, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0, "shade": Color("9a8070")})), {"box": Vector3(.34, .12, .1), "dir": Vector3(-.5, -.1, .5), "spread": 60.0, "speed": Vector2(.25, .9), "gravity": Vector3(0, .05, 0),
		"drag": Vector2(.6, 1.0), "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .3), Vector2(.3, .9), Vector2(1, 1.45)]), "spin": 25.0, "explosive": .35})
	motes = burst(22, 2.6, quad(Vector2.ONE * .055, sprite(Cell.CORE, true, {"power": 1.7})), {"box": Vector3(.8, .6, .3), "spread": 180.0, "speed": Vector2(.05, .22), "gravity": Vector3(0, .05, 0), "explosive": .35, "size": Vector2(.4, 1.2), "grow": curve([Vector2(0, 0), Vector2(.25, 1), Vector2(.7, .9), Vector2(1, 0)])})
	ring = card(Vector2.ONE * 2.4, sprite(Cell.RING, true)); if lamp: lamp.light_color = Color("ffbe70")

func tint() -> void:
	var s := dust_color().lerp(Color("e0b880"), .6); var r := ramp([[0.0, s.lightened(.25)], [.75, s], [1.0, Color(s, 0)]]); sand.color_ramp = r; shed.color_ramp = r
	dust.color_ramp = ramp([[0.0, Color(s, 0)], [.1, Color(s, .8)], [.45, Color(s, .55)], [1.0, Color(s, 0)]]); motes.color_ramp = ramp([[0.0, Color("ffe6a8")], [1.0, GOLD]]); skin.set_shader_parameter("crust_color", s.lerp(Color("c98f4e"), .55).darkened(.12))

func begin(opts: Dictionary) -> void:
	kind = clampi(opts.get("kind", 0), 0, 4); hero.mesh = meshes["Artifact%d" % kind]; revealed = false; aim(Vector3(-.12, .88, 1.0), opts)
	skin.set_shader_parameter("rim", Color("ffd9a0")); skin.set_shader_parameter("rainbow", .3 if kind == 2 else 0.0)
	beam.set_shader_parameter("count", 7.0); beam.set_shader_parameter("soft", .55); if lamp: lamp.position = rest + Vector3(0, .2, .1)
	crumbs.launch({"dir": Vector3(-.4, .25, .6), "spread": .6, "speed": Vector2(.3, 1.2), "size": Vector2(.05, .13), "box": Vector3(.28, .16, .06), "at": Vector3(0, .1, 0), "floor": opts.get("floor", -.9), "life": 1.0, "bounce": .2, "colors": [dust_color(), dust_color().darkened(.2), rock_color()]})
	sand.position = near * 1.5 + Vector3(0, .15, 0); dust.position = near * 1.2; motes.position = rest + near * 3.2; shed.position = rest + near * 3.1
	sand.restart(); dust.restart(); motes.restart(); shed.hide(); tick(0.0)

func tick(_delta: float) -> void:
	if time >= SHOW - .12 and not revealed: revealed = true; shed.show(); shed.restart()
	var out := going(time); var away := span(leave, arrive); var live := 1.0 - span(leave, leave + .3); var lift := smoothstep(0.0, 1.0, span(.35, 1.45)); var shown := span(SHOW - .15, SHOW + .35)
	var there := flight(out) if out > 0 else Vector3(0, -.05, .2).lerp(rest, lift) + Vector3(0, .03 * sin(time * 2.2) * span(1.4, 1.9), 0)
	dim.position = rest * .9 + near * 1.9; fade(dim, Color("120c14"), .74 * smoothstep(0.0, 1.0, span(.15, 1.0)) * live)
	shine(GOLD, Color("ffe6b0"), (.30 * span(.3, 1.4) + .12 * shown) * live, there + near * 2.3, 2.5 + .5 * shown, time * .12, .55 + .45 * ease_out(shown))
	halo.position = there + near * 2.4; fade(halo, GOLD, (.22 * span(.2, .9) - .06 * shown) * (1.0 - .4 * away), 1.25 * (1.0 - .6 * away))
	# Ten signs, one after another; all of them flare when the crust breaks, then they close in behind the artifact.
	var lit := 1.15 * span(.75, 1.62); var c := JADE.srgb_to_linear(); c.a = live; runes.visible = lit > 0 and live > .01; runes.position = rest + near * 2.7; runes.scale = Vector3.ONE * (1.0 + .06 * sin(PI * shown) - .75 * ease_in(1.0 - live)); runes.rotation.z = -.10 * maxf(0.0, time - SHOW) - 1.2 * (1.0 - live)
	script_mat.set_shader_parameter("tint", c); script_mat.set_shader_parameter("heart", Vector3(.42, 1.0, .72)); script_mat.set_shader_parameter("lit", lit); script_mat.set_shader_parameter("flare", pulse(SHOW - .12, SHOW + .55, .10, .5))
	ring.position = rest + near * 2.6; fade(ring, hot, .5 * (1.0 - span(SHOW, SHOW + .5)) if time > SHOW - .02 else 0.0, .3 + .75 * ease_out(span(SHOW, SHOW + .5)))
	hero.visible = time > .12 and time < arrive; hero.position = there + near * 3.0
	hero.scale = Vector3.ONE * maxf(.01, lerpf(.62, 1.16, lift) * (1.0 + .10 * pulse(SHOW - .15, SHOW + .3, .12, .3)) * (1.0 - .78 * pow(away, 1.6)) * (1.0 + .08 * pulse(leave - .16, leave + .1, .1, .14)))
	hero.rotation = Vector3(.10 + .5 * (1.0 - lift), -1.0 + .55 * lift + 1.15 * smoothstep(0.0, 1.0, span(SHOW - .1, leave)) + 5.0 * away * away, .45 * (1.0 - lift))
	skin.set_shader_parameter("crust", 1.0 - .30 * span(.5, SHOW - .15) - .70 * ease_out(span(SHOW - .15, SHOW + .28))); skin.set_shader_parameter("flash", .30 * pulse(SHOW - .06, SHOW + .30, .06, .28)); skin.set_shader_parameter("glow", 1.2 + .8 * shown)
	var sweep := span(SHOW + .5, SHOW + 1.1); skin.set_shader_parameter("glint", -.6 + 1.2 * sweep if sweep > 0 and sweep < 1 else -2.0)
	var s := pulse(SHOW + .68, SHOW + 1.08, .14, .24); twinkle.position = there + near * 3.5 + Vector3(.12, .2, 0); fade(twinkle, hot, s, .3 + .45 * s, time)
	circle(there + near * 3.0, .50 * (1.0 - .6 * away), shown * (1.0 - span(leave + .1, leave + .4)) * .8, .12)
	glow(lamp, (1.1 * span(0, .5) + 1.3 * shown + 1.6 * pulse(SHOW - .05, SHOW + .4, .05, .35)) * live * (1.0 + .06 * sin(time * 13.0)))
	fly_off(1.0)
