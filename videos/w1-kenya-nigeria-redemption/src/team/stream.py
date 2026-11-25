"""Frame pipeline with look-ahead so capsules that fade or cross-dissolve get the same change, faded.

For every capsule (tracked across frames) we find the frame where it is fully visible and record
D = processed - raw around it. While the capsule fades (or is not detected because it is faint),
we add alpha * D to the frame, where alpha is how visible the old capsule is in that frame.
A dissolve is a linear blend, so this gives exactly "new box, dissolving like the old one did".

Usage:
  python stream.py <in.mp4> <out.mp4> <ffmpeg> <ref.jpg> <f0> <f1>
"""
import os
import sys
import subprocess
from collections import deque
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clean_video as cv                    # noqa: E402
import capsules as cp                       # noqa: E402
from dedot_video import find_dots, paint, W, H   # noqa: E402

FPS = 30
LOOK = 24          # frames of look-ahead / look-back for fades
PAD = 30           # extra frames read before/after a chunk so fades at chunk edges are known


class Track:
    def __init__(self, cx, cy, n):
        self.cx, self.cy, self.first, self.last = cx, cy, n, n
        self.refc = None
        self.D = None            # processed - raw, float32, region R
        self.P = None            # raw patch at the reference frame
        self.B = None            # background estimate at the reference frame
        self.m = None            # capsule body inside R
        self.R = None            # (y0, y1, x0, x1)
        self.lw = None           # label width: one track per text
        self.scale = None
        self.anchor = None
        self.fill = None
        self.tm = None           # label pixels inside R
        self.pos = {}            # frame -> detected centre
        self.fill0 = None        # capsule colour when first seen
        self.cpos = {}           # frame -> detection contrast
        self.rc = None           # centre at the reference frame
        self.geom = None         # final box (x0, y0, w, h, label_x, mode) at the reference frame


TRACKS = []


def _find(cx, cy, n, near=45, gap=8, lw=None, fill=None):
    best, bd = None, 1e9
    for t in TRACKS:
        if n - t.last > gap or t.first - n > gap:
            continue
        if fill is not None and t.fill0 is not None and np.abs(fill.astype(np.float32) - t.fill0).max() > 70:
            continue
        if lw is not None and t.lw is not None and abs(lw - t.lw) > 0.15 * t.lw + 6:
            continue
        d = abs(t.cx - cx) + abs(t.cy - cy)
        if d < near and d < bd:
            best, bd = t, d
    return best


def _bg_fill(img, mask):
    """Column-wise fill of mask from the pixels just above/below (same as the capsule erase)."""
    out = img.copy()
    hh = img.shape[0]
    for x in np.where(mask.any(0))[0]:
        ys = np.where(mask[:, x])[0]
        t0, t1 = ys.min(), ys.max()
        a0 = img[max(0, t0 - 4):max(1, t0 - 1), x].mean(0) if t0 >= 2 else None
        a1 = img[min(hh - 1, t1 + 2):min(hh, t1 + 5), x].mean(0) if t1 <= hh - 3 else None
        if a0 is None and a1 is None:
            continue
        a0 = a1 if a0 is None else a0
        a1 = a0 if a1 is None else a1
        tt = np.linspace(0, 1, t1 - t0 + 1)[:, None]
        out[t0:t1 + 1, x] = a0 * (1 - tt) + a1 * tt
    return out


