# A wave of light runs through a chamber and wakes its crystals one after another: flash, chime ring, sparkles, slow afterglow.
extends "res://art/runtime/fx/effect.gd"
# opts: targets (Array of Vector3 relative to the origin; default the real crystals of depths 4, 6 and 7, else the ore), color (default the depth's glow), speed (m/s, default 6.5)

const Cards := preload("res://art/runtime/fx/crystal_cards.gd")
const Wave := preload("res://art/runtime/fx/crystal_wave.gd")
const MOST := 12
const SPARKS := 5                  # per crystal
# Crystal positions per depth: x, y above the shaft floor, z a little in front, size in metres. Taken from build_area4, 6 and 7.
const CRYSTALS := {
	4: [Vector4(3.72, 1.45, .55, 1.1), Vector4(2.62, 1.5, -.7, .9), Vector4(2.2, .30, -.9, .6), Vector4(1.42, .50, -.6, .4), Vector4(1.25, 2.1, -1.0, .8), Vector4(-1.05, 2.3, -1.0, .9), Vector4(-2.55, 1.6, -.7, 1.0), Vector4(-3.3, .35, -.8, .7), Vector4(-4.0, 2.6, -.8, .6), Vector4(3.5, 2.8, -.8, .6), Vector4(.35, 2.35, -4.0, 1.3)],
	6: [Vector4(3.55, .95, .9, .8), Vector4(4.0, 1.5, .5, .6), Vector4(.74, 1.12, -1.6, .8), Vector4(-1.22, 1.12, -1.6, .8), Vector4(-.90, 2.76, -.75, .5), Vector4(-.20, 2.76, -.75, .5), Vector4(.50, 2.76, -.75, .5), Vector4(-1.62, 1.35, -.7, .5), Vector4(-.22, 1.75, -2.6, 1.1), Vector4(-2.3, 3.62, 1.65, .4), Vector4(.0, 3.62, 1.65, .4)],
	7: [Vector4(3.42, 1.55, .7, 1.1), Vector4(4.1, 1.75, .5, 1.0), Vector4(3.30, .60, 1.1, .7), Vector4(4.4, .35, 1.2, .6), Vector4(1.92, .25, -.8, .6), Vector4(-.48, 1.36, -1.6, 1.0), Vector4(-.95, .22, -.8, .5), Vector4(-2.62, .25, -.5, .6), Vector4(.5, 3.25, 1.4, .5), Vector4(2.3, 3.1, 1.4, .5), Vector4(-1.6, 3.25, 1.4, .5), Vector4(-3.75, 2.4, -.6, .6)]}
const ORE := [Vector4(3.1, .7, .9, .6), Vector4(3.6, 1.1, .8, .8), Vector4(4.1, .8, .9, .6), Vector4(3.9, 1.7, .5, .7), Vector4(3.4, 1.8, .4, .5)]

var after: Cards
var flashes: Cards
var rings: Cards
var sparkles: Cards
var wave: Wave
var hall: Wave
var star: MeshInstance3D
var lamp: OmniLight3D
var spot: PackedVector3Array
var big: PackedFloat32Array
var hit_at: PackedFloat32Array
var fly: PackedVector3Array
var count := 0
var speed := 6.5
var hue := Color.WHITE
var pale := Color.WHITE

func build() -> void:
	length = 2.3
	after = Cards.new(); after.prepare(MOST, Vector2.ONE * 1.7, sprite(Cell.DOT, true, {"power": 1.3})); flashes = Cards.new(); flashes.prepare(MOST, Vector2.ONE * 1.3, sprite(Cell.STAR, true, {"power": 2.4}))
	rings = Cards.new(); rings.prepare(MOST, Vector2.ONE * 1.5, sprite(Cell.RING_THIN, true, {"power": 1.5})); sparkles = Cards.new(); sparkles.prepare(MOST * SPARKS, Vector2.ONE * .32, sprite(Cell.GLINT, true, {"power": 2.4}))
	for c in [after, rings, flashes, sparkles]: add_child(c)
	wave = Wave.new(); wave.prepare(false, NOISE); add_child(wave); hall = Wave.new(); hall.prepare(true, NOISE); add_child(hall)
	star = card(Vector2.ONE * 1.5, sprite(Cell.STAR, true, {"power": 2.6}), Vector3(0, 0, .3)); lamp = light(Color.WHITE, 3.2)
	spot.resize(MOST); big.resize(MOST); hit_at.resize(MOST); var r := RandomNumberGenerator.new(); r.seed = 8
	for i in MOST * SPARKS: fly.append(Vector3(r.randf_range(-1, 1), r.randf_range(-.4, 1.0), 0).normalized() * r.randf_range(.45, 1.0))

