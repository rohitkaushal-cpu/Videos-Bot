"""Take-finding for the SIDE angle (couch + antier wall, BT.709). Same as clips.py but for the
Second angle clips; each take carries its OWN audio (separate performance from the front).
    python -I -X utf8 clips_side.py      -> work/clips_side.json
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
C = HERE / "work" / "clips_side"
C.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
RAW = "E:/Videos/Shubham Attri/Second angle"
# id -> filename (the folder mixes IMG_01xx and a renamed clip)
SRC = {s: f"IMG_{s}.MOV" for s in ["0157", "0158", "0159", "0160", "0161", "0162", "0163", "0164", "0165"]}
SRC["2nd"] = "2nd video.MOV"

PROMPT = ("Shubham Attri, Veraile, stablecoin, stablecoins, card, Apple Pay, Google Pay, ATM, "
          "top up, Card SDK, API, white-label, admin panel, cardholders, compliance, sanctions "
          "screening, issuers, processors, wallet, fiat, local currency, freeze, PIN, limits.")

def islands(y):
    hop = int(.02 * 16000)
    rms = np.array([np.sqrt((y[i:i + hop] ** 2).mean()) for i in range(0, len(y) - hop, hop)])
    db = 20 * np.log10(rms + 1e-9)
    on = db > max(np.percentile(db, 10) + 18, -42)
    isl, k = [], 0
    while k < len(on):
        if on[k]:
            s = k
            while k < len(on) and (on[k] or (k + 12 < len(on) and on[k:k + 13].any())):
                k += 1
            if (k - s) * .02 >= .12:
                isl.append([s * .02, k * .02])
        k += 1
    m = []
    for a, b in isl:
        if m and a - m[-1][1] < .35:
            m[-1][1] = b
        else:
            m.append([a, b])
    return m


def extract(fid):
    src = f"{RAW}/{SRC[fid]}"
    w16 = C / f"{fid}.16k.wav"
    if not w16.exists():
        subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", str(w16)], check=True)
    w48 = C / f"{fid}.48k.wav"
    if not w48.exists():
        subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", "48000", str(w48)], check=True)


model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=8)
prev = json.load(open(HERE / "work" / "clips_side.json", encoding="utf8")) if (HERE / "work" / "clips_side.json").exists() else {}
out = {k: v for k, v in prev.items()}
for fid in SRC:
    if fid in out:
        continue
    extract(fid)
    y = sf.read(C / f"{fid}.16k.wav", dtype="float32")[0]
    rec = {"side": f"{RAW}/{SRC[fid]}", "dur": round(len(y) / 16000, 3), "islands": []}
    for a, b in islands(y):
        pa, pb = max(0, a - .15), min(len(y) / 16000, b + .15)
        segs, _ = model.transcribe(y[int(pa * 16000):int(pb * 16000)], word_timestamps=True, vad_filter=False,
                                   condition_on_previous_text=False, initial_prompt=PROMPT)
        words = [{"w": w.word.strip(), "a": round(pa + w.start, 3), "b": round(pa + w.end, 3)} for s in segs for w in s.words]
        rec["islands"].append({"a": round(a, 2), "b": round(b, 2), "text": " ".join(w["w"] for w in words), "words": words})
        print(f"{fid} {a:7.2f}-{b:7.2f}  {rec['islands'][-1]['text']}", flush=True)
    print(f"== {fid}: {rec['dur']}s, {len(rec['islands'])} islands", flush=True)
    out[fid] = rec
    json.dump(out, open(HERE / "work" / "clips_side.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("DONE", flush=True)
