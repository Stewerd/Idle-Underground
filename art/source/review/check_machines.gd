# Contract check for machines and tools. godot --headless --path . --script art/source/review/check_machines.gd
# Checks materials, bounds, floor contact, markers, clips, track targets, loop closure, and that Idle resets every part Work moves.
extends SceneTree
# Largest box each family sweeps while its clips play. The steam shovel swings its bucket toward the camera to dump.
const LIMIT := {"conveyor": Vector3(2.12, 1.45, .95), "storage": Vector3(2.05, 2.3, 1.3), "crusher": Vector3(2.05, 2.35, 1.25), "refinery": Vector3(2.45, 2.65, 1.25), "vent": Vector3(2.3, 2.5, 1.25), "cart": Vector3(1.5, 1.12, .95), "lift": Vector3(1.52, 1.52, 1.45), "excavator": Vector3(3.2, 2.6, 2.5)}
var bad := 0
func need(ok: bool, what: String) -> void:
	if not ok: bad += 1; push_error(what); print("  BAD ", what)

func _initialize() -> void: _run.call_deferred()

# Exact bounds from the vertices, in whatever pose the parts are in now.
func _bounds(n: Node3D) -> AABB:
	var box := AABB(); var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		if not m.is_visible_in_tree() or m.global_transform.basis.get_scale().x < .05: continue
		var sk: Skeleton3D = m.get_node_or_null(m.skeleton) as Skeleton3D if m.skin else null
		if sk:      # rigid skinning: every vertex follows one joint
			var pose: Array = []
			for i in m.skin.get_bind_count():
				var b: int = m.skin.get_bind_bone(i); b = b if b >= 0 else sk.find_bone(m.skin.get_bind_name(i))
				pose.append(sk.global_transform * sk.get_bone_global_pose(b) * m.skin.get_bind_pose(i))
			for s in m.mesh.get_surface_count():
				var a: Array = m.mesh.surface_get_arrays(s); var step: int = a[Mesh.ARRAY_BONES].size() / a[Mesh.ARRAY_VERTEX].size()
				for i in a[Mesh.ARRAY_VERTEX].size():
					var t: Transform3D = pose[a[Mesh.ARRAY_BONES][i * step]]
					if t.basis.get_scale().x < .05: continue
					var v: Vector3 = t * a[Mesh.ARRAY_VERTEX][i]
					if first: box = AABB(v, Vector3.ZERO); first = false
					else: box = box.expand(v)
			continue
		for s in m.mesh.get_surface_count():
			for v in m.global_transform * (m.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				if first: box = AABB(v, Vector3.ZERO); first = false
				else: box = box.expand(v)
	return box

func _run() -> void:
	for f in DirAccess.get_files_at("res://art/runtime"):
		if f.ends_with(".glb") and (f.begins_with("machine_") or f.begins_with("tool_") or f.get_basename() in ["cart2", "cart3", "lift2", "lift3"]): _check(f.get_basename())
	print("PASS machines" if bad == 0 else "FAIL machines %d" % bad); quit(int(bad > 0))

func _check(id: String) -> void:
	var n: Node3D = load("res://art/runtime/%s.glb" % id).instantiate(); root.add_child(n)
	var tris := 0; var surf := 0
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			surf += 1; tris += m.mesh.surface_get_array_index_len(s) / 3; var mat: Material = m.get_active_material(s)
			need(mat is BaseMaterial3D and mat.albedo_texture != null and mat.vertex_color_use_as_albedo, "%s %s material" % [id, m.name])
	var tool := id.begins_with("tool_"); var clips: PackedStringArray = []
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		clips = ap.get_animation_list(); var moved := {}
		for c in clips:
			var an: Animation = ap.get_animation(c); need(an.loop_mode == Animation.LOOP_LINEAR, "%s %s loop" % [id, c]); moved[c] = {}
			for t in an.get_track_count():
				moved[c][str(an.track_get_path(t)) + ":" + str(an.track_get_type(t))] = 1
				need(ap.get_node(ap.root_node).get_node_or_null(NodePath(an.track_get_path(t).get_concatenated_names())) != null, "%s track %s" % [id, an.track_get_path(t)])
		for c in clips:
			for k in moved.get("Roll" if "Roll" in clips else ("Travel" if "Travel" in clips else "Work"), {}): need(moved[c].has(k), "%s: %s does not reset %s" % [id, c, k])
	var box := _bounds(n)
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for c in clips:
			ap.play(c); var low := 9.0
			for i in 8: ap.seek(ap.current_animation_length * i / 8.0, true); var b := _bounds(n); low = minf(low, b.position.y); box = b if c == clips[0] and i == 0 else box.merge(b)
			need(low > (-.13 if id.begins_with("lift") else -.03) or id.begins_with("tool_"), "%s %s goes below the floor: %.3f" % [id, c, low])
	var run: String = {"cart": "Roll", "lift": "Travel"}.get(id.substr(0, 4), "Work")
	need(clips.is_empty() if id.contains("pickaxe") else ("Idle" in clips and run in clips), "%s clips %s" % [id, clips])
	if not tool:
		var lim: Vector3 = LIMIT[id.trim_prefix("machine_").rstrip("0123456789")]
		need(box.size.x <= lim.x and box.size.y <= lim.y and box.size.z <= lim.z, "%s size %s" % [id, box.size])
		for k in ["Load" if not id.contains("vent") else "Air", "Lamp"]: need(n.find_child(k, true, false) != null, "%s marker %s" % [id, k])
	print("%s tris=%d surfaces=%d size=%s min_y=%.3f clips=%s" % [id, tris, surf, box.size.snappedf(.01), box.position.y, clips]); n.free()
