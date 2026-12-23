extends Control

const Mine = preload("res://core/mine.gd")
const Save = preload("res://core/save.gd")
const TABS := ["Mine","Workers","Research","Museum","Shop"]
const GEAR := ["Miner","Pickaxe","Cart","Lift","Refinery"]
var m := Mine.new()
var store := Save.new()
var world := preload("res://view/world.gd").new()
var fx := preload("res://view/feedback.gd").new()
const Tile = preload("res://view/tile.gd")
const BADGES := ["crew","pick","cart","lift","mill"]
const UNITS := ["per sec","per hit","per trip","per trip","per sec"]
var ops := preload("res://view/operations.gd").new()
var balance: Tile
var guide: Tile
var depth_button: Tile
var nav: Array[Tile] = []
var actions: Array[Button] = []
var pipes: Array[Tile] = []
var positions: Array[Tile] = []
const STYLES := ["Pine", "Ember", "Indigo", "Brass"]
var frame := TextureRect.new()
var markers: Array[Tile] = []
var minerals: Array[Tile] = []
var edge_shade := TextureRect.new()
var vp := SubViewport.new()
var coach := preload("res://view/coach.gd").new()
var zoom: Tile
var end_lesson: Tile
var outfit_menu := false
var coach_button: Tile
var narration_button: Tile
var lesson_mode := false
var header: Tile
var brand: Tile
var settings: Tile
var dock: Tile
var paper: Tile
var band: Tile
var banner: Tile
var scroll := ScrollContainer.new()
var body := VBoxContainer.new()
var goal: Tile
var extras: Array[Tile] = []
var wide := false
var short := false
var tab := 0
var building := true
var layout_lock := false
var held := false
var popup := Label.new()
var pop_tween: Tween
var transition: Tween
var elapsed := 0.0
var age := 0
var paused_at := 0
var notice := 0.0
var amount := 0.0
var start_y := 0.0
var session := true
var ready_to_save := false

func now() -> int:
	return int(Time.get_unix_time_from_system())

func tile(kind: String, glyph := "", fn := Callable(), parent: Control = self) -> Tile:
	var b := Tile.new()
	b.kind = kind
	b.badge = glyph
	b.passive = not fn.is_valid()
	if b.passive:
		b.mouse_filter = MOUSE_FILTER_IGNORE
	else:
		b.pressed.connect(fn)
	parent.add_child(b)
	return b

func place(b: Control, x: float, y: float, w: float, h: float) -> void:
	b.position = Vector2(roundf(x),roundf(y))
	b.size = Vector2(maxf(1,roundf(w)),maxf(1,roundf(h)))
	if b is Tile:
		b.compact = not wide
		b.queue_redraw()

func scale_window() -> void:
	var win := get_window()
	var pixels := Vector2(win.size)
	if pixels.x < 1 or pixels.y < 1:
		return
	var landscape := pixels.x > 1.12*pixels.y
	var factor := minf(pixels.x/1180.0,pixels.y/760.0) if landscape else minf(pixels.x/400,pixels.y/760)
	if not OS.has_feature("mobile"):
		factor = maxf(0.75,factor)
		if pixels.x < 900 and pixels.x > pixels.y*0.8:
			factor = maxf(0.72,pixels.y/840.0)
	var design := Vector2i((pixels/factor).round())
	if win.content_scale_size != design:
		win.content_scale_size = design
	if not building:
		adjust_resolution.call_deferred()

