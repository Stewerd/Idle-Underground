# Machine effects on a real machine in the gameplay view: the machine plays its clip and each effect sits on a marker and follows it.
# godot --path . --fixed-fps 30 --rendering-method mobile --script art/source/review/fx_machine.gd -- machine=machine_crusher2 out=/tmp/a.png fx=machine_smoke:Smoke,machine_grind:Ore
#   [opts={"machine_smoke":{"tone":1.0}}] [to=machine_crusher3  model that upgrade_machine swaps in] [depth=0] [x=-.4] [z=.1] [zoom=x,y,width] [size=520x520] [times=0,1,2] [stop=2] [clip=Work] [poor] [stats] [frames=N] [none  no effects, for comparing stats]
# Marker "Base" is the machine's own origin, "Hands" the miner's hands.
extends SceneTree
var opt := {"machine": "machine_crusher2", "fx": "machine_steam:Smoke", "out": "/tmp/fx.png", "depth": "0", "x": "-.4", "z": ".1", "clip": "Work", "size": "520x520", "zoom": "-.4,-2.6,3.6", "times": ".3,.8,1.4,2,3,4"}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var i := a.find("="); opt[a.substr(0, i) if i > 0 else a] = a.substr(i + 1) if i > 0 else "1"
	_run.call_deferred()

func _place(g: Node3D, id: String) -> Array:
	var m: Node3D = load("res://art/runtime/%s.glb" % id).instantiate(); g.add_child(m); m.position = Vector3(float(opt.x), g.FLOOR_Y, float(opt.z))
	for c in m.find_children("*", "VisualInstance3D", true, false): c.layers = 2
	var p: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
	p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; p.play(opt.clip); p.advance(.1); return [m, p]

func _spot(g: Node3D, m: Node3D, marker: String) -> Vector3:
	if marker == "Hands": return Vector3(2.16, g.FLOOR_Y + .55, .45)
	if marker == "Base": return m.position
	return g.to_local((m.find_child(marker, true, false) as Node3D).global_position)

func _run() -> void:
	var s := (opt.size as String).split("x"); var vp := SubViewport.new(); vp.size = Vector2i(int(s[0]), int(s[1]))
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.msaa_3d = Viewport.MSAA_4X; vp.own_world_3d = true; root.add_child(vp)
	var g: Node3D = load("res://view/world.gd").new(); vp.add_child(g); g.set_process(false); var zone := int(opt.depth)
	if zone != 0: g.show_room(0, false); g.show_room(zone, true); g.active_zone = zone; g.atmosphere.show_area(zone); g.ore_light.light_color = Color(g.LIGHT_TINT[zone])
	g.focus(1)
	for i in 40: g._process(.1)
	for n in [g.cart, g.lift, g.crew, g.wire]: n.hide()
	var z := (opt.zoom as String).split(","); g.camera.size = float(z[2]); g.camera.position = Vector3(float(z[0]), float(z[1]), 0) + g.camera.basis.z * 23
	var now: Array = _place(g, opt.machine); var fx: Node3D = load("res://art/runtime/fx/fx.tscn").instantiate(); fx.rich = not opt.has("poor"); g.add_child(fx)
	var given: Dictionary = str_to_var(opt.opts) if opt.has("opts") else {}; var live: Array = []
	if not opt.has("none"):
		for pair in (opt.fx as String).split(","):
			var id := pair.get_slice(":", 0); var mark := pair.get_slice(":", 1); var n: Node3D = fx.run(id, _spot(g, now[0], mark), zone, given.get(id, {})); live.append([n, mark])
			if n.has_signal("swap") and opt.has("to"): n.connect("swap", func(): now[0].free(); now.assign(_place(g, opt.to)), CONNECT_ONE_SHOT)
	var movie := opt.has("frames"); var wanted: Array = Array((opt.times as String).split(",")).map(func(t): return float(t)); var shots: Array[Image] = []
	for f in (int(opt.frames) if movie else roundi(wanted.max() * 30) + 1):
		if f > 0: now[1].advance(1.0 / 30)
		for l in live:
			l[0].position = _spot(g, now[0], l[1])
			if opt.has("stop") and f == roundi(float(opt.stop) * 30): l[0].stop()
		var take: bool = movie or wanted.any(func(t): return roundi(t * 30) == f)
		if take: vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		if not take: continue
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		if movie: im.save_jpg("%s%04d.jpg" % [opt.out, f], .92)
		else: shots.append(im)
		if opt.has("stats"): print("t=%.2f draws=%d prims=%d playing=%s" % [f / 30.0, vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME), live.map(func(l): return l[0].playing)])
	if not movie:
		var cols := mini(3, shots.size()); var w := shots[0].get_width(); var h := shots[0].get_height(); var sheet := Image.create(w * cols, h * ceili(shots.size() / float(cols)), false, shots[0].get_format())
		for i in shots.size(): sheet.blit_rect(shots[i], Rect2i(0, 0, w, h), Vector2i(i % cols * w, i / cols * h))
		sheet.save_png(opt.out)
	quit()
