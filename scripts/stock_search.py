"""Search Pexels videos (no API key: reads the public search page) and build thumbnail contact sheets.

Usage: python -I -X utf8 scripts/stock_search.py <out_dir> "query one" "query two" ...
Writes <out_dir>/candidates.json and <out_dir>/sheet-<query>.jpg (numbered thumbnails = index in candidates).
Pexels licence: free for commercial use, no attribution required (we still record the author).
"""
import io
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

from PIL import Image, ImageDraw

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"


def get(url, tries=5):  # curl, not urllib: Pexels' bot filter rejects Python's TLS fingerprint
    for n in range(tries):
        r = subprocess.run(["curl", "-sfL", "-A", UA, url], capture_output=True, timeout=90)
        if r.returncode == 0:
            return r.stdout
        time.sleep(8 * (n + 1))  # rate limited: back off
    raise RuntimeError(f"failed after {tries} tries: {url}")


def search(query):
    page = get("https://www.pexels.com/search/videos/" + urllib.parse.quote(query) + "/?orientation=landscape").decode("utf8", "replace")
    data = json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S).group(1))
    out = []
    for item in data["props"]["pageProps"]["initialData"]["data"]:
        a = item["attributes"]
        files = sorted((f for f in a["video"]["video_files"] if f["width"] >= 1920), key=lambda f: f["width"])
        if not files:
            continue
        out.append({
            "id": a["id"], "title": a["title"], "description": a.get("description"), "duration": a["duration"],
            "fps": a["fps"], "author": f'{a["user"]["first_name"]} {a["user"].get("last_name") or ""}'.strip(),
            "page": f'https://www.pexels.com/video/{a["slug"]}-{a["id"]}/', "thumb": a["video"]["thumbnail"]["medium"],
            "file_1080": files[0]["link"], "file_max": files[-1]["link"], "query": query,
        })
    return out


def sheet(cands, start, path):
    w, h, cols = 360, 203, 6
    rows = (len(cands) + cols - 1) // cols
    im = Image.new("RGB", (cols * w, rows * (h + 18)), "white")
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cands):
        x, y = (i % cols) * w, (i // cols) * (h + 18)
        try:
            im.paste(Image.open(io.BytesIO(get(c["thumb"]))).convert("RGB").resize((w, h)), (x, y + 18))
        except Exception:
            pass
        d.text((x + 3, y + 3), f'#{start + i} {c["duration"]}s {c["title"][:38]}', fill="black")
    im.save(path, quality=82)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    path = out / "candidates.json"
    allc = json.loads(path.read_text(encoding="utf8")) if path.exists() else []
    seen = {c["id"] for c in allc}
    for q in sys.argv[2:]:
        try:
            found = [c for c in search(q) if c["id"] not in seen]
        except RuntimeError as e:
            print(f"{q}: skipped ({e})")
            continue
        seen.update(c["id"] for c in found)
        sheet(found, len(allc), out / f"sheet-{re.sub(r'[^a-z0-9]+', '-', q.lower())}.jpg")
        allc += found
        print(f"{q}: {len(found)} new")
        path.write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf8")
        time.sleep(4)


if __name__ == "__main__":
    main()
