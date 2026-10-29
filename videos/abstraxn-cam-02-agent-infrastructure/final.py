"""
Composite the final video.

Architecture: per-segment inputs → concat → overlay PNG sequence → encode

Each EDL segment becomes a trimmed ffmpeg input (using -ss/-t which avoids
the split/reuse problem of filter_complex trim on the same stream).
The PNG overlay frames are rendered by render.py at 25fps.

Usage:
  python final.py            → renders/v1.mp4
  python final.py --dry-run  → print ffmpeg command only
  python final.py --denoise  → run ClearerVoice on audio first

Requirements:
  ffmpeg on PATH, Playwright frames at work/frames/ (run render.py full first)
"""
import json, pathlib, subprocess, sys, shutil, math

ROOT     = pathlib.Path(__file__).parent
EDL_F    = ROOT / 'work' / 'edl.json'
FRAMES_D = ROOT / 'work' / 'frames'
RENDERS_D= ROOT / 'renders'
AUDIO_SRC= pathlib.Path(r'E:\Videos\Ankit Bhatia\Vid 2 Raw Data\IMG_E3259.MOV')
AUDIO_DEN= ROOT / 'work' / 'audio_denoised.wav'

# Pre-transcoded intermediate (H.264, fast decode, run pretranscode.py first)
# When this exists, final.py uses it instead of the raw HEVC source.
# The pre-transcoded file maps: :0 = video, :1 = AAC audio (apple_apac removed)
CAM_SRC_FAST = ROOT / 'work' / 'camera_src.mp4'

DRY   = '--dry-run' in sys.argv
DENO  = '--denoise' in sys.argv
FPS   = 25

RENDERS_D.mkdir(parents=True, exist_ok=True)
OUT_F = RENDERS_D / 'v1.mp4'

edl_data = json.loads(EDL_F.read_text())
segs     = edl_data['segments']
total    = edl_data['total_duration']

# ── Step 0: optionally denoise audio ─────────────────────────────────────────
if DENO:
    print("Running ClearerVoice MossFormer2_SE_48K …")
    try:
        wav_in = ROOT / 'work' / 'audio_raw.wav'
        subprocess.run([
            'ffmpeg', '-y', '-i', str(AUDIO_SRC),
            '-ac', '1', '-ar', '48000', '-vn', str(wav_in)
        ], check=True)
        from clearervoice import ClearerVoice
        cv = ClearerVoice(task='speech_enhancement',
                          model_names=['MossFormer2_SE_48K'])
        cv(input_path=str(wav_in), online_write=False,
           output_path=str(AUDIO_DEN))
        print(f"Denoised audio saved → {AUDIO_DEN}")
    except ImportError:
        print("clearervoice not available — using raw audio")
        DENO = False

AUDIO_F = AUDIO_DEN if AUDIO_DEN.exists() else AUDIO_SRC
print(f"Audio source: {AUDIO_F.name}")

# ── Step 1: verify frames ─────────────────────────────────────────────────────
n_frames = len(list(FRAMES_D.glob('frame_*.png'))) if FRAMES_D.exists() else 0
expected = math.ceil(total * FPS)
print(f"Overlay frames: {n_frames} (expected ~{expected})")
if n_frames < expected * 0.8 and not DRY:
    print("Too few frames. Run:  python render.py full")
    sys.exit(1)

# ── Step 2: build ffmpeg command ──────────────────────────────────────────────
# Strategy: one ffmpeg input per EDL segment (using -ss/-t for pre-trim),
# then concat filter, then overlay the PNG image sequence, then encode.
#
# Input numbering:
#   0..N-1  = trimmed video segments (one per EDL entry)
#   N       = PNG image sequence (overlay, 25fps)
#   N+1     = audio source (full clip; we build audio concat from it)

cmd = ['ffmpeg', '-y']

# Use fast H.264 intermediate if available, else raw HEVC (slow)
if CAM_SRC_FAST.exists():
    CAM_FILE   = str(CAM_SRC_FAST)
    CAM_AUDIO  = ':a:0'   # pre-transcoded: no apple_apac, audio is stream 1 → index 0
    print(f"Using fast intermediate: {CAM_SRC_FAST.name}")
else:
    CAM_FILE   = None  # filled per-segment from EDL src
    CAM_AUDIO  = ':a:1'   # raw HEVC: skip apple_apac (:a:0), use AAC (:a:1)
    print("WARNING: work/camera_src.mp4 not found — using raw HEVC (will be slow)")
    print("  Run:  python pretranscode.py")

seg_inputs = []  # (input_index, src_type)
inp_idx    = 0

