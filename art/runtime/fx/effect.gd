# Base for every effect: timing, pooling, colours per depth and small builders. One file per effect in effects/.
# An effect builds its nodes once in build(), restarts them in begin(), and may move things in tick(). Units are metres; origin is where it happens.
extends Node3D

signal finished

const ADD := preload("res://art/runtime/fx/sprite_add.gdshader")
const MIX := preload("res://art/runtime/fx/sprite_mix.gdshader")
const ATLAS := preload("res://art/runtime/textures/fx_atlas.png")
const NOISE := preload("res://art/runtime/textures/fx_noise.png")
const Chunks := preload("res://art/runtime/fx/chunks.gd")
enum Cell { DOT, CORE, PUFF, PUFF2, PUFF3, PUFF4, STREAK, GLINT, STAR, RING, RING_THIN, CRESCENT, CHIP, RAY, SWIRL, GEM }
enum Face { CAMERA, STREAK, FIXED }

# Per depth index: host rock, dust, ore, ore highlight, spark, glow.
const TINTS := [
	["8d8f98", "c9ad8c", "d9cfba", "fff3d6", "ffb653", "ffc27a"],
	["3b4052", "6d7084", "2b3040", "8b97b8", "ff8a3c", "ff6a24"],
	["5f7d78", "a99c86", "ee7630", "ffc9a0", "ff9a4a", "3fd6bd"],
	["7a5a58", "b08a78", "93a0b6", "e6eefa", "ffc36a", "ff9d5c"],
	["6a7aa6", "a3b1d6", "dfe7f5", "ffffff", "cfe6ff", "7ac8ff"],
	["8a5a44", "d1a06a", "f7a71c", "ffe27a", "ffd45a", "ffb63a"],
	["7d7a68", "d0b48a", "d8ae7e", "8ff5cc", "a8ffdc", "51ffbb"],
	["4a4470", "8376b4", "9a63ff", "d9c6ff", "b48cff", "5ce0ff"],
]

var depth := 0
var rich := true          # false halves particle counts and drops the flash light
var length := 1.0         # seconds until the effect hides itself; INF for effects that run until stop()
var time := 0.0
var playing := false
var bursts: Array[CPUParticles3D] = []
var debris: Array[Node] = []

# ---- to override -------------------------------------------------------
func build() -> void: pass
## Recolour for `depth`. Called before begin() whenever the depth changed, and once after build().
func tint() -> void: pass
func begin(_opts: Dictionary) -> void: pass
func tick(_delta: float) -> void: pass

# ---- called by fx.gd ---------------------------------------------------
func setup(at_depth: int, is_rich: bool) -> void:
	rich = is_rich; depth = at_depth; build(); tint(); hide(); set_process(false)

func fire(at_depth: int, opts := {}) -> void:
	if at_depth != depth: depth = at_depth; tint()
	time = 0.0; playing = true; show(); set_process(true)
	# Room lights only reach layer 2, daylight only layer 1.
	var mask := 2 if global_position.y < -.3 else 1
	for n in find_children("*", "VisualInstance3D", true, false):
		if not n is Light3D: n.layers = mask
	begin(opts)

func stop() -> void:
	playing = false; hide(); set_process(false)
	for b in bursts: b.emitting = false
	finished.emit()

func _process(delta: float) -> void:
	time += delta; tick(delta)
	if time >= length and playing: stop()

# ---- colours -----------------------------------------------------------
func rock_color() -> Color: return Color(TINTS[depth][0])
func dust_color() -> Color: return Color(TINTS[depth][1])
func ore_color() -> Color: return Color(TINTS[depth][2])
func shine_color() -> Color: return Color(TINTS[depth][3])
func spark_color() -> Color: return Color(TINTS[depth][4])
func glow_color() -> Color: return Color(TINTS[depth][5])

