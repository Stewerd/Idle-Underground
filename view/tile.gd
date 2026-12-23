extends Button

const Icons = preload("res://view/glyphs.gd")
const INK := "402631"
const HONEY := "ffd05a"
const CREAM := "fff1c5"
const TEAL := "40c497"
static var heavy: SystemFont
static var styles := {}
var kind := ""
var badge := ""
var heading := ""
var note := ""
var value := ""
var lit := false
var ratio := -1.0
var compact := false
var paid := false
var active := false
var accent := ""
var coached := false:
	set(v):
		if coached != v:
			coached = v
			queue_redraw()
var passive := false

func _init() -> void:
	if not heavy:
		heavy = SystemFont.new()
		heavy.font_names = PackedStringArray(["Segoe UI","Noto Sans","Arial"])
		heavy.font_weight = 710
	for key in ["normal","hover","pressed","disabled","focus","hover_pressed"]:
		add_theme_stylebox_override(key,StyleBoxEmpty.new())
	mouse_default_cursor_shape = CURSOR_POINTING_HAND
	focus_mode = FOCUS_NONE
	mouse_entered.connect(queue_redraw)
	mouse_exited.connect(queue_redraw)
	button_down.connect(queue_redraw)
	button_up.connect(queue_redraw)

func info(title: String, sub := "", right := "", bright := false, progress := -1.0) -> void:
	if heading == title and note == sub and value == right and lit == bright and ratio == progress:
		return
	heading = title
	note = sub
	value = right
	lit = bright
	ratio = progress
	accessibility_name = " ".join([title,sub,right])
	queue_redraw()

func plate(r: Rect2, color: String, radius := 7, stroke := 0, border := INK) -> void:
	if r.size.x <= 0 or r.size.y <= 0:
		return
	var key := color+str(radius)+":"+str(stroke)+border
	if not styles.has(key):
		var s := StyleBoxFlat.new()
		s.bg_color = Color(color)
		s.set_corner_radius_all(radius)
		s.set_border_width_all(stroke)
		s.border_color = Color(border)
		styles[key] = s
	draw_style_box(styles[key],r)

func face(r: Rect2, top: String, side: String, radius := 9, depth := 4) -> void:
	plate(r,side,radius,2)
	var front := Rect2(r.position,r.size-Vector2(0,depth))
	plate(front,top,radius,2)
	plate(front.grow(-3),"ffffff00",maxi(1,radius-3),1,"ffffff66")
	draw_line(front.position+Vector2(radius,4),Vector2(front.end.x-radius,front.position.y+4),Color("ffffff50"),2)

func icon(id: String, x: float, y: float, width: float) -> void:
	if id.is_empty():
		return
	draw_texture_rect(Icons.get_icon(id),Rect2(roundf(x-width/2),roundf(y-width/2),width,width),false)

func words(t: String, x: float, y: float, px: int, color: String, limit: float, center := false, outline := 0) -> void:
	if t.is_empty() or limit < 1:
		return
	var n := px
	while n > 10 and heavy.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,n).x > limit:
		n -= 1
	var p := Vector2(roundf(x),roundf(y+(heavy.get_ascent(n)-heavy.get_descent(n))*0.5))
	var align := HORIZONTAL_ALIGNMENT_CENTER if center else HORIZONTAL_ALIGNMENT_LEFT
	if outline:
		draw_string_outline(heavy,p,t,align,limit,n,outline,Color(INK))
	draw_string(heavy,p,t,align,limit,n,Color(color))

func meter(r: Rect2) -> void:
	plate(r,"623f36",4,1)
	if ratio > 0:
		var fill := r.grow(-2)
		fill.size.x *= clampf(ratio,0,1)
		plate(fill,"55dca6",2)
		fill.size.y *= 0.4
		plate(fill,"a6f5b0",2)