func _ready() -> void:
	if not get_viewport() is SubViewport:
		get_window().size_changed.connect(scale_window)
		scale_window()
	add_child(fx)
	var bg := ColorRect.new()
	bg.color = Color("35232b")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	frame.stretch_mode = TextureRect.STRETCH_SCALE
	frame.mouse_filter = MOUSE_FILTER_STOP
	frame.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	frame.gui_input.connect(gesture)
	add_child(frame)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_2X if OS.has_feature("mobile") else Viewport.MSAA_4X
	vp.mesh_lod_threshold = 0.65
	vp.texture_mipmap_bias = -0.35
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	frame.add_child(vp)
	frame.texture = vp.get_texture()
	vp.add_child(world)
	frame.clip_contents = true
	var fade := GradientTexture1D.new()
	fade.gradient = Gradient.new()
	fade.gradient.offsets = PackedFloat32Array([0,0.09,0.29,0.71,0.91,1])
	var dark := Color("111726")
	var clear := Color("11172600")
	fade.gradient.colors = PackedColorArray([dark,dark,clear,clear,dark,dark])
	edge_shade.texture = fade
	edge_shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	edge_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(edge_shade)
	for slot in m.CFG.depths.size():
		var tag := tile("depth","",Callable(),frame)
		markers.append(tag)
		minerals.append(tile("mineral","",Callable(),frame))
	RenderingServer.frame_pre_draw.connect(position_markers)
	header = tile("wood")
	brand = tile("brand")
	balance = tile("money")
	settings = tile("tiny","gear",show_tab.bind(5))
	settings.tooltip_text = tr("Settings")
	for i in 2:
		var b := tile("selector","",focus_view.bind(i-1))
		positions.append(b)
	depth_button = tile("selector","shaft",show_tab.bind(6))
	band = tile("wood")
	for i in 4:
		var p := tile("pipeline",["cart","lift","mill","coin"][i])
		p.active = i<3
		pipes.append(p)
	paper = tile("paper")
	banner = tile("banner","rock",banner_action)
	add_child(scroll)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.size_flags_horizontal = SIZE_EXPAND_FILL
	scroll.add_child(body)
	dock = tile("wood")
	for i in TABS.size():
		nav.append(tile("nav",["pick","crew","research","museum","shop"][i],show_tab.bind(i)))
	guide = tile("guide")
	zoom = tile("zoom","",toggle_zoom)
	zoom.tooltip_text = tr("Change camera   [Z]")
	end_lesson = tile("zoom","",dismiss_lesson)
	popup.mouse_filter = MOUSE_FILTER_IGNORE
	popup.add_theme_color_override("font_color",Color("ffde71"))
	popup.add_theme_color_override("font_outline_color",Color("38202a"))
	popup.add_theme_constant_override("outline_size",6)
	popup.add_theme_font_size_override("font_size",24)
	popup.add_theme_font_override("font",Tile.heavy)
	popup.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	popup.hide()
	add_child(popup)
	ops.setup(self)
	store.recover(m)
	world.focus(-1 if m.deepest > 0 or m.levels[0] else 2)
	if not m.coached and session:
		coach.begin()
	var income := m.resume(now())
	amount = m.coins
	m.changed.connect(refresh)
	building = false
	var win := get_window()
	if not OS.has_feature("mobile") and not get_viewport() is SubViewport:
		win.min_size = Vector2i(360,540)
	resized.connect(layout)
	layout()
	ready_to_save = true
	persist()
	if income:
		flash(tr("While away   +%d coins") % income,"discovery")

func adjust_resolution() -> void:
	# The HUD uses logical points. The mine renders to physical display pixels.
	var physical := Vector2(get_window().size)
	var density := physical / get_viewport_rect().size.max(Vector2.ONE)
	var desired := frame.size*density
	var target_size := Vector2i(desired.round()).max(Vector2i(2,2))
	if vp.size != target_size:
		vp.size = target_size

