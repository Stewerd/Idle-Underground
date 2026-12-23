extends SceneTree

const Main = preload("res://view/main.gd")
const Mine = preload("res://core/mine.gd")
var failed := false
var ended := false

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func run() -> void:
	var ui := Main.new()
	ui.session = false
	ui.store = Main.Save.new("detail_"+str(Time.get_ticks_usec()))
	root.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var m := ui.m
	var args := OS.get_cmdline_user_args()
	var voice := "--voice" in args
	m.sound = voice
	m.narration = voice
	if voice:
		DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_STARTED,func(id: int): print("Speech started ",id))
		DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_ENDED,func(id: int): ended = id==100)
	ui.start_lesson()
	await process_frame
	if DisplayServer.get_name() != "headless":
		var pixels := ui.frame.size*Vector2(root.size)/ui.size
		check(Vector2(ui.vp.size).x >= pixels.x-1 or ui.render_scale < 1.0,"physical resolution")
	check(ui.coach.step==0 and ui.guide.visible,"first hint")
	if "--shots" in args:
		await create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://tools/studio/lesson.png")
		print("Render ",ui.vp.size," display ",ui.frame.size*Vector2(root.size)/ui.size)
	if voice:
		print("Driver ",ui.coach.voice," active ",DisplayServer.tts_is_speaking())
		for i in 100:
			if ended:
				break
			await create_timer(0.1).timeout
		check(ended,"speech completion")
	m.sound = false
	m.strike()
	check(ui.coach.step==1,"dig")
	for i in 9:
		m.strike()
	check(ui.coach.step==2,"transport")
	m.advance(30)
	check(ui.coach.step==3,"sell")
	m.sell()
	check(ui.coach.step==4,"crew")
	m.buy(0)
	check(ui.coach.step==5,"shafts")
	ui.show_tab(6)
	check(ui.coach.step==6,"permit")
	ui.dismiss_lesson()
	check(not ui.coach.active and m.coached,"dismiss")
	check(not m.equip(-1) and not m.equip(1) and not m.equip(4),"reject invalid or unaffordable")
	var price := m.CFG.style_prices[1]
	m.wallet.add(price)
	check(m.equip(1) and m.coins==0,"price")
	check(m.equip(0) and m.equip(1) and m.coins==0,"free re-equip")
	var copy := Mine.new()
	var data := m.snapshot()
	check(copy.restore(data) and copy.style==1 and copy.coached,"restore")
	data.owned = 1
	check(not copy.restore(data),"reject unowned finish")
	data.v = 3
	for k in ["owned","style","narration","coached"]:
		data.erase(k)
	check(copy.restore(data) and copy.style==0 and copy.coached and copy.levels[0]==1,"upgrade v3")
	var key := "migration_" + str(Time.get_ticks_usec())
	m.stamp = 0
	var old := Main.Save.new(key)
	var current := Main.Save.new(key+"_new",key)
	check(old.write(m,100) and current.recover(copy) and copy.style==1,"migrate prior slot")
	check(current.write(copy,101) and current.write(copy,102),"write new slots")
	m.equip(0)
	check(old.write(m,103) and old.write(m,104),"old build still running")
	check(Main.Save.new(key+"_new",key).recover(copy) and copy.style==1 and copy.stamp==102,"ignore later legacy writes")
	for prefix in [old.path,current.path]:
		for i in 2:
			DirAccess.remove_absolute(prefix+str(i))
	m.equip(1)
	ui.switch_shop()
	if "--shots" in args:
		await create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://tools/studio/outfits.png")
	ui.queue_free()
	await process_frame
	if not failed:
		print("PASS detail suite")
	quit(int(failed))
