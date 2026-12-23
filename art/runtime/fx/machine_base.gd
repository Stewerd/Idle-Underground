# Base for machine effects that run until stop(). stop() ends the emission, lets the last particles die, then hides and frees the copy for reuse.
extends "res://art/runtime/fx/effect.gd"

var tail := .3          # seconds between stop() and hiding; grows to the longest particle life
var ending := false
var level := 0.0        # 0 to 1: rises after the start, falls after stop(); scale glows and forces with it
var attack := .7
var release := .5
var phase := 0.0        # random, so that two machines side by side do not move together

func setup(at_depth: int, is_rich: bool) -> void:
	super(at_depth, is_rich); tail = maxf(tail, release)
	for b in bursts: tail = maxf(tail, b.lifetime + .1)

func fire(at_depth: int, opts := {}) -> void:
	ending = false; length = INF; level = 0.0; phase = randf() * 60.0
	for b in bursts: b.restart(); b.emitting = false
	super(at_depth, opts)

func stop() -> void:
	if not playing or (ending and time < length): return
	if ending: ending = false; super(); return
	ending = true; length = time + tail
	for b in bursts: b.emitting = false

## Hides at once, for a scene change.
func halt() -> void:
	if playing: ending = true; length = time; stop()

func _process(delta: float) -> void:
	level = move_toward(level, 0.0 if ending else 1.0, delta / (release if ending else attack)); super(delta)

## Slow, uneven wave from 0 to 1.
func drift(rate := 1.0, shift := 0.0) -> float:
	var t := (time + phase) * rate + shift; return .5 + .25 * sin(t) + .25 * sin(t * 1.71 + 1.3)
