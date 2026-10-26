"""Automated QA ("unit tests") for an HTML-engine film before it goes to Rohit.

    python -I -X utf8 scripts/video_qa.py videos/04-overview [renders/abstraxn-one-workflow.mp4]

The film folder needs film/index.html (exposes window.render, window.TEXTS, window.END) and SCRIPT.json.
Each test prints PASS / FAIL / WARN with evidence; exit code 1 if anything FAILs.
Also writes renders/qa/sheet-*.jpg (one frame per second) for the visual review.
"""
import asyncio
import json
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from playwright.async_api import async_playwright

FF = imageio_ffmpeg.get_ffmpeg_exe()
results = []


def report(name, ok, detail="", warn=False):
    status = "PASS" if ok else ("WARN" if warn else "FAIL")
    results.append((status, name, detail))
    print(f"[{status}] {name}" + (f"\n        {detail}" if detail else ""), flush=True)


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip()


async def page_tests(film, spec):
    url = (film / "film" / "index.html").resolve().as_uri()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto(url)
        await pg.evaluate("document.fonts.ready")
        end = await pg.evaluate("window.END")
        texts = await pg.evaluate("window.TEXTS.map(T => ({s: T.s, txt: T.txt, t0: T.t0, t1: T.t1}))")

        # T1 duration
        report("duration matches script", abs(end - spec["end"]) < .05, f"film END {end}s, script {spec['end']}s")

        # T2 on-screen copy matches the script exactly, scene by scene
        bad = []
        for sc in spec["scenes"]:
            film_txt = norm(" ".join(T["txt"] for T in texts if T["s"] == sc["n"]))
            want = norm(" ".join(sc["text"]))
            if film_txt != want:
                bad.append(f"scene {sc['n']}: film '{film_txt}' vs script '{want}'")
        extra = sorted({T["s"] for T in texts} - {sc["n"] for sc in spec["scenes"]})
        if extra:
            bad.append(f"text for scenes not in script: {extra}")
        report("on-screen copy = script (word for word)", not bad, "; ".join(bad))

        # T3 timing: every line lives inside its scene window (0.4 s tolerance)
        bad = []
        for T in texts:
            sc = next(s for s in spec["scenes"] if s["n"] == T["s"])
            if T["t0"] < sc["start"] - .4 or T["t1"] > sc["end"] + .4:
                bad.append(f"'{T['txt']}' {T['t0']}-{T['t1']} outside scene {sc['n']} {sc['start']}-{sc['end']}")
            if T["t1"] - T["t0"] < 1.2:
                bad.append(f"'{T['txt']}' on screen only {T['t1'] - T['t0']:.2f}s (min 1.2 s to read)")
        report("text timing inside scene windows, readable duration", not bad, "; ".join(bad))

        # T4 no em / en dashes anywhere in the copy or the UI
        dom = await pg.evaluate("document.getElementById('stage').innerText")
        alltxt = " ".join(T["txt"] for T in texts) + " " + dom + " " + json.dumps(await pg.evaluate("window.UI_TEXT || {}"), ensure_ascii=False)
        found = sorted(set(re.findall(r"[\u2013\u2014]", alltxt)))
        report("no em or en dashes", not found, f"found {found}" if found else "")

        # T5 fonts loaded
        f1 = await pg.evaluate("document.fonts.check('300 40px Figtree')")
        f2 = await pg.evaluate("document.fonts.check('400 20px JBM')")
        report("brand fonts loaded (Figtree, JetBrains Mono)", f1 and f2, f"Figtree {f1}, JBM {f2}")

        # T6-T8 sampled every 0.25 s: safe area, overlaps, clipped UI text, script UI strings present
        safe_bad, overlap_bad, clip_bad, on_card = [], [], [], []
        cropped = {}
        seen_ui = {}
        t = 0.0
        while t < end:
            await pg.evaluate(f"window.render({t})")
            info = await pg.evaluate("""(() => {
              const vis = el => { let e = el; while (e && e !== document.body) { const cs = getComputedStyle(e);
                  if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < .05) return false; e = e.parentElement; } return true; };
              const lines = [...document.querySelectorAll('.tl')].filter(el => el.style.display !== 'none' && [...el.children].some(w => parseFloat(w.style.opacity || 1) > .5))
                .map(el => { const r = el.getBoundingClientRect(); const ws = [...el.children].map(w => w.getBoundingClientRect());
                  return {txt: el.innerText, x0: Math.min(...ws.map(q => q.left)), x1: Math.max(...ws.map(q => q.right)), y0: r.top, y1: r.bottom}; });
              const clipped = [...document.querySelectorAll('.rule .v, .tile .n, .tile .p, .chip, .row .r, .node .n, .node .d, .btn')]
                .filter(el => vis(el) && el.scrollWidth > el.clientWidth + 2).map(el => el.innerText.slice(0, 40));
              const scope = document.getElementById('light') ? (+getComputedStyle(document.getElementById('light')).opacity > .5 ? '#light *' : '#dark *') : '#stage *';
              const txt = [...document.querySelectorAll(scope)].filter(el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())
                  && vis(el)).map(el => el.innerText.trim());
              const lightEl = document.getElementById('light');
              const boxes = [...document.querySelectorAll('.card, .win, .node, .tile, #gate')].filter(el => vis(el) && (!lightEl || +getComputedStyle(lightEl).opacity > .5))
                .map(el => { const r = el.getBoundingClientRect(); return {id: el.id || el.className, x0: r.left, x1: r.right, y0: r.top, y1: r.bottom, w: r.width}; });
              return {lines, clipped, txt, boxes};
            })()""")
            for L in info["lines"]:
                if L["x0"] < 60 or L["x1"] > 1860 or L["y0"] < 40 or L["y1"] > 1050:
                    safe_bad.append(f"{t:.2f}s '{L['txt']}' at x {L['x0']:.0f}-{L['x1']:.0f}, y {L['y0']:.0f}-{L['y1']:.0f}")
            ls = info["lines"]
            for i in range(len(ls)):
                for j in range(i + 1, len(ls)):
                    a, c = ls[i], ls[j]
                    if a["x0"] < c["x1"] and c["x0"] < a["x1"] and a["y0"] < c["y1"] - 14 and c["y0"] < a["y1"] - 14:   # 14 px: gradient text carries padding below the glyphs
                        overlap_bad.append(f"{t:.2f}s '{a['txt']}' overlaps '{c['txt']}'")
            for L in info["lines"]:
                for bx in info["boxes"]:
                    if L["x0"] < bx["x1"] and bx["x0"] < L["x1"] and L["y0"] + 6 < bx["y1"] and bx["y0"] < L["y1"] - 6:
                        on_card.append(f"{t:.2f}s '{L['txt']}' over {bx['id']}")
            for bx in info["boxes"]:
                inside = bx["x0"] >= -1 and bx["x1"] <= 1921 and bx["y0"] >= -1 and bx["y1"] <= 1081
                onscreen = bx["x1"] > 0 and bx["x0"] < 1920 and bx["y1"] > 0 and bx["y0"] < 1080
                if onscreen and not inside:
                    h = bx["y1"] - bx["y0"]
                    over = max(0, -bx["x0"], bx["x1"] - 1920) / bx["w"] + max(0, -bx["y0"], bx["y1"] - 1080) / max(h, 1)
                    if over < .08:            # only a sliver out of frame reads as accidental; a bold bleed is a framing choice
                        cropped.setdefault(bx["id"], []).append(t)
            for c in info["clipped"]:
                clip_bad.append(f"{t:.2f}s '{c}'")
            for s in info["txt"]:
                seen_ui.setdefault(norm(s), t)
            t = round(t + .25, 2)
        report("value lines inside the safe area", not safe_bad, "; ".join(sorted(set(safe_bad))[:8]))
        report("no overlapping text lines", not overlap_bad, "; ".join(sorted(set(overlap_bad))[:8]))
        report("no clipped UI text", not clip_bad, "; ".join(sorted(set(clip_bad))[:8]))
        report("no text drawn over UI cards", not on_card, "; ".join(sorted(set(on_card))[:8]))
        long_crop = []
        for k, ts in cropped.items():               # a card cut by the frame edge for more than 1 s while static
            run = 1
            for ta, tb in zip(ts, ts[1:]):
                run = run + 1 if abs(tb - ta - .25) < .01 else 1
                if run * .25 > 1.0:
                    long_crop.append(f"{k} cut by frame edge around {tb:.2f}s")
                    break
        report("no card clipped by a sliver at the frame edge (>1 s)", not long_crop, "; ".join(long_crop[:8]), warn=True)
        missing = []
        for sc in spec["scenes"]:
            for u in sc.get("ui", []):
                hit = [tt for s, tt in seen_ui.items() if norm(u).lower() in s.lower()]
                if not hit:
                    missing.append(f"scene {sc['n']}: '{u}' never visible")
        report("script UI strings visible on screen", not missing, "; ".join(missing))

        # T9 persistent label from scene 3 on (light scenes)
        lab = spec.get("persistent_label")
        if lab:
            gaps = []
            for tt in [x / 2 for x in range(int(lab["from"] * 2) + 1, int(end * 2))]:
                await pg.evaluate(f"window.render({tt})")
                st = await pg.evaluate(f"({{light: window.LIGHT_AT ? (window.LIGHT_AT({tt}) ? 1 : 0) : +getComputedStyle(document.getElementById('light')).opacity, pill: +document.getElementById('pill').style.opacity}})")
                if st["light"] > .9 and st["pill"] < .25 and not any(a <= tt <= b for a, b in [(13.0, 16.1)]):
                    gaps.append(tt)
            report("'Studio Ivy · ops agent' label stays on screen in light scenes", not gaps, f"missing at {gaps[:10]}")

        report("no page errors", not errs, "; ".join(errs[:5]))
        await b.close()


