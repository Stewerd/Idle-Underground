extends SceneTree
const Main = preload("res://view/main.gd")
var failed := false

func check(ok: bool, msg: String) -> void:
	if not ok:
		failed = true
		push_error(msg)

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var ui := Main.new()
	ui.session = false
	ui.store = Main.Save.new("stack_"+str(Time.get_ticks_usec()))
	root.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui.m.sound = false
	ui.m.levels[0] = 1
	ui.m.coached = true
	var world := ui.world
	var capture := "--shots" in OS.get_cmdline_user_args()
	await process_frame
	for i in 8:
		if i > 0:
			ui.m.refined[i-1] = ui.m.CFG.quota[i-1]
			ui.m.wallet.add(ui.m.CFG.permits[i])
			ui.show_tab(6)
			ui.actions[0].pressed.emit()
			check(world.target == -1,"unlock should show the stack")
		else:
			ui.focus_view(-1)
		check(ui.m.deepest == i and ui.m.zone == i,"excavation")
		world._process(0)
		await process_frame
		for j in 8:
			check(world.rooms[j].visible == (j<=i) and world.deposits[j].visible == (j<=i),"unlocked floors only")
			if j>i:
				continue
			var point := Vector3(0,world.floor_y(j)+1.8,0)
			var uv := world.camera.unproject_position(point)/Vector2(ui.vp.size)
			check(uv.y > 0 and uv.y < 1 and world.floor_at(uv)==j,"projected floor hit")
			check(is_equal_approx(world.rooms[j].position.y,world.floor_y(j)),"floor order")
		if i > 0:
			var edge := world.camera.unproject_position(Vector3(0,world.floor_y(i),0))
			check(edge.y/ui.vp.size.y < 1.0-world.overview_inset,"deepest floor above messages")
		if capture and i in [1,3,7]:
			ui.notice = 0
			ui.refresh()
			await create_timer(0.85).timeout
			await RenderingServer.frame_post_draw
			var name := "stack%s%d.png" % [("pc" if ui.wide else ""),i]
			root.get_texture().get_image().save_png("res://tools/studio/"+name)
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = world.camera.unproject_position(Vector3(0,world.floor_y(2)+1.8,0))*ui.frame.size/Vector2(ui.vp.size)
	event.pressed = true
	ui.gesture(event)
	event.pressed = false
	ui.gesture(event)
	check(ui.m.zone == 2 and is_equal_approx(world.miner.position.y,world.floor_y(2)),"click to move crew")
	ui.step(1)
	check(ui.m.zone == 3 and world.target == -1,"scroll in overview")
	ui.toggle_zoom()
	world._process(0)
	check(world.target == 2 and absf(world.camera.unproject_position(world.miner.position).y/ui.vp.size.y-0.5)<0.45,"zoom")
	var data := ui.m.snapshot()
	var restored := Main.Mine.new()
	check(restored.restore(data),"restore stack")
	var fresh := preload("res://view/world.gd").new()
	root.add_child(fresh)
	fresh.sync(restored)
	check(fresh.rooms[7].visible and fresh.active_zone == 3,"rebuild on load")
	fresh.queue_free()
	ui.queue_free()
	await process_frame
	if not failed:
		print("PASS stacked shafts")
	quit(int(failed))