func layout() -> void:
	if layout_lock or building:
		return
	layout_lock = true
	var edge := Vector4.ZERO
	var safe := DisplayServer.get_display_safe_area()
	var screen := DisplayServer.screen_get_size()
	if OS.has_feature("mobile") and screen.x > 0 and safe.has_area():
		edge = Vector4(safe.position.x,safe.position.y,screen.x-safe.end.x,screen.y-safe.end.y) * size.x / screen.x
	var x := edge.x
	var y := edge.y
	var w := size.x-edge.x-edge.z
	var h := size.y-edge.y-edge.w
	wide = w >= 900 and w > h*1.12
	short = h < 735
	var top := 72.0 if wide else 56.0
	var bottom := 88.0 if wide else 72.0
	var rail := 76.0 if wide else 56.0
	var pw := clampf(w*0.335,360,470) if wide else w
	var ph := h-top-bottom if wide else clampf(h*0.365,295,318)
	var left := w-pw if wide else w
	var fy := y+top
	var fh := h-top-bottom-rail-(0.0 if wide else ph)
	place(frame,x,fy,left,fh)
	world.overview_inset = minf(0.22,(38.0 if wide else 28.0)/frame.size.y)
	adjust_resolution()
	place(zoom,x+left-111,fy+9,102,44)
	place(end_lesson,x+10,fy+9,86,44)
	place(header,x,y,w,top)
	brand.visible = wide
	if wide:
		place(brand,x+18,y+3,216,top-6)
	place(balance,x+12 if not wide else x+w-253,y+(top-46)/2,129 if not wide else 170,46)
	place(settings,x+w-58,y+(top-46)/2,48,46)
	var sw := clampf((w-530)/3,90,119) if wide else clampf((w-218)/2,69,104)
	var sx := x+maxf(222,(w-sw*3-12)/2) if wide else x+w-64-sw*2-5
	place(positions[0],sx,y+(top-46)/2,sw,46)
	positions[1].visible = wide
	if wide:
		place(positions[1],sx+sw+5,y+(top-46)/2,sw,46)
	place(depth_button,sx+(sw+5)*(2 if wide else 1),y+(top-46)/2,sw,46)
	place(band,x,fy+fh,left,rail)
	for i in 4:
		place(pipes[i],x+6+i*(left-12)/4,fy+fh+1,(left-12)/4,rail-2)
	var px := x+w-pw
	var py := y+h-bottom-ph
	place(paper,px,py,pw,ph)
	var bh := 74.0 if wide else 54.0
	var pad := 22.0 if wide else 14.0
	place(banner,px+pad,py+pad,pw-pad*2,bh)
	var gap := 12 if wide else 6
	place(scroll,px+pad,py+pad+bh+gap,pw-2*pad,ph-2*pad-bh-gap)
	place(dock,x,y+h-bottom,w,bottom)
	var barw := minf(w-12,1000.0)
	var order := [1,2,0,3,4]
	var space := 7 if wide else 3
	for j in 5:
		var center := 5 if j == 2 else 0
		place(nav[order[j]],x+(w-barw)/2+j*barw/5+space*0.5,y+h-bottom+7-center,barw/5-space,bottom-13+center)
	var gw := minf(left-20,560)
	place(guide,x+(left-gw)/2,fy+fh-(36 if wide else 26),gw,30 if wide else 24)
	body.add_theme_constant_override("separation",8 if wide else 5)
	show_tab(tab)
	layout_lock = false

func position_markers() -> void:
	if not is_inside_tree() or not world.is_inside_tree():
		return
	var overview := world.target < 0 and not world.foreground and m.deepest > 0
	var span := frame.size.x/world.camera.size
	edge_shade.visible = world.camera.size > 32.0
	if edge_shade.visible:
		edge_shade.size = Vector2(maxf(frame.size.x,span*51),frame.size.y)
		edge_shade.position.x = (frame.size.x-edge_shade.size.x)/2
	for i in markers.size():
		var tag := markers[i]
		tag.visible = overview and i <= m.deepest
		var ore := minerals[i]
		ore.visible = false
		if not tag.visible:
			continue
		var loc := world.camera.unproject_position(Vector3(-5.2,world.floor_y(i)+1.8,0))
		var p := frame.size*loc/Vector2(vp.size)
		var width := clampf(p.x-12,48,90 if wide else 66)
		var height := clampf(span*world.SPACING-6,16,32)
		tag.compact = not wide
		tag.size = Vector2(width,height)
		tag.position = Vector2(maxf(4,p.x-width-3),p.y-height/2).round()
		tag.info("%d m" % m.CFG.depths[i],"","",i==m.zone)
		var end := world.camera.unproject_position(Vector3(5.3+world.workshop.width,world.floor_y(i)+1.8,0)).x*frame.size.x/vp.size.x
		if frame.size.x-end >= 98 and p.y > 50:
			ore.visible = true
			ore.compact = not wide
			ore.position = Vector2(end+6,p.y-height/2).round()
			ore.size = Vector2(minf(frame.size.x-end-10,162),height)
			ore.info(tr(m.CFG.minerals[i]),"","",i==m.zone)

