# Area review through the real gameplay view: world.gd's camera, lights and motion, showing one area.
# Needs integration/world_hookup.patch and integration/areas_hookup.patch applied (use a copy of the project).
# godot --path . --rendering-method mobile --script art/source/review/area.gd -- area=1 out=/tmp/a.png [size=1500x860] [target=-1|0|1] [t=2.0] [hit] [frames=N] [zoom=x,y,width] [clip=Discover]
extends SceneTree
var opt := {"area": "1", "out": "/tmp/area.png", "size": "1500x860", "target": "1", "t": "2.0"}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("="); opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_run.call_deferred()

func _run() -> void:
	var s := (opt.size as String).split("x"); var vp := SubViewport.new(); vp.size = Vector2i(int(s[0]), int(s[1]))
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.msaa_3d = Viewport.MSAA_4X; vp.own_world_3d = true; root.add_child(vp)
	var g: Node3D = load("res://view/world.gd").new(); vp.add_child(g); g.set_process(false)
	var burst: Array = []
	var zone := int(opt.area); g.show_room(0, false); g.show_room(zone, true); g.active_zone = zone; g.atmosphere.show_area(zone); g.ore_light.light_color = Color(g.PALETTES[zone][4])
	var area: Node3D = g.rooms[zone]
	for id in ["HitChips", "HitSparks"]: burst.append(area.find_child(id, true, false))
	g.focus(int(opt.target))
	var players := area.find_children("*", "AnimationPlayer", true, false)
	for p in players: p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if opt.has("clip"):
		for p in players: if p.has_animation(opt.clip): p.play(opt.clip)
	for i in 60: g._process(.1)
	if opt.has("zoom"):
		var z := (opt.zoom as String).split(","); g.camera.size = float(z[2]); g.camera.position = Vector3(float(z[0]), g.FLOOR_Y + float(z[1]), 0) + g.camera.basis.z * 23
	if opt.has("frames"):
		g.staffed = opt.has("auto"); g.crew.visible = g.staffed
		var n := int(opt.frames); var was := false
		for f in n:
			if not g.staffed and f % 40 == 4: g.hit(); g.work_left = 1.0
			if opt.has("zoom"): pass
			var before: float = g.impact; g._process(1.0 / 24)
			if g.impact > before:
				for b in burst: if b: b.restart()
			for p in players: p.advance(float(opt.get("speed", "1")) / 24)
			vp.render_target_update_mode = SubViewport.UPDATE_ONCE
			await process_frame; await process_frame
			vp.get_texture().get_image().save_jpg("%s%04d.jpg" % [opt.out, f], .92)
		quit(); return
	for p in players: p.advance(float(opt.t))
	if opt.has("hit"):
		g.hit(); for i in 13: g._process(.05)
		for b in burst: if b: b.restart()
	else: g.cart.position.x = -.6; g.pile.visible = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in (5 if opt.has("hit") else 4): await process_frame
	print("DRAWS ", vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), " PRIMS ", vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
	vp.get_texture().get_image().save_png(opt.out); quit()
