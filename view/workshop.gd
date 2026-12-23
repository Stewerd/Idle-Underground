extends Node3D

# One bay for each hire. Travelling staff follow the active floor.
const ROLES := ["Crusher operator","Belt operator","Smelter","Vent engineer","Hopper operator"]
const TASKS := ["Crushes ore","Feeds the belt","Fires the kiln","Pumps fresh air","Sorts each load"]
const MODELS := ["crusher","conveyor","refinery","vent","storage"]
const SKINS := ["uncommon","rare","epic","legendary","mythic"]
const PITCH := 2.25
const COLUMNS := 7
const ORIGIN := 6.28
var stations := {}
var width := 0.0
var seen_zone := -1
var signature := ""
var materials := {}

func role(index: int) -> int:
	return index % ROLES.size()

func point(z: int, slot: int) -> Vector3:
	return Vector3(ORIGIN+PITCH*(slot%COLUMNS),get_parent().floor_y(z)+0.15+2.0*floori(slot/float(COLUMNS)),3.0)

func board(parent: Node3D, at: Vector3, dimensions: Vector3, color: String) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	var plank := BoxMesh.new()
	plank.size = dimensions
	if not materials.has(color):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(color)
		mat.emission_enabled = true
		mat.emission = Color(color)*0.35
		materials[color] = mat
	plank.material = materials[color]
	mesh.mesh = plank
	mesh.layers = 2
	mesh.position = at
	parent.add_child(mesh)
	return mesh

func model(parent: Node3D, id: String, clip: String, phase: float) -> Node3D:
	var actor: Node3D = load("res://art/runtime/"+id+".glb").instantiate()
	parent.add_child(actor)
	for mesh in actor.find_children("*","MeshInstance3D",true,false):
		mesh.layers = 2
	var player := actor.find_child("AnimationPlayer",true,false) as AnimationPlayer
	player.play(clip)
	player.seek(phase*player.current_animation_length,true)
	return actor

func build(id: int, job: int, tier: int) -> Node3D:
	var bay := Node3D.new()
	bay.name = "Station%d" % id
	add_child(bay)
	bay.set_meta("tier",tier)
	board(bay,Vector3(0,0.88,-0.92),Vector3(2.25,1.93,0.1),"302536")
	board(bay,Vector3(0,-0.08,0),Vector3(2.25,0.16,1.85),"81523b")
	board(bay,Vector3(0,1.83,-0.16),Vector3(2.25,0.13,1.55),"a06539")
	board(bay,Vector3(-1.07,0.9,-0.65),Vector3(0.12,1.8,0.2),"ae7144")
	var phase := fposmod(id*0.37,1.0)
	var machine := model(bay,"machine_"+MODELS[job]+str(tier),"Work",phase)
	machine.position = Vector3(0.36,0,-0.22)
	machine.scale = Vector3.ONE*0.65
	var worker := model(bay,"miner_"+SKINS[job],"Operate",phase)
	worker.name = "Operator"
	worker.position = Vector3(-0.64,0,0.36)
	worker.scale = Vector3.ONE*0.85
	var pivot := Node3D.new()
	bay.add_child(pivot)
	pivot.position = worker.position+Vector3(0.42,0.30,0.24)*0.85
	board(pivot,Vector3(0,0.25,0),Vector3(0.05,0.5,0.05),"abacb2")
	board(pivot,Vector3(0,0.51,0),Vector3(0.11,0.11,0.16),"fdb548")
	board(bay,pivot.position-Vector3(0,0.12,0),Vector3(0.19,0.29,0.18),"657081")
	var drive := create_tween().bind_node(bay).set_loops()
	pivot.rotation.z = -0.55
	drive.tween_property(pivot,"rotation:z",0.55,1.0).set_trans(Tween.TRANS_SINE)
	drive.tween_property(pivot,"rotation:z",-0.55,1.0).set_trans(Tween.TRANS_SINE)
	drive.custom_step(phase*2.0)
	var lamp := OmniLight3D.new()
	lamp.omni_range = 2.2
	lamp.light_energy = 2.0
	lamp.light_color = Color("ffdcab")
	lamp.light_cull_mask = 2
	lamp.position = Vector3(0,1.52,1.05)
	bay.add_child(lamp)
	return bay

func sync(m: RefCounted) -> void:
	var state := str(m.zone,"/",m.levels[0],"/",m.floors.ranks)
	if state == signature:
		return
	signature = state
	width = 0
	for z in m.deepest+1:
		var visitors: int = m.levels[0] if z==m.zone else 0
		var residents: int = m.floors.level(z,0)
		width = maxf(width,mini(COLUMNS,visitors+residents)*PITCH)
		for slot in visitors+residents:
			var id: int = slot if slot<visitors else 100+z*10+slot-visitors
			var job := role(id)
			var track: int = [4,2,4,3,2][job]
			var tier := 1+mini(2,floori((m.floors.level(z,track)+1)/2.0))
			var bay: Node3D = stations.get(id)
			if bay and bay.get_meta("tier") != tier:
				bay.hide()
				bay.queue_free()
				bay = null
			if not bay:
				bay = build(id,job,tier)
				stations[id] = bay
			bay.position = point(z,slot)
	seen_zone = m.zone

