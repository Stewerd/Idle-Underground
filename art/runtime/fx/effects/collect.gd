# Resource collection: ore pieces leap off the face one after another, arc into the target with light trails, each lands with a pop, then one last glint.
extends "res://art/runtime/fx/effect.gd"
# opts: to (Vector3 from the origin, default the cart), count (1..8, default 5)
# landing_time(i) gives the second at which piece i arrives, for a counter tick or sound.

const Extract := preload("res://art/runtime/fx/effects/mineral_extract.gd")
const MOST := 8
const LINKS := 9                    # streaks per trail
const FLIGHT := .62
var ore: MultiMesh
var trail: MultiMesh
var pops: MultiMesh
var ring: MeshInstance3D
var lamp: OmniLight3D
var library := {}
var count := 5
var to := Vector3(-2.2, .1, -.3)
var side := PackedFloat32Array()
var links := LINKS

func build() -> void:
	library = Extract.pieces(); links = LINKS if rich else 5
	ore = _swarm(library.Piece0, MOST); trail = _swarm(quad(Vector2(.15, 1.0), sprite(Cell.STREAK, true, {"mode": Face.STREAK, "power": 1.5})), MOST * links)
	pops = _swarm(quad(Vector2.ONE * .6, sprite(Cell.GLINT, true, {"power": 2.6})), MOST + 1)
	ring = card(Vector2.ONE * 1.1, sprite(Cell.RING_THIN, true, {"power": 1.5})); lamp = light(Color.WHITE, 2.2); side.resize(MOST)

func _swarm(mesh: Mesh, n: int) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = mesh is QuadMesh; mm.mesh = mesh; mm.instance_count = n
	mm.custom_aabb = AABB(Vector3(-8, -8, -8), Vector3(16, 16, 16)); var node := MultiMeshInstance3D.new(); node.multimesh = mm; node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(node); return mm

func tint() -> void:
	ore.mesh = library["Piece%d" % depth]
	if lamp: lamp.light_color = glow_color()

func _gap() -> float: return minf(.085, .42 / maxi(1, count - 1))
func landing_time(i: int) -> float: return i * _gap() + FLIGHT

func begin(opts: Dictionary) -> void:
	to = opts.get("to", Vector3(-2.2, .1, -.3)); count = clampi(opts.get("count", 5), 1, MOST); length = landing_time(count - 1) + .42
	for i in MOST:
		side[i] = randf_range(-1, 1); ore.set_instance_color(i, Color.WHITE * randf_range(.95, 1.1)); _hide(ore, i); _hide(pops, i)
		for k in links: _hide(trail, i * links + k)
	_hide(pops, MOST); ring.position = to + Vector3(0, .05, .35)
	if lamp: lamp.position = to + Vector3(0, .5, .8)

func _hide(mm: MultiMesh, i: int) -> void: mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * .0001), Vector3.ZERO))

## Pops up off the rock, sails over the miner and drops into the target.
func _path(i: int, u: float) -> Vector3:
	var e := lerpf(u, smoothstep(0.0, 1.0, u), .6); var high := (.75 + .12 * side[i]) * clampf(to.length() / 2.2, .5, 1.5)
	var p := (to + Vector3(.10 * side[i], 0, 0)) * e; var w := pow(u, .9); var hump := 4.0 * w * (1.0 - w)
	return p + Vector3(.12 * side[i], high, .62) * hump

func tick(_delta: float) -> void:
	var g := spark_color().lerp(shine_color(), .25).srgb_to_linear(); var hit := shine_color().lerp(Color("fff4ea"), .7).srgb_to_linear(); var lit := 0.0
	for i in count:
		var t0 := i * _gap(); var u := (time - t0) / FLIGHT; var land := landing_time(i)
		if u <= 0.0: continue
		if u < 1.0:
			var s := .29 * minf(1.0, u * 7.0 + .2) * (1.0 - .35 * ease_in(u))
			ore.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(u * 5.0, u * 8.0 + side[i] * 3.0, side[i])).scaled(Vector3.ONE * s), _path(i, u)))
		else: _hide(ore, i)
		for k in links:
			var a := u - k * .035; var b := a - .05; var alive := 1.0 - float(k) / links
			if b < 0.0 or a > 1.0: _hide(trail, i * links + k); continue
			var p := _path(i, a); var v := p - _path(i, b); var l := maxf(v.length(), .001); var y := v / l; var x := y.cross(Vector3.BACK).normalized()
			trail.set_instance_transform(i * links + k, Transform3D(Basis(x * (.35 + .65 * alive), y * l * 2.6, x.cross(y)), p - v * .5))
			g.a = alive * alive * .8; trail.set_instance_color(i * links + k, g)
		var q := span(land - .01, land + .18)
		if q > 0.0 and q < 1.0:
			_spark(i, to + Vector3(.10 * side[i], .06 + .1 * q, .35), .75 * sin(PI * pow(q, .6)), side[i], hit); lit = maxf(lit, 1.0 - q)
		else: _hide(pops, i)
	var last := landing_time(count - 1); var f := span(last + .02, last + .38)
	_spark(MOST, to + Vector3(0, .16, .4), 1.9 * sin(PI * pow(f, .55)), f * .8, hit)
	fade(ring, spark_color(), .7 * (1.0 - f) if f > 0.0 else 0.0, .3 + .8 * ease_out(f)); glow(lamp, 1.1 * lit + 1.6 * sin(PI * f))

func _spark(i: int, p: Vector3, size: float, roll: float, c: Color) -> void:
	pops.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(size, .0001)), p)); c.a = minf(1.0, size * 1.6); pops.set_instance_color(i, c); pops.set_instance_custom_data(i, Color(roll, 0, 0, 0))
