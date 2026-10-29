import difflib
import re
from pathlib import Path

import soundfile as sf
from faster_whisper import WhisperModel

y, sr = sf.read("work/final16k.wav", dtype="float32")
m = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=8)
segs, _ = m.transcribe(y, vad_filter=True, initial_prompt="Prashant Hooda, Antier, Tokel.")
hyp = " ".join(s.text for s in segs)


def n(s):
    return [w for w in (re.sub(r"[^a-z0-9]", "", x.lower()) for x in s.split()) if w]


ref = n(Path("script.txt").read_text(encoding="utf8")); h = n(hyp)
sm = difflib.SequenceMatcher(a=ref, b=h, autojunk=False)
print("match", round(sm.ratio() * 100, 1), "%")
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if op != "equal":
        print(op, ref[a1:a2], "->", h[b1:b2])