func begin(opts: Dictionary) -> void:
	var tone: Color = opts.get("color", glow_color()); hue = tone.srgb_to_linear(); pale = tone.lerp(Color.WHITE, .65).srgb_to_linear(); speed = opts.get("speed", 6.5)
	wave.paint(tone, tone.lerp(Color.WHITE, .5)); hall.paint(tone, tone.lerp(Color.WHITE, .4))
	if lamp: lamp.light_color = tone
	var given: Array = opts.get("targets", []); var room := Vector3(position.x, position.y + 4.0, position.z); hall.position = Vector3(0, -room.y + .06, 0)
	var from: Array = given if not given.is_empty() else CRYSTALS.get(depth, ORE)
	count = mini(from.size(), MOST); var last := 0.0
	for i in count:
		var t = from[i]; spot[i] = t if t is Vector3 else Vector3(t.x, t.y, t.z) - room; big[i] = .8 if t is Vector3 else t.w
		hit_at[i] = .10 + Vector2(spot[i].x, spot[i].y).length() / speed; last = maxf(last, hit_at[i])
	length = maxf(2.0, last + 1.25)
	for c in [after, rings, flashes, sparkles]: c.clear()
	tick(0.0)

func tick(_delta: float) -> void:
	var r := maxf(0.0, time - .10) * speed; var faint := exp(-r * .30) * (1.0 - smoothstep(7.0, 9.5, r))
	wave.grow(r, .9, .55 * faint * clampf(r * 3.0, 0, 1)); hall.grow(r, 1.5, .9 * faint * clampf(r * 3.0, 0, 1))
	fade(star, glow_color().lightened(.5), pulse(0.0, .38, .08, .28), .4 + .7 * ease_out(span(0, .2)), .3)
	var lit := -1; var newest := -1.0
	for i in count:
		var t := time - hit_at[i]; var s := big[i]; var at := spot[i]
		if t < 0:
			after.drop(i); flashes.drop(i); rings.drop(i)
			for k in SPARKS: sparkles.drop(i * SPARKS + k)
			continue
		if hit_at[i] > newest and t < .5: newest = hit_at[i]; lit = i
		var rise := minf(t / .07, 1.0); var glowing := rise * (.35 + .65 * exp(-t * 5.0)) * (1.0 - smoothstep(.45, 1.2, t))
		after.put(i, at, hue, glowing, s * (.9 + .25 * ease_out(minf(t / .5, 1.0))))
		flashes.put(i, at + Vector3(0, 0, .1), pale, rise * (1.0 - smoothstep(.05, .30, t)), s * (.55 + .5 * minf(t / .12, 1.0)), .4 + i * .5)
		var g := clampf(t / .62, 0.0, 1.0); rings.put(i, at + Vector3(0, 0, .08), hue.lerp(pale, .4), .75 * (1.0 - g) * (1.0 - g), s * (.25 + 1.0 * ease_out(g)))
		for k in SPARKS:
			var j := i * SPARKS + k; var life := .50 + .11 * k; var p := clampf((t - .03 * k) / life, 0.0, 1.0)
			sparkles.put(j, at + fly[j] * s * .75 * ease_out(p) + Vector3(0, .25 * p * p * s, .15), pale, sin(p * PI) * (.6 + .4 * sin(time * 30.0 + j * 2.0)) if t > .03 * k else 0.0, (.5 + .15 * k) * (.6 + .5 * s), .2 * k)
	if lamp and lit >= 0: lamp.position = Vector3(spot[lit].x, minf(spot[lit].y + .1, -1.3 - position.y), spot[lit].z + .6)     # not against the roof
	glow(lamp, 2.6 * (exp(-(time - newest) * 5.0) if lit >= 0 else 0.0))
