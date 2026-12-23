# Runs until stop(): a crystal cluster breathes. Soft halo, a warm heart, motes that rise, and now and then a glint that climbs a facet. 4 draws, no light.
# Origin is the foot of the cluster. stop() lets it fade for .6 s; `playing` stays true until then.
extends "res://art/runtime/fx/effect.gd"
# opts: color (default the depth's glow), size (height of the cluster in metres, default .8), rate (breaths and glints, default 1), lean (Vector3, top of the main crystal from its foot, default straight up)

const FADE := .6
var halo: MeshInstance3D
var heart: MeshInstance3D
var glint: MeshInstance3D
var motes: CPUParticles3D
var hue := Color.WHITE
var bright := Color.WHITE
var size := .8
var rate := 1.0
var lean := Vector3.UP
var phase := 0.0
var ending := -1.0             # time at which stop() was called

func build() -> void:
	length = INF
	halo = card(Vector2.ONE, sprite(Cell.DOT, true, {"power": 1.0})); heart = card(Vector2(.62, 1.0), sprite(Cell.CORE, true, {"power": 1.2})); glint = card(Vector2.ONE, sprite(Cell.GLINT, true, {"power": 2.4}))
	motes = burst(12, 2.6, quad(Vector2.ONE * .085, sprite(Cell.CORE, true, {"power": 1.8})), {"once": false, "explosive": 0.0, "box": Vector3(.35, .25, .1), "dir": Vector3.UP, "spread": 25.0, "speed": Vector2(.10, .30), "gravity": Vector3(0, .05, 0), "size": Vector2(.3, 1.0), "vary": .5})

func begin(opts: Dictionary) -> void:
	hue = opts.get("color", glow_color()); bright = hue.lerp(Color.WHITE, .6); size = opts.get("size", .8); rate = opts.get("rate", 1.0); lean = opts.get("lean", Vector3.UP * size)
	ending = -1.0; phase = fposmod(position.x * 1.7 + position.y * 2.3 + position.z, 1.0)      # neighbours breathe out of step
	halo.position = lean * .5 + Vector3(0, 0, .25 * size); heart.position = lean * .42 + Vector3(0, 0, .30 * size); motes.position = lean * .5 + Vector3(0, 0, .3 * size)
	motes.emission_box_extents = Vector3(.38, .30, .1) * size
	motes.color_ramp = ramp([[0.0, Color(hue, 0)], [.2, bright], [.6, Color(hue, .8)], [1.0, Color(hue, 0)]]); motes.restart(); tick(0.0)

func stop() -> void:
	if not playing or ending >= 0: return
	ending = time; motes.emitting = false

func tick(_delta: float) -> void:
	var on := smoothstep(0.0, .5, time)
	if ending >= 0:
		on *= 1.0 - span(ending, ending + FADE)
		if time >= ending + FADE: super.stop(); return
	var t := (time * rate / 3.4 + phase) * TAU; var b := .5 + .5 * sin(t - .55 * sin(t))           # quick breath in, slow breath out
	fade(halo, hue, on * (.26 + .34 * b), size * (1.9 + .22 * b)); fade(heart, hue.lerp(bright, .3), on * (.16 + .34 * b * b), size * (.95 + .10 * b))
	# The glint climbs from a third of the height to the tip, flares there and is gone.
	var cycle := fposmod(time * rate / 3.4 + phase + .12, 1.0); var p := clampf(cycle / .26, 0.0, 1.0); var edge := lean.cross(Vector3.BACK).normalized() * size * (.10 if int(time * rate / 3.4 + phase) % 2 else -.09)
	glint.position = lean * lerpf(.30, .98, p * p * (3 - 2 * p)) + edge * (1.0 - p) + Vector3(0, 0, .42 * size)
	fade(glint, bright, on * (sin(p * PI) * .7 + (1.0 if p > .6 else 0.0) * sin(clampf((p - .6) / .4, 0, 1) * PI)) if p < 1.0 else 0.0, size * (.40 + .75 * p * p), .25 * p)
