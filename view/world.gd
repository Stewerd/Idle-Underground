# Procedural stand-ins for Claude's GLBs. All dimensions are in meters.
extends Node3D

const IRON := "253748"
const TIMBER := "b56636"
const MINT := "43b29d"
const GOLD := "ffbb46"
const LAMP := "fff3b3"
const FLOOR_Y := -4.4
var camera := Camera3D.new()
var batches := {}
var cart := Node3D.new()
var lift := Node3D.new()
var tool := Node3D.new()
var crew := Node3D.new()
var rotor := Node3D.new()
var sparks := Node3D.new()
var clock := 0.0
var impact := 0.0
var travel := 0.0
var working := false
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
	add_child(sun)
	for node in [lift,cart,tool,crew,rotor,sparks]:
		add_child(node)
	landscape()
	headquarters()
	tunnel()
	machinery()
	bake()
	_process(0)

func landscape() -> void:
	for i in range(-7,8):
		part(self,i*2.4,-1,-8,7,8+3*cos(i*2.8),4,"79afb6",0,1)
		part(self,i*1.6,-1,-5,4,5+2*sin(i*2.4),2,"588b94",0,1)
		for j in 3:
			part(self,i*1.3,0.45+j*0.55,-3,1.8-j*0.35,1.7,1.6,"32666a" if j<2 else "42877b",0,1)
	part(self,0,-12,-2.4,40,24,1,"192535")
	for i in range(-13,14):
		for j in 4:
			var x := i*0.94
			if (x > -5 and x < 4 and j in [1,2]) or (x > -5 and x < -3 and j == 0):
				continue
			var c: String = ["634740","374458","2b364b","222b40"][j]
			part(self,x,-0.88-j*1.55,0,1.17,1.55,2.7+0.32*sin(i*13+j),c,0.14*sin(i+j))
	part(self,0,-13,0,40,14,3,"1b2638")
	part(self,7.5,-0.12,0,21,0.23,3.2,"7da65b")
	part(self,-11.5,-0.12,0,13,0.23,3.2,"7da65b")
	part(self,0,FLOOR_Y-0.11,0,11,0.22,3,"475467")

func headquarters() -> void:
	part(self,0,1,0,5.1,2,2,TIMBER)
	for i in range(-7,8):
		part(self,i*0.34,1,1,0.31,2,0.1,"d28a4d")
	for side in [-1,1]:
		part(self,side*1.35,2.35,0,3,0.32,2.7,IRON,-side*0.29)
		part(self,side*1.35,2.49,0,3,0.12,2.82,"3a7678",-side*0.29)
		part(self,side*2.4,1,1.1,0.24,2,0.24,"75432f")
		for i in 3:
			part(self,side*(1+i*0.4),1.19,1.09,0.32,0.69,0.12,LAMP)
	part(self,0,0.83,1.12,1.18,1.66,0.1,IRON)
	part(self,0,0.78,1.22,0.94,1.56,0.1,MINT)
	part(self,0.28,0.78,1.31,0.12,0.12,0.1,GOLD)
	part(self,3.65,1.45,-0.3,0.65,2.9,0.65,IRON)
	for i in 3:
		part(self,3.65,2.05+i*0.41,-0.3,0.76,0.19,0.76,"d67446")
	part(self,3.65,0.8,0.45,1.96,1.6,1.72,MINT)
	part(self,3.65,1.6,0.45,2.2,0.19,1.91,IRON)
	rotor.position = Vector3(3.65,0.8,1.38)
	for i in 4:
		part(rotor,0,0,0,1.18,0.21,0.15,IRON,i*PI/4)
	part(rotor,0,0,0.1,0.56,0.56,0.2,GOLD,PI/4)

func tunnel() -> void:
	var y := FLOOR_Y
	for zone in PALETTES.size():
		var deposit := Node3D.new()
		deposit.name = "Deposit%d" % zone
		deposit.position.y = FLOOR_Y
		add_child(deposit)
		deposits.append(deposit)
		geology(deposit,zone)
		deposit.visible = zone == 0
	ore_light.position = Vector3(3.1,y+1.55,1.75)
	ore_light.omni_range = 2.4
	ore_light.light_color = Color(PALETTES[0][4])
	add_child(ore_light)
	for x in [-2.7,0.55,3.65]:
		part(self,x,y+1.5,-0.38,0.24,3.1,0.36,TIMBER)
		for side in [-1,1]:
			part(self,x+side*0.39,y+2.48,-0.36,0.18,1.24,0.3,TIMBER,-side*0.73)
		part(self,x,y+2.16,-0.09,0.37,0.62,0.24,IRON)
		part(self,x,y+2.16,0.08,0.24,0.37,0.25,LAMP)
		var light := OmniLight3D.new()
		light.position = Vector3(x,y+2.16,0.5)
		light.light_color = Color("ffb34e")
		light.light_energy = 2.3
		light.omni_range = 2.5
		add_child(light)
	part(self,0.6,y+3,-0.35,8.1,0.29,0.52,TIMBER)
	part(self,0,y+0.08,1.13,5.7,0.12,0.12,"9eb9c7")
	for i in 7:
		part(sparks,cos(i*0.45),sin(i*0.45),0,0.1,0.18,0.1,GOLD,i*0.45)