def analyse(raw, n):
    painted = raw.copy()
    boxes = find_dots(painted)
    painted = paint(painted, boxes)
    need = []
    for b in boxes:
        i = cp.pill_info(painted, b)
        if i is None:
            continue
        cx, cy = (i["pl"] + i["pr"]) / 2, (i["pt"] + i["pb"]) / 2
        t = _find(cx, cy, n, lw=i["lw"], fill=i["fill"])
        if t is None:
            # a faint / partly detected label of an existing capsule: same place, same frame span
            u = _find(cx, cy, n, near=30)
            if u is not None and u.lw is not None and i["lw"] < u.lw and i["contrast"] < 0.85 * (u.refc or 1e9):
                t = u
        if t is None:
            t = Track(cx, cy, n)
            t.lw = i["lw"]
            t.fill0 = i["fill"].astype(np.float32)
            TRACKS.append(t)
        t.cx, t.cy = cx, cy
        t.pos[n] = (cx, cy)
        t.cpos[n] = i["contrast"]
        t.first, t.last = min(t.first, n), max(t.last, n)
        if t.refc is None or i["contrast"] > t.refc * 1.05:
            t.refc = i["contrast"]
            need.append((t, i))
    if need:
        cp.FRAME[0] = None
        saved, saved_d = cp.WEAK[0], cp.DECIDE[0]
        cp.WEAK[0], cp.DECIDE[0] = None, None
        proc, _, _ = cv.process(raw.copy(), n / FPS)
        cp.WEAK[0], cp.DECIDE[0] = saved, saved_d
        last = list(cp.LAST)
        for t, i in need:
            # the label's size group and alignment are fixed here, on its most visible frame
            for j in last:
                if abs((j["pl"] + j["pr"]) / 2 - (i["pl"] + i["pr"]) / 2) < 10 and abs((j["pt"] + j["pb"]) / 2 - (i["pt"] + i["pb"]) / 2) < 10:
                    if t.scale is None:
                        t.scale = j["scale"]
                    t.anchor = j.get("anchor", t.anchor)
                    if j.get("geom_out") is not None:
                        t.geom = j["geom_out"]
            t.fill = i["fill"].astype(np.float32)
            t.rc = ((i["pl"] + i["pr"]) / 2, (i["pt"] + i["pb"]) / 2)
            y0, y1 = max(0, i["pt"] - 45), min(H, i["pb"] + 50)
            x0, x1 = max(0, i["pl"] - 60), min(W, i["pr"] + 60)
            t.R = (y0, y1, x0, x1)
            rawp = raw[y0:y1, x0:x1].astype(np.float32)
            t.D = proc[y0:y1, x0:x1].astype(np.float32) - rawp
            t.P = rawp
            wy0, wy1, wx0, wx1 = i["win"]
            m = np.zeros((y1 - y0, x1 - x0), bool)
            by, bx = np.where(i["body"])
            by, bx = by + wy0 - y0, bx + wx0 - x0
            ok = (by >= 0) & (by < m.shape[0]) & (bx >= 0) & (bx < m.shape[1])
            m[by[ok], bx[ok]] = True
            t.m = m
            t.B = _bg_fill(rawp, ndimage.binary_dilation(m, iterations=6))
            tm = np.zeros_like(m)
            ty, tx = np.where(i["text"])
            ty, tx = ty + wy0 - y0, tx + wx0 - x0
            ok = (ty >= 0) & (ty < m.shape[0]) & (tx >= 0) & (tx < m.shape[1])
            tm[ty[ok], tx[ok]] = True
            t.tm = tm


def _track_of(i, n):
    cx, cy = (i["pl"] + i["pr"]) / 2, (i["pt"] + i["pb"]) / 2
    t = _find(cx, cy, n, gap=LOOK, lw=i["lw"])
    if t is None:
        # label still typing in (narrower than its final text): same capsule, found by place
        best, bd = None, 1e9
        for u in TRACKS:
            if u.lw is None or i["lw"] >= u.lw or not (u.first - LOOK <= n <= u.last + LOOK):
                continue
            d = abs(u.cy - cy) + max(0.0, abs(u.cx - cx) - u.lw / 2)
            if d < 40 and d < bd:
                best, bd = u, d
        t = best
    return t


def _siblings(t, n):
    """Other labels in the same place (text swapped inside one capsule) active around frame n."""
    return [u for u in TRACKS if u is not t and abs(u.cx - t.cx) + abs(u.cy - t.cy) < 60
            and u.lw is not None and t.lw is not None and abs(u.lw - t.lw) > 0.15 * t.lw + 6
            and any(k in u.pos for k in range(n - 3, n + 4))]


def _static(t, m):
    if t.rc is None:
        return False
    near = [t.pos[k] for k in range(m - 6, m + 7) if k in t.pos]
    return all(abs(x - t.rc[0]) + abs(y - t.rc[1]) <= 6 for x, y in near)


def _templ(i, n):
    """A detected capsule that holds still and has a recorded template: handled by the template."""
    cx, cy = (i["pl"] + i["pr"]) / 2, (i["pt"] + i["pb"]) / 2
    for t in TRACKS:
        if t.D is None or not (t.first - LOOK <= n <= t.last + LOOK):
            continue
        y0, y1, x0, x1 = t.R
        if x0 <= cx <= x1 and y0 <= cy <= y1 and _static(t, n):
            return t
    return None


def _weak(i):
    n = cp.FRAME[0] if cp.FRAME[0] is not None else 0
    return _templ(i, n) is not None


def _decide(i):
    n = cp.FRAME[0] if cp.FRAME[0] is not None else 0
    t = _track_of(i, n)
    if t is None:
        return None
    return dict(scale=t.scale, anchor=t.anchor, geom=t.geom)


