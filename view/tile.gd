extends Button

const Icons = preload("res://view/glyphs.gd")
const INK := "402631"
const HONEY := "ffd05a"
const CREAM := "fff1c5"
const BUY_TEXT := "ffffff"
const SHORT_TEXT := "b52030"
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

func price_color() -> String:
	return BUY_TEXT if lit else SHORT_TEXT

func purchase_plate(x: float, cy: float, width: float, hot: bool) -> void:
	var box := Rect2(x,cy-20,width,40)
	if lit:
		face(box,"087955" if hot else "08664f","073d39",7,4)
	else:
		plate(box,"c88068",7,1,"8c4b43")
		plate(Rect2(x,cy-20,width,37),"ffe9dc" if hot else "fff0e6",7,2,"bd6356")
	icon("coin",x+17,cy-2,24)
	words(value,x+29,cy-3,18,price_color(),width-35,true)

func stat_line(x: float, y: float, limit: float) -> void:
	var px := 12 if compact else 14
	var stats := note.split(" → ",true,1)
	if stats.size() == 2 and heavy.get_string_size(note,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x+10 <= limit:
		var before := heavy.get_string_size(stats[0],HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
		words(stats[0],x,y,px,"715849",before+1)
		var tip := Vector2(x+before+16,y)
		draw_line(tip-Vector2(10,0),tip,Color("16806b"),2,true)
		draw_polyline(PackedVector2Array([tip-Vector2(4,4),tip,tip-Vector2(4,-4)]),Color("16806b"),2,true)
		words(stats[1],tip.x+6,y,px,"076652",limit-before-22)
	else:
		words(note,x,y,px,"695241",limit)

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
			plate(r,"101c29",0)
			plate(r.grow(-2),"203547",0)
			draw_rect(Rect2(0,2,w,2),Color("cf9653"))
			draw_rect(Rect2(0,5,w,1),Color("516270"))
			draw_rect(Rect2(0,h-5,w,3),Color("142536"))
		"paper":
			plate(r,"172736",0)
			plate(r.grow(-3),"c28a4e",0)
			plate(r.grow(-6),"ffefcf",3)
		"survey":
			face(r,("1f6464" if not hot else "268378") if lit else "a39580","193941",6,3)
			if heading:
				words(heading,0,cy-2,22,HONEY,w,true)
			else:
				icon(badge,w/2,cy-2,32)
		"mineral":
			words(heading,2,cy-1,14 if compact else 17,HONEY if lit else "fff4d8",w-4,false,4)
		"depth":
			plate(Rect2(0,0,w-5,h),HONEY if lit else "122538ef",4,1,"ffdd86" if lit else "a98859")
			if lit:
				draw_colored_polygon(PackedVector2Array([Vector2(w-6,cy-5),Vector2(w,cy),Vector2(w-6,cy+5)]),Color(HONEY))
			words(heading,2,cy-1,16 if not compact else 13,INK if lit else CREAM,w-9,true)
		"zoom":
			plate(r.grow(-2),"101e2eea",7,1,"e3cba7")
			words(heading,4,cy,14,HONEY if hot else "ffefc9",w-8,true)
		"brand":
			icon("pick",26,cy,48)
			words("IDLE",54,cy-12,18,"fff4cf",w-56,false,5)
			words("UNDERGROUND",52,cy+9,21,HONEY,w-54,false,5)
		"money":
			plate(Rect2(10,cy-18,w-10,36),"111c2c",10,2,"c98349")
			icon("coin",22,cy,43)
			words(heading,45,cy-1,20,"fff1ad",w-54,true)
		"nav":
			if lit:
				face(r,HONEY,"b7662b",9,4)
			elif hot:
				plate(r,"334f62",7)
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
			face(r,("ffd477" if lit else "335269") if not hot else "f6aa4c","122332",8,3)
			if badge != "":
				icon(badge, w/2 if heading == "" else 21,cy-1,31)
			var pad := 4 if badge == "" else 38
			words(heading,pad,cy-2,14 if compact else 16,INK if lit or hot else "fff3ce",w-pad-5,true)
		"pipeline":
			if not compact:
				icon(badge,28,cy,45)
				words(heading,57,cy-12,14,"ffc373",w-70)
				words(value,57,cy+10,21,"ffffff",w-68)
			else:
				icon(badge,20,cy-8,30)
				words(value,38,cy-8,16,"ffffff",w-45)
				words(heading,0,cy+13,12,"ffe7b1",w-8,true)
			if active:
				words("›",w-15,cy,23,"d19a64",15,true)
		"banner":
			face(r,"185560" if not hot else "216673","132d3c",8,4)
			for j in 3:
				var sx := w-80-j*9
				draw_line(Vector2(sx,h-8),Vector2(sx+10,7),Color("ffffff0d"),5,true)
			icon(badge,32,cy-2,45)
			words(heading,60,cy-11,20 if compact else 23,"ffffff",w-126,false,3)
			words(note,60,cy+10,13,"c2ffea",w-121)
			plate(Rect2(w-61,cy-18,52,32),"16454a",6,1,"5cc4aa")
			words(value,w-60,cy-3,15,"fff2b9",50,true)
		"caption":
			words(heading,2,cy,13,"79482e",w-3)
			var start := heavy.get_string_size(heading,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x+13
			if start < w-22:
				draw_line(Vector2(start,cy),Vector2(w-23,cy),Color("cf9d60"),1)
				for i in 3:
					var sx := w-19+6*i
					draw_line(Vector2(sx,cy+4),Vector2(sx+4,cy-4),Color("ae713d"),3,true)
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
			plate(r.grow(-1),"d7ad76",7)
			var front := r.grow(-1)
			front.size.y -= 2
			plate(front,"fffcf0" if not hot else "fff2c9",7,1,"cda36a")
			plate(Rect2(5,front.position.y+4,42,front.size.y-8),"f7e5c2" if not accent else accent+"38",5)
			icon(badge,27,cy-1,minf(42,h-8))
			if accent:
				plate(Rect2(10,h-9,33,5),accent,2)
			var cost_w := clampf(w*0.29,78,112) if value else 0.0
			var limit := w-65-cost_w
			words(heading,53,cy-10 if note else (cy-8 if ratio >= 0 else cy-2),16 if compact else 18,INK,limit)
			stat_line(53,cy+(6 if compact else 8),limit)
			if value:
				var tx := w-cost_w-7
				if paid:
					purchase_plate(tx,cy,cost_w,hot)
				elif passive:
					plate(Rect2(tx,cy-16,cost_w,30),"d7f1df" if lit else "f3e5cd",5)
					words(value,tx+3,cy-2,15,"116247" if lit else "664633",cost_w-7,true)
				else:
					face(Rect2(tx,cy-19,cost_w,37),TEAL if lit else "e4c99d","237158" if lit else "ba8057",6,3)
					words(value,tx+3,cy-3,15,INK,cost_w-7,true)
			if ratio >= 0:
				meter(Rect2(54,h-19,limit,8))
		"hint":
			words(heading,0,cy,13,"744637",w,true)
	if coached:
		plate(r.grow(-1),"ffffff00",8,3,"13aa89")
	if has_focus() and not passive:
		plate(r.grow(-2),"ffffff00",7,2,"fff4aa")
