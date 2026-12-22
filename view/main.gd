extends Control

const Mine = preload("res://core/mine.gd")
const Save = preload("res://core/save.gd")
const TABS := ["Mine","Workers","Research","Museum","Shop"]
const GEAR := ["Miner","Pickaxe","Cart","Lift","Refinery"]
var m := Mine.new()
var store := Save.new()
var world := preload("res://view/world.gd").new()
var fx := preload("res://view/feedback.gd").new()
var wrap := MarginContainer.new()
var column := VBoxContainer.new()
var body := VBoxContainer.new()
var balance := Label.new()
var guide := Label.new()
var stats := Label.new()
var tab := 0
var actions: Array[Button] = []
var nav: Array[Button] = []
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

func box(color: String) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(color)
	style.set_corner_radius_all(5)
	return style

func label(parent: Control, item: Label, title: String, px: int, tint: String) -> Label:
	item.text = title
	item.add_theme_font_size_override("font_size",px)
	item.add_theme_color_override("font_color",Color(tint))
	item.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	item.clip_text = true
	item.size_flags_horizontal = SIZE_EXPAND_FILL
	parent.add_child(item)
	return item

func btn(parent: Control, title: String, fn: Callable, primary := false) -> Button:
	var b := Button.new()
	b.text = tr(title)
	b.size_flags_horizontal = SIZE_EXPAND_FILL
	b.custom_minimum_size.y = 50
	b.add_theme_font_size_override("font_size",16 if parent == body else 13)
	b.add_theme_stylebox_override("normal", box("ffbb55" if primary else "213744"))
	b.add_theme_stylebox_override("hover", box("ffce7c" if primary else "305064"))
	b.add_theme_stylebox_override("pressed",box("497c77"))
	if primary:
		for key in ["font_color","font_hover_color"]:
			b.add_theme_color_override(key,Color("14232e"))
	b.pressed.connect(fn)
	parent.add_child(b)
	return b

func row(parent: Control) -> HBoxContainer:
	var line := HBoxContainer.new()
	parent.add_child(line)
	return line

func insets() -> void:
	var safe := DisplayServer.get_display_safe_area()
	var screen := DisplayServer.screen_get_size()
	var edge := Vector4(0,0,0,0)
	if OS.has_feature("mobile") and screen.x > 0 and safe.has_area():
		edge = Vector4(safe.position.x,safe.position.y,screen.x-safe.end.x,screen.y-safe.end.y) * size.x / screen.x
	for i in 4:
		wrap.add_theme_constant_override("margin_"+["left","top","right","bottom"][i],12+ceili(edge[i]))

func _ready() -> void:
	add_child(fx)
	var bg := ColorRect.new()
	bg.color = Color("10202b")
	add_child(bg)
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(wrap)
	wrap.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	insets()
	resized.connect(insets)
	wrap.add_child(column)
	column.add_theme_constant_override("separation",8)
	var header := row(column)
	label(header,Label.new(),tr("SHALLOW MINES"),13,"a6ecda")
	label(header,balance,"0",19,"ffbf58")
	btn(header,"Settings",show_tab.bind(5))
	var frame := SubViewportContainer.new()
	frame.size_flags_vertical = SIZE_EXPAND_FILL
	frame.stretch = true
	frame.gui_input.connect(gesture)
	column.add_child(frame)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	frame.add_child(vp)
	vp.add_child(world)
	var locations := row(column)
	btn(locations,"Surface",world.focus.bind(0))
	btn(locations,"Overview",world.focus.bind(-1))
	btn(locations,"5 m  /  Tunnel",world.focus.bind(1))
	label(column,stats,"",14,"f5ede1")
	label(column,guide,"",14,"89dbca")
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = 222
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(scroll)
	body.size_flags_horizontal = SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation",6)
	scroll.add_child(body)
	var bar := row(column)
	for i in TABS.size():
		nav.append(btn(bar,TABS[i],show_tab.bind(i)))
	store.recover(m)
	var income := m.resume(now())
	amount = m.coins
	m.changed.connect(refresh)
	show_tab(0)
	ready_to_save = true
	persist()
	if income:
		flash(tr("While away   +%d coins") % income,"discovery")

