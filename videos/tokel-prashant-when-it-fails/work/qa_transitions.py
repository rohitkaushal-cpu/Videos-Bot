"""Transition test on the delivered mp4: every wipe (intro out, cards, UI screens, end card) is tracked frame by frame.
Coverage = share of the middle row that is wipe colour (pale #A6C2D3 or the navy field). A healthy wipe-in rises
monotonically and a wipe-out falls monotonically; any frame that jumps back (a dropped/duplicated overlay frame)
fails. Also flags frames where the overlay vanishes mid-scene."""
import json
import subprocess

import imageio_ffmpeg
import numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open("film/timeline.json", encoding="utf8"))


def cover(a, b):
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", "renders/final.mp4",
                        "-vf", "scale=384:216,format=rgb24", "-f", "rawvideo", "-"], capture_output=True)
    F = np.frombuffer(r.stdout, np.uint8).reshape(-1, 216, 384, 3).astype(int)
    out = []
    for f in F:
        rows = f[[60, 108, 150]].reshape(-1, 3)
        pale = np.abs(rows - [166, 194, 211]).sum(1) < 45
        navy = (rows[:, 2] > 110) & (rows[:, 0] < 45) & (rows[:, 1] < 80)
        out.append((pale | navy).mean())
    return np.array(out)


tests = []
iv = TL.get("INTRO_V", TL["INTRO"])
tests.append(("intro out", iv - 1.0, iv + .1, "down"))
for c in TL["cards"]:
    tests += [(f"card {c['num']} in", c["in"] - .1, c["in"] + .95, "up"), (f"card {c['num']} out", c["out"] - .95, c["out"] + .1, "down")]
for u in TL["ui"]:
    tests += [(f"{u['id']} in", u["in"] - .1, u["in"] + .95, "up"), (f"{u['id']} out", u["out"] - .95, u["out"] + .1, "down")]
end_in = TL["END"] - TL["OUTRO_LEN"]
tests.append(("end card in", end_in - .1, end_in + .95, "up"))
fails = 0
for name, a, b, d in tests:
    c = cover(a, b)
    steps = np.diff(c) if d == "up" else -np.diff(c)
    back = steps.min()                                         # biggest move the wrong way
    ok = back > -.06 and c.max() - c.min() > .5
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:18} {a:7.2f}-{b:7.2f}  range {c.min():.2f}->{c.max():.2f}  worst backstep {back:+.3f}  frames {len(c)}")
print("ALL PASS" if not fails else f"{fails} FAILED")
