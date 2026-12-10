"""Regenerate the Antier/Tokel music bed source (Rohit's pick, same track as the Shivam film).

Source: published Antier/Tokel video on YouTube, id Vts7Hg7In2w.
Step 1: download best audio -> references/r3/a48.wav (48 kHz stereo).
Step 2: Demucs htdemucs two-stems -> references/r3/sep/htdemucs/a48/no_vocals.wav (the instrumental bed).

    python -I -X utf8 music/fetch_stem.py

The length-fit step (loop/splice to the final cut) lives in music/antier_bed.py and runs after the
body cut exists (it needs film/timeline.json for END). This script only prepares the raw stem.
"""
import subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
REF = HERE.parents[1] / "references/r3"
REF.mkdir(parents=True, exist_ok=True)
SRC = REF / "a48.wav"
URL = "https://www.youtube.com/watch?v=Vts7Hg7In2w"

if not SRC.exists():
    print("downloading audio from", URL)
    subprocess.run([
        "yt-dlp", "-f", "bestaudio", "-x", "--audio-format", "wav",
        "--postprocessor-args", "-ar 48000 -ac 2",
        "-o", str(REF / "a48.%(ext)s"), URL,
    ], check=True)
else:
    print("source already present:", SRC)

print("separating music stem with Demucs (htdemucs, two-stems=vocals)...")
subprocess.run([
    sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs",
    "-o", str(REF / "sep"), str(SRC),
], check=True)

out = REF / "sep/htdemucs/a48/no_vocals.wav"
print("DONE ->", out, "exists:", out.exists())
