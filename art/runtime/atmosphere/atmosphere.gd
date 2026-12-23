# Kit 2 mood: dusk light, sky, halos, mist, light shafts, particles and ambient life. Gameplay needs only:
#   add_child(atmosphere); camera.environment = atmosphere.environment; atmosphere.strike(point) at pickaxe contact.
# Origin is the headquarters ground (y 0), first shaft floor at y -4.
extends Node3D

const NOISE := preload("res://art/runtime/textures/fx_noise.png")
const SHADERS := {
	"Water": preload("res://art/runtime/atmosphere/water.gdshader"),
	"Flag": preload("res://art/runtime/atmosphere/flag.gdshader"),
}
const GLOW := preload("res://art/runtime/atmosphere/glow.gdshader")
const BEAM := preload("res://art/runtime/atmosphere/beam.gdshader")
const HAZE := preload("res://art/runtime/atmosphere/haze.gdshader")
const SKY := preload("res://art/runtime/atmosphere/sky.gdshader")
const FACING := Vector3(-0.15, 0.06, 0)   # matches the gameplay camera so cards face it

@export var environment: Environment = preload("res://art/runtime/atmosphere/dusk.tres")
## Turn off on low-end phones: drops sun shadows and half of the particles.
@export var rich := true

var into: Node3D = self   # helpers below add to this node
var areas := {}
var chips: CPUParticles3D
var puff: CPUParticles3D
var flash: OmniLight3D

func _ready() -> void:
	_lights(); _sky(); _surface(); _strike_effects()
	scenery("res://art/runtime/life.glb")
	show_area(0)

## Call when the player changes shaft. Only the 5 m tunnel mood lives here; areas 1-7 are self-contained scenes.
func show_area(index: int) -> void:
	if not areas.has(0):
		var n := Node3D.new(); n.name = "Area0"; areas[0] = n; add_child(n); into = n; _tunnel(); into = self
	areas[0].visible = index == 0

func _light(rot: Vector3, color: Color, energy: float, mask: int, shadow := false) -> void:
	var l := DirectionalLight3D.new(); l.rotation_degrees = rot; l.light_color = color; l.light_energy = energy; l.light_cull_mask = mask
	l.shadow_enabled = shadow; l.shadow_caster_mask = 1; l.shadow_bias = .05; l.shadow_normal_bias = 1.4; l.shadow_opacity = .8
	l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; l.directional_shadow_max_distance = 40.0
	add_child(l)

func _lights() -> void:
	_light(Vector3(-24, 48, 0), Color("ffb184"), 2.0, 1, rich)      # low sun from the right, long shadows
	_light(Vector3(-32, -150, 0), Color("ff8fa8"), 1.0, 1)          # rose rim along the rooflines
	_light(Vector3(-38, -30, 0), Color("9a9ac8"), .42, 2)           # cool underground fill, first shaft and below
	flash = OmniLight3D.new(); flash.light_color = Color("ffd08a"); flash.omni_range = 3.0; flash.light_energy = 0.0; add_child(flash)

