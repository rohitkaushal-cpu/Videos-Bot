"""Word times on the CUT (work/cut16k.wav): waveform islands, each transcribed with word timestamps
(short islands keep Whisper's word times honest), then aligned to script.txt so captions use the script's
spelling where the spoken word is a near-homophone.   -> work/cut_words.json
"""
import difflib
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
y, sr = sf.read(HERE / "work/cut16k.wav", dtype="float32")
hop = int(.02 * sr)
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

model = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=8)
words = []
for a, b in m:
    pa, pb = max(0, a - .15), min(len(y) / sr, b + .15)
    segs, _ = model.transcribe(y[int(pa * sr):int(pb * sr)], word_timestamps=True, vad_filter=False,
                               condition_on_previous_text=False, initial_prompt="Shivam Pandya, InstaNodes, One-Click Nodes, validator, DevOps, custodian, staking, AgenticRPC, x402.")
    for s in segs:
        for w in s.words:
            words.append({"w": w.word.strip(), "a": round(pa + w.start, 3), "b": round(pa + w.end, 3), "isl": [a, b]})
    print(f"{a:6.2f}-{b:6.2f}", " ".join(w["w"] for w in words if w["isl"] == [a, b]))

norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
script = (HERE / "script.txt").read_text(encoding="utf8").split()
sm = difflib.SequenceMatcher(a=[norm(w["w"]) for w in words], b=[norm(s) for s in script], autojunk=False)
out = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
        for i, j in zip(range(i1, i2), range(j1, j2)):        # script spelling + punctuation (sit/set, paused/posed)
            out.append({**words[i], "w": script[j], "src": "script" if op == "equal" else f"script<-{words[i]['w']}"})
    elif op in ("replace", "delete"):
        for i in range(i1, i2):
            out.append({**words[i], "src": "spoken"})
    if op != "equal":
        print(op, [w["w"] for w in words[i1:i2]], "->", script[j1:j2])
json.dump({"islands": m, "words": out}, open(HERE / "work/cut_words.json", "w", encoding="utf8"), indent=0, ensure_ascii=False)
print(len(out), "words")
