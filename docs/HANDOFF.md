# Integration
Claude can build HQ, 5 m shaft, miner, cart and lift against ASSET_REQUIREMENTS.md. Deliver on a separate art branch and record file names, clips and import exceptions for review. No assets present at foundation. Do not merge gameplay to main before QA.
Temporary geometry is isolated in view/world.gd. Replace batches after reviewing GLBs. Use sync(model), hit() and focus(index) to drive actors and framing. No art directories changed.

The crew follows the selected seam. Add an interchangeable deposit module per index 0–7 at the ore face. Leave the seal closed. See tools/studio for local comparisons. Draft PR remains separate from main.

## Art kit 1: headquarters and first shaft (from art, branch development/art)
Files: art/runtime/{hq,shaft,deposit0,miner,cart,lift,backdrop,surround}.glb. Budgets, clips and rebuild steps are in art/source/MANIFEST.md. Not yet tested on a phone.

Placement in view/world.gd (checked with its own camera and lights through art/source/review/capture.gd, view=game; the game itself is not wired up yet)
- shaft, deposit0, surround, miner, cart and lift share the shaft floor as origin, at y FLOOR_Y. hq and backdrop go exactly 4 m above it. Setting FLOOR_Y to −4.0 instead of −4.4 puts the HQ at y 0.
- deposit0.glb is the swappable deposit for index 0, with its origin at the shaft floor centre. Later depths will be deposit1 to deposit7 with the same origin.
- The rails are at z 0, so the cart needs z 0 instead of 0.83. Keep its centre between about x −2 and 0.9 so it does not run into the miner at x 2.
- Miner faces +X at identity. At x 2 the pickaxe meets the deposit 0.60 s into Mine; trigger hit() effects there.
- Move Walk and Carry at 0.737 m/s, or scale playback speed to match, or the feet slide.
- Roll covers 1.068 m per loop toward +X; play it backwards for −X. Hide `LoadPile` for an empty cart.
- Lift deck is y 0. `Cable` marks where to attach a cable. The cage is 1.5 m tall to fit the contract and the miner is 1.6 m, so stand riders at z 0.25 or more, in front of the canopy.
- Markers: `Lamp`, `Lamp2`… for lights, `Load`, `Ore`, `Cable`. Review adds one warm OmniLight per shaft lamp, range about 4 m.

Exceptions to contract v1, please confirm or object
- backdrop.glb (mountains, z −5 to −15) and surround.glb (rock beside and below the shaft) are extra files.
- Rock uses its own 512 tiling texture beside the 1024 atlas.
- Skin and cloth use the Timber material, so no new material was added.
- HQ turf hangs 0.2 m below y 0 and 0.06 m in front. The lift frame hangs 0.1 m below its deck.
- Miner has two extra clips, Carry and Celebrate.

## Gameplay integration of kit 1
Accepted the extra backdrop and surround, rock texture set, Timber skin and fabric, turf and lift overhangs, Carry and Celebrate. The kit at 09ce073 is used without source or runtime asset changes. Floor is -4 m, surface is 0 m. The rig owns Pickaxe. Mine contact is 0.60 s. Travel, Roll and Refine follow activity. Walk and Carry run at 0.737 m/s. The lift carries ore only. Celebrate is available for future events.
Use tests/art.gd with -- --frames for inspection. The original art review view=game adds its own duplicate kit over the integrated scene. Use tests/ui.gd -- --capture for the real game view. No model corrections identified. Deposit indices 1–7 are still temporary.


No changes requested to kit 1. Keep the existing model pivots and 0.60 s contact timing. The desktop view reveals extra terrain at the edges. For the next art pass, extend the mountain and rock silhouettes for ultrawide views and deliver deposits 1–7. HUD icons are generated in view/glyphs.gd.

Gameplay now adds helmet trim, a badge and equipment via view/outfit.gd. Preserve Head, Chest and Hips rest transforms. Coordinate before baking matching pieces into the mesh to avoid overlap. For close-ups, prioritize expressive eyes, brow and beard shape, and worn leather. No art files changed.

## Layer 1 areas, index 1 and up (from art, branch development/art)
All seven areas are ready, Coal Deposit (index 1) to Sealed Cavern (index 7): art/runtime/area<N>.tscn replaces shaft.glb for that index, and deposit<N>.glb is its ore face. Both use the shaft floor origin, so place them at y FLOOR_Y.
- art/source/integration/areas_hookup.patch is the complete suggested change to view/world.gd, against gameplay e58fb54: `git apply art/source/integration/areas_hookup.patch`. It includes the atmosphere hookup, so do not apply world_hookup.patch as well (that one no longer applies to e58fb54). It shows the right room per shaft and pauses hidden ones. All eight test suites pass with it applied. No view, core, data or tests file was changed by art.
- Set visual layer 2 on the room meshes, as put() already does below ground. Room lights only affect layer 2.
- Machinery and ambience start by themselves. At pickaxe contact (0.60 s) call restart() on `HitChips` and `HitSparks` in the active room.
- Sealed Cavern has a second clip, `Discover` (6 s, plays once), on Model/AnimationPlayer. Play it when the player first arrives, then play `Work` again. The door never opens.
- load<N>.glb holds the matching ore for each depth. The patch swaps its `LoadPile` mesh into the cart, the lift and the porter when the shaft changes; index 0 keeps the stone pile.
- Loading: each room is about 2.4 to 3.4 MB. Loading only the neighbours of the active shaft is enough if memory gets tight.

