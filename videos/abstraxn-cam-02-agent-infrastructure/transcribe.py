"""
Transcribe E3259 (front-facing primary take) with word-level timestamps.
Saves work/src_words.json for EDL building.

Uses .venv-voice (faster-whisper + av). Passes numpy samples to avoid
the PyAV / faster-whisper file-reader clash (same trap as Prashant pipeline).
"""
import json, pathlib, sys
import numpy as np

ROOT   = pathlib.Path(__file__).parent
# E3259 is the front-facing primary take (apple_apac audio — use ffmpeg subprocess)
# IMG_1015 is the paired 4K profile take with standard AAC audio
SRC_VIDEO = pathlib.Path(r"E:\Videos\Ankit Bhatia\Vid 2 Raw Data\IMG_E3259.MOV")
SRC_AUDIO = pathlib.Path(r"E:\Videos\Ankit Bhatia\Vid 2 Raw Data\IMG_1015.MOV")  # AAC fallback
OUT    = ROOT / "work" / "src_words.json"
SR     = 16000  # whisper target sample rate

import subprocess

def extract_audio_ffmpeg(src, sr=16000):
    """Extract mono PCM float32 via ffmpeg subprocess — handles any codec."""
    print(f"Extracting audio from {src.name} via ffmpeg …")
    proc = subprocess.run(
        ["ffmpeg", "-y", "-i", str(src),
         "-ac", "1", "-ar", str(sr), "-f", "f32le", "pipe:1"],
        capture_output=True
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode(errors="replace")[-500:])
    audio = np.frombuffer(proc.stdout, dtype=np.float32).copy()
    print(f"  Audio: {len(audio)/sr:.1f}s  ({len(audio)} samples at {sr}Hz)")
    return audio

# Try primary first, fall back to paired take
try:
    audio = extract_audio_ffmpeg(SRC_VIDEO, SR)
    src_used = SRC_VIDEO
except Exception as e:
    print(f"  Primary audio failed ({e}), using paired AAC take …")
    audio = extract_audio_ffmpeg(SRC_AUDIO, SR)
    src_used = SRC_AUDIO
print(f"  Source: {src_used.name}")

print("Running faster-whisper (cpu, int8) …")
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")

segments, info = model.transcribe(
    audio,
    language="en",
    word_timestamps=True,
    vad_filter=True,
    vad_parameters={"min_silence_duration_ms": 400},
)

words = []
for seg in segments:
    for w in seg.words:
        words.append({
            "word":  w.word.strip(),
            "start": round(w.start, 3),
            "end":   round(w.end, 3),
        })

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(words, indent=2, ensure_ascii=False))
print(f"Saved {len(words)} words → {OUT}")

# Quick preview
print("\nFirst 20 words:")
for w in words[:20]:
    print(f"  {w['start']:6.2f}–{w['end']:6.2f}  {w['word']}")