# ---- builders ----------------------------------------------------------
func sprite(cell: Cell, additive := true, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = ADD if additive else MIX
	m.set_shader_parameter("atlas", ATLAS); m.set_shader_parameter("noise", NOISE); m.set_shader_parameter("cell", cell)
	for k in params: m.set_shader_parameter(k, params[k])
	return m

## One camera-facing card with its own material; animate it with fade().
func card(size: Vector2, mat: ShaderMaterial, at := Vector3.ZERO) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = quad(size); n.material_override = mat; n.position = at
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.extra_cull_margin = 2.0; add_child(n); return n

func fade(n: MeshInstance3D, color: Color, alpha: float, size := 1.0, roll := 0.0) -> void:
	n.visible = alpha > .004 and size > .001; n.scale = Vector3.ONE * maxf(size, .001)
	var c := color.srgb_to_linear(); c.a = alpha
	n.material_override.set_shader_parameter("tint", c); n.material_override.set_shader_parameter("roll", roll)

func quad(size: Vector2, mat: Material = null) -> QuadMesh:
	var q := QuadMesh.new(); q.size = size; q.material = mat; return q

## One-shot particle burst, restarted by hand with restart(). opts: box, dir, spread, speed (Vector2 min, max), gravity, drag (Vector2),
## size (Vector2 min, max), grow (Curve), ramp (Gradient), spin (deg/s), explosive, streak, once.
func burst(amount: int, life: float, mesh: Mesh, opts := {}) -> CPUParticles3D:
	var p := CPUParticles3D.new(); p.emitting = false; p.one_shot = opts.get("once", true); p.amount = amount if rich else maxi(1, int(amount * .5))
	p.lifetime = life; p.mesh = mesh; p.explosiveness = opts.get("explosive", 1.0); p.randomness = .3; p.lifetime_randomness = opts.get("vary", .35)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; p.emission_box_extents = opts.get("box", Vector3.ONE * .04)
	p.direction = opts.get("dir", Vector3.UP); p.spread = opts.get("spread", 45.0); var v: Vector2 = opts.get("speed", Vector2(1, 2))
	p.initial_velocity_min = v.x; p.initial_velocity_max = v.y; p.gravity = opts.get("gravity", Vector3(0, -6.5, 0))
	var d: Vector2 = opts.get("drag", Vector2.ZERO); p.damping_min = d.x; p.damping_max = d.y
	var s: Vector2 = opts.get("size", Vector2(.6, 1.0)); p.scale_amount_min = s.x; p.scale_amount_max = s.y; p.scale_amount_curve = opts.get("grow", null)
	var spin: float = opts.get("spin", 0.0); p.angular_velocity_min = -spin; p.angular_velocity_max = spin
	if spin > 0: p.angle_min = -180; p.angle_max = 180
	p.color_ramp = opts.get("ramp", null); p.particle_flag_align_y = opts.get("streak", false)
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.local_coords = opts.get("local", true); add_child(p); bursts.append(p); return p

## Bouncing solid pieces. names pick meshes from fxchunks.glb: Rock1-3, Ore1-2, Shard1-2, Splinter. See chunks.gd for launch().
func chunks(names: Array, count: int) -> Chunks:
	var c := Chunks.new(); c.prepare(names, count if rich else maxi(1, int(count * .6))); add_child(c); debris.append(c); return c

## Flash or glow light. Null when rich is off, so check before use, or go through glow().
func light(color: Color, reach := 3.0, at := Vector3(0, .2, .7)) -> OmniLight3D:
	if not rich: return null
	var l := OmniLight3D.new(); l.light_color = color; l.omni_range = reach; l.light_energy = 0.0; l.position = at; l.light_specular = .3; add_child(l); return l

func glow(l: OmniLight3D, energy: float) -> void:
	if l: l.light_energy = energy; l.visible = energy > .01

## [[0.0, Color], [1.0, Color], ...] in normal sRGB colours; the sprite shaders expect linear, so it converts.
func ramp(stops: Array) -> Gradient:
	var g := Gradient.new(); g.offsets = PackedFloat32Array(stops.map(func(s): return s[0])); g.colors = PackedColorArray(stops.map(func(s): return (s[1] as Color).srgb_to_linear())); return g

func curve(points: Array) -> Curve:    # [Vector2(t, value), ...]
	var c := Curve.new(); c.max_value = 4.0
	for p in points: c.add_point(p)
	return c

# ---- timing helpers for tick() -------------------------------------------
## 0 to 1 while time runs from a to b.
func span(a: float, b: float) -> float: return clampf((time - a) / maxf(b - a, .0001), 0.0, 1.0)
static func ease_out(t: float) -> float: return 1.0 - pow(1.0 - t, 3.0)
static func ease_in(t: float) -> float: return t * t * t
static func ease_back(t: float) -> float: var u := t - 1.0; return 1.0 + 2.7 * u * u * u + 1.7 * u * u   # overshoots a little
## Rises over `up`, holds, falls over `down`, inside a..b.
func pulse(a: float, b: float, up: float, down: float) -> float: return minf(span(a, a + up), 1.0 - span(b - down, b))
