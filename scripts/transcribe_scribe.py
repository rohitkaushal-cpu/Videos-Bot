"""Word-level verbatim transcript with ElevenLabs Scribe (hosted; needs ELEVENLABS_API_KEY, paid per minute).
Adapted from browser-use/video-use helpers/transcribe.py (MIT). Why: local Whisper small.en misheard "x402" as
"thank you very much", medium.en takes ~8 min per clip on CPU, and both normalise fillers away. Scribe keeps
"um", false starts and (laughs) as tokens with word timings, which is what take-picking and trims need.

    python -I -X utf8 scripts/transcribe_scribe.py <video or audio> [-o out.json] [--speakers N] [--lang en]

Writes the raw Scribe JSON plus a "words" list in our shape: {"w", "s", "e", "type"} (type: word / audio_event).
Cached: skips the call if the output exists and is newer than the source. Never re-transcribe an unchanged file.
Still verify any term the film depends on by ear (see memory: transcript-verify-before-cutting-a-word).
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FF = "ffmpeg"
URL = "https://api.elevenlabs.io/v1/speech-to-text"

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("-o", "--out")
ap.add_argument("--speakers", type=int)
ap.add_argument("--lang")
ap.add_argument("--model", default="scribe_v1")
A = ap.parse_args()
src = Path(A.src)
out = Path(A.out) if A.out else src.with_suffix(".scribe.json")
if out.exists() and out.stat().st_mtime > src.stat().st_mtime:
    print("cached:", out); sys.exit(0)
key = os.environ.get("ELEVENLABS_API_KEY")
if not key:
    sys.exit("ELEVENLABS_API_KEY is not set (ask Rohit for the key; never commit it)")

with tempfile.TemporaryDirectory() as td:
    wav = Path(td) / "a.wav"
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
                    str(wav)], check=True)
    data = {"model_id": A.model, "diarize": "true", "tag_audio_events": "true", "timestamps_granularity": "word"}
    if A.lang: data["language_code"] = A.lang
    if A.speakers: data["num_speakers"] = str(A.speakers)
    with open(wav, "rb") as f:
        r = requests.post(URL, headers={"xi-api-key": key}, files={"file": ("a.wav", f, "audio/wav")}, data=data, timeout=1800)
if r.status_code != 200:
    sys.exit(f"Scribe returned {r.status_code}: {r.text[:500]}")
J = r.json()
J["words_ours"] = [{"w": w["text"], "s": w["start"], "e": w["end"], "type": w.get("type", "word"),
                    "speaker": w.get("speaker_id")} for w in J.get("words", []) if w.get("type") != "spacing"]
out.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf8")
print(f"wrote {out}: {len(J['words_ours'])} tokens")