func toggle_zoom() -> void:
	if tab == 1 or outfit_menu:
		show_tab(0)
	focus_view(2 if world.target<0 else -1)

func focus_view(i: int) -> void:
	if world.foreground:
		show_tab(0)
	world.focus(-1 if not wide and i==0 and world.target==0 else i)
	refresh()

func banner_action() -> void:
	show_tab(6 if tab == 0 else (7 if tab==8 else 0))

func _unhandled_key_input(e: InputEvent) -> void:
	if not e is InputEventKey or not e.pressed or e.echo or e.ctrl_pressed or e.alt_pressed:
		return
	match e.keycode:
		KEY_SPACE: strike()
		KEY_Z: toggle_zoom()
		KEY_S: sale()
		KEY_UP: step(-1)
		KEY_DOWN: step(1)
		KEY_HOME: focus_view(0)
		KEY_D: show_tab(6)
		KEY_U: show_tab(7)
		KEY_T: show_tab(8)
		KEY_ESCAPE: show_tab(0)
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5: show_tab([1,2,0,3,4][e.keycode-KEY_1])
		KEY_F11: fullscreen()
		_: return
	get_viewport().set_input_as_handled()

func fullscreen() -> void:
	var win := get_window()
	win.mode = Window.MODE_WINDOWED if win.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
	refresh()

func gesture(e: InputEvent) -> void:
	if not e is InputEventMouseButton:
		return
	if e.button_index in [MOUSE_BUTTON_WHEEL_DOWN,MOUSE_BUTTON_WHEEL_UP]:
		if e.pressed:
			step(1 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1)
	elif e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			start_y = e.position.y
			held = true
		elif held:
			held = false
			if absf(e.position.y-start_y)>24:
				step(1 if e.position.y<start_y else -1)
			elif tab == 0:
				if world.target < 0 and not world.foreground:
					var zone := world.floor_at(e.position/frame.size)
					if zone < 0:
						focus_view(0)
					elif zone == m.zone:
						strike()
					else:
						m.travel(zone)
						persist()
				else:
					strike()

func step(direction: int) -> void:
	if world.target < 0 and m.deepest > 0:
		m.travel(clampi(m.zone+direction,0,m.deepest))
		persist()
	elif world.target == 0 and direction > 0:
		focus_view(1)
	elif m.zone == 0 and direction < 0:
		focus_view(0)
	else:
		m.travel(clampi(m.zone+direction,0,m.deepest))
		focus_view(1)

func select_zone(index: int) -> void:
	if m.travel(index):
		focus_view(-1 if m.deepest > 0 else 1)
		show_tab(0)
		flash(tr(m.CFG.locations[index]),"tap")

func unlock() -> void:
	if m.excavate():
		show_tab(0)
		focus_view(-1)
		flash(tr(m.CFG.locations[m.zone]),"discovery")
	else:
		flash(tr("Meet the refining goal and permit cost"),"denied")

func item(glyph: String, fn := Callable(), kind := "entry", price := false) -> Tile:
	var b := tile(kind,glyph,fn,body)
	b.compact = not wide
	b.paid = price
	var height := 48
	if wide:
		height = 60 if short else 72
		if kind == "main":
			height += 8
	if tab == 3 and kind == "entry":
		height = 59 if wide else 53
	if kind == "caption" or kind == "hint":
		height = 22
	elif kind == "progress":
		height = 42
	b.custom_minimum_size.y = height
	if fn.is_valid():
		actions.append(b)
	return b

func caption(t: String) -> void:
	item("",Callable(),"caption").info(tr(t))

