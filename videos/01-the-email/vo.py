"""Voiceover: lines.json -> audio/voice.wav + timeline.json (line and word timings).

Rows: [id, caption text, pause after (s), optional spoken text].
Stock narrator (edge-tts) stands in for Voice B until the GPU machine can run roheit_voice.py;
the timeline format is the same either way, so the film rebuilds from whichever voice.wav exists.

    python -I -X utf8 vo.py [voice] [rate]      default en-US-AvaNeural -6%
"""
import asyncio
import json
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = sys.argv[1] if len(sys.argv) > 1 else "en-US-AvaNeural"
RATE = sys.argv[2] if len(sys.argv) > 2 else "-6%"
SR = 48000
LEAD = 2.3  # brand open plays before the first line


async def synth(text, mp3):
    words = []
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch="-2Hz", boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "s": ch["offset"] / 1e7, "e": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def load(mp3):
    raw = subprocess.run([FF, "-loglevel", "error", "-i", str(mp3), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def align(caption, spoken_words):
    """Give every caption token a start/end time from the spoken word boundaries."""
    cap = caption.split()
    sp = [norm(w["w"]) for w in spoken_words]
    cn = [norm(w) for w in cap]
    times = [None] * len(cap)
    sm = SequenceMatcher(None, cn, sp, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (spoken_words[j1 + k]["s"], spoken_words[j1 + k]["e"])
        elif j2 > j1:  # replaced span: spread the caption tokens across the spoken span
            s, e = spoken_words[j1]["s"], spoken_words[j2 - 1]["e"]
            n = i2 - i1
            for k in range(n):
                times[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
    for k in range(len(times)):  # anything still missing borrows its neighbour
        if times[k] is None:
            prev = times[k - 1] if k else (0.0, 0.05)
            times[k] = (prev[1], prev[1] + 0.05)
    return [{"w": w, "s": t[0], "e": t[1]} for w, t in zip(cap, times)]


async def main():
    rows = json.loads((HERE / "lines.json").read_text(encoding="utf8"))
    tmp = HERE / "audio" / "lines"
    tmp.mkdir(parents=True, exist_ok=True)
    out = [np.zeros(int(LEAD * SR), np.float32)]
    t = LEAD
    timeline = []
    for row in rows:
        lid, caption, pause = row[0], row[1], row[2]
        spoken = row[3] if len(row) > 3 else caption
        mp3 = tmp / f"{lid}.mp3"
        words = await synth(spoken, mp3)
        a = load(mp3)
        idx = np.where(np.abs(a) > 0.01)[0]
        a0, a1 = (idx[0], idx[-1]) if len(idx) else (0, len(a))
        a0 = max(0, a0 - int(0.03 * SR))
        a1 = min(len(a), a1 + int(0.08 * SR))
        clip = a[a0:a1]
        off = a0 / SR
        cw = align(caption, words)
        for w in cw:
            w["s"] = round(t + max(0.0, w["s"] - off), 3)
            w["e"] = round(t + max(0.0, w["e"] - off), 3)
        dur = len(clip) / SR
        timeline.append({"id": lid, "text": caption, "s": round(t, 3), "e": round(t + dur, 3), "words": cw})
        out += [clip, np.zeros(int(pause * SR), np.float32)]
        t += dur + pause
    voice = np.concatenate(out)
    peak = np.abs(voice).max()
    voice = voice / peak * 0.89
    sf.write(HERE / "audio" / "voice.wav", voice, SR)
    (HERE / "timeline.json").write_text(json.dumps({"voice": VOICE, "rate": RATE, "end": round(t, 3), "lines": timeline}, indent=1), encoding="utf8")
    for l in timeline:
        print(f"{l['s']:6.2f}-{l['e']:6.2f}  {l['id']:5} {l['text']}")
    print("voice ends", round(t, 2))


asyncio.run(main())
