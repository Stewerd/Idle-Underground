extends SceneTree

const Main = preload("res://view/main.gd")
var failed := false

func _initialize() -> void:
	run.call_deferred()

func verify(ok: bool, msg: String) -> void:
	if not ok:
		failed = true
		push_error(msg)

func run() -> void:
	var screen := Main.new()
	screen.session = false
	screen.store = Main.Save.new("layout_"+str(Time.get_ticks_usec()))
	root.add_child(screen)
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	screen.m.sound = false
	var capture := "--shots" in OS.get_cmdline_user_args()
	var prefix := "pc" if screen.wide else "mobile"
	print("Layout ",prefix," ",screen.size)
	for i in [0,1,2,3,4,5,6]:
		screen.show_tab(i)
		await process_frame
		await process_frame
		verify(screen.frame.size.y>100,"mine hidden")
		for b in screen.nav:
			verify(screen.get_rect().encloses(b.get_rect()),"nav exceeds screen")
		for b in screen.actions:
			verify(b.size.x <= screen.scroll.size.x+1 and b.size.y>=47,"button sizing")
		if capture:
			await create_timer(0.8).timeout
			await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image()
			shot.save_png("res://tools/studio/"+prefix+str(i)+".png")
	screen.show_tab(0)
	var price := screen.actions[2]
	verify(price.paid and price.price_color()=="b52030","unavailable price")
	screen.m.wallet.add(screen.m.cost(0))
	screen.refresh()
	verify(price.price_color()=="ffffff" and screen.actions[3].price_color()=="b52030","exact balance and shortfall")
	if capture:
		await create_timer(0.9).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://tools/studio/"+prefix+"_prices.png")
	screen.m.wallet.spend(screen.m.coins)
	screen.refresh()
	verify(price.price_color()=="b52030","price refresh after spending")
	var key := InputEventKey.new()
	key.pressed = true
	key.keycode = KEY_SPACE
	screen._unhandled_key_input(key)
	verify(screen.m.career.manual==1,"mine key")
	screen.m.advance(4)
	key.keycode = KEY_S
	screen._unhandled_key_input(key)
	verify(screen.m.coins==2,"sell key")
	key.keycode = KEY_D
	screen._unhandled_key_input(key)
	verify(screen.tab==6,"shaft key")
	key.keycode = KEY_ESCAPE
	screen._unhandled_key_input(key)
	verify(screen.tab==0,"escape key")
	screen.queue_free()
	await process_frame
	if not failed:
		print("PASS layout suite")
	quit(int(failed))
