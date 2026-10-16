"""Assemble film 02's dialogue: dialogue.json + voiceB/ + audio/lines/ -> audio/dialogue.wav + timeline.json.

Each line keeps its own words and a per-frame loudness curve (talk.json) so the agent characters
move their bodies when they speak. Gaps between lines set the film's rhythm.
    python -I -X utf8 dialogue.py
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR, FPS = 48000, 30
OPEN = 3.2            # cold open before the first line
GAP_BEFORE = {"d02": .5, "d03": .45, "d04": 1.0, "d05": .45, "d06": 4.2, "d07": .45, "d08": .9,
              "d09": .4, "d10": .9, "d11": .55, "d12": .4, "d13": 1.0, "d14": .45}
TAIL = 6.0            # end card after the last line
VOL = {"meera_agent": 1.0, "arjun_agent": .92, "priya_agent": .92, "meera": .9, "arjun": .9, "priya": .9}


def load(path):
    raw = subprocess.run([FF, "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim(a):
    idx = np.where(np.abs(a) > .01)[0]
    if not len(idx):
        return a, 0.0
    s, e = max(0, idx[0] - int(.03 * SR)), min(len(a), idx[-1] + int(.08 * SR))
    return a[s:e], s / SR


def main():
    D = json.loads((HERE / "dialogue.json").read_text(encoding="utf8"))
    vb_words = json.loads((HERE / "voiceB" / "words.json").read_text(encoding="utf8"))
    vb_audio = load(HERE / "voiceB" / "voice.mp3")
    vb_ids = [r[0] for r in json.loads((HERE / "voiceB" / "lines.json").read_text(encoding="utf8"))]
    t = OPEN
    out = [np.zeros(int(OPEN * SR), np.float32)]
    lines = []
    for row in D["lines"]:
        lid, spk, text = row[0], row[1], row[2]
        t += GAP_BEFORE.get(lid, 0)
        out.append(np.zeros(int(GAP_BEFORE.get(lid, 0) * SR), np.float32))
        if D["voices"][spk]["engine"] == "voiceB":
            li = vb_ids.index(lid)
            ws = [w for w in vb_words if w["l"] == li]
            a0, a1 = ws[0]["s"] - .06, ws[-1]["e"] + .12
            clip = vb_audio[int(a0 * SR):int(a1 * SR)]
            words = [{"w": w["w"] + w.get("p", ""), "s": w["s"] - a0, "e": w["e"] - a0} for w in ws]
        else:
            clip, off = trim(load(HERE / "audio" / "lines" / f"{lid}.mp3"))
            raw = json.loads((HERE / "audio" / "lines" / f"{lid}.words.json").read_text())
            words = [{"w": w["w"], "s": max(0, w["s"] - off), "e": max(0, w["e"] - off)} for w in raw]
        clip = clip / max(np.abs(clip).max(), 1e-6) * .85 * VOL[spk]
        dur = len(clip) / SR
        # loudness per video frame -> how much the speaking character moves
        n = int(np.ceil(dur * FPS))
        talk = [float(np.sqrt(np.mean(clip[int(i / FPS * SR):int((i + 1) / FPS * SR)] ** 2) + 1e-12)) for i in range(n)]
        mx = max(talk) or 1
        talk = [round(min(1, v / mx * 1.25), 3) for v in talk]
        lines.append({"id": lid, "speaker": spk, "text": text, "s": round(t, 3), "e": round(t + dur, 3),
                      "words": [{"w": w["w"], "s": round(t + w["s"], 3), "e": round(t + w["e"], 3)} for w in words], "talk": talk})
        out.append(clip.astype(np.float32))
        t += dur
    end = t + TAIL
    out.append(np.zeros(int(TAIL * SR), np.float32))
    sf.write(HERE / "audio" / "dialogue.wav", np.concatenate(out), SR)
    (HERE / "timeline.json").write_text(json.dumps({"fps": FPS, "end": round(end, 3), "lines": lines}, indent=1), encoding="utf8")
    for l in lines:
        print(f"{l['s']:6.2f}-{l['e']:6.2f}  {l['id']} {l['speaker']:12} {l['text'][:60]}")
    print("END", round(end, 2))


if __name__ == "__main__":
    main()
