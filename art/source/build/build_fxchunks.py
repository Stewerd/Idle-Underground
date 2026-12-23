"""Debris meshes for the effects: small rocks, ore lumps, crystals and a splinter, each its own node around its centre.

Colours are near white so the MultiMesh instance colour decides the final tint. python3 build_fxchunks.py
"""
from areakit import *

begin(77, crystal=("ffffff", 1.0), ambient=(1, 1, 1))
PALE = (.86, .86, .86)
for i, (size, n) in enumerate((((1.0, .74, .86), 11), ((.92, .62, .70), 9), ((.74, .92, .66), 10))):
    Node(f"Rock{i + 1}").rock(size, (0, 0, 0), PALE, n=n, jitter=0)
for i, (size, n) in enumerate((((.92, .78, .84), 12), ((.80, .66, .92), 11))):
    Node(f"Ore{i + 1}").rock(size, (0, 0, 0), PALE, n=n, mat="Ore", strip="ore", jitter=0)
crystal(Node("Shard1"), (0, -.5, 0), (0, .5, 0), .20, PALE, (1, 1, 1), 6, "Crystal", "glow")
crystal(Node("Shard2"), (0, -.42, 0), (.06, .42, 0), .27, PALE, (1, 1, 1), 5, "Crystal", "glow")
Node("Splinter").box((.16, 1.0, .10), (0, 0, 0), "Timber", "beam", PALE, bevel=0, taper=(.35, .5), jitter=0)
finalize("fxchunks", ao=False)
