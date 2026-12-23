# Machines and tools in the real gameplay view: world.gd's camera, dusk atmosphere and room lights, with the miner for scale.
# Needs integration/world_hookup.patch and areas_hookup.patch applied (use a copy of the project).
# godot --path . --rendering-method mobile --script art/source/review/machine.gd -- show=machine_crusher1,machine_crusher2 out=/tmp/a.png
#   [size=1500x860] [zone=0] [clip=Work] [t=0.5] [zoom=x,y,width] [yaw=deg] [pitch=deg] [frames=N] [gap=2.3] [x=-0.4] [z=0.1] [tool=tool_pickaxe_iron] [mclip=Mine] [mt=0.6] [bare]
extends SceneTree
var opt := {"show": "", "out": "/tmp/machine.png", "size": "1500x860", "zone": "0", "clip": "Work", "t": "0.5", "gap": "2.3", "z": "0.1", "mclip": "Idle", "mt": "0.6"}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("="); opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_run.call_deferred()

func _run() -> void:
	var s := (opt.size as String).split("x"); var vp := SubViewport.new(); vp.size = Vector2i(int(s[0]), int(s[1]))
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.msaa_3d = Viewport.MSAA_4X; vp.own_world_3d = true; root.add_child(vp)
	var g: Node3D = load("res://view/world.gd").new(); vp.add_child(g); g.set_process(false)
	var zone := int(opt.zone); g.show_room(0, false); g.show_room(zone, true); g.active_zone = zone; g.atmosphere.show_area(zone); g.ore_light.light_color = Color(g.PALETTES[zone][4])
	g.focus(1)
	for i in 60: g._process(.1)
	g.crew.hide(); g.cart.hide(); g.lift.hide()
	if opt.has("bare"): g.miner.hide()
	var ids: PackedStringArray = (opt.show as String).split(",", false); var players: Array = []; var gap := float(opt.gap)
	for i in ids.size():
		var m: Node3D = load("res://art/runtime/%s.glb" % ids[i]).instantiate(); g.add_child(m)
		m.position = Vector3(float(opt.get("x", "-.4")) + (i - (ids.size() - 1) / 2.0) * gap, g.FLOOR_Y, float(opt.z))
		_layer(m); players.append_array(_play(m, opt.clip, float(opt.t)))
	if opt.has("tool"):
		var pick: MeshInstance3D = g.miner.find_child("Pickaxe", true, false); pick.mesh = null
		var tool: Node3D = load("res://art/runtime/%s.glb" % opt.tool).instantiate(); pick.add_child(tool); _layer(tool); players.append_array(_play(tool, opt.clip, float(opt.t)))
	var mp: AnimationPlayer = g.miner.find_children("*", "AnimationPlayer", true, false)[0]
	mp.play(opt.mclip); mp.seek(float(opt.mt), true); mp.speed_scale = 0
	if opt.has("yaw") or opt.has("pitch"): g.camera.rotation = Vector3(deg_to_rad(float(opt.get("pitch", "-8.6"))), deg_to_rad(float(opt.get("yaw", "3.4"))), 0)
	var z := (opt.get("zoom", "-0.1,1.2,6") as String).split(","); g.camera.size = float(z[2]); g.camera.position = Vector3(float(z[0]), g.FLOOR_Y + float(z[1]), 0) + g.camera.basis.z * 23
	if opt.has("frames"):
		for f in int(opt.frames):
			for p in players: p.advance(1.0 / 24)
			mp.seek(fmod(float(f) / 24, mp.current_animation_length), true)
			vp.render_target_update_mode = SubViewport.UPDATE_ONCE
			await process_frame; await process_frame
			vp.get_texture().get_image().save_jpg("%s%04d.jpg" % [opt.out, f], .92)
		quit(); return
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in 4: await process_frame
	vp.get_texture().get_image().save_png(opt.out); quit()

func _layer(n: Node) -> void:
	for c in n.find_children("*", "VisualInstance3D", true, false): c.layers = 2

func _play(n: Node, clip: String, t: float) -> Array:
	var out: Array = []
	for p in n.find_children("*", "AnimationPlayer", true, false):
		p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		if not p.has_animation(clip): push_error("missing clip " + clip); continue
		p.get_animation(clip).loop_mode = Animation.LOOP_LINEAR; p.play(clip); p.advance(t); out.append(p)
	return out