func _mat(shader: Shader, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = shader
	for k in params: m.set_shader_parameter(k, params[k])
	return m

func _card(size: Vector2, at: Vector3, mat: Material, roll := 0.0) -> MeshInstance3D:
	var q := QuadMesh.new(); q.size = size; var n := MeshInstance3D.new(); n.mesh = q; n.material_override = mat
	n.position = at; n.rotation = FACING + Vector3(0, 0, roll); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; into.add_child(n); return n

func _sky() -> void:
	# At z -24 the pitched camera lifts things by about 3.6 m: the card spans apparent y 1.4 .. 13.4.
	_card(Vector2(60, 12), Vector3(0, 3.8, -24), _mat(SKY, {"noise": NOISE}))

func haze(size: Vector2, at: Vector3, tint: Color, drift := .006) -> void:
	_card(size, at, _mat(HAZE, {"noise": NOISE, "tint": tint, "drift": drift}))

const LAMP := Color(1.0, .56, .24)
const WINDOW := Color(1.0, .62, .30)

func _surface() -> void:
	var spots := []
	for p in [Vector3(-3.22, 1.34, .95), Vector3(-.99, .76, 1.5), Vector3(2.70, .76, 1.5), Vector3(-.74, .98, .75), Vector3(.30, .98, .75)]:
		spots.append([p, 1.3, LAMP, .55, .18])
	for p in [Vector3(-.89, 1.92, .7), Vector3(-.22, 1.90, .7), Vector3(.46, 1.92, .7), Vector3(-.89, .98, .6), Vector3(.45, .98, .6),
			Vector3(-2.58, 1.77, -.5), Vector3(-1.78, 1.77, -.5), Vector3(1.52, 2.17, -.5), Vector3(4.12, 2.24, -.4), Vector3(-.84, 3.24, -.3)]:
		spots.append([p, .95, WINDOW, .34, .04])
	spots.append([Vector3(2.26, .34, .35), 1.7, Color(1.0, .42, .16), .75, .4]); spots.append([Vector3(3.42, .72, .4), .8, LAMP, .6, .3])
	halos(spots)
	drift(22, Vector3(1.0, .9, .9), Vector3(4.2, .7, .5), dots(Color(1.0, .86, .45, .95), .07), 5.0, Vector3(.10, .08, .02))       # fireflies
	var soot := drift(16, Vector3(2.98, 3.55, -.2), Vector3(.05, .02, .05), dots(Color(.98, .70, .68, .5), .62, false), 5.0, Vector3(.10, .42, 0), 9.0)
	soot.gravity = Vector3(.10, 0, 0); soot.scale_amount_curve = _ramp(.35, 1.5)
	drift(10, Vector3(2.26, 1.62, -.02), Vector3(.05, .02, .05), dots(Color(1.0, .50, .18), .05), 2.4, Vector3(.10, .55, 0), 16.0)

func _tunnel() -> void:
	var spots := []
	for p in [Vector3(-1.55, -1.58, .8), Vector3(.62, -1.64, .75), Vector3(2.62, -1.60, .5), Vector3(-2.72, -2.22, -.4)]:
		spots.append([p, 2.6, LAMP, .34, .22]); spots.append([p, .75, LAMP, .75, .22])
	halos(spots)
	beam(Vector2(1.7, 4.4), Vector3(-3.95, -1.95, -.55), .05, Color("ffc08a"), .55)   # dusk light falling down the lift well
	drift(46, Vector3(.6, -2.4, .3), Vector3(3.6, 1.3, 1.0), dots(Color(1.0, .74, .46, .7), .055), 7.0, Vector3(.05, .04, 0))
	scenery("res://art/runtime/vista.glb")

## Each spot: [position, diameter, colour, strength, flicker 0..1]. One draw call for the whole list.
func halos(spots: Array) -> void:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true
	var q := QuadMesh.new(); q.size = Vector2.ONE; mm.mesh = q; mm.instance_count = spots.size(); var face := Basis.from_euler(FACING)
	for i in spots.size():
		var s: Array = spots[i]; mm.set_instance_transform(i, Transform3D(face.scaled(Vector3.ONE * s[1]), s[0] + face.z * .12))
		mm.set_instance_color(i, s[2] * s[3]); mm.set_instance_custom_data(i, Color(fposmod(i * .37, 1.0), s[4], 0, 0))
	var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = _mat(GLOW); n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; into.add_child(n)

func beam(size: Vector2, at: Vector3, roll: float, tint: Color, power: float) -> void:
	_card(size, at, _mat(BEAM, {"noise": NOISE, "tint": tint, "power": power}), roll)

func dots(tint: Color, size: float, additive := true) -> QuadMesh:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true; m.albedo_color = tint; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if additive: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var g := GradientTexture2D.new(); g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(.5, 0); g.width = 32; g.height = 32
	g.gradient = Gradient.new(); g.gradient.set_color(0, Color.WHITE); g.gradient.set_color(1, Color(1, 1, 1, 0)); m.albedo_texture = g
	var q := QuadMesh.new(); q.size = Vector2.ONE * size; q.material = m; return q

func drift(amount: int, at: Vector3, box: Vector3, mesh: Mesh, life: float, velocity: Vector3, spread := 180.0) -> CPUParticles3D:
	var p := CPUParticles3D.new(); p.amount = amount if rich else maxi(1, amount / 2); p.position = at; p.mesh = mesh; p.lifetime = life; p.preprocess = life
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; p.emission_box_extents = box; p.gravity = Vector3.ZERO
	p.direction = velocity.normalized() if velocity.length() > 0 else Vector3.UP; p.spread = spread; p.initial_velocity_min = velocity.length() * .5; p.initial_velocity_max = velocity.length() * 1.2
	p.scale_amount_min = .4; p.scale_amount_max = 1.0; var g := Gradient.new(); g.offsets = [0.0, .25, .7, 1.0]; g.colors = [Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)]
	p.color_ramp = g; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; into.add_child(p); return p

func _strike_effects() -> void:
	chips = drift(16, Vector3.ZERO, Vector3(.05, .05, .05), dots(Color(1.0, .72, .32), .085), .55, Vector3(-1.5, 1.5, .8), 55.0)
	chips.one_shot = true; chips.emitting = false; chips.explosiveness = 1.0; chips.gravity = Vector3(0, -6.5, 0); chips.preprocess = 0; chips.initial_velocity_max = 3.4
	puff = drift(7, Vector3.ZERO, Vector3(.10, .10, .05), dots(Color(.92, .84, .76, .42), .55, false), .9, Vector3(-.4, .45, .1), 60.0)
	puff.one_shot = true; puff.emitting = false; puff.explosiveness = .95; puff.preprocess = 0; puff.scale_amount_curve = _ramp(.4, 1.4)

func _ramp(a: float, b: float) -> Curve:
	var c := Curve.new(); c.max_value = 2.0; c.add_point(Vector2(0, a)); c.add_point(Vector2(1, b)); return c

func scenery(path: String) -> void:
	if not ResourceLoader.exists(path): return
	var n: Node3D = load(path).instantiate(); into.add_child(n)
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat: Material = m.mesh.surface_get_material(i)
			if mat and SHADERS.has(mat.resource_name):
				m.set_surface_override_material(i, _mat(SHADERS[mat.resource_name], {"noise": NOISE} if mat.resource_name == "Water" else {}))
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		for clip in ap.get_animation_list(): ap.get_animation(clip).loop_mode = Animation.LOOP_LINEAR; ap.play(clip)

## Pickaxe contact: chips, a dust puff and a quick warm flash at a point in this node's space.
func strike(at := Vector3(2.9, -3.3, .3)) -> void:
	chips.position = at; chips.restart(); puff.position = at; puff.restart()
	flash.position = at + Vector3(-.2, .2, .7); var t := create_tween(); flash.light_energy = 2.6; t.tween_property(flash, "light_energy", 0.0, .22)
