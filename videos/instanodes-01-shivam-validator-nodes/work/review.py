"""Review sheets from the delivered mp4: a scan every N s, and frame strips across transitions."""
import subprocess, sys, io
import imageio_ffmpeg
from PIL import Image, ImageDraw
FF = imageio_ffmpeg.get_ffmpeg_exe()
SRC = "renders/final.mp4"

def grab(t, w=480):
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{t:.3f}", "-i", SRC, "-frames:v", "1", "-vf", f"scale={w}:-1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")

def sheet(times, cols, out, w=480):
    ims = [grab(t, w) for t in times]; h = ims[0].height
    S = Image.new("RGB", (w * cols, h * (-(-len(ims) // cols))), "white")
    for i, (t, im) in enumerate(zip(times, ims)):
        ImageDraw.Draw(im).text((6, 4), f"{t:.2f}", fill=(255, 40, 40)); S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out, quality=86)

mode = sys.argv[1]
if mode == "scan":
    a, b, step = map(float, sys.argv[2:5]); ts = []; t = a
    while t < b: ts.append(t); t += step
    sheet(ts, 5, sys.argv[5], 384)
else:   # strip: start end n out
    a, b, n = float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
    sheet([a + (b - a) * i / (n - 1) for i in range(n)], n if n <= 6 else 6, sys.argv[5], 320)