func show_tab(i: int) -> void:
	if i != 4:
		outfit_menu = false
	world.foreground = i == 1 or outfit_menu
	world.watching = -1
	ops.reset()
	tab = i
	scroll.scroll_vertical = 0
	for child in body.get_children():
		body.remove_child(child)
		child.queue_free()
	actions.clear()
	extras.clear()
	goal = null
	match tab:
		0:
			if wide and not short:
				goal = item("",Callable(),"progress")
			item("pick",strike,"main")
			item("coin",primary_sale,"sell")
			if wide:
				caption("QUICK UPGRADES")
			item("crew",purchase.bind(0),"entry",true)
			item("pick",purchase.bind(1),"entry",true)
			if wide and not short:
				extras.append(item("",Callable(),"hint"))
		1:
			goal = item("",Callable(),"progress")
			item("crew",purchase.bind(0),"entry",true)
			item("gift",daily)
			caption("ON THIS FLOOR")
			ops.roster()
			if wide:
				extras.append(item("cart"))
				extras.append(item("coin"))
		2:
			for j in 3:
				item(["pick","lift","mill"][j],study.bind(j))
			if wide:
				item("",Callable(),"hint").info(tr("Steel tips unlock both machinery studies."))
		3:
			for j in 6:
				if j == 0 or j == 3:
					caption("RELICS" if j == 0 else "ACHIEVEMENTS")
				extras.append(item("medal"))
			caption("SURVEY COLLECTION")
			for slot in m.CFG.depths.size():
				extras.append(item("rock"))
		4:
			if outfit_menu:
				for j in STYLES.size():
					item("crew",choose_style.bind(j),"entry",true)
			else:
				for j in range(1,5):
					item(BADGES[j],purchase.bind(j),"entry",true)
			var switcher := tile("entry","shop" if outfit_menu else "crew",switch_shop,body)
			switcher.custom_minimum_size.y = 56 if wide else 48
			switcher.info(tr("Equipment") if outfit_menu else tr("Miner outfits"),tr("Mine coins only"),tr("View"),true)
			body.move_child(switcher,0)
		5:
			item("gear",toggle.bind("sound"))
			if OS.has_feature("mobile"):
				item("gear",toggle.bind("haptic"))
				narration_button = item("crew",toggle.bind("narration"))
				coach_button = item("pick",start_lesson)
			else:
				item("gear",fullscreen)
				narration_button = item("crew",toggle.bind("narration"))
				coach_button = item("pick",start_lesson)
				caption("KEYBOARD")
				item("pick").info(tr("Space to mine   /   S to sell"),tr("1–5 menus     D shafts     Esc return"))
				item("shaft").info(tr("Arrow keys to change depth"),tr("Z close-up     F11 fullscreen"))
		6:
			goal = item("",Callable(),"progress")
			item("shaft",unlock,"entry",true)
			for j in range(m.deepest,-1,-1):
				var b := tile("entry","rock",select_zone.bind(j),body)
				b.custom_minimum_size.y = 60 if wide else 48
				b.compact = not wide
				b.info(tr(m.CFG.locations[j]),tr(m.CFG.minerals[j]),"%d m" % m.CFG.depths[j],m.zone == j)
		7,8: ops.build(tab)
	if transition:
		transition.kill()
	body.modulate.a = 0.45
	transition = create_tween()
	transition.tween_property(body,"modulate:a",1.0,0.15)
	refresh()

func switch_shop() -> void:
	outfit_menu = not outfit_menu
	show_tab(4)

func choose_style(index: int) -> void:
	if m.equip(index):
		flash(tr("%s equipped") % tr(STYLES[index]),"buy")
	else:
		flash(tr("Earn %d more coins") % (m.CFG.style_prices[index]-m.coins),"denied")

func start_lesson() -> void:
	notice = 0
	coach.begin()
	world.focus(2)
	show_tab(0)

func dismiss_lesson() -> void:
	m.coached = true
	coach.stop()
	notice = 0
	refresh()
	persist()

func gear(b: Tile, i: int) -> void:
	var current := m.rate(i)
	var cap := m.levels[i] >= m.CFG.max_level
	var cost := m.cost(i)
	var title := tr(GEAR[i])
	var sub := "%d → %d %s" % [current,current+m.CFG.rates[i],tr(UNITS[i])]
	if i == 0:
		title = tr("Hire miner") if not m.levels[0] else tr("Hire miner   •   %d hired") % m.levels[0]
		if m.levels[0] == 0:
			sub = tr("Auto mining & selling")
	elif m.levels[i] > 0:
		title += "   Lv. %d" % (m.levels[i]+1)
	if cap:
		sub = "%d %s" % [current,tr(UNITS[i])]
	b.paid = not cap
	b.info(title,sub,tr("Max") if cap else str(cost),not cap and m.coins >= cost)
	b.disabled = cap
	b.tooltip_text = tr("Fully upgraded") if cap else tr("%d coins") % cost

