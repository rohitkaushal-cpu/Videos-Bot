"""Roheit Voice: Rohit's cloned voice for every @roheit.ai reel (approved by Rohit, 2026-10-06).

Run inside a reel folder that has lines.json, rows: [scene, Devanagari text (what is spoken),
Roman Hinglish text (what the captions show), pause after (s)]. Scenes "hi" and "outro" are spoken
in English from the Roman text, as is any line whose Devanagari text is empty.

    python ../voice/roheit_voice.py            # generate missing lines, then assemble
    python ../voice/roheit_voice.py --redo 4,12  # regenerate just these lines (more takes)
    python ../voice/roheit_voice.py --assemble   # re-assemble only (after editing pauses)
    python ../voice/roheit_voice.py --pauses     # honour "pause after" values above the default gaps

Output: voice.mp3 (48 kHz) and words.json ({w, p, s, e, l, sc} per caption word), the same format the
reel renderers read. Line clips are cached in cl/line_XX.npy.

How it works: Chatterbox Multilingual (local, NVIDIA GPU) clones the voice from roheit-ref.wav
(11.6 s of Rohit speaking Hinglish). Each line gets up to TAKES takes; every take is transcribed with
faster-whisper and the take that best matches the script is kept. Each kept clip is cropped to its
speech, its words are aligned to the Roman script, and clips are joined with tight pauses.
"Web3" is spoken as "वेब थ्री" (otherwise the model says "web teen").

Needs: pip install chatterbox-tts faster-whisper soundfile imageio-ffmpeg numpy
       pip install --force-reinstall torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
from difflib import SequenceMatcher
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
import torch

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"   # CPU works (slower) on machines without a free NVIDIA GPU

HERE = Path(__file__).parent
REF = HERE / "roheit-ref.wav"
FF = imageio_ffmpeg.get_ffmpeg_exe()
LEAD, GAP_IN, GAP_SCENE, GAP_OUTRO = 0.45, 0.32, 0.6, 0.9
SPEED = 1.12   # playback speed of the finished voice (pitch kept); Rohit picked 1.12 on 2026-10-13
SAY = {"Web3": "वेब थ्री"}


def audio16k(fn):
    """Decoded 16 kHz mono float32 for Whisper (passing a path breaks on newer PyAV)."""
    raw = subprocess.run([FF, "-loglevel", "error", "-i", str(fn), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

# ---- rough Devanagari -> Roman, so recognised Hindi can be compared with the Roman script ----
CONS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह", ["k", "kh", "g", "gh", "n", "ch", "chh", "j", "jh", "n", "t", "th", "d", "dh", "n", "t", "th", "d", "dh", "n", "p", "ph", "b", "bh", "m", "y", "r", "l", "v", "sh", "sh", "s", "h"]))
VOW = dict(zip("अआइईउऊएऐओऔऋ", ["a", "aa", "i", "ee", "u", "oo", "e", "ai", "o", "au", "ri"]))
MAT = dict(zip("ािीुूेैोौृ", ["aa", "i", "ee", "u", "oo", "e", "ai", "o", "au", "ri"]))


def roman(w):
    w = w.replace("़", ""); out, i = "", 0
    while i < len(w):
        c = w[i]; nx = w[i + 1] if i + 1 < len(w) else ""
        if c in CONS:
            out += CONS[c]
            if nx in MAT: out += MAT[nx]; i += 1
            elif nx == "्": i += 1
            elif nx and (nx in CONS or nx in "ंँ"): out += "a"
        elif c in VOW: out += VOW[c]
        elif c in "ंँ": out += "n"
        elif c in "्": pass
        else: out += c
        i += 1
    return out


nz = lambda s: re.sub(r"[^a-z0-9]", "", roman(s).lower())
sim = lambda a, b: 1.0 if a == b else (SequenceMatcher(None, a, b).ratio() if a and b else 0.0)


def tokens(show):
    out = []
    for tok in show.split():
        m = re.match(r"^(.*?)([.,?!:;]+|\.\.\.)?$", tok)
        out.append((m.group(1), m.group(2) or ""))
    return out


def spoken(sc, say, show, voice=None):
    english = sc in ("hi", "outro") or not re.search("[ऀ-ॿ]", say)
    text = voice or (show if english else say)
    for k, v in SAY.items():
        if not english:
            text = text.replace(k, v)
    return text, english


_HN = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस "
       "पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस "
       "तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
       "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर "
       "उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे "
       "सत्तानवे अट्ठानवे निन्यानवे").split()
_hnorm = lambda w: w.replace("़", "").replace("ँ", "ं").replace("ॉ", "ा")
HINDI_NUM = {_hnorm(w): i for i, w in enumerate(_HN)}
HINDI_NUM.update({_hnorm(k): v for k, v in {"छे": 6, "छः": 6, "छ": 6, "पन्द्रह": 15, "पंदरह": 15, "अट्ठारह": 18, "उनीस": 19, "बाइस": 22, "तेइस": 23,
                                            "सत्ताइस": 27, "अट्ठाइस": 28, "अठाईस": 28, "चवालीस": 44, "चौआलीस": 44, "छयालीस": 46, "छियालिस": 46, "इक्यानबे": 91,
                                            "बानबे": 92, "तिरानबे": 93, "चौरानबे": 94, "पचानबे": 95, "छियानबे": 96, "सत्तानबे": 97, "अट्ठानबे": 98, "निन्यानबे": 99,
                                            "नवासी": 89, "उनासी": 79, "डेढ": 1.5, "ढाई": 2.5}.items()})
HINDI_MULT = {_hnorm(k): v for k, v in {"सौ": 100, "हज़ार": 1000, "हजार": 1000, "लाख": 100000, "करोड़": 10000000, "करोड": 10000000}.items()}


def hindi_numbers(s):
    """Numbers spoken as Hindi words in a transcript: 'दो हज़ार छब्बीस' -> 2026, 'पाँच सौ' -> 500, 'साढ़े तीन लाख' -> 350000,
    'इकसठ दशमलव नौ नौ' -> 61.99. Words are read in runs; anything else ends the run."""
    out, total, cur, half, dec, active = [], 0.0, 0.0, False, None, False
    def flush():
        nonlocal total, cur, half, dec, active
        if active:
            v = total + cur
            if dec is not None: v = v + float("0." + dec) if dec else v
            out.append(v)
        total, cur, half, dec, active = 0.0, 0.0, False, None, False
    for raw in re.findall(r"[ऀ-ॿ]+", s):
        w = _hnorm(raw)
        if w == _hnorm("साढ़े"): flush(); half = True; continue
        if w == "दशमलव" and active: dec = ""; continue
        if w in HINDI_NUM:
            v = HINDI_NUM[w]
            if dec is not None and v < 10 and v == int(v): dec += str(int(v)); continue
            if active and cur and cur < 100 and v < 100 and not (cur % 100 == 0): flush()   # two separate small numbers
            cur += v + (0.5 if half else 0); half = False; active = True; continue
        if w in HINDI_MULT:
            m = HINDI_MULT[w]; active = True
            if dec: cur += float("0." + dec)
            if dec is not None: dec = None
            if m == 100: cur = (cur or 1) * 100
            elif total and total < m: total = (total + cur) * m; cur = 0     # 'एक हज़ार बीस करोड़' = 1020 crore
            else: total += (cur or 1) * m; cur = 0
            continue
        flush()
    flush()
    return out


def numbers_in(s):
    """Numbers written as digits in a caption or a transcript ('15,000' -> 15000.0, '2.5' -> 2.5)."""
    out = []
    for m in re.findall(r"\d+(?:[.,]\d+)*", s):
        m = re.sub(r",(?=\d{2,3}(?:\D|$))", "", m).replace(",", "")
        try: out.append(float(m))
        except ValueError: pass
    return out


def numbers_heard_ok(show, heard):
    """How many of the caption's numbers the recogniser also heard. '15 hazaar' may be heard as 15 or 15000."""
    want = numbers_in(show)
    if not want: return 0, 0
    got = numbers_in(heard) + hindi_numbers(heard)
    # either side may carry the multiplier: '15 hazaar' vs 15000, or 8200 vs '82 सौ' heard as the digits 82
    ok = sum(1 for e in want if any(abs(g - e * k) < 1e-6 or abs(g * k - e) < 1e-6 for g in got for k in (1, 100, 1000, 100000, 10000000)))
    return ok, len(want)


