"""Speech islands from the waveform (not Whisper's drifting word times), each transcribed on its own.
Cut points for the edit come from these island edges.
    python -I -X utf8 islands.py  -> work/islands.json
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
y, sr = sf.read(HERE / "work/a16k.wav", dtype="float32")
hop = int(.02 * sr)                                   # 20 ms frames
rms = np.array([np.sqrt((y[i:i + hop] ** 2).mean()) for i in range(0, len(y) - hop, hop)])
db = 20 * np.log10(rms + 1e-9)
floor = np.percentile(db, 10)
on = db > max(floor + 18, -42)                         # speech = 18 dB over the room floor
# close gaps shorter than 250 ms (inside words / between words), drop blips shorter than 120 ms
k = 0
isl = []
while k < len(on):
    if on[k]:
        s = k
        while k < len(on) and (on[k] or (k + 12 < len(on) and on[k:k + 13].any())):
            k += 1
        if (k - s) * .02 >= .12:
            isl.append([s * .02, k * .02])
    k += 1
# merge islands separated by < 0.35 s (one phrase)
m = []
for a, b in isl:
    if m and a - m[-1][1] < .35:
        m[-1][1] = b
    else:
        m.append([a, b])

model = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=8)
out = []
for a, b in m:
    pa, pb = max(0, a - .15), b + .15
    segs, _ = model.transcribe(y[int(pa * sr):int(pb * sr)], word_timestamps=False, vad_filter=False,
                               condition_on_previous_text=False, initial_prompt="Prashant Hooda, Antier, Tokel.")
    txt = " ".join(s.text.strip() for s in segs).strip()
    peak = float(np.abs(y[int(a * sr):int(b * sr)]).max())
    out.append({"a": round(a, 2), "b": round(b, 2), "text": txt, "peak_db": round(20 * np.log10(peak + 1e-9), 1)})
    print(f"{a:7.2f}-{b:7.2f} ({b - a:4.1f}s) pk{out[-1]['peak_db']:6.1f}  {txt}")
json.dump({"floor_db": float(floor), "islands": out}, open(HERE / "work/islands.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
