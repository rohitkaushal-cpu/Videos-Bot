"""Voice B (Rohit's cloned voice) for the film: lines.json -> voiceB/ -> audio/voice.wav + timeline.json.

    python -I -X utf8 vo_voiceb.py prep        # write voiceB/lines.json in roheit_voice.py's format
    (cd voiceB && ../../../.venv-voice/Scripts/python.exe -X utf8 ../../../voice/roheit_voice.py --clarity --takes 4 --pauses)
    python -I -X utf8 vo_voiceb.py import      # voiceB/voice.mp3 + words.json -> audio/voice.wav + timeline.json

The film's timeline format is the same one vo.py writes, so build.py / render.py / audio.py run unchanged.
"""
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
LEAD = 2.3          # the brand open plays before the first line
VB = HERE / "voiceB"


def prep():
    rows = json.loads((HERE / "lines.json").read_text(encoding="utf8"))
    out = []
    for r in rows:
        lid, caption, pause = r[0], r[1], r[2]
        spoken = r[4] if len(r) > 4 else (r[3] if len(r) > 3 else caption)
        # empty Devanagari column = spoken in English; 5th field = what the clone actually says
        out.append([lid, "", caption, pause, spoken])
    VB.mkdir(exist_ok=True)
    (VB / "lines.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"wrote {VB / 'lines.json'} ({len(out)} lines)")


def imp():
    rows = json.loads((HERE / "lines.json").read_text(encoding="utf8"))
    words = json.loads((VB / "words.json").read_text(encoding="utf8"))
    raw = subprocess.run([FF, "-loglevel", "error", "-i", str(VB / "voice.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    first = min(w["s"] for w in words)
    shift = LEAD - first                       # first spoken word lands where the stock voice's did
    pad = np.zeros(max(0, int(shift * SR)), np.float32)
    voice = np.concatenate([pad, a[max(0, int(-shift * SR)):]])
    voice = voice / max(np.abs(voice).max(), 1e-6) * .89
    sf.write(HERE / "audio" / "voice.wav", voice, SR)
    lines = []
    for i, r in enumerate(rows):
        ws = [{"w": w["w"] + w.get("p", ""), "s": round(w["s"] + shift, 3), "e": round(w["e"] + shift, 3)} for w in words if w["l"] == i]
        if not ws:
            raise SystemExit(f"no words for line {i} ({r[0]})")
        lines.append({"id": r[0], "text": r[1], "s": ws[0]["s"], "e": ws[-1]["e"], "words": ws})
    end = lines[-1]["e"] + rows[-1][2]
    (HERE / "timeline.json").write_text(json.dumps({"voice": "Roheit Voice B (cloned)", "end": round(end, 3), "lines": lines}, indent=1), encoding="utf8")
    for l in lines:
        print(f"{l['s']:6.2f}-{l['e']:6.2f}  {l['id']:5} {l['text']}")


if __name__ == "__main__":
    {"prep": prep, "import": imp}[sys.argv[1]]()
