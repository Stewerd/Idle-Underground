extends SceneTree
const Main = preload("res://view/main.gd")
const Mine = preload("res://core/mine.gd")
var failed := false
var ui: Main

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, msg: String) -> void:
	if not ok:
		failed = true
		push_error(msg)

func shot(label: String) -> void:
	if "--shots" in OS.get_cmdline_user_args():
		await create_timer(0.9).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://tools/studio/"+("wide" if ui.wide else "")+label+".png")

func run() -> void:
	ui = Main.new()
	ui.session = false
	ui.store = Main.Save.new("ops_"+str(Time.get_ticks_usec()))
	root.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui.set_process(false)
	var m := ui.m
	m.sound = false
	m.wallet.add(500000)
	var old := m.snapshot()
	old.v = 4
	old.erase("floors")
	check(Mine.new().restore(old),"legacy save")
	check(not m.upgrade_floor(0),"no crew")
	for i in 4:
		ui.purchase(0)
		check(ui.world.workshop.stations.size()==i+1,"station per hire")
	await shot("team")
	ui.show_tab(1)
	ui.ops.watch(0)
	await shot("watch")
	ui.show_tab(0)
	ui.actions[1].pressed.emit()
	check(ui.tab==7,"floor menu")
	for i in 6:
		var cost := m.floors.price(0,i)
		var before := m.coins
		ui.actions[i+1].pressed.emit()
		check(m.coins==before-cost and m.floors.level(0,i)==1,"floor price")
	await shot("upgrades")
	m.advance(60)
	ui.show_tab(8)
	check(m.claim_order()>0 and m.claim_order()==0,"single payout")
	var goal := m.floors.target(0)
	var wrong := (goal+1)%9
	check(m.probe(wrong)>0 and m.probe(wrong)==-1,"no repeat")
	await shot("survey")
	check(m.probe(goal)==0 and m.probe(goal)==-1,"treasure")
	for i in 3:
		ui.ops.improve(1)
		await process_frame
	check(not m.upgrade_floor(1) and ui.world.tool_rank==4,"tool cap")
	ui.show_tab(0)
	await shot("drill")
	check(ui.world.digging.current_animation=="Drill","drill clip")
	m.deepest = 1
	m.travel(1)
	ui.focus_view(-1)
	check(m.floors.level(1,0)==0 and ui.world.tool_rank==0,"independent floor")
	check(ui.world.workshop.stations[100].position.y>ui.world.workshop.stations[0].position.y,"resident stays")
	m.advance(10)
	check(m.bins[0][0]>0 and m.bins[1][0]>0,"concurrent production")
	await shot("resident")
	var copy := Mine.new()
	check(copy.restore(m.snapshot()),"v5 round trip")
	var invalid := m.snapshot()
	invalid.floors.ranks[12] = 1
	check(not Mine.new().restore(invalid),"locked rank")
	copy.stamp = 100
	m.stamp = 100
	m.advance(300)
	copy.resume(400)
	check(m.coins==copy.coins and m.bins==copy.bins and m.floors.snapshot()==copy.floors.snapshot(),"offline floors")
	for i in 4:
		m.buy(0)
	for track in 6:
		for n in m.CFG.track_caps[track]:
			check(m.upgrade_floor(track),"upgrade to cap")
	ui.show_tab(1)
	check(ui.ops.rows.size()==13 and ui.world.workshop.stations.size()==14,"full team plus resident")
	ui.ops.watch(12)
	await shot("last")
	ui.show_tab(0)
	ui.focus_view(-1)
	await shot("full")
	ui.queue_free()
	await process_frame
	if not failed:
		print("PASS operations")
	quit(int(failed))
