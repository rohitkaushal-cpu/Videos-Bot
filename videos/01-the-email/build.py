"""Edit decision list: timeline.json (voice timings) -> film/data.js (+ footage frames, sfx cue list).

Every cut is placed relative to a spoken word, so a new voice take re-times the whole film.
    python -I -X utf8 build.py            # write data.js, extract any missing footage frames
"""
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf8"))
L = {l["id"]: l for l in TL["lines"]}
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def w(line, word, nth=1):
    """Time of a caption word in a line (nth occurrence)."""
    hits = [x for x in L[line]["words"] if norm(x["w"]) == norm(word)]
    return hits[nth - 1]


S = lambda i: L[i]["s"]
E = lambda i: L[i]["e"]

# ---- the cut list: (start, end, kind, args) --------------------------------------------------
WIPE = 2.0
cuts = []


def add(a, b, kind, **kw):
    cuts.append({"s": round(a, 3), "e": round(b, 3), "kind": kind, **kw})


add(0, WIPE + 0.6, "brand_open")
add(WIPE, w("s1", "supplier")["s"] - 0.05, "foot", clip="s01_office_wide", src=2.0, push=1.07)
add(w("s1", "supplier")["s"] - 0.05, w("s2", "Faster.")["s"] - 0.06, "foot", clip="s01_spreadsheet", src=3.0, push=1.12)
add(w("s2", "Faster.")["s"] - 0.06, w("s2", "Cheaper.")["s"] - 0.06, "foot", clip="s02_typing_calc", src=5.0, push=1.06)
add(w("s2", "Cheaper.")["s"] - 0.06, w("s2", "Never")["s"] - 0.06, "foot", clip="s02_calc_close", src=1.0, push=1.08)
add(w("s2", "Never")["s"] - 0.06, S("s3") - 0.12, "foot", clip="s02_excel", src=8.0, push=1.06)
add(S("s3") - 0.12, S("s4") - 0.2, "foot", clip="s03_head_docs", src=0.6, push=1.08)
add(S("s4") - 0.2, S("s5") - 0.25, "light")
add(S("s5") - 0.25, S("s5") + 0.75, "foot", clip="s05_typing_close", src=4.0, push=1.05)
add(S("s5") + 0.75, S("s6") - 0.05, "ui_compose")
add(S("s6") - 0.05, S("s7") - 0.1, "ui_readback")
add(S("s7") - 0.1, S("s8") - 0.25, "ui_locked")
add(S("s8") - 0.25, S("s9") - 0.12, "interlude")
add(S("s9") - 0.12, w("s10", "Priya")["s"] - 0.1, "ui_stream")
PHONE = w("s10", "Not")["s"] - 0.08
add(w("s10", "Priya")["s"] - 0.1, PHONE, "foot", clip="s10_priya_smile", src=2.0, push=1.06)
add(PHONE, S("s11") - 0.15, "foot", clip="s10_phone_desk", src=4.6, push=1.05, overlay="phone", device=True)
add(S("s11") - 0.15, S("s12") - 0.1, "ui_email")
add(S("s12") - 0.1, S("s14") - 0.2, "ui_deny")   # one continuous shot: agent pays, KYI checks, KYI says no
add(S("s14") - 0.2, S("s14b") - 0.1, "ui_receipt")
add(S("s14b") - 0.1, S("s15") - 0.12, "anchor")       # receipts batched into a Merkle tree, root anchored on-chain
add(S("s15") - 0.12, w("s15", "without")["s"] - 0.08, "foot", clip="s15_auditor_laptop", src=3.0, push=1.07)
add(w("s15", "without")["s"] - 0.08, S("s16") - 0.12, "foot", clip="s15_laptop_green", src=19.0, push=1.06, overlay="laptop", device=True)
add(S("s16") - 0.12, w("s16", "Your")["s"] - 0.06, "foot", clip="s03_head_writing", src=0.8, push=1.06)
add(w("s16", "Your")["s"] - 0.06, w("s16", "KYI")["s"] - 0.06, "foot", clip="s16_face_c", src=1.0, push=1.05)
add(w("s16", "KYI")["s"] - 0.06, E("s16") + 0.55, "foot", clip="s16_face_a", src=1.2, push=1.06)
END = E("s16") + 0.55 + 6.4
add(E("s16") + 0.55, END, "sign_off")

