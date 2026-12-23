"""Set every clip of the machines and tools to loop. Run after the first --import, then import again."""
import json, re, struct
from pathlib import Path

RT = Path(__file__).resolve().parents[2] / "runtime"
for p in sorted([*RT.glob("machine_*.glb"), *RT.glob("tool_*.glb"), *RT.glob("cart[23].glb"), *RT.glob("lift[23].glb")]):
    b = p.read_bytes(); clips = [a["name"] for a in json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]).get("animations", [])]
    side = p.with_name(p.name + ".import"); t = side.read_text()
    if not clips: continue
    body = ", ".join(f'"{c}": {{"settings/loop_mode": 1}}' for c in clips)
    new, n = re.subn(r"^_subresources=.*?(?=^\S+=|\Z)", lambda m: '_subresources={"animations": {' + body + "}}\n", t, flags=re.M | re.S)
    assert n == 1, side
    side.write_text(new)
