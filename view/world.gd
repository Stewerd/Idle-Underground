extends Node3D

const FLOOR_Y := -4.0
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
var batches := {}
var sparks := Node3D.new()
var clock := 0.0
var impact := 0.0
var target := -1
var deposits: Array[Node3D] = []
var active_zone := 0
var ore_light := OmniLight3D.new()

# Back wall, secondary stone, rich seam, face highlight, work-light tint.
const PALETTES := [
	["242f42","475467","879bb6","bcd8dc","ffb34e"],
	["343346","625767","15182a","545a79","ff9164"],
	["183938","327372","ce6836","ffae73","ff985d"],
	["372933","753e38","a3523c","c8aaa1","ffc798"],
	["202c50","354970","9daed1","eefbff","7ac8ff"],
	["412e29","78482f","ef9128","ffe370","ffbc38"],
	["183331","4b6e62","c99858","71ffcc","51ffbb"],
	["21193e","4b3372","8951fa","5ffcff","955bff"]
]

# Static parts sharing a pivot are instanced in one draw per primitive.
func part(parent: Node3D, x: float, y: float, z: float, w: float, h: float, d: float, color: String, tilt := 0.0, shape := 0) -> void:
	if not batches.has(parent):
		batches[parent] = {}
	if not batches[parent].has(shape):
		batches[parent][shape] = []
	var basis3 := Basis(Vector3.BACK,tilt).scaled_local(Vector3(w,h,d))
	batches[parent][shape].append([Transform3D(basis3,Vector3(x,y,z)), Color(color)])

func bake() -> void:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	var cone := CylinderMesh.new()
	cone.top_radius = 0
	cone.bottom_radius = 0.5
	cone.height = 1
	cone.radial_segments = 6
	var shapes := [BoxMesh.new(),cone]
	for pivot in batches:
		for kind in batches[pivot]:
			var entries: Array = batches[pivot][kind]
			var inst := MultiMeshInstance3D.new()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = shapes[kind]
			mm.instance_count = entries.size()
			for i in entries.size():
				mm.set_instance_transform(i,entries[i][0])
				mm.set_instance_color(i,entries[i][1])
			inst.multimesh = mm
			inst.material_override = mat
			pivot.add_child(inst)
	batches.clear()

func _ready() -> void:
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.rotation = Vector3(-0.15,0.06,0)
	camera.position = Vector3(0,-0.5,0) + camera.basis.z * 23
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("a4dada")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e1eaff")
	env.ambient_light_energy = 0.67
	camera.environment = env
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-47,-33,0)
	sun.light_color = Color("ffebce")
	sun.light_energy = 1.32
	sun.light_cull_mask = 1
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.light_cull_mask = 2
	fill.rotation_degrees = Vector3(-30,25,0)
	fill.light_color = Color("d3d6e2")
	fill.light_energy = 0.42
	add_child(fill)
	var floor_origin := Vector3(0,FLOOR_Y,0)
	put("backdrop",Vector3.ZERO)
	var hq := put("hq",Vector3.ZERO)
	wheel = hq.find_child("HeadframeWheel",true,false)
	refining = player(hq,"Refine")
	refining.pause()
	put("surround",floor_origin)
	put("shaft",floor_origin)
	deposits.append(put("deposit0",floor_origin))
	for zone in range(1,PALETTES.size()):
		var seam := Node3D.new()
		seam.position = floor_origin
		add_child(seam)
		geology(seam,zone)
		seam.hide()
		deposits.append(seam)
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
	add_child(sparks)
	for i in 7:
		part(sparks,cos(i*0.45),sin(i*0.45),0,0.075,0.16,0.08,"ffbb46",i*0.45)
	bake()
	ore_light.position = Vector3(2.85,FLOOR_Y+1.25,1.1)
	ore_light.omni_range = 2.4
	ore_light.light_color = Color(PALETTES[0][4])
	add_child(ore_light)
	_process(0)

func put(id: String, at: Vector3) -> Node3D:
	var n: Node3D = KIT[id].instantiate()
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

