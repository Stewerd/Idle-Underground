extends Node3D

const FLOOR_Y := -4.0
# Uniform display spacing keeps each cutaway legible regardless of real depth.
const SPACING := 4.65
var deepest := 0
var overview_inset := 0.0
var surround: Node3D
var strata: Array[Node3D] = []

func floor_y(index: int) -> float:
	return FLOOR_Y - SPACING * index

func floor_at(uv: Vector2) -> int:
	var ray := camera.project_ray_origin(uv * Vector2(get_viewport().get_visible_rect().size))
	var dir := camera.project_ray_normal(uv * Vector2(get_viewport().get_visible_rect().size))
	var point := ray - dir * (ray.z / dir.z)
	return clampi(roundi((FLOOR_Y+1.8-point.y)/SPACING),-1,deepest)

const CONTACT := 0.60
const CART_METRES := 1.068
const WALK_SPEED := 0.737
const KIT := {
	"hq": preload("res://art/runtime/hq.glb"),
	"shaft": preload("res://art/runtime/shaft.glb"),
	"surround": preload("res://art/runtime/surround.glb"),
	"backdrop": preload("res://art/runtime/backdrop.glb"),
	"deposit0": preload("res://art/runtime/deposit0.glb"),
	"miner": preload("res://art/runtime/miner.glb"),
	"cart": preload("res://art/runtime/cart.glb"),
	"lift": preload("res://art/runtime/lift.glb")
}
const ATMOSPHERE := preload("res://art/runtime/atmosphere/atmosphere.tscn")
var atmosphere: Node3D
const Outfit = preload("res://view/outfit.gd")
var kit := Outfit.new()
var porter_kit := Outfit.new()
var foreground := false
var miner: Node3D
var cart: Node3D
var lift: Node3D
var crew: Node3D
var pile: Node3D
var cargo: Node3D
var lift_load: Node3D
var anchor: Node3D
var wheel: Node3D
var wire := MeshInstance3D.new()
var refining: AnimationPlayer
var digging: AnimationPlayer
var rolling: AnimationPlayer
var hoist: AnimationPlayer
var hauling: AnimationPlayer
var swing := -1.0
var again := false
var staffed := false
var cycle := 0.0
var work_left := 0.0
const CART_START := 0.9
var stride := 0.0
var camera := Camera3D.new()
var clock := 0.0
var impact := 0.0
var target := -1
var deposits: Array[Node3D] = []
var rooms: Array[Node3D] = []
var loads: Array[Mesh] = []
var active_zone := 0
var ore_light := OmniLight3D.new()

const LIGHT_TINT := ["ffb34e","ff9164","ff985d","ffc798","7ac8ff","ffbc38","51ffbb","955bff"]
const SEALED := 7
var lightweight := OS.has_feature("mobile")

