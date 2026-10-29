"""v2 voice (Rohit: "improve the voice", "remove the background noise, bottles"):
ClearerVoice MossFormer2_SE_48K output (work/cv_denoise.py) -> soft pause expander -> EQ fitted toward the SAP presenters'
long-term spectrum -> gentle compression, de-ess -> -14 LUFS.   -> work/voice.wav (what final.py mixes)
    python -I -X utf8 work/voice_v2.py [--measure]"""
import json, subprocess, sys
from pathlib import Path
import imageio_ffmpeg, numpy as np, soundfile as sf
from scipy.signal import welch

HERE = Path(__file__).parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
y, sr = sf.read(HERE / "work/aud/voice_cv.wav", dtype="float64"); assert sr == SR
y = y if y.ndim == 1 else y.mean(1)

# soft expander: 10 ms frames under (speech level - 32 dB) for 120 ms+ are pauses; pull them 14 dB down, 20 ms ramps
h = 480
e = 20 * np.log10(np.sqrt((np.pad(y, (0, -len(y) % h)).reshape(-1, h) ** 2).mean(1)) + 1e-9)
quiet = e < np.percentile(e, 90) - 32
run = np.zeros_like(quiet)
i = 0
while i < len(quiet):
    j = i
    while j < len(quiet) and quiet[j] == quiet[i]:
        j += 1
    if quiet[i] and j - i >= 12:
        run[i + 2:j - 2] = True
    i = j
g = np.where(run, 10 ** (-14 / 20), 1.0)
k = 4; g = np.convolve(g, np.ones(k) / k, mode="same")
g = np.repeat(g, h)[:len(y)]
y = y * g
pre = HERE / "work/aud/voice_exp.wav"; sf.write(pre, y, SR, subtype="FLOAT")

# EQ toward the SAP presenters (what-is + expert), measured in octave bands against the 200-5000 Hz total
CHAIN = ("highpass=f=70:p=2,"
         "lowshelf=f=150:g=3.5:t=q:w=0.7,"
         "equalizer=f=450:t=q:w=1.0:g=-2.5,"
         "equalizer=f=950:t=q:w=0.9:g=3.5,"
         "equalizer=f=3400:t=q:w=1.1:g=1.2,"
         "highshelf=f=5200:g=6:t=q:w=0.6,"
         "equalizer=f=15000:t=q:w=0.7:g=-4,"
         "deesser=i=0.18:m=0.5:f=0.5,"
         "acompressor=threshold=-21dB:ratio=2.5:attack=6:release=110:makeup=1.5")
mid = HERE / "work/aud/voice_eq.wav"
subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(pre), "-af", CHAIN, "-ar", str(SR), "-c:a", "pcm_f32le", str(mid)], check=True)
p1 = subprocess.run([FF, "-hide_banner", "-i", str(mid), "-af", "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(mid), "-af", ln, "-ar", str(SR), "-c:a", "pcm_s24le", str(HERE / "work/voice.wav")], check=True)
print("wrote work/voice.wav")

if "--measure" in sys.argv:
    bands = [(80, 160), (160, 315), (315, 630), (630, 1250), (1250, 2500), (2500, 5000), (5000, 8000), (8000, 12000), (12000, 16000)]
    def prof(path):
        x, s = sf.read(path); x = x if x.ndim == 1 else x.mean(1)
        f, P = welch(x, s, nperseg=8192); tot = P[(f >= 200) & (f < 5000)].sum()
        return np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() / tot) for a, b in bands])
    tgt = (prof(HERE / "work/aud/sap_whatis.wav") + prof(HERE / "work/aud/sap_expert.wav")) / 2
    for nm, pth in [("target", None), ("raw", HERE / "work/voice_raw.wav"), ("v1", HERE / "work/aud/work_voice.wav"), ("v2", HERE / "work/voice.wav")]:
        v = tgt if pth is None else prof(pth)
        print(f"{nm:7}", " ".join(f"{x:6.1f}" for x in v), "" if pth is None else f"  dev {np.abs(v - tgt)[:8].mean():.2f} dB")
