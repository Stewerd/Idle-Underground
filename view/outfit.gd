extends RefCounted
# Rigid add-ons live in the gameplay scene. All coordinates are in miner rest space.
const FINISHES := ["137c79","c1422f","465493","cb8736"]
const BRASS := "edac4e"
const HIDE := "502e2a"
const STEEL := "263741"
var trim := StandardMaterial3D.new()
var parts := SurfaceTool.new()
var swatch := StandardMaterial3D.new()

func _init() -> void:
	trim.vertex_color_use_as_albedo = true
	trim.roughness = 0.56
	trim.metallic = 0.2
	trim.cull_mode = BaseMaterial3D.CULL_DISABLED
	swatch.roughness = 0.33
	swatch.metallic = 0.24
	swatch.cull_mode = BaseMaterial3D.CULL_DISABLED

func finish(index: int) -> void:
	swatch.albedo_color = Color(FINISHES[index])

func joint(actor: Node3D, name: String) -> Node3D:
	var sk := actor.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
	var hook := BoneAttachment3D.new()
	sk.add_child(hook)
	hook.bone_name = name
	var space := Node3D.new()
	hook.add_child(space)
	space.transform = (actor.global_transform.affine_inverse()*sk.global_transform*sk.get_bone_global_rest(sk.find_bone(name))).affine_inverse()
	return space

func begin() -> void:
	parts = SurfaceTool.new()
	parts.begin(Mesh.PRIMITIVE_TRIANGLES)

func bake(parent: Node3D, painted := false) -> void:
	var item := MeshInstance3D.new()
	item.mesh = parts.commit()
	item.material_override = swatch if painted else trim
	item.layers = 2
	parent.add_child(item)

func append(shape: PrimitiveMesh, pos: Vector3, rot: Vector3, tint: String) -> void:
	var data := shape.get_mesh_arrays()
	var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
	var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	var basis := Basis.from_euler(rot)
	var color := Color(tint).srgb_to_linear()
	for idx in indices:
		parts.set_normal(basis*normals[idx])
		parts.set_color(color)
		parts.add_vertex(pos+basis*vertices[idx])

func block(p: Vector3, dimensions: Vector3, tint: String, angle := 0.0) -> void:
	var shape := BoxMesh.new()
	shape.size = dimensions
	append(shape,p,Vector3(0,0,angle),tint)

func stud(p: Vector3, r: float, h: float, tint: String, tilt := PI/2) -> void:
	var shape := CylinderMesh.new()
	shape.radial_segments = 12
	shape.rings = 0
	shape.top_radius = r
	shape.bottom_radius = r
	shape.height = h
	append(shape,p,Vector3(tilt,0,0),tint)

func band(y: float, low: float, high: float, height: float, tint: String) -> void:
	var shape := CylinderMesh.new()
	shape.radial_segments = 28
	shape.rings = 0
	shape.top_radius = high
	shape.bottom_radius = low
	shape.height = height
	shape.cap_top = false
	shape.cap_bottom = false
	append(shape,Vector3(0.014,y,0),Vector3(0,0,0.087),tint)

func dress(actor: Node3D, index: int) -> void:
	finish(index)
	for surface in actor.find_children("*","MeshInstance3D",true,false):
		surface.lod_bias = 4.0
		for slot in surface.mesh.get_surface_count():
			var source: Material = surface.get_active_material(slot)
			if source is BaseMaterial3D:
				var local := source.duplicate() as BaseMaterial3D
				local.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				surface.set_surface_override_material(slot,local)
	var head := joint(actor,"Head")
	var chest := joint(actor,"Chest")
	var waist := joint(actor,"Hips")
	begin()
	band(1.348,0.258,0.252,0.012,BRASS)
	band(1.404,0.246,0.243,0.01,BRASS)
	for s in [-1,1]:
		stud(Vector3(0.013,1.374,0.246*s),0.059,0.031,STEEL)
		stud(Vector3(0.013,1.374,0.264*s),0.047,0.012,BRASS)
		stud(Vector3(0.013,1.374,0.272*s),0.036,0.01,HIDE)
		block(Vector3(0.013,1.374,0.28*s),Vector3(0.033,0.033,0.01),"ffe28c",PI/4)
		for x in [-0.097,0.123]:
			stud(Vector3(x,1.374+0.087*x,0.229*s),0.012,0.012,BRASS)
	bake(head)
	begin()
	band(1.376,0.255,0.245,0.05,"ffffff")
	bake(head,true)
	# Brass-capped survey scroll on the side of the rucksack.
	begin()
	stud(Vector3(-0.304,0.813,-0.183),0.045,0.29,"ecd099",0)
	for y in [0.677,0.952]:
		stud(Vector3(-0.304,y,-0.183),0.049,0.024,BRASS,0)
	for y in [0.746,0.877]:
		stud(Vector3(-0.304,y,-0.183),0.048,0.022,HIDE,0)
	for s in [-1,1]:
		block(Vector3(-0.267,0.857,0.167*s),Vector3(0.133,0.027,0.018),HIDE)
		stud(Vector3(-0.28,0.857,0.18*s),0.02,0.015,BRASS)
	bake(chest)
	begin()
	block(Vector3(-0.072,0.546,0.264),Vector3(0.133,0.158,0.059),HIDE,-0.105)
	block(Vector3(-0.067,0.585,0.298),Vector3(0.137,0.066,0.016),"a35328",-0.105)
	stud(Vector3(-0.065,0.573,0.31),0.015,0.015,BRASS)
	for y in [0.492,0.517]:
		block(Vector3(-0.078,y,0.296),Vector3(0.082,0.008,0.009),"d68b46",-0.105)
	bake(waist)
	begin()
	block(Vector3(-0.067,0.601,0.308),Vector3(0.121,0.012,0.004),"ffffff",-0.105)
	bake(waist,true)
