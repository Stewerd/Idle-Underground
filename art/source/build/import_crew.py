"""Loop flags for every miner_<tier>.glb. Run after the first --import, then import again. Discover is a one-shot."""
import json, re, struct
from pathlib import Path

for p in sorted((Path(__file__).resolve().parents[2] / "runtime").glob("miner_*.glb")):
    b = p.read_bytes(); g = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); s = Path(f"{p}.import"); t = s.read_text()
    if '"settings/loop_mode"' in t: continue
    body = ", ".join(f'"{a["name"]}": {{"settings/loop_mode": {0 if a["name"] == "Discover" else 1}}}' for a in g["animations"])
    t, n = re.subn(r"^_subresources=.*$", lambda m: '_subresources={"animations": {' + body + "}}", t, count=1, flags=re.M); assert n == 1; s.write_text(t)
