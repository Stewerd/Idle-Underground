# Hand-animated sprite cards in one draw, for effects that need many cards with their own timing. Used by shaft_unlock, crystal_wake and crystal_charge.
extends MultiMeshInstance3D

const GONE := Transform3D(Basis(Vector3(.0001, 0, 0), Vector3(0, .0001, 0), Vector3(0, 0, .0001)), Vector3.ZERO)

func prepare(count: int, size: Vector2, mat: ShaderMaterial, reach := 6.0) -> void:
	var q := QuadMesh.new(); q.size = size; q.material = mat
	multimesh = MultiMesh.new(); multimesh.transform_format = MultiMesh.TRANSFORM_3D; multimesh.use_colors = true; multimesh.use_custom_data = true
	multimesh.mesh = q; multimesh.instance_count = count; multimesh.custom_aabb = AABB(Vector3.ONE * -reach, Vector3.ONE * reach * 2)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; clear()

func clear() -> void:
	for i in multimesh.instance_count: drop(i)

func drop(i: int) -> void:
	multimesh.set_instance_transform(i, GONE); multimesh.set_instance_color(i, Color(0, 0, 0, 0))

## color is linear (use srgb_to_linear once in tint()). size is a factor on the card size, roll in radians.
func put(i: int, at: Vector3, color: Color, alpha: float, size := 1.0, roll := 0.0) -> void:
	if alpha < .004 or size < .001: drop(i); return
	multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * size), at)); multimesh.set_instance_color(i, Color(color, alpha)); multimesh.set_instance_custom_data(i, Color(roll, 0, 0, 0))

## For streak materials (mode 1): the card stands on `foot` and points along `dir`, `wide` and `tall` are factors. dir must not be along z.
func ray(i: int, foot: Vector3, dir: Vector3, color: Color, alpha: float, wide: float, tall: float) -> void:
	if alpha < .004 or tall < .001: drop(i); return
	var side := dir.cross(Vector3.BACK).normalized()
	multimesh.set_instance_transform(i, Transform3D(Basis(side * wide, dir * tall, Vector3.BACK), foot + dir * tall * (multimesh.mesh as QuadMesh).size.y * .5)); multimesh.set_instance_color(i, Color(color, alpha))
