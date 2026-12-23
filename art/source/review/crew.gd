# Worker review in game light: contact sheets, line-ups and clips, seen through the gameplay camera angle.
# godot --path . --resolution 1600x900 --script art/source/review/crew.gd -- out=/tmp/a.png who=miner_uncommon clip=Mine n=6      one clip, n moments across
# ... who=miner,miner_uncommon,miner_rare clip=Idle t=0.3                line-up side by side
# ... who=miner_rare clips=Idle,Walk,Run,Drill t=0.25                       several clips side by side
# extra: yaw=30 turns them, w=4.5 sets view width, y=0.8 aims, bg=lit|dark, tool=res://art/runtime/tool_x.glb puts a tool in the hand
extends SceneTree
var opt := {"out": "/tmp/crew.png", "who": "miner", "clip": "Idle", "clips": "", "n": "1", "t": "0", "yaw": "0", "w": "0", "y": "0.8", "gap": "1.5", "tool": "", "bg": "lit"}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("="); opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_run.call_deferred()

func _run() -> void:
	var who: PackedStringArray = opt.who.split(","); var clips: PackedStringArray = (opt.clips if opt.clips else opt.clip).split(",")
	var shots := []
	for w in who:
		for c in clips:
			for i in int(opt.n): shots.append([w, c, float(opt.t) + float(i) / int(opt.n)])
	var world := Node3D.new(); root.add_child(world)
	var gap := float(opt.gap); var width := float(opt.w) if float(opt.w) > 0 else gap * shots.size()
	var env := WorldEnvironment.new(); env.environment = Environment.new(); var e := env.environment
	e.background_mode = Environment.BG_COLOR; e.background_color = Color("39405e") if opt.bg == "lit" else Color("161a2b"); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("8c98c8"); e.ambient_light_energy = .75 if opt.bg == "lit" else .4; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC; e.glow_enabled = true; e.glow_intensity = .5; world.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 28, 0); sun.light_color = Color("ffd9a8"); sun.light_energy = 1.25; sun.shadow_enabled = true; world.add_child(sun)
	var rim := DirectionalLight3D.new(); rim.rotation_degrees = Vector3(-20, -150, 0); rim.light_color = Color("6fb7e8"); rim.light_energy = .5; world.add_child(rim)
	var floor_ := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 3); floor_.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color("6b5a55"); floor_.material_override = fm; world.add_child(floor_)
	for i in shots.size():
		var m: Node3D = (load("res://art/runtime/%s.glb" % shots[i][0]) as PackedScene).instantiate(); world.add_child(m)
		m.position.x = (i - (shots.size() - 1) * .5) * gap; m.rotation_degrees.y = float(opt.yaw)
		var ap: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
		if ap.has_animation(shots[i][1]): ap.play(shots[i][1]); ap.seek(fposmod(shots[i][2], 1.0001) * ap.current_animation_length, true); ap.speed_scale = 0
		else: print("NO CLIP ", shots[i][1])
		if opt.tool != "":
			var p := m.find_child("Pickaxe", true, false) as MeshInstance3D; p.mesh = null; p.add_child((load(opt.tool) as PackedScene).instantiate())
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.keep_aspect = Camera3D.KEEP_WIDTH; cam.size = width; cam.rotation_degrees = Vector3(-8, 0, 0); cam.position = Vector3(0, float(opt.y), 0) + cam.basis.z * 20; world.add_child(cam); cam.make_current()
	for i in 6: await process_frame
	# frames=N reel=Mine:2.8,Walk:1.6 writes <out>0000.jpg at 24 fps, everyone playing the reel in turn
	if opt.has("frames"):
		var reel := []
		for part in opt.reel.split(","): reel.append([part.split(":")[0], float(part.split(":")[1])])
		for f in int(opt.frames):
			var s := f / 24.0; var k := 0
			while k < reel.size() - 1 and s >= reel[k][1]: s -= reel[k][1]; k += 1
			for ap in world.find_children("*", "AnimationPlayer", true, false):
				if ap.has_animation(reel[k][0]): ap.speed_scale = 1; ap.play(reel[k][0]); ap.seek(fmod(s, ap.get_animation(reel[k][0]).length), true); ap.speed_scale = 0
			await process_frame; await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("%s%04d.jpg" % [opt.out, f], .92)
		quit(); return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(opt.out); quit()
