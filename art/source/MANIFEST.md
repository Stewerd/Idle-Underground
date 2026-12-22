# Art manifest
Kit 1: surface headquarters and first shaft. Units are metres. Bounds are rest pose, X × Y × Z. Status "Review" means it imports and renders in Godot 4.8 (mobile renderer, software Vulkan on desktop) but has not run on a phone or been wired to gameplay.

| Asset | Source (`art/source`) | Export (`art/runtime`) | Size | Triangles / surfaces | Clips (all loop) | Materials | Status |
|---|---|---|---|---|---|---|---|
| Surface headquarters | build/build_hq.py, blend/hq.blend | hq.glb | 10.0 × 4.1 × 3.1 | 19,941 / 16 | Refine 4.0 s | Timber, Iron, Ore, Lamp, Rock | Review |
| Abandoned Tunnel shaft | build/build_shaft.py, blend/shaft.blend | shaft.glb | 10.0 × 4.07 × 3.0 | 9,548 / 6 with deposit | none | Timber, Iron, Rock, Ore, Lamp | Review |
| Stone deposit | build/build_shaft.py | shaft.glb, node `StoneDeposit` | at x 3 | in shaft | none | Rock, Ore | Review |
| First miner (Common) | build/build_miner.py, blend/miner.blend | miner.glb | 1.59 tall | 3,997 / 5 with pickaxe | Idle 4.0, Mine 1.4, Walk 0.8, Carry 0.8, Celebrate 1.2 s | Timber, Iron, Lamp | Review |
| Rusty pickaxe | build/build_miner.py | miner.glb, node `Pickaxe` on `Hand.R` | in miner | in miner | none | Timber, Iron | Review |
| Mining cart | build/build_cart.py, blend/cart.blend | cart.glb | 1.26 × 1.01 × 0.91 | 3,920 / 8 | Idle 2.0, Roll 1.0 s | shared set | Review |
| Elevator cage | build/build_lift.py, blend/lift.blend | lift.glb | 1.48 × 1.48 × 1.39 | 3,678 / 9 | Idle 3.0, Travel 2.0 s | shared set | Review |
| Mountain backdrop (extra) | build/build_backdrop.py, blend/backdrop.blend | backdrop.glb | 32 × 12 × 9.5, all behind z −5 | 1,996 / 1 | none | Timber | Review |

## Shared textures
`art/runtime/textures`: one 1024 trim sheet (`kit_*`) and one 512 tiling rock set (`rock_*`), each albedo, ORM and OpenGL normal, VRAM compressed with mipmaps. Every GLB points to these files; nothing is embedded. Hue and ambient occlusion are in vertex colour, so materials must keep "vertex colour as albedo" on.

## Rebuild
Needs Python 3.13, `pip install bpy==5.2.6 numpy pillow`, Godot 4.8.
1. `python3 art/source/build/textures.py art/runtime/textures`
2. `python3 art/source/build/build_<asset>.py` writes the .blend and the GLB.
3. `godot --headless --import`, then `python3 art/source/build/import_settings.py`, then import again.

In each .blend, the named collections hold separate editable parts and `EXPORT` holds the joined copies. The scripts regenerate both files, so hand edits to a .blend must be exported by hand or moved into the script.

Review camera: `godot --path . --rendering-method mobile --script art/source/review/capture.gd -- out=/tmp/a.png view=slice`. See the header of that file for options.
