"""Listen back to every voiced line of one or more reels and check the NUMBERS that were actually spoken
against the caption (a wrong year or amount is the worst kind of voice slip, and the plain match score misses it).

python number_audit.py paper-a paper-b ...      (uses the GPU for Whisper; run when the voice queue is idle)

Prints, per reel, the lines whose spoken numbers do not all match, with what was heard, and a line
`REDO <folder> <comma list>` that can be fed to:  python ../voice/roheit_voice.py --clarity --takes 8 --redo <list>
"""
import importlib.util
import io
import json
import os
import pathlib
import sys
import tempfile

import numpy as np
import soundfile as sf
import torch  # noqa: F401  (loads the CUDA libraries faster-whisper needs)

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
REELS = pathlib.Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("rv", REELS / "voice" / "roheit_voice.py")
rv = importlib.util.module_from_spec(spec); spec.loader.exec_module(rv)
from faster_whisper import WhisperModel

asr = WhisperModel("large-v3", device="cuda", compute_type="float16")
for name in sys.argv[1:]:
    d = REELS / name
    L = json.load(open(d / "lines.json", encoding="utf-8"))
    bad = []
    for li, row in enumerate(L):
        p = d / "cl" / f"line_{li:02d}.npy"
        if not p.exists(): print(f"  {name} L{li}: no clip"); bad.append(li); continue
        fn = os.path.join(tempfile.gettempdir(), "num_audit.wav"); sf.write(fn, np.load(p).astype(np.float32), 24000)
        _, english = rv.spoken(row[0], row[1], row[2])
        heard = " ".join(s.text for s in asr.transcribe(fn, language="en" if english else "hi", beam_size=5)[0]).strip()
        ok, n = rv.numbers_heard_ok(row[2], heard)
        if ok < n:
            bad.append(li)
            print(f"  {name} L{li} numbers {ok}/{n}\n     caption: {row[2]}\n     heard:   {heard}")
    print(f"{name}: {len(L)} lines, number mismatches: {bad or 'none'}")
    if bad: print(f"REDO {name} {','.join(map(str, bad))}")