# Only the unsupplied deposits at 10–100 m retain temporary geometry.
func geology(p: Node3D, zone: int) -> void:
	var palette: Array = PALETTES[zone]
	var host: String = palette[1]
	var ore: String = palette[2]
	var shine: String = palette[3]
	# Mineral-bearing strata behind the track and on the exposed cut edge.
	for i in 15:
		var x := -2.85+i*0.49
		var ridge := sin(i*0.69+zone)
		part(p,x,1.44+ridge*0.34,-0.54,0.61,0.34,0.13,host,0.46*cos(i*0.69+zone))
		part(p,x,-0.63+ridge*0.13,1.67,0.56,0.12,0.08,ore,0.21*cos(i*0.69+zone))
		if i%3 == 0:
			part(p,x,1.44+ridge*0.34,-0.45,0.25,0.12,0.05,ore,0.58)
	match zone:
		1,2,3:
			# Granite rubble, compressed coal, patinated pillars and iron slabs.
			var w: float = [0.59,0.85,0.32,0.93][zone]
			var h: float = [0.55,0.34,0.84,0.29][zone]
			for i in 16:
				var angle := sin(i*1.3) * (0.1 if zone == 1 else 0.63)
				var color := shine if i%4 == 0 else ore
				if zone == 2 and i%5 == 0:
					color = host
				part(p,3.47+sin(i*2.5)*0.58,h*0.5+i*0.095,0.4+0.29*cos(i),w,h,0.62,color,angle)
			if zone == 1:
				for i in 5:
					part(p,-1.1,2.75-0.25*i,-0.1,1.53,0.11,0.15,host,-0.08)
			if zone == 2:
				for i in 3:
					part(p,-1.26+i*0.31,2.24,-0.15,0.14,1.39,0.15,ore)
					part(p,-1.26+i*0.31,1.87,-0.15,0.21,0.15,0.23,host)
			if zone == 3:
				for direction in [-1,1]:
					part(p,-1.16,1.68,-0.23,0.18,2.89,0.15,ore,direction*0.91)
		4,5,7:
			for i in 7:
				var height := 0.82+1.24*absf(cos(i*1.24))
				var x := 2.91+i*0.17
				var angle := (3-i)*0.135
				if zone == 5:
					for j in 4:
						part(p,x,0.22+j*0.35+0.18*sin(i),0.23+0.36*cos(i+j),0.43,0.39,0.44,shine if j == 3 else ore,angle+j)
				else:
					part(p,x,height*0.45,0.25+i*0.068,0.43,height,0.42,ore,angle)
					part(p,x-sin(angle)*height*0.52,height*0.45+cos(angle)*height*0.52,0.25+i*0.068,0.46,0.54,0.46,shine,angle,1)
				if zone != 7:
					part(p,-2.1+i*0.36,2.84,-0.22,0.41,height*0.68,0.41,ore,PI,1)
			if zone == 7:
				# Closed seal, never a traversable doorway.
				for i in 8:
					var a := i*PI/4
					part(p,-1.07+0.87*cos(a),1.75+0.87*sin(a),-0.22,0.22,0.68,0.21,ore,a)
					part(p,-1.07+0.87*cos(a),1.75+0.87*sin(a),-0.09,0.11,0.25,0.09,shine,a)
				part(p,-1.07,1.75,-0.15,0.66,0.66,0.24,shine,PI/4)
		6:
			for x in [3.36]:
				part(p,x,1.05,0,0.68,2.1,0.8,host)
				for j in 3:
					part(p,x,0.62+j*0.52,0.45,0.32,0.32,0.11,ore,PI/4)
					part(p,x,0.62+j*0.52,0.54,0.17,0.17,0.08,shine,PI/4)
				for y in [0.15,2.1]:
					part(p,x,y,0,1.07,0.28,1,ore)
			part(p,-1.26,2.38,0,2.65,0.32,0.65,host)

func sync(m) -> void:
	kit.finish(m.style)
	var selected := clampi(m.zone,0,mini(m.deepest,PALETTES.size()-1))
	if selected != active_zone:
		deposits[active_zone].hide()
		active_zone = selected
		deposits[active_zone].show()
		ore_light.light_color = Color(PALETTES[selected][4])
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
		lift.position.y = FLOOR_Y if cycle < 2 else FLOOR_Y*(0.5+0.5*cos((cycle-2)*PI))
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
		center = FLOOR_Y+1.09
		focus_x = 1.83
		width = maxf(3.48,ratio*2.85)
	elif target == 1:
		center = FLOOR_Y+1.68
		width = maxf(9.96,ratio*4.25)
	var weight := 1.0 if delta == 0 else 1.0-exp(-7*delta)
	var prev_x := camera.position.x-camera.basis.z.x*23
	camera.rotation.y = lerp_angle(camera.rotation.y,0.31 if close_up else 0.06,weight)
	camera.position.x = lerpf(prev_x,focus_x,weight)+camera.basis.z.x*23
	camera.position.z = camera.basis.z.z*23
	camera.size = lerpf(camera.size,width,weight)
	camera.position.y = lerpf(camera.position.y,center+camera.basis.z.y*23,weight)
	clock += delta
	ore_light.light_energy = (1.75+0.53*sin(clock*2.4) if active_zone == 7 else 0.7)+impact
	impact = maxf(0,impact-delta*3.6)
	animate_miner(delta)
	machinery(delta)
	sparks.visible = impact > 0
	sparks.position = Vector3(2.8,FLOOR_Y+0.91,0.45)
	sparks.position.y -= 0.36*(1-impact)*(1-impact)
	sparks.scale = Vector3.ONE * maxf(0.01,0.7*(1-impact))