func _ready() -> void:
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.rotation = Vector3(-0.15,0.06,0)
	camera.position = Vector3(0,-0.5,0) + camera.basis.z * 23
	atmosphere = ATMOSPHERE.instantiate()
	atmosphere.rich = not lightweight
	add_child(atmosphere)
	camera.environment = atmosphere.environment
	var floor_origin := Vector3(0,FLOOR_Y,0)
	put("backdrop",Vector3.ZERO)
	var hq := put("hq",Vector3.ZERO)
	wheel = hq.find_child("HeadframeWheel",true,false)
	refining = player(hq,"Refine")
	refining.pause()
	surround = put("surround",floor_origin)
	# Reuse the artist's bedrock behind the cutaways without blocking deeper levels.
	for i in [0,2,4,6]:
		var wall := put("surround",Vector3(0,floor_y(i),-7.3-i*1.2))
		wall.scale.z = 0.45
		wall.visible = false
		strata.append(wall)
	var rock := MeshInstance3D.new()
	var panel := QuadMesh.new()
	panel.size = Vector2(190,90)
	var shale := StandardMaterial3D.new()
	shale.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shale.albedo_color = Color("171528")
	panel.material = shale
	rock.mesh = panel
	rock.position = Vector3(0,-45.8,-21)
	add_child(rock)
	rooms.append(put("shaft",floor_origin))
	deposits.append(put("deposit0",floor_origin))
	for zone in range(1,LIGHT_TINT.size()):
		floor_origin.y = floor_y(zone)
		rooms.append(put_scene("res://art/runtime/area%d.tscn" % zone,floor_origin))
		deposits.append(put_scene("res://art/runtime/deposit%d.glb" % zone,floor_origin))
		show_room(zone,false)
	miner = put("miner",Vector3(2,FLOOR_Y,0))
	kit.dress(miner,0)
	digging = player(miner,"Idle")
	digging.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	crew = put("miner",Vector3(-2.4,FLOOR_Y,1.02))
	porter_kit.dress(crew,3)
	hauling = player(crew,"Walk")
	crew.hide()
	cart = put("cart",Vector3(CART_START,FLOOR_Y,0))
	rolling = player(cart,"Idle")
	pile = cart.find_child("LoadPile",true,false)
	pile.hide()
	cargo = pile.duplicate() as Node3D
	crew.find_child("Load",true,false).add_child(cargo)
	cargo.transform = Transform3D.IDENTITY.scaled(Vector3.ONE*0.48)
	lift = put("lift",Vector3(-4,FLOOR_Y,0))
	hoist = player(lift,"Idle")
	lift_load = pile.duplicate() as Node3D
	lift.find_child("Load",true,false).add_child(lift_load)
	lift_load.transform = Transform3D(Basis.IDENTITY,Vector3(0,0.09,0))
	for zone in LIGHT_TINT.size():
		loads.append(pile.mesh)
		if ResourceLoader.exists("res://art/runtime/load%d.glb" % zone):
			var source: Node = load("res://art/runtime/load%d.glb" % zone).instantiate()
			loads[zone] = source.find_child("LoadPile",true,false).mesh
			source.free()
	anchor = lift.find_child("Cable",true,false)
	var rope := CylinderMesh.new()
	rope.top_radius = 0.024
	rope.bottom_radius = 0.024
	rope.height = 1
	rope.radial_segments = 6
	var iron := StandardMaterial3D.new()
	iron.albedo_color = Color("353944")
	rope.material = iron
	wire.mesh = rope
	add_child(wire)
	ore_light.position = Vector3(2.85,FLOOR_Y+1.25,1.1)
	ore_light.omni_range = 2.4
	ore_light.light_color = Color(LIGHT_TINT[0])
	add_child(ore_light)
	_process(0)

# Hidden rooms stop their machinery and particles.
func show_room(zone: int, on: bool) -> void:
	for n in [rooms[zone],deposits[zone]]:
		n.visible = on
		n.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED


func put(id: String, at: Vector3) -> Node3D:
	return stage(KIT[id].instantiate(),at,id)

func put_scene(path: String, at: Vector3) -> Node3D:
	return stage(load(path).instantiate(),at,path)

func stage(n: Node3D, at: Vector3, id: String) -> Node3D:
	n.position = at
	add_child(n)
	if at.y < 0:
		for mesh in n.find_children("*","VisualInstance3D",true,false):
			mesh.layers = 2
	for marker in n.find_children("Lamp*","Node3D",true,false):
		if marker is MeshInstance3D:
			continue
		var lamp := OmniLight3D.new()
		lamp.light_color = Color(1.0,0.74,0.48)
		lamp.light_energy = 1.9 if id == "shaft" else (0.28 if id == "miner" else 0.7)
		lamp.omni_range = 4.2 if id == "shaft" else 1.8
		lamp.omni_attenuation = 1.3
		marker.add_child(lamp)
		lamp.position = Vector3(0,-0.05,0.25)
	return n

func player(node: Node3D, clip: String) -> AnimationPlayer:
	var ap := node.find_child("AnimationPlayer",true,false) as AnimationPlayer
	ap.play(clip)
	ap.advance(0)
	return ap

func sync(m) -> void:
	kit.finish(m.style)
	var selected := clampi(m.zone,0,mini(m.deepest,LIGHT_TINT.size()-1))
	if deepest != m.deepest:
		deepest = m.deepest
		surround.position.y = floor_y(deepest)
		for j in strata.size():
			strata[j].visible = j*2 < deepest
		for i in rooms.size():
			show_room(i,i <= deepest)
	if selected != active_zone:
		active_zone = selected
		for load_node in [pile,cargo,lift_load]:
			load_node.mesh = loads[selected]
		for actor in [miner,crew,cart,lift]:
			actor.position.y = floor_y(selected)
		ore_light.position.y = floor_y(selected)+1.25
		cycle = 0.0
		pile.hide()
		lift_load.hide()
		if selected == SEALED and not m.seal_seen:
			var seal := rooms[SEALED].get_node("Model/AnimationPlayer") as AnimationPlayer
			seal.play("Discover")
			seal.queue("Work")
			m.seal_seen = true
		ore_light.light_color = Color(LIGHT_TINT[selected])
		impact = 0
	staffed = m.levels[0] > 0
	crew.visible = staffed
	if m.stock[0]+m.stock[1]+m.stock[2] > 0:
		work_left = 1.0

