# Art manifest
Kit 1: surface headquarters and first shaft. Units are metres. Bounds are rest pose, X × Y × Z. Status "Review" means it imports and renders in Godot 4.8 (mobile renderer, software Vulkan on desktop) but has not run on a phone or been wired to gameplay.

| Asset | Source (`art/source`) | Export (`art/runtime`) | Size | Triangles / surfaces | Clips (all loop) | Materials | Status |
|---|---|---|---|---|---|---|---|
| Surface headquarters | build/build_hq.py, blend/hq.blend | hq.glb | 10.0 × 4.1 × 3.1 | 19,379 | Refine 4.0 s | Timber, Iron, Ore, Lamp, Rock, Paint | Review |
| Abandoned Tunnel shaft | build/build_shaft.py, build/cavern.py, blend/shaft.blend | shaft.glb | 10.0 × 4.07 × 3.0, cavern node `Vista` reaches back to z −5 | 19,221 / 7 | none | Timber, Iron, Rock, Ore, Lamp, Paint | Review |
| Stone deposit, depth index 0 | build/build_shaft.py (`deposit` argument), blend/deposit0.blend | deposit0.glb | about 1.8 × 1.7 × 1.6 at x 3.6 | 1,112 / 2 | none | Rock, Ore | Review |
| First miner (Common) | build/build_miner.py, blend/miner.blend | miner.glb | 1.59 tall | 4,017 / 6 with pickaxe and `Haul` | Idle 4.0, Mine 1.4, Walk 0.8, Carry 0.8, Celebrate 1.2 s, plus the seven shared clips listed under Miners | Timber, Iron, Lamp | Review |
| Rusty pickaxe | build/build_miner.py | miner.glb, node `Pickaxe` on `Hand.R` | in miner | in miner | none | Timber, Iron | Review |
| Mining cart | build/build_cart.py, blend/cart.blend | cart.glb | 1.26 × 1.01 × 0.91 | 3,920 / 8 | Idle 2.0, Roll 1.0 s | shared set | Review |
| Elevator cage | build/build_lift.py, blend/lift.blend | lift.glb | 1.48 × 1.48 × 1.39 | 3,678 / 9 | Idle 3.0, Travel 2.0 s | shared set | Review |
| Mountain backdrop (extra) | build/build_backdrop.py, blend/backdrop.blend | backdrop.glb | about 52 wide, behind z −5 | 7,890 / 1 | none | Paint | Review |
| Rock surround (extra) | build/build_surround.py, blend/surround.blend | surround.glb | 40 wide, y −10 to 4 | 16,103 / 5 | none | shared set, Paint | Review |
| Side scenery (extra) | build/build_wilds.py, blend/wilds.blend | wilds.glb, loaded by atmosphere | x ±5 to about ±20 | 16,041 / 15 | Life 8 s | shared set, Water | Review |
| Townspeople and dressing (extra) | build/build_life.py, blend/life.blend | life.glb, loaded by atmosphere | over the HQ module | 12,012 / 5 | Life 16 s | shared set, Flag | Review |
| Cavern falls (extra) | build/build_vista.py, build/cavern.py, blend/vista.blend | vista.glb, loaded by atmosphere | behind the tunnel | 52 / 1 | shader | Water | Review |
| Dusk atmosphere | runtime/atmosphere | atmosphere.tscn | whole view | sky, halos, mist, beams, particles | shaders | custom | Review |

## Measured in the game screen (atmosphere hooked up, 5 m shaft)
Phone 800 × 1640: 62 draw calls and 106k triangles, plus 20 draws and 51k triangles for the sun shadow, 14 omni lights. PC 2400 × 900: 71 draws and 107k triangles. No frame rate was measured on a real device. `Atmosphere.rich = false` drops the sun shadow and halves ambient particles.

## Shared textures
`art/runtime/textures`: one 1024 trim sheet (`kit_*`) and one 512 tiling rock set (`rock_*`), each albedo, ORM and OpenGL normal, VRAM compressed with mipmaps. Every GLB points to these files; nothing is embedded. Hue and ambient occlusion are in vertex colour, so materials must keep "vertex colour as albedo" on.

