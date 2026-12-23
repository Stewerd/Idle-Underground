# Solid debris that bounces on the floor, settles and shrinks away. One MultiMesh draw per mesh; no physics bodies.
extends Node3D

const SCENE := preload("res://art/runtime/fxchunks.glb")
static var library := {}

var parts: Array[MultiMesh] = []
var body: Array[Dictionary] = []
var floor_y := -10.0        # in this node's space
var gravity := 9.0
var bounce := .38
var age := 0.0

func prepare(names: Array, count: int) -> void:
	if library.is_empty():
		var s := SCENE.instantiate()
		for m in s.find_children("*", "MeshInstance3D", true, false): library[String(m.name)] = m.mesh
		s.free()
	for i in names.size():
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = library[names[i]]
		mm.instance_count = maxi(1, count / names.size() + int(i < count % names.size())); parts.append(mm)
		var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mm.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8)); add_child(n)
	hide(); set_process(false)

## opts: at (Vector3), box (half extents), dir, spread (0 straight .. 1 any way), speed (Vector2), size (Vector2, metres), colors (Array of Color),
## floor (y in this node's space), life (seconds, then shrinks over .35 s), bounce, gravity, seed.
func launch(opts := {}) -> void:
	var r := RandomNumberGenerator.new(); r.seed = opts.seed if opts.has("seed") else randi()
	floor_y = opts.get("floor", -10.0); gravity = opts.get("gravity", 9.0); bounce = opts.get("bounce", .38); age = 0.0; body.clear()
	var box: Vector3 = opts.get("box", Vector3.ONE * .08); var dir: Vector3 = (opts.get("dir", Vector3.UP) as Vector3).normalized(); var spread: float = opts.get("spread", .5)
	var speed: Vector2 = opts.get("speed", Vector2(1.5, 3.0)); var size: Vector2 = opts.get("size", Vector2(.06, .14)); var tints: Array = opts.get("colors", [Color.WHITE]); var life: float = opts.get("life", 1.0)
	for p in parts.size():
		for i in parts[p].instance_count:
			var any := Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1))
			body.append({"p": p, "i": i, "at": opts.get("at", Vector3.ZERO) + any * box, "v": (dir + any * spread).normalized() * r.randf_range(speed.x, speed.y),
				"q": Basis(Vector3(any.y, any.z, any.x).normalized(), r.randf() * TAU), "axis": Vector3(any.z, any.x, any.y).normalized(), "spin": r.randf_range(4, 14), "s": r.randf_range(size.x, size.y), "life": life * r.randf_range(.8, 1.25)})
			var c: Color = tints[r.randi() % tints.size()]; parts[p].set_instance_color(i, c.srgb_to_linear() * r.randf_range(.85, 1.15))
	show(); set_process(true); _process(0.0)

func _process(delta: float) -> void:
	age += delta; var alive := false
	for b in body:
		var left: float = b.life + .35 - age
		if left > 0: alive = true
		b.v.y -= gravity * delta; b.at += b.v * delta; b.q = Basis(b.axis, b.spin * delta) * b.q
		var ground: float = floor_y + b.s * .32
		if b.at.y < ground:
			b.at.y = ground
			if b.v.y < -.5: b.v.y *= -bounce
			else: b.v.y = 0.0
			b.v.x *= .62; b.v.z *= .62; b.spin *= .5
		parts[b.p].set_instance_transform(b.i, Transform3D(b.q.scaled(Vector3.ONE * maxf(.0001, b.s * clampf(left / .35, 0, 1))), b.at))
	if not alive: hide(); set_process(false)
