"""v10 voice (Rohit on v9: "the audio pitch sounds sharp and distorted, checked on various devices").
Measured cause: the front mic recorded hard-clipped (1053 and 1054 each have ~1,100 flat-topped runs up to 45 samples,
RMS -13.7 dBFS), and v3's adeclip never fired (the AAC decode ripples the flat tops, so its histogram detector sees no
clipping: 0 samples changed). v3's +1.5 dB at 4.5 kHz, +1.5 dB 10 kHz shelf and 3:1 compressor then lifted 5-12 kHz by
6-8 dB over the recording, which put the clipping crackle up front. The pitch itself is unchanged (no drift in sync).
v10: Janssen AR declip on every run over the clip level -> ClearerVoice 48k -> a flat chain (no treble boost) -> float.
    python -I -X utf8 work/voice_v10.py declip     -> work/aud/v10_declip.wav (then cv_denoise.py on it in the py3.12 venv)
    python -I -X utf8 work/voice_v10.py chain      -> work/voice.wav + a report against the raw recording and v3"""
import subprocess, sys
from pathlib import Path
import imageio_ffmpeg, numpy as np, soundfile as sf

HERE = Path(__file__).parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
A = HERE / "work/aud"
SR = 48000
CLIP = .9                                            # the flat tops sit at .98-1.03 once decoded; .9 catches their shoulders


def runs(m):
    d = np.diff(np.r_[0, m.astype(np.int8), 0])
    return np.flatnonzero(d == 1), np.flatnonzero(d == -1)


def ar_coefs(x, p):
    """AR(p) by autocorrelation (Levinson), x windowed."""
    w = x * np.hanning(len(x))
    r = np.correlate(w, w, "full")[len(w) - 1:len(w) + p]
    r[0] *= 1.0001
    a = np.zeros(p + 1); a[0] = 1; e = r[0]
    for i in range(1, p + 1):
        k = -(r[i] + a[1:i] @ r[i - 1:0:-1]) / e
        a[1:i + 1] = a[1:i + 1] + k * np.r_[a[i - 1:0:-1], 1]
        e *= 1 - k * k
    return a


def lsar(x, miss, p=40, it=3):
    """Least-squares AR interpolation of the samples flagged in miss (Janssen et al. 1986), iterated."""
    x = x.copy(); n = len(x)
    km = np.flatnonzero(miss)
    for _ in range(it):
        a = ar_coefs(x, p)
        Am = np.zeros((n - p, n))
        for j in range(p + 1):
            Am[np.arange(n - p), np.arange(n - p) + p - j] = a[j]
        M, K = Am[:, km], np.delete(Am, km, axis=1)
        x[km] = np.linalg.lstsq(M, -K @ np.delete(x, km), rcond=None)[0]
    return x


def declip(x):
    y = x.astype(np.float64).copy()
    s, e = runs(np.abs(x) > CLIP)
    keep = (e - s) >= 2                              # single samples over .9 are ordinary peaks
    s, e = s[keep], e[keep]
    i, done = 0, 0
    while i < len(s):                                # cluster runs that share a window
        j = i
        while j + 1 < len(s) and s[j + 1] - e[j] < 300:
            j += 1
        a, b = max(0, s[i] - 400), min(len(x), e[j] + 400)
        miss = np.zeros(b - a, bool)
        for k in range(i, j + 1):
            miss[s[k] - a:e[k] - a] = True
        seg = lsar(y[a:b], miss)
        # consistent declipping: a clipped sample was at least the clip level, with its own sign
        sg = np.sign(x[a:b]); lo = np.abs(x[a:b])
        seg = np.where(miss, sg * np.maximum(np.abs(seg) * (np.sign(seg) == sg), lo), seg)
        y[a:b] = seg
        done += j - i + 1; i = j + 1
    return y, done


def ff(src, dst, af):
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), "-c:a", "pcm_f32le", str(dst)], check=True)


def lufs(path):
    e = subprocess.run([FF, "-hide_banner", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e[e.rindex("I:"):].split()[1])


def bands(x):
    out = []
    for i in range(0, len(x) - SR * 10, SR * 10):              # averaged over 10 s blocks
        S = np.abs(np.fft.rfft(x[i:i + SR * 10] * np.hanning(SR * 10))) ** 2
        out.append(S)
    S = np.mean(out, 0); fr = np.fft.rfftfreq(SR * 10, 1 / SR); tot = S[(fr > 100) & (fr < 12000)].sum()
    return [10 * np.log10(S[(fr >= a) & (fr < b)].sum() / tot) for a, b in [(100, 300), (300, 1000), (1000, 2500), (2500, 5000), (5000, 8000), (8000, 12000)]]


if sys.argv[1] == "declip":
    x, sr = sf.read(HERE / "work/voice_raw.wav", dtype="float64"); assert sr == SR
    y, n = declip(x)
    print(f"declipped {n} runs; peak {np.abs(x).max():.3f} -> {np.abs(y).max():.3f}")
    sf.write(A / "v10_declip.wav", y * (.94 / np.abs(y).max()), SR, subtype="FLOAT")     # under 1.0: the enhancer clips its input at full scale
    print("wrote", A / "v10_declip.wav")
else:
    cv = A / "v10_cv.wav"
    # flat: rumble cut, -1.5 dB box at 260 Hz, a soft 2:1 (slow attack, so it rides syllables, not the inside of a vowel) and a
    # shelf that gives back what the compressor adds above 5 kHz (measured +4 dB). No presence or air boost; ffmpeg's deesser
    # measured 0.0 dB on this voice, so it is gone.
    CHAIN = ("highpass=f=80:p=2,equalizer=f=260:t=q:w=1.0:g=-1.5,"
             "acompressor=threshold=-24dB:ratio=2:attack=20:release=200:knee=6:makeup=1.5,"
             "highshelf=f=5000:g=-3.5:t=q:w=0.7")
    ff(cv, A / "v10_chain.wav", CHAIN)
    x, _ = sf.read(A / "v10_chain.wav"); x = x if x.ndim == 1 else x.mean(1)
    I = lufs(A / "v10_chain.wav")
    sf.write(HERE / "work/voice.wav", x * 10 ** ((-20 - I) / 20), SR, subtype="FLOAT")
    raw, _ = sf.read(HERE / "work/voice_raw.wav"); v3, _ = sf.read(A / "v3_cv_chain.wav"); v3 = v3 if v3.ndim == 1 else v3.mean(1)
    br = bands(raw)
    for nm, y in [("raw", raw), ("v3", v3), ("v10", x)]:
        print(f"{nm:4} vs raw dB  " + "  ".join(f"{b - r:+.1f}" for b, r in zip(bands(y), br)), " (100-300, -1k, -2.5k, -5k, -8k, -12k)")
    s, e = runs(np.abs(raw) > .95 * np.abs(raw).max()); print("raw flat runs >= 4:", int(((e - s) >= 4).sum()))
    print("wrote work/voice.wav (-20 LUFS, float)")
