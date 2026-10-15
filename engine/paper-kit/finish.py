"""Finish a paper reel once its voice exists: build, render, mix, preview sheet, copy to Downloads.

python finish.py <folder>   e.g. paper-kodak
"""
import os
import pathlib
import shutil
import subprocess
import sys

import imageio_ffmpeg

REELS = pathlib.Path(__file__).parent.parent
d = REELS / sys.argv[1]
run = lambda *a: subprocess.run([sys.executable, *a], cwd=d, check=True, capture_output=True, text=True)
run("build_html.py")
r = run("render.py"); print(r.stdout.strip().splitlines()[-1])
r = run("audio.py"); print(r.stdout.strip().splitlines()[-1])
mp4 = d / f"{d.name}-reel.mp4"
ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff, "-y", "-v", "error", "-i", str(mp4), "-vf", "fps=1/3,scale=216:384,tile=10x3:padding=4:color=black", "-frames:v", "1", str(d / "review" / "final_sheet.jpg")], check=True)
dur = [l.strip() for l in subprocess.run([ff, "-i", str(mp4)], capture_output=True, text=True).stderr.splitlines() if "Duration" in l][0]
dl = pathlib.Path(os.environ["USERPROFILE"]) / "Downloads"
shutil.copy(mp4, dl / mp4.name)
print(d.name, dur.split(",")[0], f"{mp4.stat().st_size / 1e6:.1f} MB -> Downloads")