def generate(L, redo, takes, asr, gen=None, clarity=False):
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    tts = ChatterboxMultilingualTTS.from_pretrained(device=DEVICE)
    gen = gen or dict(exaggeration=0.5, cfg_weight=0.5, temperature=0.75)
    os.makedirs("cl", exist_ok=True)
    for li, row in enumerate(L):
        sc, say, show, gap = row[:4]
        cache = f"cl/line_{li:02d}.npy"
        if os.path.exists(cache) and li not in redo:
            continue
        text, english = spoken(sc, say, show, row[4] if len(row) > 4 else None)
        t1, t2, best = nz(text), nz(show), None
        for k in range(takes if li not in redo else max(takes, 6)):
            torch.manual_seed(100 + li * 10 + k + (1000 if li in redo else 0))
            wav = tts.generate(text, language_id="en" if english else "hi", audio_prompt_path=str(REF), **gen)
            a = wav.squeeze(0).cpu().numpy().astype(np.float32)
            fn = os.path.join(tempfile.gettempdir(), "roheit_take.wav"); sf.write(fn, a, tts.sr)
            segs, _ = asr.transcribe(audio16k(fn), language="en" if english else "hi", beam_size=3)
            segs = list(segs); heard = " ".join(s.text for s in segs)
            match = max(sim(t1, nz(heard)), sim(t2, nz(heard)))
            # clarity: how sure the recogniser is of every word (mean avg_logprob, ~-0.05 clear .. -0.2 mumbled)
            lp = float(np.mean([s.avg_logprob for s in segs])) if segs else -1.0
            score = match + 0.6 * lp if clarity else match
            # a take that says a different number than the script is worse than a slightly mumbled one
            nok, nall = numbers_heard_ok(show, heard)
            if nall: score -= 0.5 * (nall - nok) / nall
            if best is None or score > best[0]:
                best = (score, a, heard, match, lp, nok, nall)
            if not clarity and match > 0.93 and nok == nall:
                break
        np.save(cache, best[1])
        print(f"{li:2d} match {best[3]:.2f} clarity {best[4]:.3f} num {best[5]}/{best[6]}  {show[:50]}  |  {best[2].strip()}", flush=True)


