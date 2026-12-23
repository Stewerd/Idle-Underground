# New or better tool in the miner's hands: light spirals inward, a held breath, a sharp flash, ring and sparks, then a slow twinkle.
extends "res://art/runtime/fx/effect.gd"
# opts: tier (0 grey-white, 1 green, 2 blue, 3 violet, 4 gold, 5 mythic red-pink and cyan; default 0). signal peak fires at the flash: swap the tool there.
signal peak

const HIT := .5
const MAIN := ["dfe6f2", "5fe06a", "4aa8ff", "b066ff", "ffce45", "ff4f86"]
const SIDE := ["ffffff", "d4ff9a", "b0ecff", "ffb0f4", "fff3b8", "4ff0ff"]
var gather: CPUParticles3D
var sparks: CPUParticles3D
var gems: CPUParticles3D
var twinkle: CPUParticles3D
var swirl: MeshInstance3D
var core: MeshInstance3D
var star: MeshInstance3D
var rays: MeshInstance3D
var ring: MeshInstance3D
var ring2: MeshInstance3D
var lamp: OmniLight3D
var tier := 0
var main := Color.WHITE
var side := Color.WHITE
var hit := true

func build() -> void:
	length = 1.7
	var streaks := quad(Vector2(.034, .24), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 2.4}))
	gather = burst(22, .5, streaks, {"streak": true, "gravity": Vector3.ZERO, "speed": Vector2(.02, .05), "explosive": .75, "vary": 0.0, "size": Vector2(.5, 1.0), "grow": curve([Vector2(0, .1), Vector2(.4, 1), Vector2(.9, .7), Vector2(1, 0)])})
	gather.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE_SURFACE; gather.emission_sphere_radius = .85; gather.radial_accel_min = -12.0; gather.radial_accel_max = -10.0; gather.tangential_accel_min = 2.0; gather.tangential_accel_max = 4.0
	sparks = burst(34, .7, streaks, {"streak": true, "spread": 180.0, "speed": Vector2(1.6, 4.6), "gravity": Vector3(0, -4.0, 0), "drag": Vector2(2.0, 3.5), "size": Vector2(.5, 1.2), "grow": curve([Vector2(0, 1), Vector2(.5, .7), Vector2(1, .05)])})
	gems = burst(9, .95, quad(Vector2.ONE * .13, sprite(Cell.GEM, false, {"shade": Color("7a6aa8")})), {"dir": Vector3(0, 1, .3), "spread": 70.0, "speed": Vector2(1.6, 3.2), "gravity": Vector3(0, -5.5, 0), "drag": Vector2(.4, .9), "spin": 200.0, "grow": curve([Vector2(0, .3), Vector2(.15, 1), Vector2(.75, 1), Vector2(1, 0)])})
	twinkle = burst(12, .8, quad(Vector2.ONE * .3, sprite(Cell.GLINT, true, {"power": 1.9})), {"spread": 180.0, "speed": Vector2(.03, .15), "gravity": Vector3(0, .15, 0), "explosive": .35, "size": Vector2(.35, 1.0), "box": Vector3(.5, .5, .1), "grow": curve([Vector2(0, 0), Vector2(.2, 1), Vector2(.4, .25), Vector2(.62, .85), Vector2(1, 0)])})
	rays = card(Vector2.ONE * 2.6, sprite(Cell.STAR, true), Vector3(0, 0, -.1)); swirl = card(Vector2.ONE * 1.5, sprite(Cell.SWIRL, true, {"power": 1.4})); core = card(Vector2.ONE * .9, sprite(Cell.CORE, true, {"power": 1.8}))
	star = card(Vector2.ONE * 1.7, sprite(Cell.GLINT, true, {"power": 2.6})); ring = card(Vector2.ONE * 2.0, sprite(Cell.RING_THIN, true, {"power": 1.8})); ring2 = card(Vector2.ONE * 1.6, sprite(Cell.RING_THIN, true, {"power": 1.8})); lamp = light(Color.WHITE, 3.0)

func begin(opts: Dictionary) -> void:
	if not hit: peak.emit()     # refired before the flash: the earlier swap still has to happen
	tier = clampi(opts.get("tier", 0), 0, 5); main = Color(MAIN[tier]); side = Color(SIDE[tier]); hit = false; if lamp: lamp.light_color = main
	# Cards come forward along the view, so that the floor and the ore heap do not cut the rings.
	var cam := get_viewport().get_camera_3d(); var ahead := cam.global_basis.z * 1.5 if cam else Vector3(0, 0, .3)
	for n in [swirl, core, star, ring, ring2]: n.position = ahead
	var half := .5 if not rich else 1.0
	for kv in [[gather, 12 + tier * 2], [sparks, 14 + tier * 5], [twinkle, 5 + tier * 2]]: kv[0].amount = maxi(3, int(kv[1] * half))
	# Mythic mixes two hues particle by particle; the others run from pale to full colour.
	var mix := ramp([[0.0, main], [.45, main], [.55, side], [1.0, side]]); var end := ramp([[0.0, Color.WHITE], [.6, Color.WHITE], [1.0, Color(1, 1, 1, 0)]])
	for p in [gather, sparks, twinkle, gems]: p.color_initial_ramp = mix; p.color_ramp = end; p.restart(); p.emitting = p == gather

func stop() -> void:
	if playing and not hit: hit = true; peak.emit()
	super()

func tick(_delta: float) -> void:
	if time >= HIT and not hit:
		hit = true; sparks.restart(); twinkle.restart(); peak.emit()
		if tier >= 3: gems.restart()
	var draw := span(0, HIT - .06); var after := span(HIT, HIT + .16); var big := 1.0 + .07 * tier
	fade(swirl, main, .75 * draw * (1.0 - span(HIT - .08, HIT)), 1.15 - .95 * ease_in(draw), 9.0 * draw * draw)
	fade(core, main.lerp(Color.WHITE, .35), (.75 * draw if time < HIT else 1.0 - span(HIT, HIT + .3)), .25 + .4 * draw if time < HIT else big * (1.0 - .4 * after))
	fade(star, side, (1.0 - after) if time >= HIT else 0.0, big * (.55 + .75 * ease_out(after)), .0)
	fade(rays, main, (.14 + .06 * tier) * pulse(HIT - .02, HIT + .55, .03, .5), big * (.7 + .35 * ease_out(span(HIT, HIT + .5))), .5 * time)
	fade(ring, main, 1.0 - span(HIT + .02, HIT + .34) if time >= HIT else 0.0, big * (.2 + .85 * ease_out(span(HIT, HIT + .4))))
	fade(ring2, side, (1.0 - span(HIT + .12, HIT + .45)) if time >= HIT + .08 and tier >= 2 else 0.0, big * (.2 + .7 * ease_out(span(HIT + .08, HIT + .5))))
	glow(lamp, 1.2 * draw * draw if time < HIT else (3.0 + .3 * tier) * pow(1.0 - span(HIT, HIT + .45), 2))
