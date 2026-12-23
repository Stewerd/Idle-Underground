# Contract check for the Layer 1 areas. godot --headless --path . --script art/source/review/check_areas.gd
extends SceneTree
var bad := 0
func need(ok: bool, what: String) -> void:
	if not ok: bad += 1; push_error(what)
func bounds(n: Node3D) -> AABB:
	var box := AABB(); var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		if m.mesh is PrimitiveMesh: continue
		var t := Transform3D.IDENTITY; var p: Node = m
		while p and p is Node3D and p != n: t = p.transform * t; p = p.get_parent()
		var b: AABB = t * m.mesh.get_aabb(); box = b if first else box.merge(b); first = false
	return box
func _initialize() -> void:
	for i in range(1, 8):
		var path := "res://art/runtime/area%d.tscn" % i
		if not ResourceLoader.exists(path): continue
		var area: Node3D = load(path).instantiate(); var dep: Node3D = load("res://art/runtime/deposit%d.glb" % i).instantiate()
		root.add_child(area)
		var tris := 0; var lights := area.find_children("*", "OmniLight3D", true, false).size()
		for n in [area, dep]:
			for m in n.find_children("*", "MeshInstance3D", true, false):
				if m.mesh is PrimitiveMesh: continue
				for s in m.mesh.get_surface_count():
					tris += m.mesh.surface_get_array_index_len(s) / 3; var mat: Material = m.get_active_material(s); need(mat != null, "%s material" % m.name)
					if mat is BaseMaterial3D: need(mat.albedo_texture != null and mat.vertex_color_use_as_albedo, "area%d %s vertex colour" % [i, m.name])
		var a := bounds(area.get_node("Model")); var d := bounds(dep)
		need(a.position.x > -9 and a.end.x < 9 and a.end.y < 4.6 and a.end.z < 1.75, "area%d bounds %s" % [i, a]); need(d.position.x > 2.4 and d.end.x < 5.01, "deposit%d bounds %s" % [i, d])
		need(area.scale == Vector3.ONE and dep.scale == Vector3.ONE, "scale"); need(dep.find_child("Ore", true, false) != null, "Ore marker"); need(lights <= 6, "lights")
		for id in ["HitChips", "HitSparks"]: need(area.get_node_or_null(id) is GPUParticles3D and area.get_node(id).one_shot, id)
		var clips := []
		for ap in area.find_children("*", "AnimationPlayer", true, false):
			need(ap.autoplay != "", "autoplay"); for c in ap.get_animation_list(): clips.append(c); need(c == "Discover" or ap.get_animation(c).loop_mode == Animation.LOOP_LINEAR, "loop " + c)
			for c in ap.get_animation_list():
				var an: Animation = ap.get_animation(c)
				for t in an.get_track_count(): need(ap.get_node(ap.root_node).get_node_or_null(NodePath(an.track_get_path(t).get_concatenated_names())) != null, "track " + str(an.track_get_path(t)))
		print("area%d tris=%d lights=%d clips=%s size=%s deposit=%s..%s" % [i, tris, lights, clips, a.size.snappedf(.01), d.position.snappedf(.01), d.end.snappedf(.01)])
		area.free(); dep.free()
		var pile: Node3D = load("res://art/runtime/load%d.glb" % i).instantiate(); var l := bounds(pile)
		need(pile.find_child("LoadPile", true, false) is MeshInstance3D, "load%d mesh" % i); need(l.position.x > -.47 and l.end.x < .47 and l.position.z > -.35 and l.end.z < .35 and l.end.y < .241, "load%d bounds %s" % [i, l]); pile.free()
	print("PASS areas" if bad == 0 else "FAIL areas %d" % bad); quit(int(bad > 0))
