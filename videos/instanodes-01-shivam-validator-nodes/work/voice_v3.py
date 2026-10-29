"""v3 voice (Rohit on v2: "voice break and background noise from 0:18", "voice is no good, check it properly").
v2's causes: a clipped take (1051) mixed with 1054, the voice written as 24-bit (peaks cut flat), an EQ fitted to SAP *mixes*
(music included), and a pause expander that made the floor jump between takes. v3: one take (1054), float throughout,
declip -> ClearerVoice 48k -> a light, standard voice chain, no gating; candidates scored with DNSMOS (whole + every 10 s).
    python -I -X utf8 work/voice_v3.py stage1      -> work/aud/v3_declip.wav (then run cv_denoise.py on it in the py3.12 venv)
    python -I -X utf8 work/voice_v3.py stage2      -> candidates, DNSMOS table, the winner to work/voice.wav"""
import json, subprocess, sys
from pathlib import Path
import imageio_ffmpeg, librosa, numpy as np, soundfile as sf

HERE = Path(__file__).parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
A = HERE / "work/aud"
SR = 48000


def ff(src, dst, af):
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), "-c:a", "pcm_f32le", str(dst)], check=True)


def dns(path):
    from speechmos import dnsmos
    y, _ = librosa.load(path, sr=16000, mono=True)
    def sc(seg):
        seg = seg / max(1e-6, np.abs(seg).max()) * .9
        r = dnsmos.run(seg, 16000); return r["ovrl_mos"], r["sig_mos"], r["bak_mos"], r["p808_mos"]
    whole = sc(y)
    win = [sc(y[i:i + 160000])[0] for i in range(0, len(y) - 80000, 160000)]
    return whole, win


if sys.argv[1] == "stage1":
    x, sr = sf.read(HERE / "work/voice_raw.wav", dtype="float64"); assert sr == SR
    print("raw peak", round(float(np.abs(x).max()), 3), "samples > .98:", int((np.abs(x) > .98).sum()))
    sf.write(A / "v3_raw_half.wav", x * .5, SR, subtype="FLOAT")      # headroom so the declipper sees the flat tops whole
    ff(A / "v3_raw_half.wav", A / "v3_declip.wav", "adeclip=window=55:overlap=75:arorder=8:threshold=8:hsize=1000:method=s")
    print("wrote", A / "v3_declip.wav")
else:
    cv = A / "v3_cv.wav"
    CHAIN = ("highpass=f=80:p=2,equalizer=f=260:t=q:w=1.0:g=-1.5,equalizer=f=4500:t=q:w=1.0:g=1.5,"
             "highshelf=f=10000:g=1.5:t=q:w=0.7,deesser=i=0.2:m=0.5:f=0.5,"
             "acompressor=threshold=-22dB:ratio=3:attack=8:release=140:makeup=2")
    ff(cv, A / "v3_cv_chain.wav", CHAIN)
    c, _ = sf.read(cv); r, _ = sf.read(A / "v3_declip.wav"); n = min(len(c), len(r))
    sf.write(A / "v3_blend.wav", .88 * c[:n] + .12 * r[:n] * (np.abs(c).max() / max(1e-9, np.abs(r).max())), SR, subtype="FLOAT")
    ff(A / "v3_blend.wav", A / "v3_blend_chain.wav", CHAIN)
    rows = {}
    for nm, pth in [("v2 final", HERE / "work/aud/v2_voice.wav"), ("raw", A / "v3_raw_half.wav"), ("declip", A / "v3_declip.wav"),
                    ("cv", cv), ("cv+chain", A / "v3_cv_chain.wav"), ("blend+chain", A / "v3_blend_chain.wav")]:
        if not pth.exists():
            continue
        (o, s_, b, p8), win = dns(pth)
        rows[nm] = (o, win)
        print(f"{nm:12} OVRL {o:.2f}  SIG {s_:.2f}  BAK {b:.2f}  P808 {p8:.2f} | worst 10 s {min(win):.2f} | " + " ".join(f"{w:.1f}" for w in win))
    best = max([k for k in rows if k in ("cv+chain", "blend+chain")], key=lambda k: (min(rows[k][1]), rows[k][0]))
    src = A / ("v3_cv_chain.wav" if best == "cv+chain" else "v3_blend_chain.wav")
    # plain gain to -20 LUFS, float, no limiter: loudnorm went "dynamic" here and squashed the voice (DNSMOS 3.05 -> 2.96)
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(src), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(p1[p1.rindex("I:"):].split()[1])
    x, _ = sf.read(src); sf.write(HERE / "work/voice.wav", x * 10 ** ((-20 - I) / 20), SR, subtype="FLOAT")
    print("winner:", best, "-> work/voice.wav")