func gesture(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			world.focus(1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP:
			world.focus(0)
		elif e.pressed:
			start_y = e.position.y
		elif absf(e.position.y-start_y)>24:
			world.focus(int(e.position.y<start_y))
		elif tab == 0:
			strike()

func show_tab(i: int) -> void:
	tab = i
	for child in body.get_children():
		body.remove_child(child)
		child.queue_free()
	actions.clear()
	for j in nav.size():
		nav[j].add_theme_color_override("font_color",Color("ffba53" if j == i else "c7d6dd"))
	match i:
		0:
			for fn in [strike,sale,purchase.bind(0),purchase.bind(1)]:
				actions.append(btn(body,"",fn,actions.is_empty()))
		1:
			actions.append(btn(body,"",purchase.bind(0),true))
			label(body,Label.new(),tr("Miners dig and sell automatically."),15,"91ddc8")
			actions.append(btn(body,"",daily))
		2:
			for j in 3:
				actions.append(btn(body,"",study.bind(j)))
		3:
			for j in 6:
				label(body,Label.new(),"",15,"a7e3d3" if j<3 else "f3d69c")
		4:
			for j in range(1,5):
				actions.append(btn(body,"",purchase.bind(j)))
		5:
			for key in ["sound","haptic"]:
				actions.append(btn(body,"",toggle.bind(key)))
			btn(body,"Back to mine",show_tab.bind(0))
	body.modulate.a = 0.3
	create_tween().tween_property(body,"modulate:a",1.0,0.16)
	refresh()

func offer(i: int) -> String:
	if m.levels[i] >= m.CFG.max_level:
		return tr("%s   /   Max") % tr(GEAR[i])
	var value := m.rate(i)
	return tr("%s   %d → %d     /     %d coins") % [tr(GEAR[i]),value,value+m.CFG.rates[i],m.cost(i)]

func refresh() -> void:
	world.sync(m)
	stats.text = tr("Stone  %d    /    Lift queue  %d    /    Mill  %d    /    Ready  %d") % Array(m.stock)
	if notice <= 0:
		guide.text = tr("Mine stone with your rusty pickaxe")
		if m.levels[0]:
			guide.text = m.career.worker_text()
		elif m.coins >= m.cost(0):
			guide.text = tr("Hire your first miner to automate sales")
		elif m.stock[3]:
			guide.text = tr("Sell refined stone to earn coins")
		elif m.stock[0]+m.stock[1]+m.stock[2]:
			guide.text = tr("Cart → Lift → Refinery   /   Keep mining")
	match tab:
		0:
			actions[0].text = tr("Mine stone    +%d") % m.rate(1)
			actions[1].text = tr("Sell   /   +%d coins") % (m.stock[3]*m.CFG.sale) if not m.levels[0] else tr("Automatic sales   /   %d coins per stone") % m.CFG.sale
			actions[1].disabled = m.stock[3] == 0
			actions[2].text = offer(0)
			actions[3].text = offer(1)
		1:
			actions[0].text = offer(0)
			actions[1].text = m.career.daily_text(now())
		2:
			var rows := m.career.research_rows()
			for j in 3:
				actions[j].text = rows[j]
		3:
			var rows := m.career.museum_rows()
			for j in 6:
				body.get_child(j).text = rows[j]
		4:
			for j in 4:
				actions[j].text = offer(j+1)
		5:
			actions[0].text = tr("Sound on") if m.sound else tr("Sound off")
			actions[1].text = tr("Haptics on") if m.haptic else tr("Haptics off")

func flash(message: String, event: String) -> void:
	notice = 2.0
	guide.text = message
	fx.play(event,m.sound,m.haptic)
	refresh()
	persist()

func strike() -> void:
	var n := m.strike()
	if n:
		world.hit()
		fx.play("mine",m.sound,m.haptic)
	else:
		flash(tr("Bin full. Upgrade the cart or lift."),"denied")

func sale() -> void:
	var value := m.sell()
	if value:
		flash(tr("Sold   +%d coins") % value,"sell")

func purchase(i: int) -> void:
	if m.buy(i):
		flash(tr("%s upgraded") % tr(GEAR[i]),"buy")
	else:
		flash(tr("Check your balance or upgrade limit"),"denied")

func study(i: int) -> void:
	var price := m.career.research(i,m.coins)
	m.coins -= price
	flash(tr("Research complete") if price else tr("Check cost and prerequisites"),"buy" if price else "denied")

func daily() -> void:
	var gift := m.career.claim(now())
	m.coins += gift
	flash(tr("Daily pay   +%d") % gift,"discovery" if gift else "denied")

func toggle(key: String) -> void:
	m.set(key,not m.get(key))
	flash(tr("Settings saved"),"tap")

func persist() -> void:
	if ready_to_save and session and not store.write(m,now()):
		guide.text = tr("Save failed. Check available space.")
		notice = 5.0

func _process(delta: float) -> void:
	if paused_at:
		return
	elapsed += delta
	notice -= delta
	while elapsed >= 1.0:
		elapsed -= 1.0
		m.advance(1)
		age += 1
		if age % 15 == 0:
			persist()
	amount = lerpf(amount,m.coins,1.0-exp(-12*delta))
	balance.text = str(roundi(amount)) + tr(" coins")

func _notification(what: int) -> void:
	if not ready_to_save or not session:
		return
	if what == NOTIFICATION_APPLICATION_PAUSED:
		paused_at = now()
		persist()
	elif what == NOTIFICATION_APPLICATION_RESUMED and paused_at:
		m.resume(now())
		paused_at = 0
		persist()
	elif what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_EXIT_TREE:
		persist()
