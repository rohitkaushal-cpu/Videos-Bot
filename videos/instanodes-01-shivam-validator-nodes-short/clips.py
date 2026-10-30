"""Reel (vertical short) take-finding: extract 16k+48k audio from each front clip,
find speech islands from the waveform, transcribe each with word times (small.en for picking).
Single camera (front only, IMG_10xx). -> work/clips.json
    python -I -X utf8 clips.py
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
C = HERE / "work" / "clips"
C.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
RAW = "E:/Videos/Shivam Pandya/Raw Data for Reel"
CLIPS = ["1056", "1057", "1058", "1060", "1062", "1067", "1069", "1075"]


def extract(fr):
    src = f"{RAW}/IMG_{fr}.MOV"
    w16 = C / f"IMG_{fr}.16k.wav"
    w48 = C / f"IMG_{fr}.48k.wav"
    if not w16.exists():
        subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", str(w16)], check=True)
    if not w48.exists():
        subprocess.run([FF, "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", "48000", str(w48)], check=True)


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


model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=8)   # picking only; cut gets medium.en
prev = json.load(open(HERE / "work" / "clips.json", encoding="utf8")) if (HERE / "work" / "clips.json").exists() else {}
out = {k: v for k, v in prev.items()}
for fr in CLIPS:
    if fr in out:
        continue
    extract(fr)
    y = sf.read(C / f"IMG_{fr}.16k.wav", dtype="float32")[0]
    rec = {"front": f"{RAW}/IMG_{fr}.MOV", "dur": round(len(y) / 16000, 3), "islands": []}
    for a, b in islands(y):
        pa, pb = max(0, a - .15), min(len(y) / 16000, b + .15)
        segs, _ = model.transcribe(y[int(pa * 16000):int(pb * 16000)], word_timestamps=True, vad_filter=False,
                                   condition_on_previous_text=False,
                                   initial_prompt="Shivam Pandya, InstaNodes, One-Click Nodes, validator, stake, block, chain, checkout, keys, dashboard, agentic commerce, agenticRPC, x402.")
        words = [{"w": w.word.strip(), "a": round(pa + w.start, 3), "b": round(pa + w.end, 3)} for s in segs for w in s.words]
        rec["islands"].append({"a": round(a, 2), "b": round(b, 2), "text": " ".join(w["w"] for w in words), "words": words})
        print(f"{fr} {a:6.2f}-{b:6.2f}  {rec['islands'][-1]['text']}", flush=True)
    print(f"== {fr}: {rec['dur']}s, {len(rec['islands'])} islands", flush=True)
    out[fr] = rec
    json.dump(out, open(HERE / "work" / "clips.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("DONE", flush=True)
