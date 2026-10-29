"""Per front clip: speech islands from the waveform, each transcribed with word times (medium.en),
plus the side-camera sync offset from audio cross-correlation.   -> work/clips.json

Front = iPhone 13 Pro IMG_10xx (4K HLG), side = iPhone 16e IMG_00xx (1080p SDR), paired by creation time.
    python -I -X utf8 clips.py
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
C = HERE / "work" / "clips"
RAW = "E:/Videos/Shivam Pandya/Raw Data for Video"
PAIRS = {"1044": "0002", "1045": "0003", "1046": "0004", "1047": "0005", "1048": "0006", "1049": "0007",
         "1050": "0009", "1051": "0010", "1052": "0012", "1053": "0013", "1054": None}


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


def offset(front, side):
    """side_time = front_time + offset, from the cross-correlation of 100 Hz envelopes, refined at 16 kHz."""
    def env(y, hop=160):
        n = len(y) // hop
        return np.abs(y[:n * hop]).reshape(n, hop).mean(1)
    a, b = env(front), env(side)
    a, b = (a - a.mean()) / (a.std() + 1e-9), (b - b.mean()) / (b.std() + 1e-9)
    xc = np.correlate(np.pad(b, (len(a), len(a))), a, "valid")
    lag = int(np.argmax(xc)) - len(a)                # in 10 ms steps
    coarse = lag * .01
    # refine +/-20 ms on raw samples around a speech-rich 8 s window
    s0 = int(16000 * max(0, len(front) / 16000 / 2 - 4)); w = front[s0:s0 + 8 * 16000]
    best, bt = -1e9, coarse
    for d in np.arange(coarse - .02, coarse + .02, 1 / 16000 * 4):
        j = int(round((s0 / 16000 + d) * 16000))
        if j < 0 or j + len(w) > len(side):
            continue
        v = float(np.dot(w, side[j:j + len(w)]))
        if v > best:
            best, bt = v, d
    return round(bt, 4)


model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=8)   # take picking only; the cut gets medium.en
prev = json.load(open(HERE / "work" / "clips.json", encoding="utf8")) if (HERE / "work" / "clips.json").exists() else {}
out = {k: v for k, v in prev.items()}
for fr, sd in PAIRS.items():
    if fr in out:
        continue
    y = sf.read(C / f"IMG_{fr}.16k.wav", dtype="float32")[0]
    rec = {"front": f"{RAW}/IMG_{fr}.MOV", "dur": round(len(y) / 16000, 3), "side": None, "offset": None, "islands": []}
    if sd:
        ys = sf.read(C / f"IMG_{sd}.16k.wav", dtype="float32")[0]
        rec["side"], rec["offset"] = f"{RAW}/IMG_{sd}.MOV", offset(y, ys)
    for a, b in islands(y):
        pa, pb = max(0, a - .15), min(len(y) / 16000, b + .15)
        segs, _ = model.transcribe(y[int(pa * 16000):int(pb * 16000)], word_timestamps=True, vad_filter=False,
                                   condition_on_previous_text=False,
                                   initial_prompt="Shivam Pandya, InstaNodes, validator, DevOps, custodian, AgenticRPC, x402.")
        words = [{"w": w.word.strip(), "a": round(pa + w.start, 3), "b": round(pa + w.end, 3)} for s in segs for w in s.words]
        rec["islands"].append({"a": round(a, 2), "b": round(b, 2), "text": " ".join(w["w"] for w in words), "words": words})
        print(f"{fr} {a:6.2f}-{b:6.2f}  {rec['islands'][-1]['text']}", flush=True)
    print(f"== {fr}: side {sd} offset {rec['offset']}", flush=True)
    out[fr] = rec
    json.dump(out, open(HERE / "work" / "clips.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
