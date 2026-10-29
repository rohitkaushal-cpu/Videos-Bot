"""v2 picture compositor: graded camera -> full frame or the split inset -> graphics overlay.
- Full frame: each shot creeps in 3% toward his face over its length (a slow push, never a jump).
- Split (timeline "splits"): the frame eases from full screen into a rounded inset on the left half (cubic in-out over
  SPLIT_T, the same curve the overlay uses for the product card), recentred on his face, over a flat ink field.
    python -I -X utf8 comp.py final AUDIO.wav OUT.mp4     -> the delivery file (frames from work/ovl/)
    python -I -X utf8 comp.py stills 12.0 40.5 ...        -> renders/stills/c#####.jpg + sheet.jpg (overlays from render.py stills)
    python -I -X utf8 comp.py layout                      -> work/layout.json (per-frame split k + inset rect + face box, for QA)
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
FPS, W, H = 30, 1920, 1080
INTRO, END, ST = TL["INTRO"], TL["END"], TL["SPLIT_T"]
CUT_END = TL["CUT_END"]
INK = (16, 13, 13)                       # #0D0D10 in BGR
INSET = (48, 48, 1066, 984)              # v3: 60/40 split (Rohit); the product card sits at x=1162, 710 wide
R_IN = 24
GRADE = "curves=all='0/0 0.25/0.22 0.5/0.5 0.75/0.79 1/1',eq=saturation=0.97,vignette=angle=0.3:mode=forward"
PUSH = .03


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def eio(x):
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def split_k(t):
    for s in TL["splits"]:
        if s["in"] <= t < s["out"]:
            a = eio(clamp((t - s["in"]) / ST))
            b = 0 if s.get("hard_out") else eio(clamp((t - (s["out"] - ST)) / ST))
            return a * (1 - b)
    return 0.0


def shot_at(t):
    for f in TL["faces"]:
        if f["in"] <= t < f["out"]:
            return f
    return TL["faces"][0] if t < TL["faces"][0]["in"] else TL["faces"][-1]


def geometry(t):
    """(dest rect x,y,w,h, radius, crop x,y,w,h in camera px, k) at film time t."""
    k = split_k(t)
    x0, y0, w0, h0 = INSET
    dx, dy = round(x0 * k), round(y0 * k)
    dw, dh = round(W + (w0 - W) * k), round(H + (h0 - H) * k)
    sh = shot_at(t); b = sh["box"]
    fcx, fcy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    z = 1 + PUSH * clamp((t - sh["in"]) / max(.5, sh["out"] - sh["in"]))
    ch = H / z; cw = ch * dw / dh
    if cw > W:
        cw = W; ch = cw * dh / dw
    cx = clamp(fcx, cw / 2, W - cw / 2); cy = clamp(fcy + 40, ch / 2, H - ch / 2)
    return (dx, dy, dw, dh), R_IN * k, (cx - cw / 2, cy - ch / 2, cw, ch), k


_masks = {}


def rmask(w, h, r):
    key = (w, h, round(r, 1))
    if key not in _masks:
        if len(_masks) > 64:
            _masks.clear()
        s = 4                                                     # supersampled corners, antialiased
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


def compose(t, cam, ovl):
    """cam: graded BGR camera frame (or None), ovl: BGRA overlay -> BGR output frame."""
    (dx, dy, dw, dh), r, (cx, cy, cw, ch), k = geometry(t)
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK if k > 0 else (0, 0, 0)
    if cam is not None:
        M = np.float32([[dw / cw, 0, -cx * dw / cw], [0, dh / ch, -cy * dh / ch]])     # sub-pixel crop + scale
        win = cv2.warpAffine(cam, M, (dw, dh), flags=cv2.INTER_CUBIC if dw / cw > 1 else cv2.INTER_AREA,
                             borderMode=cv2.BORDER_REPLICATE)
        if r < .5 and dw == W:
            out[:] = win
        else:
            m = rmask(dw, dh, r)
            reg = out[dy:dy + dh, dx:dx + dw].astype(np.float32)
            out[dy:dy + dh, dx:dx + dw] = (win * m + reg * (1 - m)).astype(np.uint8)
    if ovl is not None and ovl.shape[2] == 3:                    # Chrome writes fully opaque frames as RGB
        return ovl.copy()
    if ovl is not None:
        a = ovl[..., 3:4].astype(np.float32) / 255
        out = (ovl[..., :3] * a + out * (1 - a)).astype(np.uint8)
    return out


def cam_index(t):
    """Camera frame for film time t: held on the first frame under the intro dissolve, none on the end card."""
    ct = t - INTRO
    if ct < -SHOW or ct > CUT_END - 1 / FPS:
        return None
    return round(warp(ct) * FPS)                                  # negative = the preroll (real footage before his first word)


SHOW = .6                                                         # camera seen from 0.6 s before his first word (under the tile cut)
PRE = .8                                                          # source pulled from before the take (warp reaches back 0.8 s)


def warp(ct):
    """v5 (Rohit: "03 to 04 sec Shivam opens the mouth too long"): his first word is a long open "I'm" in every take.
    Source -0.1..0.5 s (the open vowel) plays 1.5x in film 0.1..0.5; the closed-mouth preroll before it plays at 1x.
    Nothing is frozen and every cue after 0.5 s keeps its time. final.py applies the same map to the voice."""
    if ct < .1:
        return ct - .2
    if ct < .5:
        return -.1 + (ct - .1) * 1.5
    return ct


def make_preroll():
    """The 0.6 s of source just before the first take, same framing and tone map as edit.py -> renders/preroll.mp4."""
    E = json.load(open(HERE / "edl.json")); tk = E["takes"][0]; fr = E["framing"][tk["shots"][0][1]]
    TONE = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
            "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    vf = f"crop={fr['w']}:{fr['h']}:{fr['x']}:{fr['y']},{TONE},scale=1920:1080:flags=lanczos,fps={FPS},setsar=1"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{tk['in'] - PRE:.3f}", "-i", E["clips"][tk["clip"]]["front"],
                    "-frames:v", str(round(PRE * FPS)), "-an", "-vf", vf, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                    str(HERE / "renders/preroll.mp4")], check=True)


def preroll_frames():
    if not (HERE / "renders/preroll.mp4").exists():
        make_preroll()
    r = subprocess.run([FF, "-loglevel", "error", "-i", str(HERE / "renders/preroll.mp4"), "-vf", GRADE, "-f", "rawvideo",
                        "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    n = len(r) // (W * H * 3)
    return [np.frombuffer(r[i * W * H * 3:(i + 1) * W * H * 3], np.uint8).reshape(H, W, 3) for i in range(n)]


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


def final(audio, dst):
    nfr = int(round(END * FPS))
    enc = subprocess.Popen([FF, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(audio), "-map", "0:v", "-map", "1:a", "-frames:v", str(nfr),
                            "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE)
    rd = cam_reader(); cur = next(rd); first = cur[1].copy(); last = first
    pre = preroll_frames()
    for f in range(nfr):
        t = f / FPS
        ci = cam_index(t); cam = None
        if ci is not None and ci < 0:
            cam = pre[max(0, len(pre) + ci)]
        elif ci is not None:
            while cur is not None and cur[0] < ci:
                cur = next(rd, None)
            cam = cur[1] if cur is not None else last
            if cur is not None:
                last = cur[1]
        ovl = cv2.imread(str(HERE / f"work/ovl/{f:05d}.png"), cv2.IMREAD_UNCHANGED)
        enc.stdin.write(compose(t, cam, ovl).tobytes())
        if f % 300 == 0:
            print(f"  {f}/{nfr}", flush=True)
    enc.stdin.close(); enc.wait()
    json.dump([cam_index(f / FPS) for f in range(nfr)], open(HERE / "work/camlog.json", "w"))     # for the camera_live test
    print("wrote", dst)


def grab(t):
    ci = cam_index(t)
    if ci is None:
        return None
    if ci < 0:
        pre = preroll_frames(); return pre[max(0, len(pre) + ci)]
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{ci / FPS:.3f}", "-i", str(HERE / "renders/camera.mp4"), "-frames:v", "1",
                        "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3)


def stills(times):
    out = HERE / "renders/stills"; ims = []
    for t in times:
        ovl = cv2.imread(str(out / f"t{int(round(t * 100)):05d}.png"), cv2.IMREAD_UNCHANGED)
        im = compose(t, grab(t), ovl)
        cv2.imwrite(str(out / f"c{int(round(t * 100)):05d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        sm = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)
        cv2.putText(sm, f"{t:.2f}", (10, 350), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 255, 255), 2)
        ims.append(sm)
    cols = 4
    while len(ims) % cols:
        ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]
    cv2.imwrite(str(out / "sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("sheet", out / "sheet.jpg")


def layout():
    rows = []
    for f in range(int(round(END * FPS))):
        t = f / FPS
        (dx, dy, dw, dh), r, (cx, cy, cw, ch), k = geometry(t)
        b = shot_at(t)["box"]
        sx, sy = dw / cw, dh / ch                                 # his face box in output pixels
        fb = [dx + (b[0] - cx) * sx, dy + (b[1] - cy) * sy, dx + (b[2] - cx) * sx, dy + (b[3] - cy) * sy]
        rows.append({"f": f, "k": round(k, 4), "cam": cam_index(t) is not None, "inset": [dx, dy, dw, dh], "face": [round(v) for v in fb]})
    json.dump(rows, open(HERE / "work/layout.json", "w"))
    print("wrote work/layout.json", len(rows))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "final":
        final(sys.argv[2], sys.argv[3])
    elif mode == "stills":
        stills([float(x) for x in sys.argv[2:]])
    elif mode == "camlog":                                       # which camera frame each output frame shows (for QA)
        json.dump([cam_index(f / FPS) for f in range(int(round(END * FPS)))], open(HERE / "work/camlog.json", "w"))
        print("wrote work/camlog.json")
    elif mode == "preroll":
        make_preroll()
    elif mode == "layout":
        layout()
