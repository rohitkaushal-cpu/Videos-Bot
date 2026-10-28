"""Word-level transcript of the raw take (Whisper on the GPU).
    python -I -X utf8 transcribe.py work/a16k.wav work/words.json
"""
import json
import sys

import soundfile as sf
from faster_whisper import WhisperModel

pcm = sf.read(sys.argv[1], dtype="float32")[0]
model = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=8)  # GPU: cublas DLLs not installed
segs, _ = model.transcribe(pcm, word_timestamps=True, vad_filter=False, condition_on_previous_text=False,
                           initial_prompt="Prashant Hooda, Antier, Tokel, on-chain, multi-party, issuer, regulator.")
out = []
for s in segs:
    for w in s.words:
        out.append({"w": w.word.strip(), "a": round(w.start, 3), "b": round(w.end, 3), "p": round(w.probability, 3)})
json.dump(out, open(sys.argv[2], "w", encoding="utf8"), indent=0, ensure_ascii=False)
print(len(out), "words")
