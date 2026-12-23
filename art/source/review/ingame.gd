# Captures the real game screen, interface included, after a few strikes and one hire.
# godot --path . --resolution 800x1640 --script art/source/review/ingame.gd -- out=/tmp/x.png [target=-1|0|1] [zone=0] [frames=N]
extends SceneTree
const Main = preload("res://view/main.gd")
const Save = preload("res://core/save.gd")
var opt := {"out": "/tmp/ingame.png", "target": "-1", "wait": "1.05"}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("="); opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_run.call_deferred()

func _run() -> void:
	var s := Main.new(); var slot := "art_review_" + str(Time.get_ticks_usec())
	s.store = Save.new(slot); root.add_child(s); s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	s.m.sound = false; s.set_process(false); s.world.set_process(false)
	await process_frame
	s.m.levels[0] = 1; s.m.coins = 240; s.world.sync(s.m); s.world.focus(int(opt.target))
	for i in 60: s.world._process(1.0 / 30)
	# The game draws the 3D view at logical size and stretches it. Draw at window pixels here unless soft=1.
	if not opt.has("soft"):
		var k: float = root.get_final_transform().get_scale().x; s.frame.size *= k; s.frame.scale = Vector2.ONE / k
	# life=<seconds> jumps every ambient Life clip to that moment.
	if opt.has("life"):
		for ap in s.world.find_children("*", "AnimationPlayer", true, false):
			if ap.has_animation("Life"): ap.play("Life"); ap.seek(float(opt.life), true); ap.speed_scale = 1.0 if n_frames() > 0 else 0.0
	if opt.has("stats"):
		for i in 6: await process_frame
		var v: SubViewport = s.world.get_viewport(); var K := Viewport
		print("STATS draws=", v.get_render_info(K.RENDER_INFO_TYPE_VISIBLE, K.RENDER_INFO_DRAW_CALLS_IN_FRAME), " tris=", v.get_render_info(K.RENDER_INFO_TYPE_VISIBLE, K.RENDER_INFO_PRIMITIVES_IN_FRAME),
			" shadow_draws=", v.get_render_info(K.RENDER_INFO_TYPE_SHADOW, K.RENDER_INFO_DRAW_CALLS_IN_FRAME), " shadow_tris=", v.get_render_info(K.RENDER_INFO_TYPE_SHADOW, K.RENDER_INFO_PRIMITIVES_IN_FRAME),
			" lights=", s.world.find_children("*", "OmniLight3D", true, false).size())
	var n := int(opt.get("frames", "0"))
	if n == 0:
		for i in int(float(opt.wait) * 30): s.world._process(1.0 / 30)
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(opt.out)
	for f in n:
		s.world._process(1.0 / 24); await process_frame; await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s%04d.jpg" % [opt.out, f], .9)
	for i in 2: DirAccess.remove_absolute(s.store.path + str(i))
	quit()

func n_frames() -> int: return int(opt.get("frames", "0"))
