# Selling at the headquarters: a fountain of stamped gold coins that spin, catch the light, ring on the ground and settle, with warm light behind.
extends "res://art/runtime/fx/effect.gd"
# opts: amount (0..1, how big the sale is, default .5), floor (y of the ground below the point, default -.58)

const Extract := preload("res://art/runtime/fx/effects/mineral_extract.gd")
const MOST := 34
const GOLD := Color("ffc23a")
const PALE := Color("fff0b8")
const GLINTS := 12
var coins: MultiMesh
var glints: MultiMesh
var motes: CPUParticles3D
var flash: MeshInstance3D
var halo: MeshInstance3D
var ring: MeshInstance3D
var lamp: OmniLight3D
var count := 16
var amount := .5
var ground := -.58
var at := PackedVector3Array()
var vel := PackedVector3Array()
var spin := PackedVector3Array()
var born := PackedFloat32Array()

func build() -> void:
	length = 2.4; coins = _swarm(Extract.pieces().Coin, MOST); glints = _swarm(quad(Vector2.ONE * .46, sprite(Cell.GLINT, true, {"power": 2.6})), GLINTS)
	at.resize(MOST); vel.resize(MOST); spin.resize(MOST); born.resize(MOST)
	motes = burst(20, 1.1, quad(Vector2.ONE * .10, sprite(Cell.GLINT, true, {"power": 2.4})), {"explosive": .6, "box": Vector3(.12, .05, .1), "dir": Vector3.UP, "spread": 34.0, "speed": Vector2(1.2, 3.4), "gravity": Vector3(0, -2.4, 0),
		"drag": Vector2(.8, 1.6), "size": Vector2(.6, 1.8), "grow": curve([Vector2(0, .2), Vector2(.15, 1), Vector2(.5, .45), Vector2(.7, 1), Vector2(1, 0)]), "ramp": ramp([[0.0, PALE], [.5, GOLD], [1.0, Color(GOLD, 0)]])})
	halo = card(Vector2.ONE * 2.4, sprite(Cell.DOT), Vector3(0, .35, -.1)); flash = card(Vector2.ONE * 1.5, sprite(Cell.STAR, true, {"power": 2.2}), Vector3(0, .05, .3)); ring = card(Vector2.ONE * 1.5, sprite(Cell.RING_THIN, true, {"power": 1.4}), Vector3(0, .15, .25))
	lamp = light(Color("ffc060"), 3.2, Vector3(0, .5, .9))

func _swarm(mesh: Mesh, n: int) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = mesh is QuadMesh; mm.mesh = mesh; mm.instance_count = n
	mm.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8)); var node := MultiMeshInstance3D.new(); node.multimesh = mm; node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(node); return mm

func begin(opts: Dictionary) -> void:
	amount = clampf(opts.get("amount", .5), 0, 1); ground = opts.get("floor", -.58); count = int(lerpf(7, MOST, amount)); if not rich: count = maxi(6, int(count * .6))
	for i in MOST:
		var a := i * 2.39996 + randf_range(-.4, .4); var out := randf_range(.45, 1.35) * lerpf(.75, 1.15, amount)
		born[i] = .05 + (float(i) / count) * lerpf(.18, .62, amount); at[i] = Vector3(randf_range(-.06, .06), 0, randf_range(0, .1)); vel[i] = Vector3(cos(a) * out, randf_range(2.6, 3.7) * lerpf(.85, 1.12, amount), absf(sin(a)) * out * .6)
		spin[i] = Vector3(randf_range(7, 15), randf() * TAU, randf() * TAU); coins.set_instance_color(i, Color.WHITE * randf_range(.92, 1.08)); _place(coins, i, at[i], .0001)
	for i in GLINTS: _place(glints, i, Vector3.ZERO, .0001)
	motes.restart()

func _place(mm: MultiMesh, i: int, p: Vector3, s: float) -> void: mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(s, .0001)), p))

func tick(delta: float) -> void:
	var k := lerpf(.7, 1.15, amount); var pale := PALE.srgb_to_linear()
	fade(flash, PALE, 1.0 - span(.03, .2), k * (.55 + .5 * ease_out(span(0, .2))), .2); fade(ring, GOLD, .7 * (1.0 - span(.04, .3)), k * (.25 + .8 * ease_out(span(0, .4))))
	fade(halo, GOLD, .26 * pulse(0, 1.1, .08, .8), k); glow(lamp, .7 * k * pulse(0, 1.4, .06, 1.1))
	for i in count:
		var t := time - born[i]
		if t < 0.0: continue
		vel[i].y -= 7.5 * delta; at[i] += vel[i] * delta; var lying := 0.0
		if at[i].y < ground + .035:
			at[i].y = ground + .035; vel[i] = Vector3(vel[i].x * .6, -vel[i].y * .36 if vel[i].y < -.7 else 0.0, vel[i].z * .6); spin[i].x *= .55
		if at[i].y < ground + .05 and absf(vel[i].y) < .3: lying = 1.0; spin[i].x = 0.0; spin[i].y = lerp_angle(spin[i].y, PI * roundf(spin[i].y / PI) + .22, minf(1.0, delta * 14.0))
		spin[i].y += spin[i].x * delta
		var s := .215 * minf(1.0, .3 + t * 8.0) * (1.0 - ease_in(span(length - .5 + .1 * fmod(i * .618, 1.0), length - .1 + .1 * fmod(i * .618, 1.0) - .02)))
		coins.set_instance_transform(i, Transform3D((Basis(Vector3.UP, spin[i].z) * Basis(Vector3.RIGHT, spin[i].y)).scaled(Vector3.ONE * maxf(s, .0001)), at[i]))
		if i < GLINTS:                                   # the first coins flash at the top of their arc, then again on the ground
			var g := maxf(sin(PI * span(born[i] + .30, born[i] + .56)), .7 * lying * sin(PI * span(1.35 + .05 * i, 1.6 + .05 * i)))
			_place(glints, i, at[i] + Vector3(0, .03, .12), g); pale.a = g; glints.set_instance_color(i, pale); glints.set_instance_custom_data(i, Color(time * 1.5 + i, 0, 0, 0))
