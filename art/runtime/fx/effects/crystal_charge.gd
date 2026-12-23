# Sealed Cavern only: the floating crystal draws strands of light out of the hall, brightens, holds its breath, and lets go a silent ring. Then something far below answers, once, very softly.
# Origin is the crystal; a call at (0, 0, 0) uses CRYSTAL. The seal is never touched.
extends "res://art/runtime/fx/effect.gd"

const CRYSTAL := Vector3(-.48, -2.64, -2.05)      # world position in area7
const Cards := preload("res://art/runtime/fx/crystal_cards.gd")
const Wave := preload("res://art/runtime/fx/crystal_wave.gd")
const RUN := preload("res://art/runtime/fx/crystal_charge.gdshader")
const HOLD := 1.15                                # the last strand has arrived
const LET_GO := 1.55
const VIOLET := Color("b06cff")
# Where the strands start, relative to the crystal: runes, clusters and the ore of the hall.
const SOURCES := [Vector3(3.9, .2, 2.6), Vector3(4.4, -.9, 2.9), Vector3(2.4, -1.1, 1.2), Vector3(3.8, .85, 1.2), Vector3(1.5, 1.7, 2.6), Vector3(-1.2, 1.75, 2.6), Vector3(-3.3, 1.35, 1.5), Vector3(-3.7, .35, 1.5), Vector3(-3.2, -.6, 1.5), Vector3(-2.1, -1.1, 1.5), Vector3(-.5, -1.15, 1.2), Vector3(3.1, 1.9, 2.6)]
const STEPS := 18

static var web: ArrayMesh
var strands: MeshInstance3D
var skin: ShaderMaterial
var dots: Cards
var halo: MeshInstance3D
var core: MeshInstance3D
var cross_glint: MeshInstance3D
var ring: Wave
var floor_ring: Wave
var answer: MeshInstance3D
var fall: CPUParticles3D
var lamp: OmniLight3D
var violet := Color.WHITE
var cyan := Color.WHITE

static func path(i: int, t: float) -> Vector3:
	var from: Vector3 = SOURCES[i]; var side := from.cross(Vector3.BACK).normalized() * (.55 if i % 2 else -.55)
	var bend := from * .5 + side + Vector3(0, .35, .3); var end := from.normalized() * .12 + Vector3(0, 0, .25)
	return from.lerp(bend, t).lerp(bend.lerp(end, t), t)

static func weave() -> void:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var uv := PackedVector2Array(); var c := PackedColorArray(); var ix := PackedInt32Array()
	for i in SOURCES.size():
		var tone := Color(fposmod(i * .618, 1.0), .25 + .5 * (i % 3) / 2.0, 0)
		for s in STEPS + 1:
			var t := float(s) / STEPS; var p := path(i, t); var d := (path(i, minf(t + .02, 1.0)) - path(i, maxf(t - .02, 0.0))).normalized(); var b := v.size()
			for k in 2: v.append(p); n.append(d); uv.append(Vector2(t, k)); c.append(tone)
			if s < STEPS: ix.append_array([b, b + 1, b + 2, b + 2, b + 1, b + 3])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ix
	web = ArrayMesh.new(); web.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)

func fire(at_depth: int, opts := {}) -> void:
	if position.is_zero_approx(): position = CRYSTAL
	super.fire(at_depth, opts)