## Rebuild
Needs Python 3.13, `pip install bpy==5.2.6 numpy pillow`, Godot 4.8.
1. `python3 art/source/build/textures.py art/runtime/textures`
2. `python3 art/source/build/build_<asset>.py` writes the .blend and the GLB (`build_shaft.py deposit` writes the stone deposit).
3. `godot --headless --import`, then `python3 art/source/build/import_settings.py`, then import again.

In each .blend, the named collections hold separate editable parts and `EXPORT` holds the joined copies. The scripts regenerate both files, so hand edits to a .blend must be exported by hand or moved into the script.

Game screen capture: `godot --path . --resolution 800x1640 --script art/source/review/ingame.gd -- out=/tmp/a.png` on a copy with `art/source/integration/world_hookup.patch` applied.

Older review camera: `godot --path . --rendering-method mobile --script art/source/review/capture.gd -- out=/tmp/a.png view=slice`. `view=game` loads the real view/world.gd camera and lights with this kit in place of the stand-in boxes; judge assets there first.

## Layer 1 areas
Each depth index has a room scene, its room model and an ore face. `area<N>.tscn` is what gameplay loads: it holds the model with its `Work` clip on autoplay, up to 4 lights, halos (one draw), light shafts, mist, particles and the one-shot `HitChips` and `HitSparks`. Rooms keep the shaft contract (10 x 4 x 3 m, floor-centre origin, lift well at x -5 to -3, rails at z 0) plus a scenic recess behind the back wall to z -6 and ore fringe set into the surrounding rock. Status "Review": checked in Godot 4.8 through the gameplay camera on software Vulkan, not on a phone.

| Index | Area | Source (`art/source/build`) | Export (`art/runtime`) | Triangles, room / ore face | Clips (loop) | Extra materials | Status |
|---|---|---|---|---|---|---|---|
| 1 | Coal Deposit, 10 m | build_area1.py | area1.tscn, area1.glb, deposit1.glb | 23,766 / 1,320 | Work 2.0 s: fan, flywheel, crank, piston, canary | Crystal (ember glow) | Review |
| 2 | Copper Cavern, 20 m | build_area2.py | area2.tscn, area2.glb, deposit2.glb | 24,799 / 4,418 | Work 4.0 s: water wheel, gears, bucket hoist, hook | Water | Review |
| 3 | Iron Veins, 35 m | build_area3.py | area3.tscn, area3.glb, deposit3.glb | 20,380 / 846 | Work 8.0 s: magnet crane, crusher drums, drop hammer, ladle, ingots, beacon | Crystal, Crystal2, Beacon, Water | Review |
| 4 | Silver Chamber, 50 m | build_area4.py | area4.tscn, area4.glb, deposit4.glb | 19,328 / 2,126 | Work 6.0 s: beam pump, rowing boat | Crystal, Crystal2, Paint, lake shader in the scene | Review |
| 5 | Golden Cavern, 65 m | build_area5.py | area5.tscn, area5.glb, deposit5.glb | 24,780 / 2,050 | Work 4.0 s: trommel, pinion, sluice wheel, governor, chandelier, scale | Crystal, Water | Review |
| 6 | Ancient Excavation, 80 m | build_area6.py | area6.tscn, area6.glb, deposit6.glb | 24,772 / 2,524 | Work 16.0 s: ring relic, winch and idol, lantern, flames | Crystal | Review |
| 7 | Sealed Cavern, 100 m | build_area7.py | area7.tscn, area7.glb, deposit7.glb | about 18,000 / 1,238 | Work 12.0 s: door rings, floating crystal, shards, lantern. Discover 6.0 s, plays once | Crystal, Crystal2 | Review |

Ore loads: `load1.glb` to `load7.glb`, from build_loads.py `<N>`. One `LoadPile` mesh each, same origin and base as the cart's own pile (at most 0.94 x 0.67 m, 0.24 m high), 484 to 2,484 triangles, no clips, status Review. They swap in for the mesh in the cart, the lift and the porter's hands.

Rebuild: `python3 art/source/build/build_area<N>.py` (room and scene), the same with `deposit` (ore face), then Godot import, `import_areas.py`, import again. Coloured light and depth haze are painted into vertex colour by `areakit.py`. Check with `check_areas.gd` and `area.gd` in art/source/review.

