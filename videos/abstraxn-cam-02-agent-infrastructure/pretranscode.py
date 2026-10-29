"""
Pre-transcode the iPhone 17 HEVC Main 10 + Dolby Vision source to H.264.
This makes composite encoding ~20x faster by avoiding slow CPU HEVC decode.

Run once:
  python pretranscode.py

Output: work/camera_src.mp4  (H.264 CRF18, ultrafast, AAC stereo)
"""
import pathlib, subprocess, sys

ROOT      = pathlib.Path(__file__).parent
SRC       = pathlib.Path(r'E:\Videos\Ankit Bhatia\Vid 2 Raw Data\IMG_E3259.MOV')
OUT       = ROOT / 'work' / 'camera_src.mp4'

OUT.parent.mkdir(parents=True, exist_ok=True)

if OUT.exists() and '--force' not in sys.argv:
    print(f"Already exists: {OUT}  (pass --force to redo)")
    sys.exit(0)

print(f"Transcoding {SRC.name} → {OUT.name}")
print("Using -preset ultrafast (input-only intermediate, quality doesn't matter)")
print("This takes ~1-2 minutes …")

cmd = [
    'ffmpeg', '-y',
    # Hardware-accelerated decode where possible
    '-hwaccel', 'auto',
    '-i', str(SRC),
    # Map: video stream 0, AAC audio stream 2 (skipping apple_apac stream 1)
    '-map', '0:0',
    '-map', '0:2',
    '-c:v', 'libx264',
    '-preset', 'ultrafast',
    '-crf', '18',
    '-pix_fmt', 'yuv420p',
    '-vf', 'colormatrix=bt2020:bt709',   # HDR→SDR tone-map (simple)
    '-c:a', 'copy',
    str(OUT),
]

result = subprocess.run(cmd)
if result.returncode != 0:
    print(f"\nERROR: ffmpeg returned {result.returncode}")
    sys.exit(result.returncode)

size_mb = OUT.stat().st_size / 1024 / 1024
print(f"\nDone: {OUT}  ({size_mb:.0f} MB)")
print("Now update final.py to use work/camera_src.mp4, then re-run final.py")
