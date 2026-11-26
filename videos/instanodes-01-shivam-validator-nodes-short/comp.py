"""Vertical picture compositor: graded camera -> full frame (3% push) or eased top-inset (splits) -> graphics overlay.
    python -I -X utf8 comp.py final AUDIO.wav OUT.mp4     -> delivery (overlay frames from work/ovl/)
    python -I -X utf8 comp.py stills 2.0 20.0 ...         -> renders/stills/c#####.jpg + sheet (overlays from render.py stills)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
FPS, W, H = 30, 1080, 1920
INTRO, END, ST = TL["INTRO"], TL["END"], TL["SPLIT_T"]
CUT_END = TL["CUT_END"]
INK = (16, 13, 13)                       # #0D0D10 BGR
INSET = (0, 0, 1080, 1344)               # split: camera fills top 70%, full-bleed; the docked sheet covers the bottom 30%
R_IN = 0
GRADE = "curves=all='0/0 0.25/0.225 0.5/0.5 0.75/0.785 1/1',eq=saturation=0.98,vignette=angle=0.22:mode=forward"
PUSH = .03


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def smoothstep(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def eio(x):
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def split_k(t):
    for s in TL["splits"]:
        if s["in"] <= t < s["out"]:
            a = eio(clamp((t - s["in"]) / ST))
            b = eio(clamp((t - (s["out"] - ST)) / ST))
            return a * (1 - b)
    return 0.0


def shot_at(t):
    for f in TL["faces"]:
        if f["in"] <= t < f["out"]:
            return f
    return TL["faces"][0] if t < TL["faces"][0]["in"] else TL["faces"][-1]


_FACES = TL["faces"]
PUNCH = 0.0    # 2026-11-05: disabled per review. The alternating zoom read as a "transition" at each cut
               # (first felt right after "Run a validator yourself"). Cuts now play normal; the deliberate
               # tighter beats still come from the edl "M" framing, not this mechanical alternation.


def shot_zoom(sh):
    try:
        i = _FACES.index(sh)
    except ValueError:
        i = 0
    return 1.0 + PUNCH * (i % 2)


def geometry(t):
    k = split_k(t)
    x0, y0, w0, h0 = INSET
    dx, dy = round(x0 * k), round(y0 * k)
    dw, dh = round(W + (w0 - W) * k), round(H + (h0 - H) * k)
    sh = shot_at(t); b = sh["box"]
    fcx, fcy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    # 2026-11-05: locked static frame per shot (no push-in, no breathing) per review -- keep it simple.
    z = shot_zoom(sh)
    ch = H / z; cw = ch * dw / dh
    if cw > W:
        cw = W; ch = cw * dh / dw
    cx = clamp(fcx, cw / 2, W - cw / 2); cy = clamp(fcy, ch / 2, H - ch / 2)
    return (dx, dy, dw, dh), R_IN * k, (cx - cw / 2, cy - ch / 2, cw, ch), k


_masks = {}


def rmask(w, h, r):
    key = (w, h, round(r, 1))
    if key not in _masks:
        if len(_masks) > 64:
            _masks.clear()
        s = 4
        m = np.zeros((h * s, w * s), np.uint8)
        rr = int(r * s)
        if rr < 1:
            m[:] = 255
        else:
            cv2.rectangle(m, (rr, 0), (w * s - rr - 1, h * s - 1), 255, -1)
            cv2.rectangle(m, (0, rr), (w * s - 1, h * s - rr - 1), 255, -1)
            for cx, cy in ((rr, rr), (w * s - rr - 1, rr), (rr, h * s - rr - 1), (w * s - rr - 1, h * s - rr - 1)):
                cv2.circle(m, (cx, cy), rr, 255, -1, lineType=cv2.LINE_AA)
        _masks[key] = (cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]
    return _masks[key]


def cam_base(t, cam):
    """The camera layer (on the INK/black background), before the overlay is composited on top."""
    (dx, dy, dw, dh), r, (cx, cy, cw, ch), k = geometry(t)
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK if k > 0 else (0, 0, 0)
    if cam is not None:
        M = np.float32([[dw / cw, 0, -cx * dw / cw], [0, dh / ch, -cy * dh / ch]])
        win = cv2.warpAffine(cam, M, (dw, dh), flags=cv2.INTER_CUBIC if dw / cw > 1 else cv2.INTER_AREA,
                             borderMode=cv2.BORDER_REPLICATE)
        if dw == W and dh == H:
            out[:] = win
        else:
            m = rmask(dw, dh, r)
            reg = out[dy:dy + dh, dx:dx + dw].astype(np.float32)
            out[dy:dy + dh, dx:dx + dw] = (win * m + reg * (1 - m)).astype(np.uint8)
    if BLUR_BOARD:
        out = board_blur(out, t)                     # soften the whiteboard BEFORE the overlay goes on top
    return out


def face_comp(t):
    """The shot's face-box centre mapped into composed (final-frame) coordinates."""
    (dx, dy, dw, dh), r, (cx, cy, cw, ch), k = geometry(t)
    sh = shot_at(t); b = sh["box"]
    fcx, fcy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return np.float32([dx + (fcx - cx) * dw / cw, dy + (fcy - cy) * dh / ch])


