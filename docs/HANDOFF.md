# Integration
Claude can build HQ, 5 m shaft, miner, cart and lift against ASSET_REQUIREMENTS.md. Deliver on a separate art branch and record file names, clips and import exceptions for review. No assets present at foundation. Do not merge gameplay to main before QA.

## Art kit 1: headquarters and first shaft (from art, branch development/art)
Files: art/runtime/{hq,shaft,miner,cart,lift,backdrop}.glb. Budgets, clips and rebuild steps are in art/source/MANIFEST.md. Not yet tested on a phone.

Placement
- Stack modules at 4 m steps: HQ at y 0, first shaft at y −4. HQ ground covers the top of the first shaft.
- Miner faces +X at identity. At x 2 in the shaft the pickaxe meets the deposit 0.60 s into Mine; trigger hit effects there.
- Move Walk and Carry at 0.737 m/s, or scale playback speed to match, or the feet slide.
- Cart sits at y 0, z 0 on the rails. Roll covers 1.068 m per loop toward +X; play it backwards for −X. Hide `LoadPile` for an empty cart. Keep the cart centre below about x 0.9 while a miner stands at x 2.
- Lift deck is y 0. `Cable` marks where to attach a cable. The cage is 1.5 m tall to fit the contract and the miner is 1.6 m, so stand riders at z 0.25 or more, in front of the canopy.
- Markers: `Lamp`, `Lamp2`… for lights, `Load`, `Ore`, `Cable`.

Lighting used in review: cool ambient at about 0.6, sun on the surface only, a weak cool fill underground, one warm OmniLight (range 4 m) per shaft lamp. Keep the sun off the shafts or it shines through the rock.

Exceptions to contract v1, please confirm or object
- backdrop.glb is an extra file: mountains behind the HQ, z −5 to −15.
- Rock uses its own 512 tiling texture beside the 1024 atlas.
- Skin and cloth use the Timber material, so no new material was added.
- HQ turf hangs 0.2 m below y 0 and 0.06 m in front. The lift frame hangs 0.1 m below its deck.
- Miner has two extra clips, Carry and Celebrate.