Exceptions to contract v1, please confirm or object: rooms are up to 25k triangles instead of 20k, because they include the scenic recess. Emissive materials `Crystal`, `Crystal2` and `Beacon` are added per area. Rooms reach z -6 and their ore fringe reaches x +-7.7 and y -1.7.

## Art kit 1, second pass: dusk atmosphere and widescreen scenery (from art)
stewerd asked for more life and more dramatic views. Models hq, shaft, backdrop and surround changed in place. Module sizes, pivots, clip names, markers and the 0.60 s contact are unchanged, and tests/art.gd passes with the hookup.

Please merge the art and the hookup together. The new models are coloured for dusk light and look unfinished under the old noon lights.
- `art/source/integration/world_hookup.patch` is the whole hookup for view/world.gd, against 40bcd34: `git apply art/source/integration/world_hookup.patch`. It replaces the environment, sun and fill with `atmosphere.tscn`, calls `strike()` at contact and `show_area(index)` when the shaft changes, and hides the box sparks. Nothing in view/ was edited on the art branch.
- atmosphere.tscn also loads life.glb, wilds.glb and vista.glb, so KIT does not need them. Its origin is the HQ ground, y 0.
- `Atmosphere.rich = false` before adding it turns off the sun shadow and half of the ambient particles, for a low graphics setting.

One finding in view/main.gd: the SubViewport renders at logical size (about 400 px wide on a phone) and is stretched to the screen, so the world looks blurry and jagged. Rendering at window pixels fixes it. art/source/review/ingame.gd does it by multiplying the frame's size by the window scale and dividing its scale by the same number. All second-pass previews were captured that way.

The world now reaches x ±20 at ground level for wide PC windows. Checked at 800x1640, 1280x800 and 2400x900 on a desktop software renderer, not on a phone.

## Gameplay acceptance of 0d9ca71
Applied only areas_hookup.patch. All eight areas, the dusk atmosphere, ore loads and contact effects are integrated. Removed the obsolete procedural deposits and box sparks. Accepted the scenic recess, emissive materials and extended bounds pending physical device profiling. Discover queues Work on the first 100 m visit. The optional v4 seal_seen flag preserves this across sessions. The door stays shut. Mobile uses the lighter atmosphere and 2x MSAA. The 3D frame matches its physical screen pixels on both platforms.

Layer 1 now stacks room origins vertically below HQ. Keep local pivots unchanged. Gameplay positions each scene and repeats the surround behind the stack. No art sources were changed. Please review side rock transitions and particle cost with all eight rooms visible.


## Floor operations

Gameplay integrates new operators, tools, carts, lifts and workshop machines. Excavators and the separate effects patch remain pending. Source models are unchanged.

## Machines and hand tools (from art, branch development/art)
17 machines and 4 tools are ready: art/runtime/machine_{conveyor,storage,crusher,refinery,vent}{1,2,3}.glb, machine_excavator{1,2}.glb and tool_{pickaxe_iron,pickaxe_steel,drill_mechanical,drill_industrial}.glb. Sizes, clips and markers are in art/source/MANIFEST.md. Nothing in view, core, data or tests was changed, and nothing is placed in the game yet; where they stand and what unlocks them is gameplay's choice.
- Machines: floor-centre pivot, so place them at y FLOOR_Y, or y 0 at the surface. Below ground, set visual layer 2 on the meshes, as put() does. Play `Idle` when waiting and `Work` when running; always play one, because the rest pose is not a finished pose. The rails and cart use z 0, so a machine in a shaft needs its own spot, in front of or behind the track.
- Conveyors are exactly 2.0 m long with the belt top at y 0.66 on every tier, so they tile end to end and tiers can be mixed. Work moves the belt 2 m toward -X in 4 s; scale playback speed for faster belts, or play backwards to reverse.
- Storage: scale `LoadPile` in Y to show how full it is. Its pivot is at the pile's base and no clip touches it. Partial fill has not been reviewed.
- Excavators face +X. `Move` turns the tracks in place: travel at 0.196 m/s for the shovel and 0.273 m/s for the borer, or scale playback. While digging the shovel swings its bucket about 1.2 m toward the camera, so keep that space clear.
- Tools: on the miner, set the `Pickaxe` node's mesh to null and add the tool scene as its child with an identity transform. Both pickaxes keep the rusty pickaxe's tip, so the 0.60 s contact stands.
- Drills: play the miner's `Drill` clip together with the drill's own `Work` clip. Hide the drill in clips where the `Pickaxe` node moves to the back.
- Upgraded carts and elevators: load cart2.glb or cart3.glb in place of cart.glb, and lift2.glb or lift3.glb in place of lift.glb. Origins, clip names and lengths, `Load`, `Cable` and `LoadPile` match, so no other change is needed. With cart3 and lift3 swapped in, tests/art.gd and tests/detail.gd pass and load<N>.glb still fits. Roll covers 1.068 m on all three carts.
- Moving parts of most machines are joints of one skinned mesh, so expect a Skeleton3D under the root. find_child still finds every marker.