## Machines and tools
Upgradeable machines, built by `build/build_<family>.py [tier]` on `build/machinekit.py`. Floor-centre pivot, front toward +Z, ore moves right to left (the excavators face +X, toward the ore). Every tier is a different machine. All clips loop. Sizes are X x Y x Z at rest; "sweep" is the extra room moving parts need. Status "Review": checked in Godot 4.8 through the gameplay camera on software Vulkan, not on a phone, not placed by gameplay.

| Asset (`art/runtime/machine_*.glb`) | Design | Size | Triangles / surfaces | Clips (s) | Markers | Extra materials |
|---|---|---|---|---|---|---|
| conveyor1 | Timber slat belt, treadwheel and rope | 2.0 x 1.17 x 0.87 | 5,893 / 9 | Idle 2, Work 4 | Ore, Load, Lamp | none |
| conveyor2 | Steel pan belt, boiler, gear train | 2.0 x 1.30 x 0.87 | 9,004 / 7 | Idle 2, Work 4 | Ore, Load, Lamp, Lamp2 | Crystal |
| conveyor3 | Armoured gallery, lit windows, twin pistons | 2.0 x 1.37 x 0.81 | 9,420 / 8 | Idle 2, Work 4 | Ore, Load, Lamp, Lamp2 | Crystal, Crystal2 |
| storage1 | Patched timber bin, rope gate | 1.78 x 1.76 x 1.16 | 6,916 / 11 | Idle 3, Work 4.5 | Ore, Load, Lamp | none |
| storage2 | Steel hopper on legs, clamshell gate | 1.73 x 2.12 x 1.04 | 7,596 / 12 | Idle 3, Work 5 | Ore, Load, Lamp, Lamp2 | none |
| storage3 | Vault silo, lock wheel, iris door | 1.71 x 2.27 x 1.24 | 10,436 / 10 | Idle 3, Work 5.5 | Ore, Load, Lamp, Lamp2 | Crystal, Crystal2 |
| crusher1 | Stamp mill with camshaft | 2.01 x 2.06 x 1.05, sweep to 2.31 high | 7,258 / 5 | Idle 2, Work 2 | Ore, Load, Lamp | none |
| crusher2 | Steam jaw crusher | 2.00 x 2.17 x 1.11 | 5,854 / 6 | Idle 2, Work 4 | Ore, Load, Lamp, Smoke | Crystal |
| crusher3 | Heated twin toothed rollers | 2.00 x 2.15 x 1.05 | 8,270 / 5 | Idle 2, Work 4 | Ore, Load, Lamp, Smoke, Smoke2 | Crystal |
| refinery1 | Brick kiln, bellows, tilting ladle | 1.99 x 2.11 x 1.15 | 6,004 / 6 | Idle 2, Work 6 | Ore, Load, Lamp, Lamp2, Smoke | Crystal |
| refinery2 | Tilting converter, casting table | 2.00 x 2.23 x 1.17 | 6,653 / 6 | Idle 2, Work 6 | Ore, Load, Lamp, Lamp2, Smoke | Crystal |
| refinery3 | Glowing tower, columns, bar press | 2.36 x 2.57 x 1.13 | 9,044 / 7 | Idle 4, Work 4 | Ore, Load, Lamp to Lamp3, Smoke, Smoke2 | Crystal, Crystal2 |
| vent1 | Leather bellows, walking beam | 2.02 x 2.44 x 1.17, sweep to 2.26 wide | 6,090 / 4 | Idle 4, Work 3 | Air, Lamp | none |
| vent2 | Belt-driven blower, steam engine | 2.00 x 2.44 x 1.05, sweep to 2.20 wide | 5,757 / 4 | Idle 3, Work 2 | Air, Lamp, Smoke | Crystal |
| vent3 | Twin turbine with louvres | 1.86 x 2.41 x 1.02 | 7,624 / 4 | Idle 4, Work 4 | Air, Lamp, Lamp2 | Crystal |
| excavator1 | Crawler steam shovel | 2.97 x 2.33 x 1.31, sweep 3.18 x 2.53 x 2.45 | 8,450 / 6 | Idle 4, Work 5.2, Move 0.8 | Ore, Load, Lamp, Lamp2, Smoke | Crystal |
| excavator2 | Spiral-cone tunnel borer | 2.97 x 2.29 x 1.43, sweep 3.03 x 2.50 | 10,342 / 5 | Idle 4, Work 4, Move 0.6 | Ore, Load, Lamp, Lamp2, Smoke | Crystal |

