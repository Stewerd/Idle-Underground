extends SceneTree

const World = preload("res://view/world.gd")
const Mine = preload("res://core/mine.gd")
var failed := false
var w := World.new()
var model := Mine.new()

func check(ok: bool, label: String) -> void:
	if not ok:
		failed = true
		push_error(label)

func _initialize() -> void:
	run.call_deferred()

func capture(label: String) -> void:
	if "--frames" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://tools/studio/"+label+".png")

func run() -> void:
	root.add_child(w)
	w.set_process(false)
	w.sync(model)
	w.focus(1)
	w._process(0)
	for id in World.KIT:
		var actor: Node3D = World.KIT[id].instantiate()
		check(actor.scale.is_equal_approx(Vector3.ONE),id+" scale")
		var meshes := actor.find_children("*","MeshInstance3D",true,false)
		check(not meshes.is_empty(),id+" meshes")
		for mesh in meshes:
			for i in mesh.mesh.get_surface_count():
				var mat: Material = mesh.get_active_material(i)
				check(mat != null,id+" material")
				if mat is BaseMaterial3D:
					check(mat.albedo_texture != null and mat.vertex_color_use_as_albedo,id+" albedo")
		actor.free()
	for key in ["kit","rock"]:
		for suffix in ["albedo","normal","orm"]:
			var tex := load("res://art/runtime/textures/%s_%s.png" % [key,suffix]) as Texture2D
			check(tex != null and tex.get_width() == (1024 if key == "kit" else 512),"texture "+suffix)
	for clip in ["Mine","Idle","Walk","Carry","Celebrate"]:
		check(w.digging.has_animation(clip),clip)
	check(w.miner.find_child("Pickaxe",true,false) != null,"pickaxe")
	check(w.cart.position.z == 0 and not w.pile.visible and not w.crew.visible,"idle")
	await capture("idle")
	model.strike()
	w.sync(model)
	w.hit()
	w._process(0.59)
	check(w.impact == 0 and w.digging.current_animation == "Mine","windup")
	w._process(0.02)
	check(w.impact > 0 and absf(w.digging.current_animation_position-0.61)<0.01,"contact")
	check(w.rolling.assigned_animation == "Roll" and w.pile.visible,"loaded roll")
	check(w.refining.is_playing() and w.hoist.current_animation == "Travel","plant")
	await capture("contact")
	w._process(1.39)
	check(is_equal_approx(w.cart.position.x,-2.0) and not w.pile.visible,"unload")
	w._process(0.5)
	check(w.lift_load.visible and is_equal_approx(w.lift.position.y,-2.0),"lift deck")
	await capture("travel")
	w._process(1.5)
	check(w.digging.current_animation == "Idle" and w.hoist.current_animation == "Idle","return to idle")
	model.levels[0] = 1
	w.sync(model)
	for i in 260:
		w._process(1.0/60)
	check(w.hauling.current_animation == "Carry" and w.cargo.visible,"porter")
	check(w.digging.current_animation == "Mine","auto mining")
	await capture("porter")
	w.queue_free()
	await process_frame
	if not failed:
		print("PASS art suite")
	quit(int(failed))
