"""Storyboard v9 stills: one 960x540 still per beat from the delivered v9 render, plus panels.json (timecode, shot,
spoken words) for the Figma board. The Figma frame is built with use_figma and the stills are uploaded into its Still frames.
    python -I -X utf8 work/storyboard_v9.py   -> work/sb9/p01.jpg ..., work/sb9/panels.json"""
import json, subprocess
from pathlib import Path
import imageio_ffmpeg

HERE = Path(__file__).parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
PLAN = json.load(open(HERE / "work/plan.json", encoding="utf8"))
MP4 = HERE / "renders/final.mp4"
OUT = HERE / "work/sb9"; OUT.mkdir(exist_ok=True)
FPS = 30
SHOT = {"M": "Camera · medium", "C": "Camera · close", "S": "Side angle"}

# camera shots on the film clock: the cut starts at INTRO_V
shots, t = [], TL["INTRO_V"]
for p in PLAN:
    shots.append((t, t + p["n"] / FPS, p["framing"])); t += p["n"] / FPS


def shot_at(x):
    return next((SHOT[f] for a, b, f in shots if a <= x < b), "Camera")


def spoken(a, b):
    return " ".join(c[2] for c in TL["subs"] if (c[0] + c[1]) / 2 >= a and (c[0] + c[1]) / 2 < b)


def tc(x):
    return f"{int(x // 60)}:{int(x % 60):02d}"


sp, cd, st, cl = TL["splits"], TL["cards"], TL["statements"], TL["close"]
endIn = TL["END"] - TL["OUTRO_LEN"]
# (still time, range start, range end, kind or None for the camera shot)
B = [
    (1.2, 0, 1.45, "Intro · mark"),
    (2.95, 1.45, TL["INTRO"], "Intro · lockup"),
    (5.6, TL["INTRO"], st[0]["in"], None),
    (10.4, st[0]["in"], cl["items"][0][1], None),
    (18.2, cl["items"][0][1], cd[0]["in"], None),
    (21.6, cd[0]["in"], cd[0]["out"], "Card 01"),
    (25.4, cd[0]["out"], st[2]["in"], None),
    (28.2, st[2]["in"], st[3]["in"], None),
    (31.6, st[3]["in"], sp[0]["in"], None),
    (37.5, sp[0]["in"], sp[0]["out"], "UI · One-Click Nodes"),
    (47.2, sp[0]["out"], TL["ui"][1]["in"], "UI · Checkout"),
    (53.4, TL["ui"][1]["in"], sp[1]["out"], "UI · Provisioned"),
    (58.0, sp[1]["out"], sp[2]["in"], None),
    (63.0, sp[2]["in"], sp[2]["out"], "UI · Boundary"),
    (66.9, cd[1]["in"], cd[1]["out"], "Card 02"),
    (70.2, cd[1]["out"], sp[3]["in"], None),
    (78.0, sp[3]["in"], sp[3]["out"], "UI · Network rules"),
    (82.8, cd[2]["in"], cd[2]["out"], "Card 03"),
    (89.8, cd[2]["out"], sp[4]["in"], None),
    (97.6, sp[4]["in"], sp[4]["out"], "UI · AgenticRPC x402"),
    (100.4, sp[4]["out"], endIn, None),
    (endIn + 3.6, endIn, TL["END"], "End card"),
]
panels = []
for i, (t, a, b, kind) in enumerate(B, 1):
    jp = OUT / f"p{i:02d}.jpg"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(MP4), "-frames:v", "1", "-vf", "scale=960:540",
                    "-q:v", "2", str(jp)], check=True)
    panels.append({"n": i, "t": t, "tc": f"{tc(a)} – {tc(b)}", "kind": kind or shot_at(t),
                   "spoken": spoken(a, b) or "(music only)"})
json.dump(panels, open(OUT / "panels.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
for p in panels:
    print(p["n"], p["tc"], p["kind"], "|", p["spoken"][:110])