func focus(index: int) -> void:
	target = index

func hit() -> void:
	if swing < 0:
		swing = 0
		digging.play("Mine",0.06)
	else:
		again = true

func animate_miner(delta: float) -> void:
	if swing < 0 and staffed:
		hit()
	digging.advance(delta)
	if swing < 0:
		return
	var before := swing
	swing += delta
	if before < CONTACT and swing >= CONTACT:
		impact = 1
		atmosphere.strike(Vector3(2.9,floor_y(active_zone)+0.7,0.3))
		for id in ["HitChips","HitSparks"]:
			var burst := rooms[active_zone].find_child(id,true,false) as GPUParticles3D
			if burst:
				burst.restart()
	var length := digging.get_animation("Mine").length
	if swing >= length:
		if again or staffed:
			swing = fmod(swing,length)
			again = false
		else:
			swing = -1
			digging.play("Idle",0.1)

func machinery(delta: float) -> void:
	var moving := staffed or work_left > 0 or cycle > 0
	work_left = maxf(0,work_left-delta)
	if moving:
		if not refining.is_playing():
			refining.play()
			hoist.play("Travel")
			rolling.play("Roll")
			rolling.pause()
		cycle += delta
		if cycle >= 4.0:
			cycle = fmod(cycle,4.0) if staffed or work_left > 0 else 0.0
		var x := -0.55+1.45*cos(cycle*PI*0.5)
		cart.position.x = x
		pile.visible = cycle > 0 and cycle < 2
		lift_load.visible = cycle >= 2 and cycle < 3
		rolling.seek(fposmod((x-CART_START)/CART_METRES,1.0)*rolling.current_animation_length,true)
		lift.position.y = floor_y(active_zone) if cycle < 2 else floor_y(active_zone)*(0.5+0.5*cos((cycle-2)*PI))
		if cycle == 0.0:
			hoist.play("Idle")
			rolling.play("Idle")
			refining.pause()
	var a := to_local(anchor.global_position)
	var b := to_local(wheel.global_position)
	wire.position = (a+b)*0.5
	wire.basis = Basis(Quaternion(Vector3.UP,(b-a).normalized())).scaled_local(Vector3(1,a.distance_to(b),1))
	if staffed:
		stride = fmod(stride+delta*WALK_SPEED,6.0)
		var returning := stride >= 3
		crew.position.x = -2.4+minf(stride,6.0-stride)
		crew.rotation.y = PI if returning else 0.0
		cargo.visible = returning
		var clip := "Carry" if returning else "Walk"
		if hauling.current_animation != clip:
			hauling.play(clip,0.08)

func _process(delta: float) -> void:
	var viewport_size := get_viewport().get_visible_rect().size
	var ratio := viewport_size.x / maxf(viewport_size.y,1)
	var center := -0.1 if target < 0 else (1.65 if target == 0 else -2.4)
	var width := maxf(10.6, ratio * (9.4 if target < 0 else 5.2))
	var close_up := target == 2 or foreground
	var focus_x := 0.0
	if close_up:
		center = floor_y(active_zone)+1.09
		focus_x = 1.83
		width = maxf(3.48,ratio*2.85)
	elif target == 1:
		center = floor_y(active_zone)+1.68
		width = maxf(9.96,ratio*4.25)
	elif target < 0:
		var bottom := floor_y(deepest)-1.25
		var top := 4.6
		# Keep the deepest shaft above the status strip even as messages change.
		if deepest > 0:
			bottom -= (top-bottom)*overview_inset/(1.0-overview_inset)
		center = (top+bottom)*0.5
		width = maxf(11.0,ratio*(top-bottom))
	var weight := 1.0 if delta == 0 else 1.0-exp(-7*delta)
	var prev_x := camera.position.x-camera.basis.z.x*23
	camera.rotation.y = lerp_angle(camera.rotation.y,0.31 if close_up else 0.06,weight)
	camera.rotation.x = lerp_angle(camera.rotation.x,-0.04 if target < 0 and not close_up else -0.15,weight)
	camera.position.x = lerpf(prev_x,focus_x,weight)+camera.basis.z.x*23
	camera.position.z = camera.basis.z.z*23
	camera.size = lerpf(camera.size,width,weight)
	camera.position.y = lerpf(camera.position.y,center+camera.basis.z.y*23,weight)
	clock += delta
	ore_light.light_energy = (1.75+0.53*sin(clock*2.4) if active_zone == 7 else 0.7)+impact
	impact = maxf(0,impact-delta*3.6)
	animate_miner(delta)
	machinery(delta)