def file_tests(mp4, spec):
    if not mp4.exists():
        report("rendered file exists", False, str(mp4))
        return
    meta = subprocess.run([FF, "-hide_banner", "-i", str(mp4)], capture_output=True, text=True).stderr
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", meta)
    d = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3])
    report("file duration", abs(d - spec["end"]) < .15, f"{d:.2f}s")
    report("1920x1080 @ 30 fps", "1920x1080" in meta and re.search(r"\b30 fps", meta) is not None, re.search(r"Video: .*", meta)[0][:120])
    report("has an audio stream", "Audio:" in meta)
    lo = subprocess.run([FF, "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", lo)[-1])
    report("loudness -14 LUFS (+/-1)", abs(I + 14) <= 1, f"{I} LUFS")
    report("true peak <= -1 dBTP", tp <= -.9, f"{tp} dBFS")
    # unexpected silence
    sil = subprocess.run([FF, "-hide_banner", "-i", str(mp4), "-af", "silencedetect=n=-45dB:d=0.8", "-f", "null", "-"], capture_output=True, text=True).stderr
    spans = list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", sil)), map(float, re.findall(r"silence_end: ([\d.]+)", sil))))
    allowed = spec.get("music_cuts", []) + [[spec["end"] - 2.5, spec["end"] + 1]]
    bad = [f"{a:.2f}-{b:.2f}" for a, b in spans if not any(a >= x - .5 and b <= y + .5 for x, y in allowed)]
    report("no unplanned silence", not bad, f"unplanned: {bad}; planned cuts {allowed}")
    # frozen picture (beyond 1.5 s) and black frames
    fz = subprocess.run([FF, "-hide_banner", "-i", str(mp4), "-vf", "freezedetect=n=0.0008:d=1.5", "-map", "0:v", "-f", "null", "-"], capture_output=True, text=True).stderr
    fr = list(zip(re.findall(r"freeze_start: ([\d.]+)", fz), re.findall(r"freeze_end: ([\d.]+)", fz)))
    fr = [x for x in fr if not any(float(x[0]) >= h0 - .1 and float(x[1]) <= h1 + .1 for h0, h1 in spec.get("allowed_holds", []))]
    report("no frozen stretches over 1.5 s", not fr, f"{fr}", warn=True)
    bk = subprocess.run([FF, "-hide_banner", "-i", str(mp4), "-vf", "blackdetect=d=0.3:pix_th=0.03:pic_th=0.995", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    bl = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bk)
    bl = [x for x in bl if not any(float(x[0]) >= a - .05 and float(x[1]) <= b + .05 for a, b in spec.get("allowed_black", []))]
    report("no black frames", not bl, f"{bl}")
    # text shake: in camera-only windows the frame-to-frame motion must be smooth (no pixel snapping)
    wins = spec.get("smooth_motion_windows", [])
    if wins:
        import cv2
        import numpy as np
        cap = cv2.VideoCapture(str(mp4))
        worst = []
        for a, b in wins:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(a * 30))
            F = []
            for _ in range(int((b - a) * 30)):
                ok, f = cap.read()
                if not ok:
                    break
                F.append(cv2.cvtColor(f[60:1020, 60:1860], cv2.COLOR_BGR2GRAY).astype(np.float32))
            w = cv2.createHanningWindow(F[0].shape[::-1], cv2.CV_32F)
            sh = np.array([cv2.phaseCorrelate(F[i], F[i + 1], w)[0] for i in range(len(F) - 1)])
            jit = float(np.std(np.diff(sh[:, 0])) + np.std(np.diff(sh[:, 1])))
            worst.append((round(jit, 3), a, b))
        bad = [x for x in worst if x[0] > .2]
        report("no text shake (sub-pixel smooth motion)", not bad, f"jitter px per window {worst} (limit 0.2)")

    # contact sheets for the visual review
    out = mp4.parent / "qa"
    out.mkdir(exist_ok=True)
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(mp4), "-vf",
                    "fps=1,scale=480:-1,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=18:fontcolor=red:box=1,tile=4x5", str(out / "sheet-%02d.jpg")])
    report("contact sheets written", True, str(out))


def main():
    film = Path(sys.argv[1]).resolve()
    spec = json.loads((film / "SCRIPT.json").read_text(encoding="utf8"))
    asyncio.run(page_tests(film, spec))
    if len(sys.argv) > 2:
        file_tests(film / sys.argv[2], spec)
    fails = [r for r in results if r[0] == "FAIL"]
    warns = [r for r in results if r[0] == "WARN"]
    print(f"\nSUMMARY: {len(results) - len(fails) - len(warns)} pass, {len(warns)} warn, {len(fails)} fail")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
