"""Write contract import settings into the Godot sidecars. Run after the first --import, then import again."""
import glob, os, re
from pathlib import Path

RT = Path(__file__).resolve().parents[2] / "runtime"
CLIPS = {"hq": ["Refine"], "miner": ["Idle", "Mine", "Walk", "Carry", "Celebrate"], "cart": ["Idle", "Roll"], "lift": ["Idle", "Travel"], "life": ["Life"], "wilds": ["Life"]}


def put(text, key, value):
    new, n = re.subn(rf"^{re.escape(key)}=.*$", lambda m: f"{key}={value}", text, flags=re.M)
    assert n == 1, key
    return new


for p in RT.glob("textures/*.png.import"):
    t = p.read_text(); normal = "_normal" in p.name
    for k, v in {"compress/mode": 2, "mipmaps/generate": "true", "compress/normal_map": 1 if normal else 2, "detect_3d/compress_to": 0}.items(): t = put(t, k, v)
    p.write_text(t)
for asset, clips in CLIPS.items():
    p = RT / f"{asset}.glb.import"
    if '"settings/loop_mode"' in p.read_text(): continue
    body = ", ".join(f'"{c}": {{"settings/loop_mode": 1}}' for c in clips)
    p.write_text(put(p.read_text(), "_subresources", '{"animations": {' + body + "}}"))
