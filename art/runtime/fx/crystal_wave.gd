# A ring of light that grows from its centre; see crystal_wave.gdshader. Stands upright facing the camera, or lies flat for a wave across the floor.
extends MeshInstance3D

static var strip: ArrayMesh
var paintwork := ShaderMaterial.new()

func prepare(lying: bool, noise: Texture2D) -> void:
	if strip == null:
		var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array(); var n := 64
		for i in n + 1:
			var d := Vector3(cos(TAU * i / n), sin(TAU * i / n), 0)
			for k in 2: v.append(d); uv.append(Vector2(float(i) / n, k))
			if i < n: ix.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3])
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ix
		strip = ArrayMesh.new(); strip.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	mesh = strip; paintwork.shader = preload("res://art/runtime/fx/crystal_wave.gdshader"); paintwork.set_shader_parameter("noise", noise); material_override = paintwork
	custom_aabb = AABB(Vector3.ONE * -7, Vector3.ONE * 14); cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if lying: rotation.x = -PI * .5

func paint(tint: Color, edge: Color) -> void:
	var a := tint.srgb_to_linear(); var b := edge.srgb_to_linear()
	paintwork.set_shader_parameter("tint", Vector3(a.r, a.g, a.b)); paintwork.set_shader_parameter("edge", Vector3(b.r, b.g, b.b))

func grow(radius: float, width: float, alpha: float) -> void:
	visible = alpha > .004 and radius > .01
	paintwork.set_shader_parameter("radius", radius); paintwork.set_shader_parameter("width", minf(width, radius)); paintwork.set_shader_parameter("alpha", alpha)
