"""v6: frames of Shivam's own screen recording of the InstaNodes app (Rohit: "compare with the original UI, make it accordingly").
    python -I -X utf8 work/screen_extract.py   -> film/screen/s#####.jpg (30 fps, 2240 px wide, private details blurred)
Blurred before anything else touches them: his email in the sidebar, the billing address, the Stripe test-mode chip and the
API key in the Node URL. Rects are in half-resolution (1680 px) coordinates, each with the recording time range it applies to."""
import subprocess
from pathlib import Path
import cv2
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).parent.parent
SRC = next(Path("E:/Videos/Shivam Pandya/Raw Data for Video").glob("Screen Recording*.mov"))
OUT = HERE / "film/screen"; OUT.mkdir(exist_ok=True)
W, H, FPS = 2240, 1218, 30
K = W / 1680
BLUR = [  # (x, y, w, h) at 1680 px, from, to (recording seconds)
    ((66, 636, 180, 28), 0, 99),        # email under his name in the sidebar
    ((330, 240, 300, 58), 8.9, 31.5),   # billing address
    ((1540, 840, 120, 60), 18, 31.5),   # Stripe test-mode chip
    ((1476, 494, 128, 34), 33.5, 99),   # API key in the Node URL
]
FF = imageio_ffmpeg.get_ffmpeg_exe()
p = subprocess.Popen([FF, "-loglevel", "error", "-i", str(SRC), "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos",
                      "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
n = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); t = n / FPS
    for (x, y, w, h), a, z in BLUR:
        if a <= t < z:
            x, y, w, h = [int(round(v * K)) for v in (x, y, w, h)]
            im[y:y + h, x:x + w] = cv2.GaussianBlur(im[y:y + h, x:x + w], (0, 0), 14)
    cv2.imwrite(str(OUT / f"s{n:05d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    n += 1
print(n, "frames ->", OUT)
