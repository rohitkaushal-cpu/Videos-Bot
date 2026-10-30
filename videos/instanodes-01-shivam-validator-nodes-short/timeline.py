"""Build film/timeline.json from work/plan.json (+ face boxes detected on renders/camera.mp4).
Captions are authored per take (tightened from the spoken line). Splits mark the UI / agentic-flow windows.
    python -I -X utf8 timeline.py
"""
import json
import subprocess
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS, W, H = 30, 1080, 1920
OUTRO_LEN = 1.5
SPLIT_T = 0.42

pl = json.load(open(HERE / "work" / "plan.json"))
CUT_END = round(pl[-1]["cut_end"], 3)
END = round(CUT_END + OUTRO_LEN, 3)

# caption per take index (html; <v> = violet keyword; sm = smaller size). None = no full-frame caption (split carries it).
# verbatim to Shivam's spoken words (transcribed medium.en), chunked to each take window
CAPS = {
 0: ("Run a validator<br>yourself,", False),
 1: ("and one mistake can cost you<br><v>part of the money you staked.</v>", True),
 2: ("It must stay online<br><v>every hour of the day,</v>", True),
 3: ("and it must never<br>sign a <v>block twice.</v>", False),
 4: ("Most people who stake<br><v>never signed up for that job.</v>", True),
 5: ("InstaNodes<br><v>One-Click Nodes</v>", False),
 6: ("takes the job<br><v>off your hands.</v>", False),
 9: ("Your keys stay<br><v>with you.</v>", False),
 10: ("We never take control<br>of your <v>keys</v>", True),
 11: ("or your <v>tokens.</v>", False),
 12: ("We show every data and trade-off<br><v>transparently, on the dashboard.</v>", True),
 14: ("We're also building <v>agentic commerce</v><br>for AI agents, with our <v>agentic RPC.</v>", True),
 18: ("Learn more about it on the<br><v>InstaNodes official website.</v>", True),
}

# captions 12 spans takes 12-13 (transparency)
SPAN = {12: 13}

captions = []
for i, p in enumerate(pl):
    if i not in CAPS:
        continue
    html, sm = CAPS[i]
    out = pl[SPAN[i]]["cut_end"] if i in SPAN else p["cut_end"]
    txt = html.replace("<br>", " ").replace("<v>", "").replace("</v>", "")
    captions.append({"in": round(p["cut_start"] + 0.04, 3), "out": round(out, 3), "html": html, "sm": sm, "txt": txt})

# splits: product UI (takes 7-8), agentic flow (takes 15-17)
splits = [
 {"in": round(pl[7]["cut_start"], 3), "out": round(pl[8]["cut_end"], 3), "kind": "ui"},
 {"in": round(pl[15]["cut_start"], 3), "out": round(pl[17]["cut_end"], 3), "kind": "flow",
  "cap": "They pay each other in crypto,<br>with the <v>x402 standard.</v>"},
]
# srt carries Shivam's full verbatim words across the split sections
captions.append({"in": round(pl[7]["cut_start"] + 0.3, 3), "out": round(pl[8]["cut_end"], 3),
                 "html": "", "sm": False, "txt": "Pick a chain, choose your setup, and hit checkout. Three clicks, and a validator node is running for you."})
captions.append({"in": round(pl[15]["cut_start"] + 0.3, 3), "out": round(pl[17]["cut_end"], 3),
                 "html": "", "sm": False, "txt": "As AI agents start doing real work, they need to pay each other. With agentic RPC, they can pay each other in crypto, using a payment standard called x402."})

# face boxes per clip (measured from stills, in 1080x1920 px) -> inset centring + full-frame push
CLIP_FACE = {
 "1057": [300, 700, 560, 1090], "1058": [300, 710, 560, 1100], "1060": [320, 700, 580, 1090],
 "1062": [40, 620, 400, 1120], "1067": [345, 680, 650, 1080], "1069": [300, 720, 560, 1090],
 "1075": [510, 610, 770, 1030],
}
faces = []
for p in pl:
    faces.append({"in": round(p["cut_start"], 3), "out": round(p["cut_end"], 3), "box": CLIP_FACE[p["clip"]]})

# the instant Shivam says "x402" (clip 1075 @ 17.08; take 17 starts at clip-in 15.50) -> emphasise the x402 pill then
X402_AT = round(pl[17]["cut_start"] + (17.08 - 15.50), 3)
tl = {"INTRO": 0.0, "CUT_END": CUT_END, "END": END, "OUTRO_LEN": OUTRO_LEN, "SPLIT_T": SPLIT_T,
      "x402_at": X402_AT, "captions": captions, "splits": splits, "faces": faces}
json.dump(tl, open(HERE / "film" / "timeline.json", "w"), indent=1)
print(f"CUT_END {CUT_END}  END {END}  caps {len(captions)}  splits {len(splits)}  faces {len(faces)}")
for f in faces:
    print(f"  {f['in']:5.1f}-{f['out']:5.1f} face {f['box']}")