func refresh() -> void:
	if building or nav.size() != 5:
		return
	world.sync(m)
	var z := m.zone
	var d := m.deepest
	var cfg := m.CFG
	var c := m.career
	var refined := m.refined[d]
	var needed := cfg.quota[d]
	var done := refined >= needed
	var can_dig := d < 7 and done and m.coins >= cfg.permits[d+1]
	var has_pay := c._next(now()/86400)>0
	var auto := m.levels[0]>0
	positions[0].info(tr("All mines") if not wide and world.target==0 else tr("Surface"),"","",world.target==0)
	positions[1].info(tr("All mines"),"","",world.target<0)
	depth_button.info(tr("Shafts") if wide else "%d m" % cfg.depths[z],"","",tab==6 or can_dig)
	for i in 5:
		nav[i].active = i==1 and has_pay
		nav[i].info(tr(TABS[i]),"","",tab==i)
	for i in 4:
		pipes[i].info(tr(["Cart","Lift","Refinery","Ready"][i]),"",str(m.stock[i]))
	var titles := [cfg.locations[z],"Workers","Research","Museum","Outfits" if outfit_menu else "Equipment","Settings","Shafts","Floor upgrades","Fieldwork"]
	var subtitles := ["Shallow Mines","Crew & daily pay","Permanent upgrades","Relics & achievements","Cosmetic only" if outfit_menu else "Tools & machinery","Game controls","Choose a mining level","%d m  •  %s"%[cfg.depths[z],tr(cfg.minerals[z])],"%d m  •  %s"%[cfg.depths[z],tr(cfg.minerals[z])]]
	banner.badge = ["rock","crew","research","museum","shop","gear","shaft","gear","rock"][tab]
	banner.info(tr(titles[tab]),tr(subtitles[tab]),"%d m" % cfg.depths[z] if tab==0 else tr("Back"))
	coach.update(m,tab)
	lesson_mode = coach.active and coach.step >= 0
	end_lesson.visible = lesson_mode
	end_lesson.info(tr("Done") if coach.step==6 else tr("Skip"))
	zoom.visible = not world.foreground
	zoom.info(tr("Close up") if world.target < 0 else tr("All mines"))
	guide.visible = lesson_mode or notice>0 or (tab==0 and (can_dig or (d==7 and done)))
	if notice <= 0:
		var help := tr("Mine stone to fill your first cart")
		if auto:
			help = tr("Automatic sales   •   %d coins per unit") % cfg.values[z]
		elif m.coins >= m.cost(0):
			help = tr("Hire a miner to automate sales")
		elif m.ready_value():
			help = tr("Sell your refined ore to earn coins")
		elif m.stock[0]+m.stock[1]+m.stock[2]:
			help = tr("Ore in transit to the refinery")
		else:
			help = tr("Click the mine or press Space to dig") if wide else tr("Tap the mine to fill the cart")
		if can_dig:
			help = tr("Open Shafts to unlock %d m") % cfg.depths[d+1]
		elif d==7 and done:
			help = tr("Beneath the seal, a second pulse answers.")
		guide.info(coach.caption() if lesson_mode else help)
	for b in actions:
		b.coached = false
	depth_button.coached = lesson_mode and coach.step == 5
	if lesson_mode and tab==0:
		var highlight: int = [0,0,-1,1,2,-1,-1][coach.step]
		if highlight >= 0:
			actions[highlight].coached = true
	if goal and tab in [0,6]:
		var target := tr("Next shaft   •   %d m") % cfg.depths[d+1] if d<7 else tr("Sealed Cavern")
		goal.info(target+"   /   "+tr(cfg.minerals[d]),"","%d / %d" % [refined,needed],done,float(refined)/needed)
	match tab:
		0:
			actions[0].info(tr("Mine %s") % tr(cfg.minerals[z]),tr("+%d per hit") % m.local_rate(z,1),"Space" if wide else "")
			var sale_value := m.ready_value()
			actions[1].badge = "gear" if auto else "coin"
			if auto:
				var ready := m.floors.contract_ready(z) or m.floors.survey_ready(z)
				actions[1].info(tr("Floor upgrades"),tr("Fieldwork ready!") if ready else tr("%d m  •  Auto sell on")%cfg.depths[z],"U" if wide else "›",true)
			else:
				actions[1].info(tr("Sell ore"),tr("+%d coins")%sale_value if sale_value else tr("Waiting for refined ore"),"S" if wide else "")
			actions[1].disabled = not auto and sale_value==0
			gear(actions[2],0)
			gear(actions[3],1)
			if extras:
				extras[0].info(tr("D    Shafts      /      ↑ ↓    Change level      /      F11    Fullscreen"))
		1:
			ops.refresh_roster()
			var rank := c._rank()
			var max_xp := c.CFG.promotion_xp[rank] if rank<c.CFG.promotion_xp.size() else maxi(c.xp,1)
			goal.info(tr(c.RANKS[rank])+tr(" crew   •   ")+str(m.levels[0]),"",str(c.xp)+" XP",true,float(c.xp)/max_xp)
			gear(actions[0],0)
			actions[1].info(tr("Daily pay"),c.daily_text(now()),tr("Claim") if has_pay else tr("Claimed"),has_pay)
			actions[1].disabled = not has_pay
			if extras:
				extras[0].info(tr("Mining speed"),tr("Ore per second"),str(m.local_rate(z,0)))
				extras[1].info(tr("Crew production"),tr("Total ore mined"),str(c.xp))
		2:
			for i in 3:
				var owned := c._owned(i)
				var open := c._open(i)
				var cost := c.CFG.prices[i]
				var detail := "+%d %s" % [c.CFG.boost[i],tr(["per hit","lift capacity","refining speed"][i])]
				actions[i].paid = open and not owned
				actions[i].info(tr(c.STUDIES[i]),detail if open else tr("Requires Steel tips"),tr("Done") if owned else (str(cost) if open else tr("Locked")),open and not owned and m.coins>=cost)
				actions[i].disabled = owned or not open
		3:
			for j in cfg.depths.size():
				var found_cache := m.floors.collected[j] == 1
				extras[6+j].info(tr(cfg.finds[j]) if found_cache else tr("Buried cache"),"%d m" % cfg.depths[j],tr("Found") if found_cache else tr("Hidden"),found_cache)
			for i in 6:
				var n := i%3
				var target: int = c.CFG.discoveries[n] if i<3 else c.CFG.trophies[n]
				var total: int = c.manual+c.xp if i<3 else [c.manual,c.xp,c.manual+c.xp][n]
				var found := total>=target
				var title := tr(c.RELICS[n]) if i<3 else tr(c.AWARDS[n])
				extras[i].badge = ("gift" if i<3 else "medal") if found else "lock"
				extras[i].info(tr("Relic %d") % (i+1) if i<3 and not found else title,"",(tr("Found") if i<3 else tr("Earned")) if found else "%d/%d" % [total,target],found,float(total)/target)
		4:
			for j in 4:
				if not outfit_menu:
					gear(actions[j],j+1)
					continue
				var unlocked := (m.owned & (1<<j)) != 0
				var equipped := m.style==j
				var price := cfg.style_prices[j]
				actions[j].paid = not unlocked
				actions[j].accent = world.kit.FINISHES[j]
				actions[j].info(tr(STYLES[j]),tr("Helmet & pouch"),(tr("Wearing") if equipped else tr("Equip")) if unlocked else str(price),unlocked or m.coins>=price)
				actions[j].disabled = equipped
		5:
			narration_button.info(tr("Tutorial voice"),tr("If available on device") if m.sound else tr("Turn on sound to hear voice"),tr("On") if m.narration else tr("Off"),m.narration)
			coach_button.info(tr("First shift"),tr("Guided tutorial"),tr("Start"),true)
			actions[0].info(tr("Sound"),"",tr("On") if m.sound else tr("Off"),m.sound)
			if OS.has_feature("mobile"):
				actions[1].info(tr("Haptics"),"",tr("On") if m.haptic else tr("Off"),m.haptic)
			else:
				var full := get_window().mode == Window.MODE_FULLSCREEN
				actions[1].info(tr("Fullscreen"),"F11",tr("On") if full else tr("Off"),full)
		6:
			if d<7:
				actions[0].info(tr("Dig to %d m") % cfg.depths[d+1],tr(cfg.locations[d+1]),str(cfg.permits[d+1]),can_dig)
			else:
				actions[0].paid = false
				actions[0].info(tr("The seal holds"),tr("Something stirs below."))
				actions[0].disabled = true

		7: ops.upgrades()
		8: ops.fieldwork()

