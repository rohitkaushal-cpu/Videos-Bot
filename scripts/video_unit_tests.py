"""Unit tests for any finished video in this repo (animated, camera or reference), run by the video-unit-tester agent.

    python -I -X utf8 scripts/video_unit_tests.py <video.mp4> [--script script.txt] [--srt subs.srt]
                                                 [--expect 145.0] [--out <folder>] [--vertical]

Each test prints PASS / FAIL / WARN with evidence. Exit code 1 if anything FAILs.
Writes <out>/sheet-NN.jpg (one frame per second, 6x6) and <out>/cut-*.jpg (a frame either side of every hard cut)
for the visual pass, and <out>/unit-report.json for the agent.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
results = []


def report(name, ok, detail="", warn=False):
    status = "PASS" if ok else ("WARN" if warn else "FAIL")
    results.append({"status": status, "test": name, "detail": detail})
    print(f"[{status}] {name}" + (f"\n        {detail}" if detail else ""), flush=True)


def ff(*args):
    return subprocess.run([FF, "-hide_banner", "-nostats", *args], capture_output=True, text=True, errors="replace").stderr


def probe(mp4):
    info = ff("-i", str(mp4))
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    v = re.search(r"Video: (\w+).*?, (\w+)\(.*?(\d{3,4})x(\d{3,4}).*?([\d.]+) fps", info)
    a = re.search(r"Audio: (\w+).*?, (\d+) Hz, (\w+)", info)
    return {
        "dur": int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3]),
        "vcodec": v and v[1], "pix": v and v[2], "w": v and int(v[3]), "h": v and int(v[4]), "fps": v and float(v[5]),
        "acodec": a and a[1], "rate": a and int(a[2]), "layout": a and a[3],
    }


def norm_words(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"[^a-z0-9$' ]+", " ", s)
    return s.split()


def transcribe(mp4):
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run([FF, "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    model = WhisperModel("small.en", device="cpu", compute_type="int8")  # GPU build misses cublas on this machine
    segs, _ = model.transcribe(np.frombuffer(raw, np.float32), vad_filter=True)
    return " ".join(s.text.strip() for s in segs)


def srt_cues(path):
    cues = []
    for block in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").strip()):
        lines = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+) --> (\d+):(\d+):(\d+)[,.](\d+)", lines[1] if len(lines) > 1 else "")
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        cues.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, lines[2:]))
    return cues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--script")
    ap.add_argument("--srt")
    ap.add_argument("--expect", type=float)
    ap.add_argument("--out")
    ap.add_argument("--vertical", action="store_true")
    a = ap.parse_args()
    mp4 = Path(a.video)
    out = Path(a.out) if a.out else mp4.parent / "unit-tests" / mp4.stem
    out.mkdir(parents=True, exist_ok=True)
    p = probe(mp4)
    print(f"{mp4.name}: {p['dur']:.2f}s {p['w']}x{p['h']} {p['fps']}fps {p['vcodec']}/{p['pix']}, audio {p['acodec']} {p['rate']}Hz {p['layout']}\n")

    # U1 delivery format: YouTube-safe h264/yuv420p, aac 48 kHz, 1080p
    want = (1080, 1920) if a.vertical else (1920, 1080)
    fmt_ok = (p["w"], p["h"]) == want and p["vcodec"] == "h264" and p["pix"] == "yuv420p" and p["acodec"] == "aac" and p["rate"] == 48000
    report("delivery format (h264 yuv420p, aac 48 kHz, 1080p)", fmt_ok, f"{p['w']}x{p['h']} {p['vcodec']} {p['pix']} {p['acodec']} {p['rate']}")

    # U2 duration
    if a.expect:
        report("duration as expected", abs(p["dur"] - a.expect) < .5, f"{p['dur']:.2f}s vs {a.expect}s")

    # U3 frame cadence: every frame one step apart (dropped / doubled frames show as uneven steps)
    md5 = subprocess.run([FF, "-v", "error", "-i", str(mp4), "-map", "0:v", "-f", "framemd5", "-"], capture_output=True, text=True).stdout
    pts = [int(l.split(",")[2]) for l in md5.splitlines() if l and not l.startswith("#")]
    steps = [b - c for c, b in zip(pts, pts[1:])]
    common = max(set(steps), key=steps.count) if steps else 0
    uneven = [i for i, s in enumerate(steps) if s != common]
    want_n = round(p["dur"] * p["fps"])
    report("frame cadence even, no dropped or doubled frames", not uneven and abs(len(pts) - want_n) <= 2,
           f"{len(pts)} frames (expected about {want_n}), {len(uneven)} uneven steps" + (f" at frames {uneven[:10]}" if uneven else ""))

    # U4 black frames inside the film (fades at the very start/end are fine)
    bl = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", ff("-i", str(mp4), "-vf", "blackdetect=d=0.25:pix_th=0.06", "-an", "-f", "null", "-"))
    bl = [(float(s), float(e)) for s, e in bl if float(s) > .5 and float(e) < p["dur"] - .5]
    report("no black flashes inside the film", not bl, f"black at {bl}" if bl else "")

    # U5 frozen picture (a hold over 6 s is suspicious in a talking or animated film)
    fz = re.findall(r"freeze_start: ([\d.]+).*?freeze_duration: ([\d.]+)", ff("-i", str(mp4), "-vf", "freezedetect=n=0.0008:d=6", "-an", "-f", "null", "-"), re.S)
    report("no frozen stretches over 6 s", not fz, f"frozen at {[(float(s), float(d)) for s, d in fz]}" if fz else "", warn=True)

    # U6 audio and video end together
    vdur = len(pts) / p["fps"] if p["fps"] else 0
    adur = re.search(r"time=(\d+):(\d+):([\d.]+)", subprocess.run([FF, "-i", str(mp4), "-map", "0:a", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr.split("\r")[-1] or "")
    adur = int(adur[1]) * 3600 + int(adur[2]) * 60 + float(adur[3]) if adur else 0
    report("audio and picture lengths match", abs(adur - vdur) < .15, f"audio {adur:.2f}s, picture {vdur:.2f}s")

    # U7 loudness: YouTube master -14 LUFS (+/-1), true peak at or under -1 dBTP
    ln = ff("-i", str(mp4), "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-")
    j = json.loads(ln[ln.rindex("{"):ln.rindex("}") + 1])
    lufs, tp = float(j["input_i"]), float(j["input_tp"])
    report("loudness -14 LUFS +/-1", -15 <= lufs <= -13, f"{lufs} LUFS")
    report("true peak at or under -1 dBTP (no clipping)", tp <= -1.0, f"{tp} dBTP")

    # U8 dead air inside the film
    sil = re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)", ff("-i", str(mp4), "-vn", "-af", "silencedetect=n=-45dB:d=1.5", "-f", "null", "-"))
    sil = [(float(s), float(e)) for s, e in sil if float(s) > .5 and float(e) < p["dur"] - 1]
    report("no dead air over 1.5 s", not sil, f"silent at {sil}" if sil else "", warn=True)

    # U9 the audio ends cleanly (no chopped music or word at the last frame)
    tail = ff("-sseof", "-0.3", "-i", str(mp4), "-vn", "-af", "volumedetect", "-f", "null", "-")
    m = re.search(r"mean_volume: (-?[\d.]+)", tail)
    report("audio fades out at the end", not m or float(m[1]) < -35, f"last 0.3 s mean {m[1] if m else '?'} dB", warn=True)

    # U10 speech matches the script (word diff on a fresh transcript of the final mix)
    if a.script:
        script = Path(a.script).read_text(encoding="utf-8")
        heard = transcribe(mp4)
        (out / "transcript.txt").write_text(heard, encoding="utf-8")
        sw, hw = norm_words(script), norm_words(heard)
        sm = difflib.SequenceMatcher(a=sw, b=hw, autojunk=False)
        ratio = sum(b.size for b in sm.get_matching_blocks()) / max(len(sw), 1)
        missing = [" ".join(sw[i1:i2]) for t, i1, i2, j1, j2 in sm.get_opcodes() if t in ("delete", "replace") and i2 - i1 >= 2]
        report("speech matches the script (95% or better)", ratio >= .95, f"{ratio:.1%} of script words heard" + (f"; not heard: {missing[:8]}" if missing else ""))
        report("script has no em or en dashes", not re.search(r"[–—]", script))

    # U11 subtitles
    if a.srt:
        cues = srt_cues(a.srt)
        bad = []
        for i, (s, e, lines) in enumerate(cues):
            txt = " ".join(lines)
            if re.search(r"[–—]", txt):
                bad.append(f"#{i + 1} dash")
            if e - s < .8:
                bad.append(f"#{i + 1} only {e - s:.2f}s")
            if any(len(l) > 42 for l in lines):
                bad.append(f"#{i + 1} line over 42 chars")
            if len(txt) / max(e - s, .01) > 21:
                bad.append(f"#{i + 1} {len(txt) / (e - s):.0f} chars/s (max 21)")
            if i and s < cues[i - 1][1] - .01:
                bad.append(f"#{i + 1} overlaps #{i}")
        if cues and cues[-1][1] > p["dur"] + .1:
            bad.append("last cue runs past the end")
        report(f"subtitles clean ({len(cues)} cues)", bool(cues) and not bad, "; ".join(bad[:12]))

    # Review material for the agent's eye pass
    scale = "180:-1" if a.vertical else "320:-1"
    ff("-y", "-i", str(mp4), "-vf", f"fps=1,scale={scale},tile=6x6", str(out / "sheet-%02d.jpg"))
    cuts = [float(t) for t in re.findall(r"pts_time:([\d.]+)", ff("-i", str(mp4), "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"))]
    for k, t in enumerate(cuts[:40]):
        for tag, at in (("a", max(t - .1, 0)), ("b", t + .1)):
            ff("-y", "-ss", f"{at:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=960:-1", str(out / f"cut-{k:02d}{tag}-{t:.1f}s.jpg"))
    print(f"\nReview material: {out} ({len(cuts)} hard cuts)")

    (out / "unit-report.json").write_text(json.dumps({"video": str(mp4), "probe": p, "cuts": cuts, "results": results}, indent=1), encoding="utf-8")
    n = {k: sum(r["status"] == k for r in results) for k in ("PASS", "WARN", "FAIL")}
    print(f"\n{n['PASS']} PASS, {n['WARN']} WARN, {n['FAIL']} FAIL")
    sys.exit(1 if n["FAIL"] else 0)


if __name__ == "__main__":
    main()