Upgraded carts and elevators, drop-in replacements for cart.glb and lift.glb with the same origin, clips, clip lengths and load spot. Built by `build/build_cart_upgrades.py [2|3]` and `build/build_lift_upgrades.py [2|3]`.

| Asset (`art/runtime`) | Design | Size without load | Triangles / surfaces | Clips (s) | Markers | Extra materials |
|---|---|---|---|---|---|---|
| cart2.glb | Sprung steel tipper, swinging bell | 1.28 x 0.99 x 0.90 | 7,336 / 5 | Idle 2, Roll 1 | Load, Lamp | none |
| cart3.glb | Self-propelled steam cart, linked wheels | 1.32 x 1.00 x 0.91 | 7,146 / 6 | Idle 2, Roll 1 | Load, Lamp, Lamp2, Smoke | Crystal |
| lift2.glb | Geared steel cage, floor dial, chain wheels | 1.48 x 1.49 x 1.40 | 6,514 / 5 | Idle 3, Travel 2 | Load, Cable, Lamp | none |
| lift3.glb | Brass express, lit dome, crystal regulator | 1.49 x 1.48 x 1.38 | 6,438 / 7 | Idle 3, Travel 2 | Load, Cable, Lamp | Crystal, Paint |

Crushers, refineries, vents, excavators and the two carts are merged by `build/lighten.py` after their build script: one skinned mesh with a rigid joint per moving part, one surface per material. This cut them from 11 to 29 surfaces down to 4 to 7 with no visible change. The .blend files keep the separate parts.

Hand tools, built by `build/build_tools.py [name]`. Authored in the first miner's rest space so they drop into its `Pickaxe` node.

| Asset (`art/runtime/tool_*.glb`) | Triangles / surfaces | Clips (s) | Extra materials | Status |
|---|---|---|---|---|
| pickaxe_iron | 596 / 2 | none | none | Checked in the first miner's Idle and Mine |
| pickaxe_steel | 800 / 3 | none | Crystal (teal) | Checked in Idle, Mine and Celebrate |
| drill_mechanical | 1,512 / 6 | Idle 0.8, Work 0.8 | none | Checked in `Drill` with all six miners |
| drill_industrial | 1,794 / 6 | Idle 0.8, Work 0.8 | Crystal | Checked in `Drill` with the five new miners |

Rebuild: run the build script, then `lighten.py` for the families above, Godot import, `import_machines.py`, import again. `review/check_machines.gd` checks materials, markers, clips, floor contact and moving bounds; `review/machine.gd` renders any machine or tool in the game view.

## Miners, Uncommon to Mythic
Built by `build/build_miner_<tier>.py` on `build/crew.py` (parametric skeleton, body builders, shared clips, cloth and hair physics, export). Source `blend/miner_<tier>.blend`, export `miner_<tier>.glb`. Status Review: checked in Godot through the gameplay camera on software Vulkan, not on a phone or wired to gameplay.

| Tier | Character | Height | Triangles, all parts | Surfaces | Materials | Own clips |
|---|---|---|---|---|---|---|
| uncommon | Trail Scout | 1.49 m | 3,789 | 6 | Timber, Iron, Lamp | Idle, Celebrate, Rest |
| rare | Blaster | 1.59 m | 3,758 | 6 | Timber, Iron, Lamp | Idle, Celebrate, Rest |
| epic | Steam Engineer | 1.71 m | 4,000 | 7 | Timber, Iron, Lamp, Crystal | Idle, Celebrate, Discover, Rest |
| legendary | Old Foreman | 1.75 m | 4,000 | 6 | Timber, Iron, Lamp | Idle, Unload, Celebrate, Rest |
| mythic | Crystal Warden | 1.76 m | 4,000 | 7 | Timber, Iron, Crystal | Idle, Celebrate, Rest |

