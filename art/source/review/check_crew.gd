# Contract checks for miner.glb and every miner_<tier>.glb. godot --headless --path . --script art/source/review/check_crew.gd
extends SceneTree
const CLIPS := ["Idle", "Mine", "Walk", "Run", "Carry", "Drill", "Load", "Unload", "Operate", "Celebrate", "Discover", "Rest"]
const SPEED := {"Walk": .737, "Carry": .737, "Run": 1.930}
var bad := 0

func check(ok: bool, label: String) -> void:
	if not ok: bad += 1; print("FAIL ", label)

func _initialize() -> void: _run.call_deferred()

func _run() -> void:
	var base: Node3D = (load("res://art/runtime/miner.glb") as PackedScene).instantiate(); root.add_child(base)
	var core: Skeleton3D = base.find_children("*", "Skeleton3D", true, false)[0]
	var tip0 := Vector3(.918, .646, .190)      # kit 1 contact point, 0.60 s into Mine
	for tier in ["common", "uncommon", "rare", "epic", "legendary", "mythic"]:
		var m: Node3D = (load("res://art/runtime/miner%s.glb" % ("" if tier == "common" else "_" + tier)) as PackedScene).instantiate(); root.add_child(m)
		var sk: Skeleton3D = m.find_children("*", "Skeleton3D", true, false)[0]; var ap: AnimationPlayer = m.find_child("AnimationPlayer", true, false)
		for i in core.get_bone_count(): check(sk.find_bone(core.get_bone_name(i)) >= 0, "%s bone %s" % [tier, core.get_bone_name(i)])
		for n in ["Pickaxe", "Lamp", "Load"]: check(m.find_child(n, true, false) != null, "%s node %s" % [tier, n])
		var tris := 0; var surfaces := 0
		for mesh in m.find_children("*", "MeshInstance3D", true, false):
			for i in mesh.mesh.get_surface_count():
				tris += mesh.mesh.surface_get_array_index_len(i) / 3; surfaces += 1; var mat: BaseMaterial3D = mesh.get_active_material(i)
				check(mat != null and mat.albedo_texture != null and mat.vertex_color_use_as_albedo, "%s material %d" % [tier, i])
		check(tris <= (4017 if tier == "common" else 4000), "%s triangles %d" % [tier, tris])
		for c in CLIPS:
			check(ap.has_animation(c), "%s clip %s" % [tier, c]); if not ap.has_animation(c): continue
			var a := ap.get_animation(c); check((a.loop_mode == Animation.LOOP_NONE) == (c == "Discover"), "%s loop %s" % [tier, c])
			var pose := [[], []]
			for k in 2:
				ap.play(c); ap.seek(a.length * k, true)
				for b in sk.get_bone_count(): pose[k].append(sk.get_bone_global_pose(b))
			for b in sk.get_bone_count(): check(pose[0][b].origin.distance_to(pose[1][b].origin) < .004, "%s %s loop gap at %s" % [tier, c, sk.get_bone_name(b)])
		check(is_equal_approx(snappedf(ap.get_animation("Mine").length, .01), 1.4), tier + " Mine length")
		var tip := contact(m); check(tip.distance_to(tip0) < .02, "%s contact %s vs %s" % [tier, tip, tip0])
		var slide := 0.0
		for c in SPEED:
			var foot := sk.find_bone("Foot.R") if sk.find_bone("Foot.R") >= 0 else sk.find_bone("Foot_R"); ap.play(c); var len_ := ap.get_animation(c).length
			var stance := .56 if c != "Run" else .38      # flat part of the stance only, where the ankle moves with the sole
			var x := []
			for f in [.2, .45]: ap.seek(len_ * stance * f, true); x.append((sk.global_transform * sk.get_bone_global_pose(foot)).origin.x)
			slide = maxf(slide, absf((x[0] - x[1]) / (len_ * stance * .25) - SPEED[c]))
		check(slide < .03, "%s feet slide %.3f m/s" % [tier, slide])
		print("%s: %d triangles, %d surfaces, %d bones, foot slide %.3f m/s, contact %s" % [tier, tris, surfaces, sk.get_bone_count(), slide, tip]); m.queue_free()
	print("PASS crew checks" if bad == 0 else "%d FAILED" % bad); quit(int(bad > 0))

# Pick spike in miner space at 0.60 s of Mine. The tip is a fixed point of the tool frame.
func contact(m: Node3D) -> Vector3:
	var ap: AnimationPlayer = m.find_child("AnimationPlayer", true, false); ap.play("Mine"); ap.seek(.6, true)
	var sk: Skeleton3D = m.find_children("*", "Skeleton3D", true, false)[0]; sk.force_update_all_bone_transforms()
	for b in m.find_children("*", "BoneAttachment3D", true, false): b.on_skeleton_update()
	var p: Node3D = m.find_child("Pickaxe", true, false); return m.global_transform.affine_inverse() * p.global_transform * Vector3(.395632, .406, .858)