def overlay_on(base, ovl):
    if ovl is not None and ovl.shape[2] == 3:
        return ovl.copy()
    if ovl is not None:
        a = ovl[..., 3:4].astype(np.float32) / 255
        return (ovl[..., :3] * a + base * (1 - a)).astype(np.uint8)
    return base


def compose(t, cam, ovl):
    return overlay_on(cam_base(t, cam), ovl)


def cam_index(t):
    ct = t - INTRO
    if ct < 0 or ct > CUT_END - 1 / FPS:
        return None
    return round(ct * FPS)


PLAN = json.load(open(HERE / "work/plan.json", encoding="utf8"))
SOFT = 5       # morph radius: a 2*SOFT-frame window (~0.33s) centred on every shot boundary

_GX, _GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
_SEG = None


def _seg_session():
    global _SEG
    if _SEG is None:
        from rembg import new_session
        _SEG = new_session("u2net_human_seg")
    return _SEG


def _mask(bgr):
    """Soft person alpha (0..1, HxWx1) via rembg human segmentation."""
    from rembg import remove
    m = np.asarray(remove(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), session=_seg_session(), only_mask=True))
    return (m.astype(np.float32) / 255)[..., None]


# --- Whiteboard blur (v9 variation) -------------------------------------------------
# Soften ONLY the whiteboard so the handwriting/digits aren't readable; Shivam stays sharp
# (person matte) and the overlay (logo/url/captions) lands on top of this -> stays sharp.
# Light blur: enough to cover the text, reads as a defocused board, not a heavy frost.
# Gated by env var so the no-blur v8 stays reproducible: WB_BLUR=0 disables it.
BLUR_BOARD = os.environ.get("WB_BLUR", "1") == "1"
BOARD_SIGMA = int(os.environ.get("BOARD_SIGMA", "16"))  # blur strength (light=16); raise to hide text more
_BOARD_LEFT  = (0.00, 0.33, 0.315, 0.86)            # standing shots: board on his left
_BOARD_UPPER = (0.00, 0.00, 1.000, 0.50)            # seated shots: board fills the upper background
CLIP_BOARD = {"1057": _BOARD_LEFT, "1058": _BOARD_LEFT, "1060": _BOARD_LEFT,
              "1062": _BOARD_UPPER, "1067": _BOARD_UPPER, "1069": _BOARD_UPPER}
# (clip 1075 = wood-slat wall, no board -> absent -> no blur)


def clip_at(t):
    ct = t - INTRO
    for p in PLAN:
        if p["cut_start"] <= ct < p["cut_end"]:
            return p["clip"]
    return None


