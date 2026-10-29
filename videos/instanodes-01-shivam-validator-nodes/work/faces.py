"""Face box per shot of renders/camera.mp4 (film px, 1920x1080), so graphics and split crops can keep clear of his face.
    python -I -X utf8 work/faces.py   -> work/faces.json  [{shot, t0, t1, framing, box:[x0,y0,x1,y1]}]"""
import json, subprocess
from pathlib import Path
import cv2, numpy as np, imageio_ffmpeg
HERE = Path(__file__).parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
plan = json.load(open(HERE / "work/plan.json"))
det = cv2.FaceDetectorYN.create(str(HERE / "work/models/yunet.onnx"), "", (960, 540), 0.7)
def grab(t):
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", str(HERE / "renders/camera.mp4"), "-frames:v", "1",
                          "-vf", "scale=960:540", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(540, 960, 3)
out, t = [], 0
for i, s in enumerate(plan):
    t0, t1 = t / 30, (t + s["n"]) / 30; t += s["n"]
    boxes = []
    for k in np.linspace(t0 + .1, max(t0 + .1, t1 - .1), max(2, int((t1 - t0) / .7))):
        g = grab(k); _, f = det.detect(g)
        if f is not None and len(f): x, y, w, h = (max(f, key=lambda r: r[2] * r[3])[:4] * 2); boxes.append([x, y, x + w, y + h])
    b = np.median(np.array(boxes), 0).astype(int).tolist() if boxes else None
    out.append({"shot": i, "t0": round(t0, 3), "t1": round(t1, 3), "framing": s["framing"], "box": b, "n": len(boxes)})
    print(i, s["framing"], round(t0, 2), round(t1, 2), b, len(boxes))
json.dump(out, open(HERE / "work/faces.json", "w"), indent=1)
