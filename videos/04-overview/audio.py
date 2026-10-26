"""Film 04 sound: music-led like the Joule Work reference, with soft UI sounds, then mux.

Reads the cue list and music plan straight from film/index.html (window.CUES, window.MUSIC, window.END),
so picture and sound share one source of truth.
    python -I -X utf8 audio.py            -> audio/mix.wav (-14 LUFS) + renders/abstraxn-one-workflow.mp4
"""
import asyncio
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
SFX = HERE.parent / "01-the-email" / "audio" / "sfx"
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
MUSIC_OFFSET = 4.0          # skip the track's sparse intro so the bed is already moving at 0:00
db = lambda x: 10 ** (x / 20)


async def plan():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto((HERE / "film" / "index.html").resolve().as_uri())
        out = await pg.evaluate("({cues: window.CUES, music: window.MUSIC, end: window.END})")
        await b.close()
        return out


def load(path, start=0.0):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(start), "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def ramp(g, t0, t1, v0, v1):
    a, b = max(0, int(t0 * SR)), min(len(g), int(t1 * SR))
    if b > a:
        g[a:b] = np.linspace(v0, v1, b - a)


def main():
    P = asyncio.run(plan())
    END = P["end"]
    N = int(END * SR)
    music = load(HERE / "audio" / "music.mp3", MUSIC_OFFSET)[:N]
    music = np.pad(music, ((0, max(0, N - len(music))), (0, 0)))
    g = np.ones(N)
    ramp(g, 0, 1.2, 0, 1)
    for a, b in P["music"]["cuts"]:                        # silence beats: quick dip out, gentle return
        ramp(g, a - .12, a, 1, 0)
        g[int(a * SR):int(b * SR)] = 0
        ramp(g, b, b + .5, 0, 1)
    ramp(g, END - 2.6, END, 1, 0)
    music *= g[:, None]

    fx = np.zeros((N, 2), np.float32)
    for t, name, gain in P["cues"]:
        clip = load(SFX / f"{name}.mp3")
        a = int(t * SR)
        seg = clip[:max(0, N - a)] * db(gain)
        fx[a:a + len(seg)] += seg

    mix = music * db(-3) + fx
    mix = mix / max(np.abs(mix).max(), 1e-6) * .9
    raw = HERE / "audio" / "mix_raw.wav"
    sf.write(raw, mix, SR)
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1:LRA=9:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,alimiter=limit=0.8:level=false")
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), str(HERE / "audio" / "mix.wav")], check=True)
    out = HERE / "renders" / "abstraxn-one-workflow.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-framerate", "30", "-i", str(HERE / "renders" / "frames" / "%05d.jpg"), "-i", str(HERE / "audio" / "mix.wav"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
