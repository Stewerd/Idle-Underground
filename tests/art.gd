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
	check(w.cart.position.z == 0 and not w.pile.visible and w.workshop.stations.is_empty(),"idle")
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
	check(w.workshop.stations[0].get_node("Operator").find_child("AnimationPlayer",true,false).current_animation=="Operate","crusher operator")
	check(w.digging.current_animation == "Mine","auto mining")
	await capture("porter")
	model.deepest = 7
	for zone in 8:
		model.travel(zone)
		w.sync(model)
		for i in 8:
			for part in [w.rooms[i],w.deposits[i]]:
				check(part.visible and part.can_process() and is_equal_approx(part.position.y,w.floor_y(i)),"room activation %d" % i)
		for carrier in [w.pile,w.lift_load]:
			check(carrier.mesh == w.loads[zone],"ore on %s" % carrier.name)
		if zone > 0:
			check(w.loads[zone] != w.loads[0],"stone fallback")
			for id in ["HitChips","HitSparks"]:
				check(w.rooms[zone].get_node(id) is GPUParticles3D,"contact FX")
			for mesh in w.rooms[zone].find_children("*","MeshInstance3D",true,false):
				check(mesh.layers == 2,"room light mask")
	var seal := w.rooms[7].get_node("Model/AnimationPlayer") as AnimationPlayer
	check(seal.current_animation == "Discover","first arrival")
	seal.advance(6.1)
	check(seal.current_animation == "Work","resume Work")
	var copy := Mine.new()
	check(copy.restore(model.snapshot()) and copy.seal_seen,"remember discovery")
	copy.travel(1)
	w.sync(copy)
	copy.travel(7)
	w.sync(copy)
	check(seal.current_animation == "Work","seal does not replay")
	w.queue_free()
	await process_frame
	if not failed:
		print("PASS art suite")
	quit(int(failed))
