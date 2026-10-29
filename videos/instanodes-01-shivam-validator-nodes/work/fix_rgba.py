"""Make every overlay frame RGBA: Chrome writes fully opaque frames as RGB, and a format switch mid-sequence makes
ffmpeg re-initialise the overlay filter, which drops/duplicates frames at every full-screen transition."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
fs = sorted(Path("work/ovl").glob("*.png"))
def fix(f):
    im = Image.open(f)
    if im.mode != "RGBA":
        im.convert("RGBA").save(f, compress_level=1); return 1
    return 0
with ThreadPoolExecutor(8) as ex: n = sum(ex.map(fix, fs))
print(f"{n} of {len(fs)} frames converted to RGBA")
