"""Download the heavy media behind data/linkedin/posts.json: carousel pages, native videos
and captions, and the original text of reshared posts.

Usage: python -I -X utf8 scripts/fetch_linkedin_media.py   (run after extract_linkedin.py)
LinkedIn media URLs are signed and expire, so re-run extract_linkedin.py first if these 403.
"""
import html
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "linkedin"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=60).read()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def carousels(post):
    for doc in post["documents"]:
        folder = OUT / "carousels" / f"{post['date'][:10]}_{slug(doc['title'])}"
        folder.mkdir(parents=True, exist_ok=True)
        manifest = json.loads(get(doc["manifest"]))
        best = max(manifest["perResolutions"], key=lambda r: r["width"])
        pages = json.loads(get(best["imageManifestUrl"]))["pages"]
        doc["page_files"] = []
        for i, url in enumerate(pages, 1):
            dest = folder / f"page-{i:02d}.jpg"
            if not dest.exists():
                dest.write_bytes(get(url))
            doc["page_files"].append(str(dest.relative_to(OUT)).replace("\\", "/"))
        for key, name in [("transcribedDocumentUrl", "document.pdf"), ("transcriptManifestUrl", "transcript.json")]:
            try:
                (folder / name).write_bytes(get(manifest[key]))
            except Exception as e:
                print("  skipped", name, "for", doc["title"], "-", e)
        print(f"carousel {doc['title']}: {len(pages)} pages")


def videos(post):
    urls = [u for u in post["videos"] if u.startswith("https://")]
    mp4 = sorted((u for u in urls if "/mp4-" in u), key=lambda u: int(re.search(r"mp4-(\d+)p", u).group(1)))
    vtt = [u for u in urls if "webvtt" in u]
    folder = OUT / "videos"
    folder.mkdir(exist_ok=True)
    stem = f"{post['date'][:10]}_{post['activity_id']}"
    post["video_files"] = []
    if mp4:
        (folder / f"{stem}.mp4").write_bytes(get(mp4[-1]))
        post["video_files"].append(f"videos/{stem}.mp4")
    if vtt:
        (folder / f"{stem}.vtt").write_bytes(get(vtt[0]))
        post["video_files"].append(f"videos/{stem}.vtt")
    print(f"video {stem}: {post['video_files']}")


def reshare(post):
    page = get(post["url"].replace("www.linkedin.com", "in.linkedin.com")).decode("utf8", "replace")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        data = json.loads(block)
        if data.get("@type") in ("SocialMediaPosting", "DiscussionForumPosting"):
            shared = data.get("sharedContent") or {}
            post["reshared_from"] = {
                "author": (shared.get("author") or data.get("author") or {}).get("name"),
                "text": shared.get("text") or data.get("articleBody") or data.get("text"),
                "url": shared.get("url"),
            }
    if not post.get("reshared_from"):
        m = re.search(r'<meta property="og:description" content="([^"]*)"', page)
        post["reshared_from"] = {"text": html.unescape(m.group(1)) if m else None}
    print(f"reshare {post['activity_id']}: {(post['reshared_from'].get('text') or '')[:70]!r}")


def main():
    posts = json.loads((OUT / "posts.json").read_text(encoding="utf8"))
    for p in posts:
        for step, wanted in [(carousels, p["documents"]), (videos, p["videos"]), (reshare, p["possibly_reshare"])]:
            if wanted:
                try:
                    step(p)
                except Exception as e:
                    print(f"  {step.__name__} failed for {p['activity_id']}: {e}")
    (OUT / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
