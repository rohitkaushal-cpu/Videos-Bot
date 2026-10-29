"""Measure every video in dl/: cuts, shot lengths, transcript, pace, loudness, and a sheet of one frame per shot.

    python -I -X utf8 analyse.py      (writes out/<name>/ and out/summary.json)
"""
import json
import re
import statistics
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from faster_whisper import WhisperModel

FF = imageio_ffmpeg.get_ffmpeg_exe()
HERE = Path(__file__).resolve().parent
model = WhisperModel("small.en", device="cpu", compute_type="int8")


def ff(*a):
    return subprocess.run([FF, "-hide_banner", "-nostats", *a], capture_output=True, text=True, errors="replace").stderr


summary = {}
for mp4 in sorted((HERE / "dl").glob("*.mp4")):
    name, out = mp4.stem, HERE / "out" / mp4.stem
    out.mkdir(parents=True, exist_ok=True)
    info = ff("-i", str(mp4))
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    dur = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])
    wh = re.search(r", (\d{3,4})x(\d{3,4})", info)
    cuts = [float(t) for t in re.findall(r"pts_time:([\d.]+)", ff("-i", str(mp4), "-vf", "select='gt(scene,0.28)',showinfo", "-an", "-f", "null", "-"))]
    bounds = [0.0] + cuts + [dur]
    shots = [round(b - a, 2) for a, b in zip(bounds, bounds[1:]) if b - a > .05]
    # one frame from the middle of each shot (max 48), tiled
    mids = [(a + b) / 2 for a, b in zip(bounds, bounds[1:]) if b - a > .05][:48]
    for k, t in enumerate(mids):
        ff("-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=480:-1", str(out / f"shot{k:02d}.jpg"))
    ff("-y", "-pattern_type", "sequence", "-i", str(out / "shot%02d.jpg"), "-vf", "tile=6x8:padding=4", "-frames:v", "1", str(out / "shots.jpg"))
    raw = subprocess.run([FF, "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    segs = list(model.transcribe(np.frombuffer(raw, np.float32), vad_filter=True)[0])
    words = sum(len(s.text.split()) for s in segs)
    speech = sum(s.end - s.start for s in segs)
    ln = ff("-i", str(mp4), "-vn", "-af", "ebur128", "-f", "null", "-")
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", ln)
    lra = re.findall(r"LRA:\s+([\d.]+) LU", ln)
    (out / "transcript.txt").write_text("\n".join(f"{s.start:7.2f} {s.text.strip()}" for s in segs), encoding="utf-8")
    summary[name] = {
        "dur": round(dur, 1), "size": f"{wh[1]}x{wh[2]}" if wh else "?",
        "shots": len(shots), "cuts_per_min": round(len(shots) / dur * 60, 1),
        "median_shot": statistics.median(shots) if shots else None, "longest_shot": max(shots) if shots else None,
        "speech_share": round(speech / dur, 2), "wpm": round(words / (speech / 60), 0) if speech else 0,
        "first_line_at": round(segs[0].start, 1) if segs else None,
        "hook_10s": " ".join(s.text.strip() for s in segs if s.start < 10),
        "lufs": float(lufs[-1]) if lufs else None, "lra": float(lra[-1]) if lra else None,
    }
    print(name, json.dumps(summary[name], ensure_ascii=False), flush=True)
(HERE / "out" / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
