"""Film 04 sound: music-led like the Joule Work reference, with soft UI sounds, then mux.

Mixes music/score.wav (original score) and music/sfx.wav (per-animation sound design); END comes from film/index.html.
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
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
MUSIC_DB, FX_DB = -2.0, 12.0
db = lambda x: 10 ** (x / 20)


async def plan():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.goto((HERE / "film" / "index.html").resolve().as_uri())
        out = await pg.evaluate("({end: window.END})")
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

    def wav(name):
        x, sr = sf.read(HERE / "music" / name, dtype="float32", always_2d=True)
        assert sr == SR, (name, sr)
        return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]

    music = wav("score.wav")                               # original score, arranged to the cut (music/score.py)
    fx = wav("sfx.wav")                                    # one designed sound per animation (music/sfx.py)
    env = np.convolve(np.abs(fx).max(1), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
    duck = 1 - .3 * np.clip(env / .05, 0, 1)               # music dips ~3 dB under each UI sound so it reads
    mix = music * duck[:, None] * db(MUSIC_DB) + fx * db(FX_DB)
    mix = mix / max(np.abs(mix).max(), 1e-6) * .9
    raw = HERE / "audio" / "mix_raw.wav"
    sf.write(raw, mix, SR)
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-2:LRA=9:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-2:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,volume=1.2dB,aresample=192000,alimiter=limit=0.7:level=false,aresample=48000")  # true-peak safe for AAC
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), str(HERE / "audio" / "mix.wav")], check=True)
    out = HERE / "renders" / "abstraxn-one-workflow.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-framerate", "30", "-i", str(HERE / "renders" / "frames" / "%05d.jpg"), "-i", str(HERE / "audio" / "mix.wav"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
