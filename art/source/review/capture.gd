# Art review harness: stacks the kit the way the contract describes and captures the portrait view.
# godot --path . --script art/source/review/capture.gd -- out=/tmp/x.png [view=slice|hq|shaft|x,y,width] [clip=0.0..1.0] [size=800x1640] [gray]
extends SceneTree
const RT := "res://art/runtime/"
var opt := {"out": "/tmp/art.png", "view": "slice", "t": "0.25", "size": "800x1640"}
var world := Node3D.new()

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("=")
		opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_run.call_deferred()

func put(asset: String, pos: Vector3, clip := "", rotation_y := 0.0) -> Node3D:
	if not ResourceLoader.exists(RT + asset + ".glb"): return null
	var n: Node3D = load(RT + asset + ".glb").instantiate()
	n.position = pos; n.rotation_degrees.y = rotation_y; world.add_child(n)
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap and clip != "" and ap.has_animation(clip):
		ap.play(clip); ap.seek(float(opt.t) * ap.get_animation(clip).length, true); ap.pause()
	if pos.y < -.1 or asset == "shaft":   # underground is lit by its own lamps and a cool fill, never by the sun
		for g in n.find_children("*", "VisualInstance3D", true, false): (g as VisualInstance3D).layers = 2
	for m in n.find_children("Lamp*", "Node3D", true, false):
		if m is MeshInstance3D: continue
		var l := OmniLight3D.new(); l.light_color = Color(1.0, .74, .48)
		l.light_energy = 2.3 if asset == "shaft" else .7; l.omni_range = 4.2 if asset == "shaft" else 1.8
		l.omni_attenuation = 1.3; m.add_child(l); l.position = Vector3(0, -.05, .25)
	return n

func _run() -> void:
	var sz := (opt.size as String).split("x"); var size := Vector2i(int(sz[0]), int(sz[1]))
	var vp := SubViewport.new(); vp.size = size; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X; vp.own_world_3d = true; root.add_child(vp); vp.add_child(world)
	if opt.view == "game": await _game(vp); return
	var env := Environment.new(); env.background_mode = Environment.BG_SKY
	var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color("4f9cc4"); sm.sky_horizon_color = Color("cfe6e2"); sm.sky_curve = .12
	sm.ground_horizon_color = Color("cfe6e2"); sm.ground_bottom_color = Color("2a303a"); var sky := Sky.new(); sky.sky_material = sm; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color("a9b3cb"); env.ambient_light_energy = .62
	env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_white = 5.0; env.tonemap_exposure = 1.15
	env.glow_enabled = true; env.glow_intensity = .5; env.glow_bloom = .04; env.glow_hdr_threshold = 1.1
	var we := WorldEnvironment.new(); we.environment = env; world.add_child(we)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 38, 0); sun.light_color = Color("ffe6c4"); sun.light_energy = 1.25
	sun.light_cull_mask = 1; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 60; world.add_child(sun)
	var fill := DirectionalLight3D.new(); fill.rotation_degrees = Vector3(-30, 25, 0); fill.light_color = Color("d3d6e2"); fill.light_energy = .5
	fill.light_cull_mask = 2; world.add_child(fill)
	var bd := put("backdrop", Vector3.ZERO); put("hq", Vector3.ZERO, "Refine")
	for y in [-4, -8, -12]: put("shaft", Vector3(0, y, 0)); put("deposit0", Vector3(0, y, 0))
	put("lift", Vector3(-4, -4, 0), "Travel"); put("cart", Vector3(-.6, -4, 0), "Roll")
	put("miner", Vector3(2.0, -4, 0), opt.get("clip", "Mine"))
	if bd: for g in bd.find_children("*", "GeometryInstance3D", true, false): (g as GeometryInstance3D).layers = 4
	sun.light_cull_mask = 5; sun.shadow_caster_mask = 1; sun.shadow_bias = .06; sun.shadow_normal_bias = 1.5; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 45
	var cam := Camera3D.new(); cam.fov = 18; cam.keep_aspect = Camera3D.KEEP_WIDTH; world.add_child(cam)
	var c := Vector3(0, -2.6, 0); var w := 10.0
	match opt.view:
		"hq": c = Vector3(0, 2.0, 0)
		"shaft": c = Vector3(0, -2.0, 0)
		"slice": pass
		_:
			var p := (opt.view as String).split(","); c = Vector3(float(p[0]), float(p[1]), 0); w = float(p[2])
	var dist := w / 2 / tan(deg_to_rad(9)) + 1.5; var pitch := deg_to_rad(float(opt.get("pitch", "9")))
	cam.far = 200; cam.position = c + Vector3(0, sin(pitch) * dist, cos(pitch) * dist); cam.look_at(c); cam.current = true
	for i in 6: await process_frame
	if opt.has("frames"): await _record(vp); quit(); return
	var img := vp.get_texture().get_image()
	print("DRAWS ", vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), " PRIMS ", vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
	if opt.has("gray"): img.convert(Image.FORMAT_L8)
	img.save_png(opt.out); quit()

# frames=N writes out=<prefix>0000.jpg... at 24 fps: hoist, cart and miner move as gameplay would drive them.
func _record(vp: SubViewport) -> void:
	for f in int(opt.frames):
		var s := f / 24.0; var ph := .5 - .5 * cos(TAU * s / 8.0)
		for n in world.get_children():
			var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if ap == null: continue
			var clip := ap.assigned_animation; var len := ap.get_animation(clip).length; var t := fmod(s, len)
			if clip == "Roll": n.position.x = lerpf(-2.0, .7, ph); t = fposmod(n.position.x / 1.068, 1.0) * len
			if clip == "Travel": n.position.y = lerpf(-8.0, -4.0, ph)
			ap.seek(t, true)
		await process_frame; await process_frame
		vp.get_texture().get_image().save_jpg("%s%04d.jpg" % [opt.out, f], .92)

# view=game: the real gameplay scene (view/world.gd camera, lights and motion) with its stand-in boxes hidden
# and this kit in their place. target=-1 overview, 0 surface, 1 shaft.
func _game(vp: SubViewport) -> void:
	var g: Node3D = load("res://view/world.gd").new(); world.add_child(g); await process_frame
	for b in g.find_children("*", "MultiMeshInstance3D", true, false): (b as Node3D).visible = false
	var floor_y: float = g.FLOOR_Y; var top := floor_y + 4.0
	put("backdrop", Vector3(0, top, 0)); put("hq", Vector3(0, top, 0), "Refine")
	for a in ["surround", "shaft", "deposit0"]: put(a, Vector3(0, floor_y, 0))
	put("miner", Vector3(2, floor_y, 0), "Mine")
	for pair in [["cart", g.cart, "Roll"], ["lift", g.lift, "Travel"]]:
		var n := put(pair[0], Vector3.ZERO, pair[2]); n.reparent(pair[1], false)
	g.focus(int(opt.get("target", "-1"))); g.camera.current = true
	for i in 40: g._process(.1)
	g.cart.position = Vector3(-.6, floor_y, 0); g.lift.position.y = floor_y; g.set_process(false)
	for i in 6: await process_frame
	vp.get_texture().get_image().save_png(opt.out); quit()
