# Effects in the real gameplay view, as a contact sheet or a frame sequence.
# godot --path . --fixed-fps 30 --rendering-method mobile --script art/source/review/fx.gd -- id=rock_break out=/tmp/a.png [depth=0] [at=2.9,-3.1,.35]
#   [size=520x520] [zoom=x,y,width  centre in world metres] [times=0,.07,.15,.3,.6,1] [opts={"power":1.2}] [swing  miner swings, effect fires at contact] [bare  hide miner, cart, lift, porter]
#   [frames=N  writes out0000.jpg.. at 30 fps] [again=1.4  refires every so many seconds] [poor  low graphics setting] [stats] [stop=2  calls stop() on a running effect]
extends SceneTree
var opt := {"id": "rock_break", "out": "/tmp/fx.png", "depth": "0", "at": "2.9,-3.1,.35", "size": "520x520", "zoom": "2.0,-2.9,3.4", "times": "0,.07,.15,.3,.6,1.0"}

func vec(s: String) -> Vector3: var p := s.split(","); return Vector3(float(p[0]), float(p[1]), float(p[2]))

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var i := a.find("="); opt[a.substr(0, i) if i > 0 else a] = a.substr(i + 1) if i > 0 else "1"
	_run.call_deferred()

func _run() -> void:
	var s := (opt.size as String).split("x"); var vp := SubViewport.new(); vp.size = Vector2i(int(s[0]), int(s[1]))
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.msaa_3d = Viewport.MSAA_4X; vp.own_world_3d = true; root.add_child(vp)
	var g: Node3D = load("res://view/world.gd").new(); vp.add_child(g); g.set_process(false); var zone := int(opt.depth)
	if zone != 0: g.show_room(0, false); g.show_room(zone, true); g.active_zone = zone; g.atmosphere.show_area(zone); g.ore_light.light_color = Color(g.LIGHT_TINT[zone])
	g.focus(1)
	for i in 40: g._process(.1)
	if opt.has("bare"): for n in [g.miner, g.cart, g.lift, g.crew, g.wire]: n.hide()
	var fx: Node3D = load("res://art/runtime/fx/fx.tscn").instantiate(); fx.rich = not opt.has("poor"); g.add_child(fx); fx.warm([opt.id], zone)
	var z := vec(opt.zoom); g.camera.size = z.z; g.camera.position = Vector3(z.x, z.y, 0) + g.camera.basis.z * 23
	var cam: Transform3D = g.camera.transform; var opts: Dictionary = {}
	if opt.has("opts"): opts = str_to_var(opt.opts)
	if opt.has("swing"):
		g.hit()
		while g.impact < .9: g._process(1.0 / 30)
		g.camera.transform = cam; g.camera.size = z.z
	var node: Node3D = fx.play(opt.id, vec(opt.at), zone, opts); var movie := opt.has("frames")
	var wanted: Array = Array((opt.times as String).split(",")).map(func(t): return float(t)); var shots: Array[Image] = []; var last := 0.0
	var n := int(opt.get("frames", "0")) if movie else int(ceil(wanted.max() * 30)) + 1; var next := float(opt.get("again", "0"))
	for f in n:
		if f > 0 and next > 0 and fmod(f / 30.0, next) < fmod((f - 1) / 30.0, next): fx.play(opt.id, vec(opt.at), zone, opts)
		if opt.has("stop") and f == int(float(opt.stop) * 30) and node.playing: node.stop()
		if opt.has("swing") and f > 0: g._process(1.0 / 30); g.camera.transform = cam; g.camera.size = z.z
		var take: bool = movie or wanted.any(func(t): return roundi(t * 30) == f)
		if opt.has('time'): print('T f',f,' ',Time.get_ticks_msec())
		if take: vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		if take:
			await RenderingServer.frame_post_draw
			var im := vp.get_texture().get_image()
			if movie: im.save_jpg("%s%04d.jpg" % [opt.out, f], .92)
			else: shots.append(im)
			if opt.has("stats"): print("t=%.2f draws=%d prims=%d" % [f / 30.0, vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)])
	if not movie:
		var cols := mini(3, shots.size()); var rows := ceili(shots.size() / float(cols)); var w := shots[0].get_width(); var h := shots[0].get_height()
		var sheet := Image.create(w * cols, h * rows, false, shots[0].get_format())
		for i in shots.size(): sheet.blit_rect(shots[i], Rect2i(0, 0, w, h), Vector2i(i % cols * w, i / cols * h))
		sheet.save_png(opt.out)
	quit()