Both columns include `Haul`, the 20-triangle Rock lump used by Load and Unload. `build/crewglb.py` finishes each export: it drops triangles that no pose ever shows, then merges the least noticeable edges down to 4,000. The .blend files keep full detail. Clips (seconds): Idle 4, Mine 1.4, Walk 0.8, Run 0.6, Carry 0.8, Drill 2, Load 2.4, Unload 2.6, Operate 2, Celebrate 1.2, Discover 3 (once), Rest 5.

Rebuild: run the build script, Godot import, `import_crew.py`, import again; `review/crew.sh` does the imports and renders a sheet. `review/check_crew.gd` checks nodes, bones, clips, loops, foot slide and the contact point.

## Effects
`art/runtime/fx/fx.tscn` plays every effect by name; one script per effect in `art/runtime/fx/effects`, on the shared base `effect.gd` (timing, pooling, colours per depth, particle, card, light and debris builders). Sprites come from one 512 atlas (`textures/fx_atlas.png`, built by `build/fx_textures.py`). No physics, no screen reads, no GPU particles. Draws and triangles are the peak added to the scene. Status "Review": checked in Godot 4.8 through the gameplay camera on software Vulkan, not on a phone.

| Brief item | Effect | Seconds | Draws / triangles | Options (default) |
|---|---|---|---|---|
| Rock destruction | rock_break | 2.0 | 9 / 660 | floor (-.9), power (1) |
| | rock_shatter | 2.9, bursts at 0.32 | 9 / 990 | floor, power, dir (-1) |
| Mineral extraction | mineral_extract | 2.3 | 9 / 1,130 | count 3 to 6 (5), floor |
| Mining sparks | strike | 0.7 | 5 / 120 | tier 0 to 2, crit |
| | drill_sparks | until stop() | 5 / 210 | tier 0 or 1 |
| Dust clouds | dust_puff | 1.0 | 2 / 32 | dir, size (1) |
| | dust_cloud | 4.0 | 4 / 130 | dir (-1), power (1) |
| Falling debris | debris_fall | 3.2 | 5 / 610 | amount 0 to 1 (.3), width (4), floor (-3.2) |
| Resource collection | collect | 1.3 to 1.5 | 5 / 1,400 | to, count 1 to 8 (5) |
| | sale_burst | 2.4 | 6 / 2,000 | amount 0 to 1 (.5), floor (-.58) |
| Machinery operation | machine_steam, machine_smoke | until stop() | 3 / 94 | period, power, dir; tone, embers, power |
| | machine_grind | until stop() | 6 / 598 | width, period, power |
| | machine_heat | until stop() | 6 / 82 | size, power, flames, spit |
| | machine_air | until stop() | 2 / 284 | dir, reach, width, power |
| Equipment upgrades | upgrade_tool | 1.7, `peak` at 0.5 | 9 / 180 | tier 0 to 5 |
| | upgrade_machine | 2.6, `swap` at 1.22 | 11 / 430 | size (2, 2.2), color, z (.7) |
| Rare mineral discoveries | rare_find | 3.3 to 3.9 | 12 / 1,000 | kind 0 to 7 (depth), tier 0 to 2, to, floor |
| Artifact discoveries | artifact_find | 4.0 | 11 / 1,400 | kind 0 to 4, to, floor |
| New shaft unlocks | shaft_unlock | 4.0, `revealed` at 1.35 | 9 / 1,700 | none |
| Crystal illumination | crystal_glow | until stop() | 4 / 30 | color, size (.8), rate, lean |
| | crystal_wake | 2.0 to 2.6 | 6 / 440 | targets, color, speed (6.5) |
| | crystal_charge, Sealed Cavern only | 3.0 | 6 / 440 | none |

Effect meshes, all built with bpy, sources in `source/blend`: `fxchunks.glb` (debris, build_fxchunks.py), `fx_pieces.glb` (ore pieces and coin, build_fxpieces.py), `fx_gems.glb` (8 gems, 104 to 291 triangles), `fx_artifacts.glb` (5 artifacts, 748 to 872 triangles), `fx_barrier.glb` (16 slabs, 1,064 triangles). Mesh LODs are off for gems and artifacts so that their facets survive at phone size.

Check: `review/check_fx.gd` (headless: every effect at every depth, restart, stop, pooling, budgets). View: `review/fx.sh id=<effect> out=/tmp/a.png` and `review/fx_machine.gd` for effects on a working machine.