# captions: which lines are captioned (only over footage, as in the reference)
CAPTIONED = ["s1", "s2", "s3", "s10", "s15", "s16"]
CHUNKS = {"s1": [3, 2, 4, 2], "s2": [1, 1, 2], "s3": [3, 4], "s10": [3, 2, 3], "s15": [3, 3, 3, 3, 2], "s16": [4, 5, 4]}
GREEN = {"s16": ["rules.", "payables.", "receipts."], "s3": [], "s15": ["verify"]}

# ---- sound design cues: (time, name, gain dB) ------------------------------------------------
sfx = [(0.15, "start", -10), (WIPE - 0.25, "whoosh", -8),
       (S("s4") - 0.35, "sweep", -10), (S("s5") - 0.4, "whoosh", -10),
       (S("s5") + 0.7, "whoosh_cine", -12)]
sfx += [(S("s5") + 0.95, "typing", -16)]
sfx += [(w("s6", "confirm")["s"] + 0.15, "click", -6), (w("s6", "locked.")["s"] + 0.05, "chime", -9)]
sfx += [(S("s8") - 0.4, "whoosh_cine", -12), (S("s7") + 0.4, "sweep", -16)] + [(S("s8") - 0.13 + 0.5 * k, "pop", -14) for k in range(4)]
sfx += [(w("s9", "Paid.")["s"], "confirm", -10), (w("s10", "Over")["s"] + 0.1, "pop", -12),
        (PHONE + 0.75, "click_tone", -10), (PHONE + 0.95, "approve", -12)]
sfx += [(S("s11") + 0.35, "email_pop", -8), (E("s12") + 0.08, "click_tone", -14)]
sfx += [(S("s13") - 0.04, "impact", -9), (S("s13") + 0.02, "deny_tone", -8)]
sfx += [(S("s14b") - 0.15, "whoosh_cine", -13)] + [(S("s14b") + 0.1 + d, "pop", -16) for d in (0.0, 0.55, 0.85, 1.25)] + [(S("s14b") + 2.6, "chime", -14)]
sfx += [(S("s14") + 0.1, "sweep", -12), (w("s15", "verify")["s"] + 0.2, "click_tone", -12)]
sfx += [(E("s16") + 0.45, "whoosh_cine", -8)]

# ---- footage frames ----------------------------------------------------------------------------
for c in cuts:
    if c["kind"] != "foot":
        continue
    out = HERE / "film" / "footage" / f"{c['clip']}_{c['src']:.1f}"
    n = int((c["e"] - c["s"]) * FPS) + 3
    if out.exists() and len(list(out.glob("*.jpg"))) >= n:
        c["frames"] = len(list(out.glob("*.jpg")))
        continue
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", str(c["src"]), "-i", str(HERE / "stock" / "clips" / f"{c['clip']}.mp4"),
                    "-t", f"{n / FPS + 0.1:.2f}", "-r", str(FPS), "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
                    "-q:v", "3", str(out / "%04d.jpg")], check=True)
    c["frames"] = len(list(out.glob("*.jpg")))

data = {"fps": FPS, "end": round(END, 3), "cuts": cuts, "lines": TL["lines"], "captioned": CAPTIONED, "green": GREEN, "chunks": CHUNKS,
        "L": {k: {"s": v["s"], "e": v["e"]} for k, v in L.items()}}
(HERE / "film" / "data.js").write_text("window.FILM = " + json.dumps(data) + ";\n", encoding="utf8")
(HERE / "sfx.json").write_text(json.dumps({"end": END, "cues": sfx, "music_dip": [S("s11"), S("s13")]}, indent=1), encoding="utf8")

for c in cuts:
    print(f"{c['s']:6.2f}-{c['e']:6.2f} {c['kind']:12} {c.get('clip', '')}")
print("END", round(END, 2))
