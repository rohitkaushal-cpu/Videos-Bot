"""Remove the cyan bullet dot in front of every pill label, frame by frame.

The dot is baked into the team's render, so it is painted over with the pill's
own fill colour. A blob counts as a pill dot only when it is a small round cyan
blob sitting on a plain (uniform) pill background; the cyan dot of the antier
logo's "i" sits on top of a letter stem, so its surround is not uniform and it
is left alone.

Usage:
  python dedot_video.py test  <in_dir> <out_dir>     # stills: writes before/after + report
  python dedot_video.py video <in.mp4> <out.mp4> <ffmpeg>
"""
import sys, os, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage

W, H = 1920, 1080


def cyan_mask(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R < 120) & (G > 105) & (G < 215) & (B > 160) & (B > R + 60) & (B >= G - 15)


def find_dots(a):
    """Return list of (y0, y1, x0, x1, fill) boxes to paint."""
    ai = a.astype(np.int16)
    m = cyan_mask(ai)
    # include soft anti-aliased edge so no cyan halo stays behind
    lbl, n = ndimage.label(m)
    if n == 0:
        return []
    out = []
    for i, sl in enumerate(ndimage.find_objects(lbl), start=1):
        ys, xs = sl
        h = ys.stop - ys.start
        w = xs.stop - xs.start
        if not (8 <= w <= 30 and 8 <= h <= 30 and 0.7 <= w / h <= 1.4):
            continue
        if xs.start < 40 or xs.stop > W - 40:  # pill dots never sit on the frame edge
            continue
        area = int((lbl[sl] == i).sum())
        fill_ratio = area / (w * h)          # a disc fills ~0.78 of its box
        if not (0.55 <= fill_ratio <= 0.95):
            continue
        pad = max(4, int(0.35 * max(w, h)))
        y0, y1 = max(0, ys.start - pad), min(H, ys.stop + pad)
        x0, x1 = max(0, xs.start - pad), min(W, xs.stop + pad)
        # ring just outside the padded box
        r = 4
        ry0, ry1, rx0, rx1 = max(0, y0 - r), min(H, y1 + r), max(0, x0 - r), min(W, x1 + r)
        ring = np.concatenate([
            ai[ry0:y0, rx0:rx1].reshape(-1, 3), ai[y1:ry1, rx0:rx1].reshape(-1, 3),
            ai[y0:y1, rx0:x0].reshape(-1, 3), ai[y0:y1, x1:rx1].reshape(-1, 3)])
        if len(ring) < 20:
            continue
        std = ring.std(axis=0).max()
        if std > 14:                          # surround not plain -> not a pill dot (e.g. logo "i")
            continue
        fill = np.median(ring, axis=0).astype(np.uint8)
        out.append((y0, y1, x0, x1, fill, float(std)))
    return out


def paint(a, boxes):
    for y0, y1, x0, x1, fill, _ in boxes:
        a[y0:y1, x0:x1] = fill
    return a


def test(in_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for f in sorted(os.listdir(in_dir)):
        if not f.endswith(".jpg"):
            continue
        a = np.asarray(Image.open(os.path.join(in_dir, f)).convert("RGB")).copy()
        boxes = find_dots(a)
        total += len(boxes)
        print(f, len(boxes), [(b[2], b[0], round(b[5], 1)) for b in boxes])
        Image.fromarray(paint(a, boxes)).save(os.path.join(out_dir, f), quality=92)
    print("total dots", total)


def video(src, dst, ff):
    dec = subprocess.Popen([ff, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", "30", "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
    n = hits = 0
    fs = W * H * 3
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs:
            break
        a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        boxes = find_dots(a)
        hits += bool(boxes)
        enc.stdin.write(paint(a, boxes).tobytes())
        n += 1
        if n % 600 == 0:
            print(f"{n} frames, {hits} with dots", flush=True)
    enc.stdin.close()
    enc.wait(); dec.wait()
    print(f"done: {n} frames, {hits} frames had dots painted")


if __name__ == "__main__":
    if sys.argv[1] == "test":
        test(sys.argv[2], sys.argv[3])
    else:
        video(sys.argv[2], sys.argv[3], sys.argv[4])
