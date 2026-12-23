extends SceneTree
# Graphical desktop workload. This cannot measure mobile GPU or thermal behavior.
const Main = preload("res://view/main.gd")

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	if DisplayServer.get_name() == "headless":
		quit(2)
		return
	root.unfocusable = true
	var ui := Main.new()
	ui.world.lightweight = true
	ui.session = false
	ui.store = Main.Save.new("profile_"+str(Time.get_ticks_usec()))
	root.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui.vp.msaa_3d = Viewport.MSAA_2X
	ui.m.sound = false
	ui.m.levels[0] = 2
	ui.m.deepest = 7
	ui.world.focus(-1)
	await create_timer(1.0).timeout
	print("Window ",root.size," render ",ui.vp.size," logical ",ui.frame.size)
	if ui.vp.size != Vector2i((ui.frame.size*Vector2(root.size)/ui.size).round()):
		quit(1)
		return
	for i in 8:
		var begin := Time.get_ticks_usec()
		ui.m.travel(i)
		await RenderingServer.frame_post_draw
		var first := Time.get_ticks_usec()-begin
		await create_timer(0.35).timeout
		var samples: Array[float] = []
		var last := Time.get_ticks_usec()
		for frame in 120:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			samples.append((now-last)/1000.0)
			last = now
		samples.sort()
		print("Zone %d first %.2f ms, %.1f FPS, p95 %.2f ms, max %.2f ms" % [i, first/1000.0,120000.0/samples.reduce(func(a,b): return a+b), samples[113],samples.back()])
	ui.queue_free()
	await process_frame
	quit()
