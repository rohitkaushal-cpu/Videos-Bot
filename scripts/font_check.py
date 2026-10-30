"""Fonts fail silently: a web font that did not load renders in a fallback face with no error, and the film ships in
"almost Arial" (rule borrowed from browser-use/video-use, MIT). This checks every face the page actually uses.

    python -I -X utf8 scripts/font_check.py <film/index.html> [--times 0,5,12.5]

For each sample time (default: every 2 s up to window.END, if the page has window.render), every visible text element's
first font-family + weight + style must match a @font-face that is status "loaded". A family with no @font-face at all
is a system fallback and fails too, unless it is a generic family (sans-serif, monospace, ...).
"""
import argparse
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ap = argparse.ArgumentParser()
ap.add_argument("html")
ap.add_argument("--times", default="")
A = ap.parse_args()
GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "inherit", "initial"}

USED = """(() => {
  const vis = el => { for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < .05) return false; } return true; };
  const out = new Set();
  for (const el of document.querySelectorAll('body *')) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) || !vis(el)) continue;
    const cs = getComputedStyle(el);
    const fam = cs.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g, '');
    out.add(JSON.stringify([fam, cs.fontWeight, cs.fontStyle, el.textContent.trim().slice(0, 30)]));
  }
  return [...out].map(s => JSON.parse(s));
})()"""
FACES = """[...document.fonts].map(f => ({family: f.family.replace(/^["']|["']$/g, ''), weight: f.weight, style: f.style, status: f.status}))"""


def covers(face, w):
    ws = [int(float(x)) for x in str(face["weight"]).replace("normal", "400").replace("bold", "700").split()]
    return ws[0] <= int(w) <= ws[-1]


async def main():
    url = Path(A.html).resolve().as_uri()
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        await pg.goto(url)
        await pg.evaluate("document.fonts.ready")
        has_render = await pg.evaluate("typeof window.render === 'function'")
        end = await pg.evaluate("window.END || (window.TL && window.TL.END) || 0")
        times = [float(t) for t in A.times.split(",") if t.strip()] or \
                ([t * 2.0 for t in range(int(end // 2) + 1)] if has_render and end else [None])
        used = {}
        for t in times:
            if t is not None:
                await pg.evaluate(f"window.render({t})")
                await pg.evaluate("document.fonts.ready")
            for fam, wt, st, txt in await pg.evaluate(USED):
                used.setdefault((fam, wt, st), (t, txt))
        faces = await pg.evaluate(FACES)
        await b.close()
    bad = []
    for (fam, wt, st), (t, txt) in sorted(used.items()):
        if fam.lower() in GENERIC:
            continue
        fs = [f for f in faces if f["family"].lower() == fam.lower()]
        if not fs:
            bad.append(f"{fam} {wt} {st}: no @font-face, renders in a system font (e.g. '{txt}' at {t}s)")
            continue
        ok = [f for f in fs if f["status"] == "loaded" and covers(f, wt) and (f["style"] == st or st == "normal")]
        if not ok:
            bad.append(f"{fam} {wt} {st}: no loaded face covers this weight/style, so Chrome synthesises it (faux bold/italic) "
                       f"({', '.join(f['weight'] + '/' + f['status'] for f in fs)}; e.g. '{txt}' at {t}s)")
    print(f"{len(used)} face(s) used across {len(times)} sample(s): " + ", ".join(sorted({f'{k[0]} {k[1]}' for k in used})))
    print(("FAIL  fonts_loaded  " + "\n      ".join(bad)) if bad else "PASS  fonts_loaded  every used face is loaded")
    sys.exit(1 if bad else 0)


asyncio.run(main())
