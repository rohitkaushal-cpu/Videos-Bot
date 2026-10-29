"""
Composite the final video — robust two-stage pipeline.

Why two stages: a single filter_complex that does (20-input concat) + (PNG
image-sequence overlay) in one pass deadlocks — the concat filter and the
image2 demuxer schedule frames differently and ffmpeg stalls (fps drops to 0,
0 bytes written). Splitting avoids it:

  Stage 1  per-segment clips: trim + scale/pad + normalize audio to 48k stereo.
           Each clip is a trivial, non-deadlocking graph. All clips share the
           exact same codec params so they can be concatenated by copy.
  Stage 2  concat the clips with the concat DEMUXER (one continuous input,
           not the concat filter) and overlay the PNG sequence in one simple
           pass. One base input + one overlay input = no scheduling stall.

Usage:
  python final.py            → renders/v1.mp4
  python final.py --denoise  → ClearerVoice audio denoise first
  python final.py --keep     → keep stage-1 clips (debug)

Requirements:
  ffmpeg on PATH; PNG frames in work/frames/ (run render.py full first);
  work/camera_src.mp4 (run pretranscode.py first — fast H.264 of the HEVC).
"""
import json, pathlib, subprocess, sys, shutil, math

ROOT      = pathlib.Path(__file__).parent
EDL_F     = ROOT / 'work' / 'edl.json'
FRAMES_D  = ROOT / 'work' / 'frames'
RENDERS_D = ROOT / 'renders'
SEG_D     = ROOT / 'work' / 'segments'
AUDIO_DEN = ROOT / 'work' / 'audio_denoised.wav'

# Fast H.264 intermediate of the iPhone HEVC source (pretranscode.py).
CAM_SRC_FAST = ROOT / 'work' / 'camera_src.mp4'
CAM_SRC_RAW  = pathlib.Path(r'E:\Videos\Ankit Bhatia\Vid 2 Raw Data\IMG_E3259.MOV')

DENO = '--denoise' in sys.argv
KEEP = '--keep' in sys.argv
FPS  = 25

RENDERS_D.mkdir(parents=True, exist_ok=True)
SEG_D.mkdir(parents=True, exist_ok=True)
OUT_F = RENDERS_D / 'v1.mp4'
BASE_F = ROOT / 'work' / 'base.mp4'

edl_data = json.loads(EDL_F.read_text())
segs     = edl_data['segments']
total    = edl_data['total_duration']

# Camera source + its AAC audio stream index.
if CAM_SRC_FAST.exists():
    CAM_FILE, CAM_AIDX = str(CAM_SRC_FAST), 1   # pretranscoded: v=0, aac=1
    print(f"Camera source: {CAM_SRC_FAST.name} (fast H.264)")
else:
    CAM_FILE, CAM_AIDX = str(CAM_SRC_RAW), 2    # raw HEVC: v=0, apple_apac=1, aac=2
    print(f"Camera source: {CAM_SRC_RAW.name} (raw HEVC — run pretranscode.py for speed)")

# ── optional denoise (speech enhancement on the camera audio) ───────────────
if DENO:
    print("Running ClearerVoice MossFormer2_SE_48K …")
    try:
        wav_in = ROOT / 'work' / 'audio_raw.wav'
        subprocess.run(['ffmpeg', '-y', '-i', CAM_FILE,
                        '-map', f'0:{CAM_AIDX}', '-ac', '1', '-ar', '48000',
                        '-vn', str(wav_in)], check=True)
        from clearervoice import ClearerVoice
        cv = ClearerVoice(task='speech_enhancement',
                          model_names=['MossFormer2_SE_48K'])
        cv(input_path=str(wav_in), online_write=False, output_path=str(AUDIO_DEN))
        print(f"Denoised audio → {AUDIO_DEN}")
    except ImportError:
        print("clearervoice not available — using raw audio")
        DENO = False

# ── verify PNG overlay frames ────────────────────────────────────────────────
n_frames = len(list(FRAMES_D.glob('frame_*.png'))) if FRAMES_D.exists() else 0
expected = math.ceil(total * FPS)
print(f"Overlay frames: {n_frames} (expected ~{expected})")
if n_frames < expected * 0.8:
    print("Too few frames. Run:  python render.py full")
    sys.exit(1)

# Shared encode params so every segment clip is concat-copy compatible.
V_ENC = ['-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p',
         '-r', str(FPS), '-g', str(FPS * 2)]
