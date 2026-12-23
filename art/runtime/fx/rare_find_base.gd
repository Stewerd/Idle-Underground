# Shared stage for the two discoveries (rare_find, artifact_find): hero mesh, dimmed backdrop, rays, orbiting sparkles, flight with a tail.
# The camera is orthographic, so everything is moved a few metres along the view axis: same picture, never cut by rock or by the headquarters on the way out.
extends "res://art/runtime/fx/effect.gd"

const HERO := preload("res://art/runtime/fx/rare_find_hero.gdshader")
const RAYS := preload("res://art/runtime/fx/rare_find_rays.gdshader")
const DIM := preload("res://art/runtime/fx/rare_find_dim.gdshader")
const AWAY := Vector3(-4.6, 4.2, 1.0)      # default for opts.to, up and left

var meshes := {}
var hero: MeshInstance3D
var skin: ShaderMaterial
var rays: MeshInstance3D
var beam: ShaderMaterial
var dim: MeshInstance3D
var halo: MeshInstance3D
var pop: MeshInstance3D
var twinkle: MeshInstance3D
var orbit: MultiMesh
var tail: MultiMesh
var lamp: OmniLight3D
var near := Vector3.BACK          # unit vector toward the camera
var rest := Vector3.ZERO          # where the hero hovers
var goal := AWAY
var bend := Vector3.ZERO
var leave := 2.8                  # when it flies off
var arrive := 3.4
var hot := Color.WHITE            # colours of the running discovery
var main := Color.WHITE

func stage(scene: PackedScene) -> void:
	var s := scene.instantiate()
	for m in s.find_children("*", "MeshInstance3D", true, false): meshes[String(m.name)] = m.mesh
	s.free()
	var pool := ShaderMaterial.new(); pool.shader = DIM; dim = card(Vector2.ONE * 3.4, pool)
	beam = ShaderMaterial.new(); beam.shader = RAYS; rays = card(Vector2.ONE, beam)
	halo = card(Vector2.ONE * 1.5, sprite(Cell.CORE, true)); skin = ShaderMaterial.new(); skin.shader = HERO
	hero = MeshInstance3D.new(); hero.material_override = skin; hero.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(hero)
	orbit = swarm(12 if rich else 6, Cell.GLINT, 2.2); tail = swarm(20 if rich else 12, Cell.CORE, 1.5)
	twinkle = card(Vector2.ONE, sprite(Cell.GLINT, true, {"power": 2.6})); pop = card(Vector2.ONE * 1.6, sprite(Cell.STAR, true, {"power": 2.0}))
	lamp = light(Color.WHITE, 3.6)

## Sprites placed by hand every frame in one draw.
func swarm(count: int, cell: Cell, power: float) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = quad(Vector2.ONE); mm.instance_count = count
	mm.custom_aabb = AABB(Vector3(-12, -12, -12), Vector3(24, 24, 24)); var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = sprite(cell, true, {"power": power})
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n)
	for i in count: put(mm, i, Vector3.ZERO, 0.0, Color.WHITE, 0.0)
	return mm

func put(mm: MultiMesh, i: int, at: Vector3, size: float, color: Color, alpha: float) -> void:
	mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * maxf(size, .0001)), at)); var c := color.srgb_to_linear(); c.a = alpha; mm.set_instance_color(i, c)

func aim(hover: Vector3, opts: Dictionary) -> void:
	var cam := get_viewport().get_camera_3d(); near = cam.global_basis.z if cam else Vector3(.06, .15, .99).normalized()
	rest = hover; goal = opts.get("to", AWAY); bend = rest.lerp(goal, .25) + Vector3(.55, -.55, 0)      # dips away first, then swings up

func flight(t: float) -> Vector3:
	return rest.lerp(bend, t).lerp(bend.lerp(goal, t), t)

## 0..1 along the way out, slow start.
func going(at: float) -> float:
	var t := clampf((at - leave) / (arrive - leave), 0.0, 1.0); return t * t * (1.6 - .6 * t)

## Tail and arrival star. The hero itself is placed by the effect.
func fly_off(size: float) -> void:
	var n := tail.instance_count; var on := time > leave and time < arrive + .3
	for i in n:
		var t := going(time - i * .013); var k := 1.0 - i / float(n)
		put(tail, i, flight(t) + near * 2.9, size * (.46 * k * k + .05) * (1.0 - .45 * t), hot.lerp(main, minf(1.0, i / 6.0)), .55 * k if on and t > .002 and t < .999 else 0.0)
	var p := span(arrive - .03, arrive + .27); pop.position = goal + near * 3.2; fade(pop, hot, (1.0 - p) if p > 0 else 0.0, .35 + .6 * ease_out(p), .3)

## Sparkles on two tilted orbits; they pass behind the hero as well.
func circle(centre: Vector3, radius: float, amount: float, size := .17) -> void:
	for i in orbit.instance_count:
		var a := time * (1.5 if i % 2 else -1.15) + i * 2.4; var lean := .42 if i % 2 else -.30; var r := radius * (.85 + .3 * fmod(i * .618, 1.0))
		var at := Vector3(cos(a) * r, sin(a) * r * lean + sin(time * 1.7 + i) * .06 + (.12 * (i % 3 - 1)), sin(a) * r * .8)
		put(orbit, i, centre + at, size * (.55 + .45 * sin(time * 9.0 + i * 1.9)), hot if i % 3 else main, amount)

func shine(color: Color, heart: Color, alpha: float, at: Vector3, size: float, turn: float, grown := 1.0) -> void:
	rays.visible = alpha > .004; rays.position = at; rays.scale = Vector3.ONE * size
	var c := color.srgb_to_linear(); c.a = alpha; beam.set_shader_parameter("tint", c); var h := heart.srgb_to_linear(); beam.set_shader_parameter("heart", Vector3(h.r, h.g, h.b))
	beam.set_shader_parameter("turn", turn); beam.set_shader_parameter("reach", grown)