func primary_sale() -> void:
	if m.levels[0]:
		show_tab(7)
	else:
		sale()

func flash(message: String, event: String) -> void:
	notice = 2.0
	guide.info(message)
	fx.play(event,m.sound,m.haptic)
	refresh()
	persist()

func strike() -> void:
	var n := m.strike()
	if n:
		world.hit()
		if pop_tween:
			pop_tween.kill()
		popup.text = "+%d" % n
		var loc := world.camera.unproject_position(Vector3(2.8,world.floor_y(m.zone)+1.45,0.4))
		popup.position = frame.position + (frame.size*loc/Vector2(vp.size)).clamp(Vector2(36,85),frame.size-Vector2(36,24))-Vector2(30,10)
		popup.size = Vector2(60,36)
		popup.modulate.a = 1.0
		popup.show()
		pop_tween = create_tween().set_parallel()
		pop_tween.tween_property(popup,"position:y",popup.position.y-50,0.62)
		pop_tween.tween_property(popup,"modulate:a",0.0,0.35).set_delay(0.27)
		fx.play("mine",m.sound,m.haptic)
	else:
		flash(tr("Bin full. Upgrade the cart or lift."),"denied")

func sale() -> void:
	if not m.ready_value():
		return
	var value := m.sell()
	if value:
		flash(tr("Sold   +%d coins") % value,"sell")

