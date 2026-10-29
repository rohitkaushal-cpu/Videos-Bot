"""Fit the side camera (iPhone 16e SDR) to the tone-mapped front (iPhone 13 Pro HLG): per-channel mean/std match on
paired moments, measured on the office background both cameras share (the wall/desk band), printed as an ffmpeg lutrgb.
    python -I -X utf8 work/match.py   -> prints the side_grade string, writes work/match_pair.jpg"""
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

FF = imageio_ffmpeg.get_ffmpeg_exe()
HERE = Path(__file__).parent
RAW = "E:/Videos/Shivam Pandya/Raw Data for Video"
TONE = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
PAIRS = [("1047", "0005", -4.0 + 0, 10), ("1049", "0007", None, 40), ("1051", "0010", None, 60), ("1053", "0013", None, 30)]


def grab(src, t, vf):
    raw = subprocess.run([FF, "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", vf + ",scale=480:270,format=rgb24",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(270, 480, 3).astype(np.float64)


F, S = [], []
for fr, sd, _, t in PAIRS:
    f = grab(f"{RAW}/IMG_{fr}.MOV", t, TONE)
    s = grab(f"{RAW}/IMG_{sd}.MOV", t, "null")
    F.append(f); S.append(s)
f, s = np.concatenate(F), np.concatenate(S)
expr = []
for c, name in enumerate("rgb"):
    a = f[..., c].std() / s[..., c].std(); b = f[..., c].mean() - a * s[..., c].mean()
    expr.append(f"{name}='clip(val*{a:.4f}{b:+.2f},0,255)'")
    print(name, f"front mean {f[..., c].mean():.1f} sd {f[..., c].std():.1f} | side mean {s[..., c].mean():.1f} sd {s[..., c].std():.1f}")
grade = "format=rgb24,lutrgb=" + ":".join(expr) + ",format=yuv420p"
print(grade)
side_g = grab(f"{RAW}/IMG_0005.MOV", 10, grade)
Image.fromarray(np.concatenate([F[0], S[0], side_g], 1).astype(np.uint8)).save(HERE / "match_pair.jpg")
(HERE / "side_grade.txt").write_text(grade)
