"""Tile review stills into one contact sheet: python sheet.py out.jpg 2 4.5 7 ..."""
import pathlib, sys
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).parent
out, ts = sys.argv[1], sys.argv[2:]
w, h, cols = 360, 640, min(4, len(ts))
rows = -(-len(ts) // cols)
S = Image.new("RGB", (cols * w, rows * h), "black")
for i, t in enumerate(ts):
    im = Image.open(HERE / "review" / f"still_{t}.jpg").resize((w, h), Image.LANCZOS)
    S.paste(im, ((i % cols) * w, (i // cols) * h))
    ImageDraw.Draw(S).text(((i % cols) * w + 8, (i // cols) * h + 6), t, fill="yellow")
S.save(HERE / "review" / out, quality=88)
