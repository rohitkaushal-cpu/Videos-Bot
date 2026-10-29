"""
Master the audio of renders/v1.mp4 and mux back without re-encoding video.

Chain:  highpass 75Hz  →  gentle afftdn denoise  →  two-pass loudnorm to -14 LUFS
Output: renders/v1_mastered.mp4  (video stream-copied, audio AAC 320k)

The camera lavalier was recorded at low gain (~-33 LUFS integrated); publishing
target is -14 LUFS, so ~+19 dB of makeup gain is needed. The denoise keeps that
gain from lifting room hiss. Two-pass loudnorm is used for accurate linear gain
(no pumping on speech).

Usage:  python master_audio.py
"""
import json, re, subprocess, pathlib, sys

ROOT    = pathlib.Path(__file__).parent
IN_MP4  = ROOT / 'renders' / 'v1.mp4'
WORK    = ROOT / 'work'
DN_WAV  = WORK / 'v1_audio_dn.wav'
OUT_MP4 = ROOT / 'renders' / 'v1_mastered.mp4'

I_TARGET, TP, LRA = -14.0, -1.5, 11.0
DENOISE = "highpass=f=75,afftdn=nf=-21"

def run(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=capture, text=True)
    if r.returncode != 0:
        if capture:
            print(r.stderr)
        print(f"ffmpeg failed ({r.returncode})"); sys.exit(1)
    return r

# 1) denoise to intermediate wav
print("1/4  denoise (highpass + afftdn) …")
run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(IN_MP4),
     '-vn', '-af', DENOISE, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le',
     str(DN_WAV)])

# 2) loudnorm measurement pass (on the denoised wav)
print("2/4  measure loudness …")
meas = run(['ffmpeg', '-hide_banner', '-i', str(DN_WAV),
            '-af', f'loudnorm=I={I_TARGET}:TP={TP}:LRA={LRA}:print_format=json',
            '-f', 'null', 'NUL'], capture=True)
m = re.search(r'\{[^{}]*"input_i"[\s\S]*?\}', meas.stderr)
if not m:
    print("Could not parse loudnorm JSON:\n", meas.stderr[-2000:]); sys.exit(1)
d = json.loads(m.group(0))
print(f"     measured I={d['input_i']} LUFS  TP={d['input_tp']}  LRA={d['input_lra']}")

# 3) loudnorm apply pass (linear, two-pass) → mux with video copy in one step
print("3/4  apply loudnorm + mux (video copy) …")
ln = (f"loudnorm=I={I_TARGET}:TP={TP}:LRA={LRA}:"
      f"measured_I={d['input_i']}:measured_TP={d['input_tp']}:"
      f"measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:"
      f"offset={d['target_offset']}:linear=true")
run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
     '-i', str(IN_MP4), '-i', str(DN_WAV),
     '-filter_complex', f'[1:a]{ln}[a]',
     '-map', '0:v:0', '-map', '[a]',
     '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-ac', '2',
     '-movflags', '+faststart', str(OUT_MP4)])

# 4) verify
print("4/4  verify integrated loudness …")
chk = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(OUT_MP4),
           '-af', 'ebur128=framelog=verbose', '-f', 'null', 'NUL'], capture=True)
mi = re.findall(r'I:\s*(-?\d+\.\d+)\s*LUFS', chk.stderr)
print(f"     output integrated: {mi[-1] if mi else '?'} LUFS  (target {I_TARGET})")

import shutil
dst = pathlib.Path(r'E:\Downloads') / 'abstraxn-agent-infra-v1.mp4'
shutil.copy2(str(OUT_MP4), str(dst))
size_mb = OUT_MP4.stat().st_size / 1024 / 1024
print(f"\nDone: {OUT_MP4}  ({size_mb:.1f} MB)")
print(f"Delivered → {dst}")
