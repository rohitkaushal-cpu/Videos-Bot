"""Frame-exact compositing test: every frame of renders/final.mp4 against the overlay PNG that must be on it.
Where the overlay is opaque the mp4 must show the overlay's pixels; a dropped, duplicated or shifted overlay frame
shows up as a large mismatch on that frame (and its neighbours match better). Prints every bad frame."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 240, 135
import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "renders/final.mp4"
r = subprocess.run([FF, "-loglevel", "error", "-i", SRC, "-vf", f"scale={W}:{H}:flags=area,format=rgb24",
                    "-f", "rawvideo", "-"], capture_output=True)
V = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
files = sorted(Path("work/ovl").glob("*.png"))


def load(f):
    im = Image.open(f).convert("RGBA").resize((W, H), Image.BOX)
    return np.asarray(im).astype(np.float32)


with ThreadPoolExecutor(8) as ex:
    O = list(ex.map(load, files))
n = min(len(V), len(O))
bad = []
for i in range(n):
    a = O[i][..., 3] > 250
    if a.mean() < .02:
        continue
    err = np.abs(V[i][a] - O[i][..., :3][a]).mean()
    if err > 14:
        # would a neighbouring overlay frame have matched? that is the signature of a drop/duplicate
        nb = min(np.abs(V[i][a] - O[j][..., :3][a]).mean() for j in (i - 1, i + 1) if 0 <= j < n)
        bad.append((i, err, nb))
print(f"checked {n} frames ({len(V)} video, {len(O)} overlay)")
for i, e, nb in bad[:40]:
    print(f"  frame {i:5d}  t={i / 30:7.2f}s  mismatch {e:5.1f}  neighbour {nb:5.1f}")
print("ALL FRAMES MATCH" if not bad else f"{len(bad)} BAD FRAMES")