def align_line(toks, heard, dur):
    A = [nz(w) for w, _ in toks]; B = [nz(h["w"]) for h in heard]
    n, m = len(A), len(B); G = -0.45
    S = np.zeros((n + 1, m + 1)); P = np.zeros((n + 1, m + 1), np.int8)
    S[:, 0] = np.arange(n + 1) * G; S[0, :] = np.arange(m + 1) * G
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = sim(A[i - 1], B[j - 1])
            S[i, j], P[i, j] = max((S[i - 1, j - 1] + (s * 2 - 0.9 if s >= 0.45 else -1.2), 0), (S[i - 1, j] + G, 1), (S[i, j - 1] + G, 2))
    i, j, match = n, m, {}
    while i > 0 and j > 0:
        if P[i, j] == 0:
            if sim(A[i - 1], B[j - 1]) >= 0.45: match[i - 1] = j - 1
            i -= 1; j -= 1
        elif P[i, j] == 1: i -= 1
        else: j -= 1
    t = [None] * n
    for k, jj in match.items():
        t[k] = [heard[jj]["s"], heard[jj]["e"]]
    anchors = [k for k in range(n) if t[k]]
    fs = heard[0]["s"] if heard else 0.0; le = heard[-1]["e"] if heard else dur
    for a, b in zip([-1] + anchors, anchors + [n]):
        run = list(range(a + 1, b))
        if not run: continue
        t0 = t[a][1] if a >= 0 else min(fs, t[b][0] if b < n else fs)
        t1 = t[b][0] if b < n else max(le, t0 + 0.25 * len(run))
        if a < 0 and b < n and t1 - t0 < 0.2 * len(run): t0 = max(0.0, t1 - 0.3 * len(run))
        wt = np.array([len(toks[k][0]) + 2 for k in run], float); cs = np.concatenate([[0], np.cumsum(wt)]) / wt.sum()
        for q, k in enumerate(run): t[k] = [t0 + (t1 - t0) * cs[q], t0 + (t1 - t0) * cs[q + 1]]
    for k in range(1, n):
        t[k][0] = max(t[k][0], t[k - 1][0] + 0.04); t[k - 1][1] = min(t[k - 1][1], t[k][0])
    return t, len(match)


