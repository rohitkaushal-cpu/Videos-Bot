"""Insert new lines into a paper reel, keeping cached voice clips and story.js line indices in step.

python insert_lines.py <folder> <new_rows.json>
new_rows.json: [[new_index, row], ...] where new_index is the index in the final list (ascending).
"""
import json, pathlib, re, sys
d = pathlib.Path(__file__).parent.parent / sys.argv[1]
L = json.load(open(d / "lines.json", encoding="utf-8")); ins = json.load(open(sys.argv[2], encoding="utf-8"))
new, old_to_new, oi = [], {}, 0
pending = {i: r for i, r in ins}
total = len(L) + len(ins)
for ni in range(total):
    if ni in pending: new.append(pending[ni])
    else: old_to_new[oi] = ni; new.append(L[oi]); oi += 1
assert oi == len(L)
# cached clips: rename high to low index first via temp names
cl = d / "cl"
for o in old_to_new:
    p = cl / f"line_{o:02d}.npy"
    if p.exists(): p.rename(cl / f"tmp_{o:02d}.npy")
for o, n in old_to_new.items():
    p = cl / f"tmp_{o:02d}.npy"
    if p.exists(): p.rename(cl / f"line_{n:02d}.npy")
s = (d / "story.js").read_text(encoding="utf-8")
s = re.sub(r"(wordAt\(|LINES\[)(\d+)", lambda m: m.group(1) + str(old_to_new[int(m.group(2))]), s)
(d / "story.js").write_text(s, encoding="utf-8")
json.dump(new, open(d / "lines.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
for f in ("words.json", "voice.mp3"):
    (d / f).unlink(missing_ok=True)
print(sys.argv[1], "lines", len(new), "map", old_to_new)