A_ENC = ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-ac', '2']
VF_FIT = (f"fps={FPS},scale=1920:1080:force_original_aspect_ratio=decrease,"
          f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1")

def run(cmd, label):
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"\nERROR in {label}: ffmpeg returned {r.returncode}")
        sys.exit(r.returncode)

# ── STAGE 1: render each segment to its own clip ─────────────────────────────
print(f"\nStage 1 — rendering {len(segs)} segment clips …")
clip_paths = []
for i, seg in enumerate(segs):
    out = SEG_D / f"seg_{i:02d}.mp4"
    clip_paths.append(out)
    dur = seg['out_end'] - seg['out_start']
    stype = seg['type']

    if stype == 'cam':
        ss = seg['src_start']; t = seg['src_end'] - seg['src_start']
        cmd = ['ffmpeg', '-y', '-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', CAM_FILE,
               '-map', '0:0', '-map', f'0:{CAM_AIDX}',
               '-vf', VF_FIT, *V_ENC, *A_ENC, str(out)]
    elif stype == 'broll':
        ss = seg['src_start']; t = seg['src_end'] - seg['src_start']
        cmd = ['ffmpeg', '-y',
               '-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', seg['src'],
               '-f', 'lavfi', '-t', f'{dur:.3f}', '-i', 'anullsrc=r=48000:cl=stereo',
               '-map', '0:v:0', '-map', '1:a:0',
               '-vf', VF_FIT, *V_ENC, *A_ENC, '-shortest', str(out)]
    else:  # overlay-only → black base, silent
        cmd = ['ffmpeg', '-y',
               '-f', 'lavfi', '-t', f'{dur:.3f}', '-i',
               f'color=c=0x0A1628:s=1920x1080:r={FPS}',
               '-f', 'lavfi', '-t', f'{dur:.3f}', '-i', 'anullsrc=r=48000:cl=stereo',
               '-map', '0:v:0', '-map', '1:a:0',
               *V_ENC, *A_ENC, '-shortest', str(out)]

    run(cmd, f"stage1 seg {i:02d} ({stype})")
    print(f"  seg_{i:02d}  {stype:8s}  {dur:5.2f}s  → {out.name}")

# ── STAGE 1b: concat clips (demuxer, stream copy) → base.mp4 ──────────────────
print("\nStage 1b — concatenating clips (copy) → base.mp4 …")
list_f = SEG_D / 'list.txt'
list_f.write_text(''.join(f"file '{p.as_posix()}'\n" for p in clip_paths))
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', str(list_f),
     '-c', 'copy', str(BASE_F)], "stage1b concat")

# ── STAGE 2: overlay PNG sequence onto base in one simple pass ────────────────
print("\nStage 2 — overlaying PNG sequence → v1.mp4 …")
audio_map = []
if DENO and AUDIO_DEN.exists():
    # swap in denoised audio as a third input
    cmd = ['ffmpeg', '-y',
           '-i', str(BASE_F),
           '-framerate', str(FPS), '-i', str(FRAMES_D / 'frame_%06d.png'),
           '-i', str(AUDIO_DEN),
           '-filter_complex',
           '[1:v]format=rgba[ov];[0:v][ov]overlay=0:0:shortest=1,format=yuv420p[v]',
           '-map', '[v]', '-map', '2:a']
else:
    cmd = ['ffmpeg', '-y',
           '-i', str(BASE_F),
           '-framerate', str(FPS), '-i', str(FRAMES_D / 'frame_%06d.png'),
           '-filter_complex',
           '[1:v]format=rgba[ov];[0:v][ov]overlay=0:0:shortest=1,format=yuv420p[v]',
           '-map', '[v]', '-map', '0:a']

cmd += ['-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-r', str(FPS), '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-ac', '2',
        '-movflags', '+faststart', str(OUT_F)]
run(cmd, "stage2 overlay")

out_mb = OUT_F.stat().st_size / 1024 / 1024
print(f"\nDone: {OUT_F}  ({out_mb:.1f} MB,  {int(total//60)}:{int(total%60):02d})")

if not KEEP:
    shutil.rmtree(SEG_D, ignore_errors=True)
    BASE_F.unlink(missing_ok=True)

dst = pathlib.Path(r'E:\Downloads') / 'abstraxn-agent-infra-v1.mp4'
shutil.copy2(str(OUT_F), str(dst))
print(f"Delivered → {dst}")