func _draw() -> void:
	var w := size.x
	var h := size.y
	var cy := h/2
	var r := Rect2(Vector2.ZERO,size)
	var hot := is_hovered() and not passive and not disabled
	if button_pressed and not passive:
		r.position.y += 3
		r.size.y -= 3
		cy += 2
	match kind:
		"wood":
			plate(r,"452b2a",0)
			plate(r.grow(-2),"63392e",0)
			draw_rect(Rect2(0,2,w,2),Color("a76945"))
			draw_rect(Rect2(0,h-4,w,2),Color("341e23"))
		"paper":
			plate(r,"65392d",0)
			plate(r.grow(-3),"e8b676",0)
			plate(r.grow(-6),"fff1d3",3)
		"zoom":
			plate(r.grow(-2),"221c26df",7,1,"e3cba7")
			words(heading,4,cy,14,HONEY if hot else "ffefc9",w-8,true)
		"brand":
			icon("pick",26,cy,48)
			words("IDLE",54,cy-12,18,"fff4cf",w-56,false,5)
			words("UNDERGROUND",52,cy+9,21,HONEY,w-54,false,5)
		"money":
			plate(Rect2(10,cy-18,w-10,36),"38212b",10,2,"c98349")
			icon("coin",22,cy,43)
			words(heading,45,cy-1,20,"fff1ad",w-54,true)
		"nav":
			if lit:
				face(r,HONEY,"b7662b",9,4)
			elif hot:
				plate(r,"814f36",7)
			if lit:
				plate(Rect2(w*0.25,3,w*0.5,3),"fff1a1",2)
			if compact:
				icon(badge,w/2,cy-10,36 if lit else 32)
				words(heading,2,h-17,13,INK if lit else CREAM,w-4,true)
			else:
				icon(badge,32,cy-2,47 if lit else 41)
				words(heading,60,cy-3,19,INK if lit else CREAM,w-73,true)
			if active:
				plate(Rect2(w-22,1,21,21),"ec5941",5,2)
				words("!",w-22,10,14,"ffffff",21,true)
		"tiny","selector":
			face(r,("ffd477" if lit else "945133") if not hot else "f6aa4c","51282a",8,3)
			if badge != "":
				icon(badge, w/2 if heading == "" else 21,cy-1,31)
			var pad := 4 if badge == "" else 38
			words(heading,pad,cy-2,14 if compact else 16,INK if lit or hot else "fff3ce",w-pad-5,true)
		"pipeline":
			if not compact:
				icon(badge,28,cy,45)
				words(heading,57,cy-12,14,"f8d29b",w-70)
				words(value,57,cy+10,21,"ffffff",w-68)
			else:
				icon(badge,20,cy-8,30)
				words(value,38,cy-8,16,"ffffff",w-45)
				words(heading,0,cy+13,12,"ffe7b1",w-8,true)
			if active:
				words("›",w-15,cy,23,"d19a64",15,true)
		"banner":
			face(r,"237c79" if not hot else "28908a","13424d",8,4)
			icon(badge,32,cy-2,45)
			words(heading,60,cy-11,20 if compact else 23,"ffffff",w-126,false,3)
			words(note,60,cy+10,13,"c2ffea",w-121)
			plate(Rect2(w-61,cy-18,52,32),"16454a",6,1,"5cc4aa")
			words(value,w-60,cy-3,15,"fff2b9",50,true)
		"caption":
			words(heading,2,cy,13,"885339",w-3)
		"guide":
			plate(r,"281d28e8",7,1,"e9ac65")
			words(heading,7,cy,12 if compact else 14,"fff2cf",w-14,true)
		"main","sell":
			var mining := kind == "main"
			var top := ("ffda67" if hot else "ffbd39") if mining else ("70e6a2" if hot else "54d397")
			if disabled:
				top = "cdb896" if not lit else "a2dcc2"
			face(r,top,"c56429" if mining else "227565",10,5)
			icon(badge,29,cy-2,minf(45,h-8))
			var edge := 66 if value else 5
			words(heading,57,cy-3 if note == "" else (cy-10 if compact else cy-11),19 if compact else 22,INK,w-edge-61)
			words(note,57,cy+(7 if compact else 10),12 if compact else 13,"503427",w-edge-60)
			if value:
				plate(Rect2(w-63,cy-15,53,26),"42243140",5,1,"50282a66")
				words(value,w-63,cy-3,12,INK,53,true)
		"progress":
			words(heading,1,cy-9,14,"795039",w-94)
			words(value,w-93,cy-9,14,"277663",91,true)
			meter(Rect2(1,cy+5,w-2,12))
		"entry":
			plate(r.grow(-1),"fffbec" if not hot else "ffebae",7,1,"dab57e")
			icon(badge,27,cy-1,minf(42,h-8))
			if accent:
				plate(Rect2(10,h-9,33,5),accent,2)
			var cost_w := clampf(w*0.29,78,112) if value else 0.0
			var limit := w-65-cost_w
			words(heading,53,cy-10 if note else (cy-8 if ratio >= 0 else cy-2),16 if compact else 18,INK,limit)
			words(note,53,cy+(7 if compact else 9),12 if compact else 14,"685044",limit)
			if value:
				var tx := w-cost_w-7
				face(Rect2(tx,cy-19,cost_w,37),TEAL if lit else "e4c99d","237158" if lit else "ba8057",6,3)
				if paid:
					icon("coin",tx+16,cy-2,23)
				var pad := 28 if paid else 3
				words(value,tx+pad,cy-3,15,INK,cost_w-pad-4,true)
			if ratio >= 0:
				meter(Rect2(54,h-19,limit,8))
		"hint":
			words(heading,0,cy,13,"744637",w,true)
	if coached:
		plate(r.grow(-1),"ffffff00",8,3,"13aa89")
	if has_focus() and not passive:
		plate(r.grow(-2),"ffffff00",7,2,"fff4aa")