func build() -> void:
	length = 3.0
	if web == null: weave()
	skin = ShaderMaterial.new(); skin.shader = RUN
	strands = MeshInstance3D.new(); strands.mesh = web; strands.material_override = skin; strands.custom_aabb = AABB(Vector3(-5, -3, -1), Vector3(11, 6, 6)); strands.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(strands)
	dots = Cards.new(); dots.prepare(SOURCES.size(), Vector2.ONE * .7, sprite(Cell.STAR, true, {"power": 2.0})); add_child(dots)
	halo = card(Vector2.ONE * 2.6, sprite(Cell.DOT, true, {"power": 1.3}), Vector3(0, 0, .7)); core = card(Vector2(.9, 1.7), sprite(Cell.CORE, true, {"power": 1.8}), Vector3(0, 0, .75)); cross_glint = card(Vector2.ONE * 2.0, sprite(Cell.GLINT, true, {"power": 2.4}), Vector3(0, .05, .8))
	ring = Wave.new(); ring.prepare(false, NOISE); ring.position = Vector3(0, 0, 1.5); add_child(ring); floor_ring = Wave.new(); floor_ring.prepare(true, NOISE); floor_ring.position = Vector3(0, -1.28, 0); add_child(floor_ring)
	answer = card(Vector2(2.6, .7), sprite(Cell.DOT, true, {"power": 1.2}), Vector3(0, -1.18, .95))
	fall = burst(16, 1.2, quad(Vector2.ONE * .085, sprite(Cell.CORE, true, {"power": 1.8})), {"box": Vector3(.30, .25, .1), "dir": Vector3.DOWN, "spread": 25.0, "speed": Vector2(.15, .5), "gravity": Vector3(0, -.9, 0), "size": Vector2(.35, 1.0), "explosive": .5}); fall.position = Vector3(0, -.1, .8)
	lamp = light(Color.WHITE, 4.5, Vector3(0, .1, 1.0))

func tint() -> void:
	violet = VIOLET.srgb_to_linear(); cyan = glow_color().srgb_to_linear()
	skin.set_shader_parameter("near_tint", Vector3(violet.r, violet.g, violet.b) * 1.3); skin.set_shader_parameter("far_tint", Vector3(cyan.r, cyan.g, cyan.b) * 1.2)
	ring.paint(VIOLET, Color("e4d4ff")); floor_ring.paint(VIOLET.lerp(glow_color(), .35), Color("cfeaff"))
	fall.color_ramp = ramp([[0.0, Color(VIOLET, 0)], [.2, Color("e4d4ff")], [.6, VIOLET], [1.0, Color(glow_color(), 0)]])
	if lamp: lamp.light_color = VIOLET.lerp(Color.WHITE, .15)

func begin(_opts: Dictionary) -> void:
	dots.clear(); fall.restart(); fall.emitting = false; fall.hide(); tick(0.0)

func tick(delta: float) -> void:
	skin.set_shader_parameter("head", span(.08, HOLD + .25)); skin.set_shader_parameter("width", .12); skin.set_shader_parameter("alpha", 1.0 - span(HOLD + .1, LET_GO))
	strands.visible = time < LET_GO; dots.visible = time < .95
	for i in SOURCES.size():
		var at: float = .02 + .35 * fposmod(i * .618, 1.0); dots.put(i, SOURCES[i], cyan.lerp(violet, .3), pulse(at, at + .5, .08, .4) if time > at else 0.0, .5 + .5 * span(at, at + .2), i)
	# Fills in steps as the strands arrive, tightens while it holds, then lets go.
	var fill := smoothstep(.35, HOLD, time); var held := span(HOLD, LET_GO); var out := span(LET_GO, LET_GO + .9); var hum := .06 * sin(time * 34.0) * held
	var level := (fill * (.75 + .25 * held) + hum) if time < LET_GO else pow(1.0 - out, 2.0)
	fade(halo, VIOLET, .75 * level, (1.15 - .40 * held) if time < LET_GO else .75 + .8 * ease_out(out)); fade(core, Color("d9b8ff"), .8 * level, .75 + .15 * fill - .15 * held if time < LET_GO else .8)
	fade(cross_glint, Color("f0e4ff"), pulse(HOLD + .1, LET_GO + .35, .30, .28), .35 + .75 * ease_in(span(HOLD + .1, LET_GO)) - .3 * span(LET_GO, LET_GO + .35), 0.0)
	glow(lamp, 4.2 * level)
	var r := ease_out(span(LET_GO, LET_GO + 1.5) * .62) / ease_out(.62) * 6.0; var thin := pulse(LET_GO, LET_GO + 1.35, .06, 1.1)
	ring.grow(r, .55 + .10 * r, .62 * thin); floor_ring.grow(r, 1.8, 1.0 * thin)
	# The answer from beneath: a slow cold breath under the pedestal. Nothing opens.
	if time >= LET_GO and time - delta < LET_GO: fall.show(); fall.restart()
	fade(answer, glow_color(), .6 * pulse(2.05, 3.0, .35, .55), .8 + .25 * span(2.05, 3.0))