def _apply_templates(a, raw, m, drawn):
    act = []
    for t in TRACKS:
        if t.D is None or not (t.first - LOOK <= m <= t.last + LOOK) or not _static(t, m):
            continue
        y0, y1, x0, x1 = t.R
        if any(x0 - 40 <= x <= x1 + 40 and y0 - 40 <= y <= y1 + 40 for x, y in drawn):
            continue                                   # a moving capsule is drawn here this frame
        act.append(t)
    # group templates that overlap (labels cross-fading in one place)
    groups = []
    for t in act:
        for g in groups:
            if any(not (t.R[1] < u.R[0] or u.R[1] < t.R[0] or t.R[3] < u.R[2] or u.R[3] < t.R[2]) for u in g):
                g.append(t)
                break
        else:
            groups.append([t])
    def same_label(t, u):
        return (t.lw is not None and u.lw is not None and abs(t.lw - u.lw) <= 0.15 * max(t.lw, u.lw) + 6
                and t.fill0 is not None and u.fill0 is not None and np.abs(t.fill0 - u.fill0).max() <= 70)

    for gi, g in enumerate(groups):
        keep = []
        for t in sorted(g, key=lambda t: -(t.refc or 0)):
            if not any(same_label(t, u) for u in keep):
                keep.append(t)
        groups[gi] = keep
    for g in groups:
        strong = [t for t in g if m in t.cpos and t.refc and t.cpos[m] >= 0.85 * t.refc]
        if strong:
            t = max(strong, key=lambda t: t.cpos[m])
            y0, y1, x0, x1 = t.R
            reg = raw[y0:y1, x0:x1].astype(np.float32) + t.D
            a[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)
            continue
        Y0 = min(t.R[0] for t in g); Y1 = max(t.R[1] for t in g)
        X0 = min(t.R[2] for t in g); X1 = max(t.R[3] for t in g)
        F = raw[Y0:Y1, X0:X1].astype(np.float32)
        LF = cv.lum(F)
        Bu = None
        cols, sel = [], np.zeros(F.shape[:2], bool)
        for t in g:
            y0, y1, x0, x1 = t.R
            Pf = np.zeros_like(LF); Bf = np.zeros_like(LF); mk = np.zeros(F.shape[:2], bool)
            Pf[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = cv.lum(t.P)
            Bf[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = cv.lum(t.B)
            mk[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = t.m
            if Bu is None:
                Bu = Bf.copy(); Bu[Bf == 0] = LF[Bf == 0]
            cols.append((Pf, mk))
            sel |= mk & (np.abs(Pf - Bf) > 25)
        if sel.sum() < 50:
            continue
        y = (LF - Bu)[sel]
        A = np.stack([np.where(mk, Pf - Bu, 0)[sel] for Pf, mk in cols], 1)
        coef, *_ = np.linalg.lstsq(A, y, rcond=None)
        coef = np.clip(coef, 0, 1)
        coef = np.where(coef >= 0.9, 1.0, coef)
        if coef.max() < 0.04:
            continue
        res = y - A @ coef
        r2 = 1.0 - float((res ** 2).sum()) / max(float((y ** 2).sum()), 1e-3)
        if r2 < 0.7:
            continue                                   # something else is there (another scene)
        acc = a[Y0:Y1, X0:X1].astype(np.float32)
        rawu = raw[Y0:Y1, X0:X1].astype(np.float32)
        for t in g:                                    # templates were recorded against the untouched frame
            y0, y1, x0, x1 = t.R
            acc[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = rawu[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
        for t, al in zip(g, coef):
            if al < 0.02:
                continue
            y0, y1, x0, x1 = t.R
            acc[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] += al * t.D
        a[Y0:Y1, X0:X1] = np.clip(acc, 0, 255).astype(np.uint8)


def render(raw, m):
    cp.WEAK[0], cp.DECIDE[0] = _weak, _decide
    a, _, _ = cv.process(raw.copy(), m / FPS)
    cp.WEAK[0], cp.DECIDE[0] = None, None
    drawn = list(cp.RENDERED)
    if m / FPS < cv.END_T0:
        _apply_templates(a, raw, m, drawn)
    return a


def run(src, dst, ff, ref_jpg, f0, f1, total):
    cv._init_ref(np.asarray(Image.open(ref_jpg).convert("RGB")).copy())
    r0, r1 = max(0, f0 - PAD), min(total, f1 + PAD)
    dec = subprocess.Popen([ff, "-v", "error", "-i", src, "-vf", f"select='between(n\\,{r0}\\,{r1 - 1})'",
                            "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                            "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    buf = deque()
    n = r0
    fs = W * H * 3
    written = 0

    def flush_one():
        nonlocal written
        m, raw = buf.popleft()
        if f0 <= m < f1:
            enc.stdin.write(render(raw, m).tobytes())
            written += 1

    while True:
        b = dec.stdout.read(fs)
        if len(b) < fs:
            break
        raw = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        analyse(raw, n)
        buf.append((n, raw))
        if len(buf) > LOOK:
            flush_one()
        n += 1
        if n % 300 == 0:
            print(f"frame {n}", flush=True)
    while buf:
        flush_one()
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"done: {written} frames ({f0}-{f1})")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]))