for seg in segs:
    out_s = seg['out_start']
    out_e = seg['out_end']
    dur   = out_e - out_s

    if seg['type'] == 'cam':
        src = CAM_FILE if CAM_FILE else seg['src']
        ss  = seg['src_start']
        t   = seg['src_end'] - seg['src_start']
        cmd += ['-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', src]
        seg_inputs.append((inp_idx, 'cam', ss, t, dur))

    elif seg['type'] == 'broll':
        src = seg['src']
        ss  = seg['src_start']
        t   = seg['src_end'] - seg['src_start']
        cmd += ['-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', src]
        seg_inputs.append((inp_idx, 'broll', ss, t, dur))

    elif seg['type'] == 'overlay':
        # Black video source — no input file needed yet; handle via lavfi color
        seg_inputs.append((inp_idx, 'overlay', 0, dur, dur))
        cmd += ['-f', 'lavfi', '-t', f'{dur:.3f}',
                '-i', f'color=black:size=1920x1080:rate={FPS}']

    inp_idx += 1

N = inp_idx  # total segment inputs

# PNG overlay image sequence
cmd += [
    '-framerate', str(FPS),
    '-i', str(FRAMES_D / 'frame_%06d.png')
]
ovl_idx = N  # input index of overlay PNG sequence
# NOTE: no separate full-audio input — we use each cam input's own AAC stream
#       (:a:1 selects the second audio stream = AAC stereo, skipping apple_apac)

# ── Build filter_complex ──────────────────────────────────────────────────────
fc_parts = []
concat_v  = []
concat_a  = []

for i, si in enumerate(seg_inputs):
    inp, stype, ss, t_len, out_dur = si
    vlabel = f'v{i}'
    alabel = f'a{i}'

    if stype == 'cam':
        # Video: normalize fps and size (input is already ss/t trimmed)
        fc_parts.append(
            f"[{inp}:v]fps={FPS},scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2[{vlabel}]"
        )
        # Audio: CAM_AUDIO is ':a:0' for pre-transcoded (no apple_apac) or ':a:1' for raw HEVC
        fc_parts.append(
            f"[{inp}{CAM_AUDIO}]asetpts=PTS-STARTPTS[{alabel}]"
        )

    elif stype == 'broll':
        # Video: normalize fps and size
        fc_parts.append(
            f"[{inp}:v]fps={FPS},scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2[{vlabel}]"
        )
        # Audio: silence (broll is Gemini 3D animation, no speech)
        fc_parts.append(
            f"aevalsrc=0:c=mono:s=48000:d={out_dur:.3f}[{alabel}]"
        )

    else:  # overlay-only segment — black video, silence
        fc_parts.append(
            f"[{inp}:v]fps={FPS}[{vlabel}]"
        )
        fc_parts.append(
            f"aevalsrc=0:c=mono:s=48000:d={out_dur:.3f}[{alabel}]"
        )

    concat_v.append(f"[{vlabel}]")
    concat_a.append(f"[{alabel}]")

# Concat all segments
n = len(segs)
fc_parts.append(
    ''.join(concat_v) + f"concat=n={n}:v=1:a=0[vcam]"
)
fc_parts.append(
    ''.join(concat_a) + f"concat=n={n}:v=0:a=1[acam]"
)

# Overlay PNG sequence on top of camera composite
# PNG frames are RGBA transparent — overlay composites cleanly
fc_parts.append(
    f"[{ovl_idx}:v]fps={FPS},format=rgba[ovl]"
)
fc_parts.append(
    f"[vcam][ovl]overlay=0:0:shortest=1[vfinal]"
)

filter_complex = '; '.join(fc_parts)

cmd += [
    '-filter_complex', filter_complex,
    '-map', '[vfinal]',
    '-map', '[acam]',
    # Video codec
    '-c:v', 'libx264',
    '-crf', '16',
    '-preset', 'slow',
    '-pix_fmt', 'yuv420p',
    '-color_primaries', 'bt709',
    '-color_trc', 'bt709',
    '-colorspace', 'bt709',
    '-r', str(FPS),
    # Audio codec
    '-c:a', 'aac',
    '-b:a', '320k',
    '-ar', '48000',
    '-ac', '2',
    str(OUT_F),
]

if DRY:
    print("\nFFmpeg command:")
    # Pretty-print, one arg per line
    for j in range(0, len(cmd), 1):
        print(f"  {cmd[j]}")
    print(f"\nFilter complex:\n{filter_complex}")
    sys.exit(0)

print(f"\nRendering → {OUT_F}")
print(f"Duration:  {total:.1f}s  ({int(total//60)}:{int(total%60):02d})")
print(f"Segments:  {n}")
print("Running ffmpeg …\n")

result = subprocess.run(cmd)

if result.returncode != 0:
    print(f"\nERROR: ffmpeg returned {result.returncode}")
    sys.exit(result.returncode)

out_mb = OUT_F.stat().st_size / 1024 / 1024
print(f"\nDone: {OUT_F}  ({out_mb:.1f} MB)")

# Deliver to E:\Downloads
dst = pathlib.Path(r'E:\Downloads') / 'abstraxn-agent-infra-v1.mp4'
shutil.copy2(str(OUT_F), str(dst))
print(f"Delivered → {dst}")