func geology(p: Node3D, zone: int) -> void:
	var palette: Array = PALETTES[zone]
	var host: String = palette[1]
	var ore: String = palette[2]
	var shine: String = palette[3]
	part(p,0,1.52,-1.1,10,3.4,1,palette[0])
	# Mineral-bearing strata behind the track and on the exposed cut edge.
	for i in 15:
		var x := -2.85+i*0.49
		var ridge := sin(i*0.69+zone)
		part(p,x,1.44+ridge*0.34,-0.54,0.61,0.34,0.13,host,0.46*cos(i*0.69+zone))
		part(p,x,-0.63+ridge*0.13,1.67,0.56,0.12,0.08,ore,0.21*cos(i*0.69+zone))
		if i%3 == 0:
			part(p,x,1.44+ridge*0.34,-0.45,0.25,0.12,0.05,ore,0.58)
	match zone:
		0,1,2,3:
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
			for x in [-2.09,-0.43,3.36]:
				part(p,x,1.05,0,0.68,2.1,0.8,host)
				for j in 3:
					part(p,x,0.62+j*0.52,0.45,0.32,0.32,0.11,ore,PI/4)
					part(p,x,0.62+j*0.52,0.54,0.17,0.17,0.08,shine,PI/4)
				for y in [0.15,2.1]:
					part(p,x,y,0,1.07,0.28,1,ore)
			part(p,-1.26,2.38,0,2.65,0.32,0.65,host)

func machinery() -> void:
	for side in [-1,1]:
		part(self,-4+side*0.83,-1.1,0,0.18,6.8,0.27,IRON)
		part(self,-4+side*0.53,-1.35,-0.22,0.056,7,0.06,"8899a9")
		part(cart,side*0.47,0.27,0.38,0.33,0.33,0.21,IRON,0.78)
		part(lift,side*0.66,0.75,0.51,0.11,1.5,0.16,GOLD)
	part(self,-4,2.23,0,2,0.31,0.61,GOLD)
	part(lift,0,0.37,0,1.43,0.74,1.11,MINT)
	part(lift,0,1.48,0,1.46,0.17,1.22,GOLD)
	part(cart,0,0.67,0,1.28,0.59,0.87,MINT)
	part(cart,0,0.99,0,1.45,0.12,1,IRON)
	for actor in [self,crew]:
		var x := 1.86 if actor == self else -1.91
		for side in [-1,1]:
			part(actor,x+side*0.15,FLOOR_Y+0.24,0,0.23,0.48,0.42,IRON)
		part(actor,x,FLOOR_Y+0.69,0,0.56,0.61,0.47,"d36730" if actor == self else MINT)
		part(actor,x,FLOOR_Y+1.19,0,0.56,0.48,0.53,"e0a471")
		part(actor,x+0.16,FLOOR_Y+1.21,0.27,0.08,0.11,0.05,IRON)
		part(actor,x,FLOOR_Y+1.49,0,0.65,0.29,0.64,GOLD)
		part(actor,x,FLOOR_Y+1.38,0,0.82,0.09,0.72,GOLD)
	part(tool,0,0.37,0,0.1,1.17,0.11,TIMBER)
	part(tool,0,0.92,0,0.79,0.16,0.16,"b8cfdd")
	tool.position = Vector3(2.12,FLOOR_Y+0.8,0.36)
	crew.hide()

func sync(m) -> void:
	var selected := clampi(m.zone,0,mini(m.deepest,PALETTES.size()-1))
	if selected != active_zone:
		deposits[active_zone].hide()
		active_zone = selected
		deposits[active_zone].show()
		ore_light.light_color = Color(PALETTES[selected][4])
		impact = 0
	crew.visible = m.levels[0] > 0
	working = crew.visible or m.stock[0]+m.stock[1]+m.stock[2] > 0

func focus(index: int) -> void:
	target = index

func hit() -> void:
	impact = 1.0

func _process(delta: float) -> void:
	var viewport_size := get_viewport().get_visible_rect().size
	var ratio := viewport_size.x / maxf(viewport_size.y,1)
	var center := -0.5 if target < 0 else (1.15 if target == 0 else -2.95)
	var width := maxf(10.6, ratio * (9.4 if target < 0 else 5.2))
	var weight := 1.0 if delta == 0 else 1.0-exp(-7*delta)
	camera.size = lerpf(camera.size,width,weight)
	camera.position.y = lerpf(camera.position.y,center+camera.basis.z.y*23,weight)
	clock += delta
	ore_light.light_energy = (1.75+0.53*sin(clock*2.4) if active_zone == 7 else 0.7)+impact
	if working:
		travel += delta
	rotor.rotation.z = travel*2
	lift.position = Vector3(-4,FLOOR_Y*(0.5+0.5*cos(travel*PI)),0)
	cart.position = Vector3(1.94*cos(travel*PI),FLOOR_Y,0.83)
	crew.position.y = 0.08*abs(sin(clock*4))
	impact = maxf(0,impact-delta*3.6)
	tool.rotation.z = -0.34-impact*1.34-(0.42*sin(clock*6) if crew.visible else 0.0)
	sparks.visible = impact > 0
	sparks.position = Vector3(3,FLOOR_Y+0.87,1)
	sparks.scale = Vector3.ONE * maxf(0.01,1-impact)
