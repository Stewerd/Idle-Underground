"""Loop flags for miner.glb and every miner_<tier>.glb. Run after the first --import, then import again. Discover is a one-shot."""
import json, re, struct
from pathlib import Path

for p in sorted((Path(__file__).resolve().parents[2] / "runtime").glob("miner*.glb")):
    b = p.read_bytes(); g = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); s = Path(f"{p}.import"); t = s.read_text()
    if all(f'"{a["name"]}": {{' in t for a in g["animations"]): continue
    body = ", ".join(f'"{a["name"]}": {{"settings/loop_mode": {0 if a["name"] == "Discover" else 1}}}' for a in g["animations"])
    t, n = re.subn(r"^_subresources=\{.*?\}$(?=\n[a-z_]+/|\n*\Z)", lambda m: '_subresources={"animations": {' + body + "}}", t, count=1, flags=re.M | re.S); assert n == 1; s.write_text(t)
