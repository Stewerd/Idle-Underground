extends SceneTree
const Main = preload("res://view/main.gd")
const Save = preload("res://core/save.gd")
var failed := false

func check(ok: bool, msg: String) -> void:
	if not ok:
		failed = true
		push_error(msg)

func _initialize() -> void:
	start.call_deferred()

func start() -> void:
	var screen := Main.new()
	var slot := "ui_test_" + str(Time.get_ticks_usec())
	screen.store = Save.new(slot)
	root.add_child(screen)
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	screen.set_process(false)
	screen.m.sound = false
	await process_frame
	for i in 10:
		screen.actions[0].pressed.emit()
	screen.m.advance(12)
	screen.actions[1].pressed.emit()
	check(screen.m.coins == 20,"first sale")
	screen.actions[2].pressed.emit()
	screen.m.advance(18)
	screen.actions[3].pressed.emit()
	check(screen.m.levels[0] == 1 and screen.m.levels[1] == 1 and screen.m.coins == 0,"hire and upgrade")
	screen.m.advance(40)
	for i in [1,2,3,4,5,0]:
		screen.show_tab(i)
		await process_frame
		check(screen.size.x <= root.get_visible_rect().size.x+1,"layout overflow")
		if i == 2:
			screen.actions[0].pressed.emit()
			check(screen.m.rate(1) == 3,"research")
	screen.persist()
	var loaded := Main.Mine.new()
	check(Save.new(slot).recover(loaded) and screen.m.snapshot() == loaded.snapshot(),"career persistence")
	screen.session = false
	for i in 2:
		DirAccess.remove_absolute(screen.store.path+str(i))
	if "--capture" in OS.get_cmdline_user_args():
		screen.set_process(true)
		await create_timer(2.8).timeout
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.save_png(ProjectSettings.globalize_path("res://../preview.png")) == OK,"capture")
	screen.queue_free()
	await process_frame
	if not failed:
		print("PASS UI loop")
	quit(int(failed))