func purchase(i: int) -> void:
	if m.buy(i):
		if i==0:
			ops.selected = m.levels[0]-1
			world.focus(-1)
			refresh()
			flash(tr("Hired %s") % tr(world.workshop.ROLES[world.workshop.role(ops.selected)]),"buy")
		else:
			flash(tr("%s upgraded") % tr(GEAR[i]),"buy")
	else:
		flash(tr("Check your balance or upgrade limit"),"denied")

func study(i: int) -> void:
	var price := m.career.research(i,m.coins)
	m.wallet.spend(price)
	flash(tr("Research complete") if price else tr("Check cost and prerequisites"),"buy" if price else "denied")

func daily() -> void:
	var gift := m.career.claim(now())
	m.wallet.add(gift)
	flash(tr("Daily pay   +%d") % gift,"discovery" if gift else "denied")

func toggle(key: String) -> void:
	m.set(key,not m.get(key))
	if not m.narration or not m.sound:
		coach.silence()
	flash(tr("Settings saved"),"tap")

func persist() -> void:
	if ready_to_save and session and not store.write(m,now()):
		guide.info(tr("Save failed. Check available space."))
		notice = 5.0

func _process(delta: float) -> void:
	if paused_at:
		return
	coach.tick(delta)
	elapsed += delta
	notice -= delta
	while elapsed >= 1.0:
		elapsed -= 1.0
		m.advance(1)
		age += 1
		if age % 15 == 0:
			persist()
	amount = lerpf(amount,m.coins,1.0-exp(-12*delta))
	balance.info(m.wallet.display() if m.coins >= 10000 else str(roundi(amount)))

func _notification(what: int) -> void:
	if not ready_to_save or not session:
		return
	if what == NOTIFICATION_APPLICATION_PAUSED:
		coach.silence()
		paused_at = now()
		persist()
	elif what == NOTIFICATION_APPLICATION_RESUMED and paused_at:
		m.resume(now())
		paused_at = 0
		persist()
	elif what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_EXIT_TREE:
		coach.stop()
		persist()