def assemble(L, asr, vmax, pauses=False):
    SR = 24000
    pieces, words, pos, matched, total = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD, 0, 0
    for li, row in enumerate(L):
        sc, say, show, gap = row[:4]
        a = np.load(f"cl/line_{li:02d}.npy").astype(np.float32); dur = len(a) / SR
        fn = os.path.join(tempfile.gettempdir(), "roheit_clip.wav"); sf.write(fn, a, SR)
        _, english = spoken(sc, say, show)
        segs, _ = asr.transcribe(audio16k(fn), language="en" if english else "hi", word_timestamps=True, beam_size=5, initial_prompt=show)
        heard = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]
        if heard:
            c0 = max(0.0, heard[0]["s"] - 0.08); c1 = min(dur, heard[-1]["e"] + 0.18)
            a = a[int(c0 * SR): int(c1 * SR)]; dur = len(a) / SR
            for h in heard: h["s"] = max(0.0, h["s"] - c0); h["e"] = max(0.0, h["e"] - c0)
        toks = tokens(show); tt, mc = align_line(toks, heard, dur); matched += mc; total += len(toks)
        for (w, p), (s, e) in zip(toks, tt):
            words.append({"w": w, "p": p, "s": round(pos + s, 3), "e": round(pos + e, 3), "l": li, "sc": sc})
        # even level line to line (RMS of the speech), and short fades so joins don't click
        a = a / max(1e-6, np.sqrt(np.mean(a ** 2))) * 0.08
        fi, fo = int(0.01 * SR), int(0.03 * SR)
        a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo)
        pieces.append(a); pos += dur
        if li + 1 < len(L):
            nxt = L[li + 1][0]
            g = GAP_OUTRO if nxt == "outro" else GAP_SCENE if nxt != sc else min(GAP_IN, max(0.18, gap))
            if pauses and gap > g:
                g = gap
            pieces.append(np.zeros(int(g * SR), np.float32)); pos += g
    pieces.append(np.zeros(int(0.3 * SR), np.float32))
    y = np.concatenate(pieces); y = y / max(1e-6, np.abs(y).max()) * 0.9
    tempo = max(SPEED, min(1.25, (len(y) / SR) / vmax)) if vmax else SPEED
    af = ["-af", f"atempo={tempo:.4f}"] if tempo > 1.0 else []
    subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-"] + af + ["-ar", "48000", "-c:a", "libmp3lame", "-b:a", "256k", "voice.mp3"], input=y.tobytes(), check=True)
    for w in words:
        w["s"] = round(w["s"] / tempo, 3); w["e"] = round(w["e"] / tempo, 3)
    json.dump(words, open("words.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    print(f"matched {matched}/{total}; voice {len(y) / SR / tempo:.2f}s (x{tempo:.3f}); last word ends {words[-1]['e']:.2f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--redo", default=""); ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--assemble", action="store_true")
    ap.add_argument("--pauses", action="store_true", help="keep pauses longer than the default gaps (script PAUSE beats)"); ap.add_argument("--vmax", type=float, default=171.0,
                                                                         help="longest voice allowed (s); sped up (pitch kept) to fit. 0 = off")
    ap.add_argument("--clarity", action="store_true", help="try every take and keep the clearest that matches (Whisper confidence + script match)")
    ap.add_argument("--exag", type=float, default=0.55); ap.add_argument("--cfg", type=float, default=0.4); ap.add_argument("--temp", type=float, default=0.7)
    o = ap.parse_args()
    from faster_whisper import WhisperModel
    asr = WhisperModel("large-v3", device="cuda", compute_type="float16") if DEVICE == "cuda" else WhisperModel("medium", device="cpu", compute_type="int8")
    L = json.load(open("lines.json", encoding="utf-8"))
    if not o.assemble:
        generate(L, {int(x) for x in o.redo.split(",") if x}, o.takes, asr,
                 dict(exaggeration=o.exag, cfg_weight=o.cfg, temperature=o.temp), o.clarity)
    assemble(L, asr, o.vmax, o.pauses)
