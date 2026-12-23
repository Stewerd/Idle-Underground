# All one-shot and running effects behind one node. Add it beside the atmosphere, at the same origin (headquarters ground, y 0).
#   fx.play("rock_break", at, depth)            one-shot; at is in this node's space
#   var steam = fx.run("machine_steam", at, depth)   runs until steam.stop()
extends Node3D

const FOLDER := "res://art/runtime/fx/effects/%s.gd"
const KEEP := 3                      # copies of one effect that may overlap; the oldest restarts after that

## Turn off on low-end phones: halves particles and drops the effect lights.
@export var rich := true
var pool := {}

func play(id: String, at := Vector3.ZERO, depth := 0, opts := {}) -> Node3D:
	return _start(id, at, depth, opts, KEEP)

## For effects that run until stop(). Every call gets its own copy, so keep the returned node and stop it.
func run(id: String, at := Vector3.ZERO, depth := 0, opts := {}) -> Node3D:
	return _start(id, at, depth, opts, 1 << 16)

## Builds an effect ahead of time, so its first use does not hitch.
func warm(ids: Array, depth := 0) -> void:
	for id in ids:
		if not pool.has(id): pool[id] = [_make(id, depth)]

func _make(id: String, depth: int) -> Node3D:
	var n: Node3D = load(FOLDER % id).new(); n.name = id; add_child(n); n.setup(depth, rich); return n

func _start(id: String, at: Vector3, depth: int, opts: Dictionary, limit: int) -> Node3D:
	var copies: Array = pool.get_or_add(id, []); var n: Node3D = null
	for c in copies:
		if not c.playing: n = c; break
	if n == null:
		if copies.size() < limit: n = _make(id, depth)
		else: n = copies.pop_front(); n.stop()
		copies.append(n)
	n.position = at; n.fire(depth, opts); return n
