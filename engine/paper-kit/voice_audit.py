"""After the voice is made: show, for every line whose match score stayed low, what was meant to be said
next to what the recogniser heard, so a human (or Claude) can tell a real slip from a number-format mismatch
("2017" in the caption vs "दो हज़ार सत्रह" heard).

python voice_audit.py <folder> [threshold=0.85]
"""
import io
import json
import pathlib
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
d = pathlib.Path(__file__).parent.parent / sys.argv[1]
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.85
L = json.load(open(d / "lines.json", encoding="utf-8"))
final = {}
for f in ("voice.log", "voice_redo.log", "voice_redo2.log"):
    p = d / f
    if not p.exists(): continue
    for raw in p.read_bytes().decode("utf-16" if p.read_bytes()[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "replace").splitlines():
        m = re.match(r"^\s*(\d+) match (\d\.\d+) clarity (-?\d\.\d+)\s+.*?\|\s+(.*)$", raw)
        if m: final[int(m.group(1))] = (float(m.group(2)), float(m.group(3)), m.group(4).strip())
weak = [i for i in sorted(final) if final[i][0] < thr]
print(sys.argv[1], f"{len(final)}/{len(L)} lines scored; weak (<{thr}): {weak or 'none'}")
for i in weak:
    print(f"  L{i} match {final[i][0]:.2f}\n     meant: {L[i][1]}\n     heard: {final[i][2]}")
