# Rock face gives way: flash, stone chunks that bounce and settle, dust rolling off the face, grit. Use it for a full bin, a combo or a broken boulder.
# The other stone effects (rock_shatter, dust_puff, dust_cloud, debris_fall) take their dust and stone colours from the tables here.
extends "res://art/runtime/fx/effect.gd"
# opts: floor (y of the ground below the point, default -.9), power (.6 light .. 1.5 heavy, default 1)

# Per depth: lit side and shaded side of dust. More saturated than the dust in TINTS, because the tonemapper greys thin sprites.
const DUST := [["f0c493", "8f5f6e"], ["66688a", "33243f"], ["efae88", "73608a"], ["e09a7c", "7a3f56"], ["d3e2ff", "5a78cf"], ["ffc887", "c4663f"], ["f2c486", "9c6250"], ["a58ff0", "4636a0"]]
# Per depth: two stone colours, matched to the deposit the pieces come from.
const STONE := [["cdb9a0", "8d8794"], ["4b4f66", "33354a"], ["6d9088", "b77a4c"], ["8f97ab", "8a5650"], ["8fa6e0", "5f77c4"], ["e3c4a6", "a8785e"], ["c9b692", "8b8468"], ["6a5cb0", "4a4086"]]
# Depths whose ore breaks into crystal shards instead of lumps.
const CRYSTAL := [3, 4, 6, 7]

static func lit_dust(d: int) -> Color: return Color(DUST[d][0])
static func dark_dust(d: int) -> Color: return Color(DUST[d][1])
static func stones(d: int) -> Array: return [Color(STONE[d][0]), Color(STONE[d][1]), Color(STONE[d][0]).darkened(.12)]
## hold is how much is left at 70 % of its life.
## Tints a puff burst made with sprite(Cell.PUFF, false): lit colour in the ramp, dark side in the shader.
static func paint(p: CPUParticles3D, d: int, alpha := .95, hold := .45) -> void:
	p.mesh.material.set_shader_parameter("shade", dark_dust(d))
	var hot := lit_dust(d).lightened(.35).srgb_to_linear(); var c := lit_dust(d).srgb_to_linear(); var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, .06, .35, .7, 1.0])
	g.colors = PackedColorArray([Color(hot, 0), Color(hot, alpha), Color(c, alpha * .85), Color(c, alpha * hold), Color(c, 0)]); p.color_ramp = g

## Crystal shards ship with a white glow material that blows out; this one keeps the ore colour and a little inner light.
static func glassy(c: Chunks) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.roughness = .22; m.metallic_specular = .8; m.emission_enabled = true; m.emission_energy_multiplier = .5
	for n in c.get_children(): n.material_override = m
	return m
## Keeps launched pieces on the tunnel floor, which ends at z 1.5; anything past it would lie on air.
static func rein(c: Chunks) -> void:
	for b in c.body: b.v.z = clampf(b.v.z, -.9, .55)

var rocks: Chunks
var lumps: Chunks
var shards: Chunks
var dust: CPUParticles3D
var grit: CPUParticles3D
var flash: MeshInstance3D
var core: MeshInstance3D
var lamp: OmniLight3D
var glass: StandardMaterial3D

func build() -> void:
	length = 2.0
	rocks = chunks(["Rock1", "Rock2", "Rock3"], 18); lumps = chunks(["Ore1", "Ore2"], 7); shards = chunks(["Shard1", "Shard2"], 7); glass = glassy(shards)
	dust = burst(18, 1.35, quad(Vector2.ONE * .62, sprite(Cell.PUFF, false, {"cells": 4, "dissolve": 1.0})), {"box": Vector3(.18, .26, .1), "dir": Vector3(-.5, .3, .4), "spread": 62.0,
		"speed": Vector2(.4, 1.8), "gravity": Vector3(-.1, -.28, 0), "drag": Vector2(1.7, 2.6), "size": Vector2(.4, 1.1), "grow": curve([Vector2(0, .3), Vector2(.2, .9), Vector2(1, 1.4)]), "spin": 35.0, "explosive": .94})
	dust.position.z = -.4       # mostly behind the miner, so his face stays clear
	grit = burst(28, .8, quad(Vector2.ONE * .07, sprite(Cell.CHIP, false)), {"box": Vector3(.12, .18, .08), "dir": Vector3(-.7, .8, .3), "spread": 55.0, "speed": Vector2(1.6, 4.8), "gravity": Vector3(0, -9, 0), "spin": 500.0, "size": Vector2(.4, 1.1)})
	flash = card(Vector2.ONE * 1.7, sprite(Cell.STAR, true, {"power": 2.4}), Vector3(0, 0, .3))
	core = card(Vector2.ONE * 1.5, sprite(Cell.CORE, true, {"power": 1.3}), Vector3(0, 0, .25))
	lamp = light(Color.WHITE)

func tint() -> void:
	paint(dust, depth); glass.emission = ore_color(); var s: Array = stones(depth)
	grit.color_ramp = ramp([[0.0, shine_color()], [.3, s[0]], [.8, s[1]], [1.0, Color(s[1], 0)]])
	if lamp: lamp.light_color = glow_color()

func begin(opts: Dictionary) -> void:
	var k: float = opts.get("power", 1.0); var ground: float = opts.get("floor", -.9)
	rocks.launch({"dir": Vector3(-.65, .8, .3), "spread": .65, "speed": Vector2(1.6, 3.8) * k, "size": Vector2(.08, .25) * k, "box": Vector3(.2, .28, .1), "floor": ground, "life": 1.1, "colors": stones(depth)})
	var gem := depth in CRYSTAL; lumps.hide(); shards.hide(); lumps.set_process(false); shards.set_process(false)
	var ore := shards if gem else lumps
	ore.launch({"dir": Vector3(-.6, 1.0, .4), "spread": .6, "speed": Vector2(2.0, 4.0) * k, "size": (Vector2(.12, .24) if gem else Vector2(.07, .15)) * k, "floor": ground, "life": 1.2, "colors": [ore_color(), ore_color().lerp(shine_color(), .5 if gem else 1.0)]}); rein(rocks); rein(ore)
	dust.restart(); grit.restart()

func tick(_delta: float) -> void:
	fade(flash, spark_color(), 1.0 - span(.0, .13), .6 + .6 * span(0, .13), .4)
	fade(core, glow_color(), .55 * (1.0 - span(.0, .24)), .5 + .7 * ease_out(span(0, .24)))
	glow(lamp, 3.4 * pow(1.0 - span(0, .28), 2))
