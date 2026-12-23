"""Loop the machinery clips of the Layer 1 areas. Run after the first --import, then import again."""
import json, re, struct
from pathlib import Path

for p in sorted((Path(__file__).resolve().parents[2] / "runtime").glob("area*.glb")):
    b = p.read_bytes(); g = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); s = Path(f"{p}.import"); t = s.read_text()
    clips = [a["name"] for a in g.get("animations", [])]
    if clips:
        body = ", ".join(f'"{c}": {{"settings/loop_mode": {0 if c == "Discover" else 1}}}' for c in clips)
        t = re.sub(r"^_subresources=\{.*?\n?\}$" if "_subresources={}" not in t else r"^_subresources=\{\}$", lambda m: '_subresources={"animations": {' + body + "}}", t, count=1, flags=re.M | re.S)
        s.write_text(t)
