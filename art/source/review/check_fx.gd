# Pool, restart, stop and budget check for every effect at every depth. godot --headless --path . --script art/source/review/check_fx.gd
extends SceneTree
const MAX_PARTICLES := 160
var bad := 0
func need(ok: bool, what: String) -> void:
	if not ok: bad += 1; push_error(what)
func _initialize() -> void: _run.call_deferred()
func _run() -> void:
	for rich in [true, false]:
		var fx: Node3D = load("res://art/runtime/fx/fx.tscn").instantiate(); fx.rich = rich; root.add_child(fx)
		for file in DirAccess.get_files_at("res://art/runtime/fx/effects"):
			if not file.ends_with(".gd"): continue
			var id := file.get_basename(); var n: Node3D
			for depth in 8:
				n = fx.play(id, Vector3(2.9, -3.1, .35), depth); need(n.playing and n.visible, id + " starts")
				n._process(.4); n.fire(depth); n._process(.1)          # restart mid-play
				if n.length < INF:
					for i in int(n.length * 10) + 12: if n.playing: n._process(.1)
				else:
					n._process(1.0); n.stop()
					for i in 60: if n.playing: n._process(.1)
				need(not n.playing and not n.visible, "%s depth %d ends" % [id, depth])
			var sprites := 0; var lights := n.find_children("*", "OmniLight3D", true, false).size()
			for p in n.find_children("*", "CPUParticles3D", true, false): sprites += p.amount
			need(sprites <= MAX_PARTICLES, "%s particles %d" % [id, sprites]); need(lights <= int(rich), "%s lights %d" % [id, lights]); need(fx.pool[id].size() == 1, id + " reuses its copy")
			if rich: print("%-16s length=%s particles=%d lights=%d" % [id, "until stopped" if n.length == INF else "%.1f s" % n.length, sprites, lights])
		await process_frame; fx.free()
	print("PASS effects" if bad == 0 else "FAIL effects %d" % bad); quit(int(bad > 0))