def board_blur(out, t):
    roi = CLIP_BOARD.get(clip_at(t))
    if roi is None:
        return out
    x0, y0, x1, y1 = roi
    rm = np.zeros((H, W), np.float32)
    rm[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1.0
    rm = cv2.GaussianBlur(rm, (0, 0), 11)                       # feather ROI edge (seamless merge)
    pm = cv2.GaussianBlur(_mask(out)[..., 0], (0, 0), 2)       # person matte at his TRUE edge (no bite)
    w = (rm * (1.0 - pm))[..., None]
    bl = cv2.GaussianBlur(out, (0, 0), BOARD_SIGMA).astype(np.float32)
    return (out.astype(np.float32) * (1 - w) + bl * w).clip(0, 255).astype(np.uint8)


def _flow(a, b):
    """Dense optical flow a->b on greyscale (DIS medium: fast + robust for talking-head motion)."""
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setUseSpatialPropagation(True)
    return dis.calc(ga, gb, None)


def grab_idx(i):
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{i / FPS:.3f}", "-i", str(HERE / "renders/camera.mp4"),
                        "-frames:v", "1", "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3).copy() if len(r) >= W * H * 3 else None


def build_dissolves():
    """Per cut, pre-build the two composed camera layers (outgoing @ bi-1, incoming @ bi), dense optical flow
    both ways, and a PERSON mask covering both silhouettes. The transition morphs only Shivam (flow-warp) while
    the background is a plain crossfade underneath (never warped), so the room can't melt/wobble."""
    d = {}
    for p in PLAN[1:]:
        bi = round(p["cut_start"] * FPS)
        A, B = grab_idx(bi - 1), grab_idx(bi)
        if A is None or B is None:
            continue
        cA, cB = cam_base((bi - 1) / FPS, A), cam_base(bi / FPS, B)
        # union of both person silhouettes, dilated + feathered -> the region we morph (hides the person in bg)
        m = np.maximum(_mask(cA), _mask(cB))[..., 0]
        m = cv2.dilate((m > 0.3).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
        m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 12)[..., None]
        d[bi] = (cA, cB, _flow(cA, cB), _flow(cB, cA), m)
    return d


def morph_cam(ci, dissolves):
    """Person-locked optical-flow morph: Shivam's pixels are warped from one shot into the next (features move
    into place, no double-exposure), composited over a plain background crossfade that is never warped."""
    for bi, (A, B, fwd, bwd, M) in dissolves.items():
        if bi - SOFT <= ci < bi + SOFT:
            a = smoothstep((ci - (bi - SOFT) + 0.5) / (2 * SOFT))
            mAx = _GX - a * fwd[..., 0]; mAy = _GY - a * fwd[..., 1]
            mBx = _GX - (1 - a) * bwd[..., 0]; mBy = _GY - (1 - a) * bwd[..., 1]
            wA = cv2.remap(A, mAx, mAy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            wB = cv2.remap(B, mBx, mBy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            person = wA.astype(np.float32) * (1 - a) + wB.astype(np.float32) * a
            bg = A.astype(np.float32) * (1 - a) + B.astype(np.float32) * a   # static room, no warp
            res = bg * (1 - M) + person * M
            return np.clip(res, 0, 255).astype(np.uint8)
    return None


def cam_reader():
    p = subprocess.Popen([FF, "-loglevel", "error", "-i", str(HERE / "renders/camera.mp4"), "-vf", GRADE,
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield n, np.frombuffer(b, np.uint8).reshape(H, W, 3)
        n += 1


MORPH = False   # Rohit 2026-10-30: clean hard cuts only (morph/dissolve ghosted + stuttered). No blend at cuts.


def final(audio, dst):
    nfr = int(round(END * FPS))
    enc = subprocess.Popen([FF, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(audio), "-map", "0:v", "-map", "1:a", "-frames:v", str(nfr),
                            "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE)
    print("  clean hard cuts (no morph)..." if not MORPH else "  building optical-flow morph cuts...", flush=True)
    dissolves = build_dissolves() if MORPH else {}
    rd = cam_reader(); cur = next(rd, None); last = cur[1].copy() if cur else None
    for f in range(nfr):
        t = f / FPS
        ci = cam_index(t); cam = None
        if ci is not None:
            while cur is not None and cur[0] < ci:
                cur = next(rd, None)
            cam = cur[1] if cur is not None else last
            if cur is not None:
                last = cur[1]
        ovl = cv2.imread(str(HERE / f"work/ovl/{f:05d}.png"), cv2.IMREAD_UNCHANGED)
        base = morph_cam(ci, dissolves) if ci is not None else None
        if base is None:
            base = cam_base(t, cam)
        enc.stdin.write(overlay_on(base, ovl).tobytes())
        if f % 300 == 0:
            print(f"  {f}/{nfr}", flush=True)
    enc.stdin.close(); enc.wait()
    print("wrote", dst)


def grab(t):
    ci = cam_index(t)
    if ci is None:
        return None
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{ci / FPS:.3f}", "-i", str(HERE / "renders/camera.mp4"), "-frames:v", "1",
                        "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3) if len(r) >= W * H * 3 else None


def stills(times):
    out = HERE / "renders/stills"; ims = []
    for t in times:
        ovl = cv2.imread(str(out / f"t{int(round(t * 100)):05d}.png"), cv2.IMREAD_UNCHANGED)
        im = compose(t, grab(t), ovl)
        cv2.imwrite(str(out / f"c{int(round(t * 100)):05d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        sm = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA)
        cv2.putText(sm, f"{t:.1f}", (10, 625), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 255, 255), 2)
        ims.append(sm)
    cols = 6
    while len(ims) % cols:
        ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]
    cv2.imwrite(str(out / "sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("sheet", out / "sheet.jpg")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "final":
        final(sys.argv[2], sys.argv[3])
    elif mode == "stills":
        stills([float(x) for x in sys.argv[2:]])