Exceptions to contract v1, please confirm or object: machines are 5.8k to 10.4k triangles, over the 4k actor budget, and 7 to 29 surfaces each. Showing the active shaft's machines only is advised on phones. No frame rate was measured on a device. `Crystal` and `Crystal2` are emissive, as in the areas.

## Five new miners (from art, branch development/art)
miner_uncommon.glb (Trail Scout), miner_rare.glb (Blaster), miner_epic.glb (Steam Engineer), miner_legendary.glb (Old Foreman) and miner_mythic.glb (Crystal Warden) are ready. Sizes and budgets are in art/source/MANIFEST.md. Every view, core, data and tests file is unchanged. The game does not load the new miners yet; which worker uses which model is gameplay's choice.
- They replace miner.glb directly: same floor-centre pivot, facing, bone names, `Pickaxe`, `Lamp` and `Load` nodes, 0.60 s Mine contact at the same point, and 0.737 m/s Walk and Carry. art/source/review/check_crew.gd checks this.
- Do not call outfit.dress() on them. Its helmet band, scroll and pouch are fitted to the first miner's helmet and pack. Keep dress() for the Common miner. Tell art if you want tint or badge hooks on the new ones.
- Clips, all looping except Discover: Idle, Mine, Walk, Run, Carry, Drill, Load, Unload, Operate, Celebrate, Discover (3 s, plays once), Rest. Move Run at 1.93 m/s. miner.glb now has the same twelve clips; its body, pickaxe, pivots, markers, five original clips and contact point match the kit 1 file. Its only new node is `Haul`.
- Load expects a cart rim about 0.9 m high and 0.7 m ahead. Unload takes from a cart in front and sets down toward the camera. Operate throws a lever pivoting at x 0.42, y 0.30, z 0.24 in miner space. Load and Unload show their own ore lump (node `Haul`), so hide the cargo pile on `Load` during them.
- Drill needs a tool_drill_* scene under `Pickaxe`, as in the tools section, with the drill's own Work clip. The Pickaxe node moves to the back in Run, Carry, Load, Unload, Operate and Discover, so swap the drill for a pickaxe or hide it there.

Exceptions to contract v1, please confirm or object: heights are 1.49 to 1.76 m, not 1.6 m. All five are at or under the 4,000 triangle actor budget. miner.glb is 4,017 with the new 20-triangle `Haul`. Mythic and Epic add the emissive `Crystal` material. Checked in the game view on a desktop software renderer, not on a phone.

## Special effects (from art, branch development/art)
All twelve effect types in the brief are ready, 23 effects in total, behind one node. Names, options, lengths and costs are in art/source/MANIFEST.md under "Effects". Nothing in view, core, data or tests was changed.

Quick start: `git apply art/source/integration/fx_hookup.patch`, against gameplay 1bbe88b. It only touches view/world.gd, and the eight headless test suites pass with it. It adds the pickaxe strike (instead of atmosphere.strike), ore flying into the cart, dust where the cart stops, an occasional trickle from the ceiling, the pickaxe upgrade flash and the shaft opening when a new depth is bought. It also holds the Sealed Cavern's Discover clip until the slabs break.

Using it yourself: add `fx.tscn` at the world origin, then
- `fx.play("rare_find", at, depth, {"tier": 1})` for one-shots, `var steam = fx.run("machine_steam", at, depth)` for effects that last until `steam.stop()`. `at` is in world metres; the ore face is (2.9, -3.1, 0.35).
- `fx.rich = false` before adding it halves the particles and drops the effect lights. `fx.warm([...])` at load avoids a hitch on first use; rare_find, artifact_find and shaft_unlock need it most.
- Not in the patch, because gameplay decides when they happen: `sale_burst` at (0, 0.6, 1.2) on a manual sale, `mineral_extract`, `rock_shatter`, `rare_find`, `artifact_find`, `upgrade_machine`, and the crystal, drill and machine effects.
- Swap a machine model on `upgrade_machine`'s `swap` signal and a tool on `upgrade_tool`'s `peak` signal. Effects are reused, so connect with CONNECT_ONE_SHOT.
- `rare_find` and `artifact_find` fly to `to` (relative to `at`). Read `leave` and `arrive` from the returned node, to time the name label and the counter. Interface text fits above the find, from about y -1.2 up.
- Machine effects sit on the machine markers: steam and smoke on `Smoke`, grind on `Ore`, heat on the furnace `Lamp`, air on `Air`.
- `rock_shatter` bursts 0.32 s in: change the deposit then, behind the flash.

Known limits: not tested on a phone. At silver and sealed, the ore face sits about 0.15 m further right, so add that to x if the sparks look early.

