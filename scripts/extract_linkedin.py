"""Extract the public Abstraxn LinkedIn company page into structured JSON + Markdown.

Usage: python -I -X utf8 scripts/extract_linkedin.py
Reads  data/linkedin/raw-company.html (fetched logged-out from in.linkedin.com)
Writes data/linkedin/company.json, posts.json, linkedin.md, images/
"""
import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "linkedin"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"


def text(fragment):
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    fragment = html.unescape(fragment)
    return re.sub(r"[ \t]+", " ", re.sub(r"\s*\n\s*", "\n", fragment)).strip()


def activity_date(activity_id):
    ms = int(activity_id) >> 22
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat()


def about(s):
    info = {}
    m = re.search(r'data-test-id="about-us__description">(.*?)</p>', s, re.S)
    info["description"] = text(m.group(1)) if m else None
    for key in ["website", "industry", "size", "headquarters", "organizationType", "foundedOn", "specialties"]:
        m = re.search(rf'data-test-id="about-us__{key}"[^>]*>(.*?)</div>', s, re.S)
        if m:
            val = text(m.group(1))
            val = re.sub(r"^(Website|Industry|Company size|Headquarters|Type|Founded|Specialties)\s*", "", val)
            info[key] = val
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    info["meta_description"] = html.unescape(m.group(1)) if m else None
    m = re.search(r"([\d,]+) followers", s)
    info["followers"] = int(m.group(1).replace(",", "")) if m else None
    m = re.search(r'<h4[^>]*top-card-layout__second-subline[^>]*>(.*?)</h4>', s, re.S)
    info["subline"] = text(m.group(1)) if m else None
    m = re.search(r'<h4[^>]*top-card-layout__headline[^>]*>(.*?)</h4>', s, re.S)
    info["tagline"] = text(m.group(1)) if m else None
    logos = re.findall(r'(https://media\.licdn\.com/dms/image/[^"]*company-logo_400_400[^"]*)', s)
    info["logo_url"] = html.unescape(logos[0]) if logos else None
    covers = re.findall(r'(https://media\.licdn\.com/dms/image/[^"]*company-background[^"]*)', s)
    info["cover_url"] = html.unescape(covers[0]) if covers else None
    people = []
    for m in re.finditer(r'<a[^>]+href="(https://[a-z]+\.linkedin\.com/in/[^"?]+)[^"]*"[^>]*>(.*?)</a>', s, re.S):
        name = text(m.group(2))
        if name and m.group(1) not in [p["url"] for p in people]:
            people.append({"url": m.group(1), "text": name})
    info["people_listed"] = people
    return info


def posts(s):
    ld = {}
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        data = json.loads(block)
        for item in data.get("@graph", [data]):
            if item.get("@type") == "SocialMediaPosting":
                aid = re.search(r"activity-(\d+)", item["url"]).group(1)
                ld[aid] = item
    out = []
    starts = [m.start() for m in re.finditer(r'<[a-z]+[^>]*data-activity-urn="urn:li:activity:', s)]
    cards = [s[a:b] for a, b in zip(starts, starts[1:] + [len(s)])]
    seen = set()
    for card in cards:
        m = re.search(r'data-activity-urn="urn:li:activity:(\d+)"', card)
        if not m or m.group(1) in seen:
            continue
        aid = m.group(1)
        seen.add(aid)
        body = re.search(r'data-test-id="main-feed-activity-card__commentary"[^>]*>(.*?)</p>', card, re.S)
        reshare = "reshare" in card[:3000].lower() and aid not in ld
        raw = card
        card = html.unescape(card)
        url_chars = r"[^\"'\s<>]*"
        imgs = re.findall(rf"https://media\.licdn\.com/dms/image/{url_chars}feedshare-shrink{url_chars}", card)
        docs = []
        for d in re.finditer(r'"title":"([^"]*)","type":"presentation","totalPageCount":(\d+)[^}]*?"manifestUrl":"([^"]+)"', card):
            docs.append({"title": d.group(1), "pages": int(d.group(2)), "manifest": d.group(3)})
        videos = re.findall(rf"https://dms\.licdn\.com/playlist/{url_chars}", card)
        videos += re.findall(rf'data-sources="(\[[^\]]*\])"', raw)
        likes = re.search(r'data-test-id="social-actions__reaction-count"[^>]*>\s*([\d,]+)', card)
        comments = re.search(r"([\d,]+) Comments?", card)
        item = ld.get(aid, {})
        out.append({
            "activity_id": aid,
            "date": item.get("datePublished") or activity_date(aid),
            "url": item.get("url") or f"https://www.linkedin.com/feed/update/urn:li:activity:{aid}/",
            "text": item.get("text") or (text(body.group(1)) if body else None),
            "likes": (item.get("interactionStatistic") or {}).get("userInteractionCount")
            or (int(likes.group(1).replace(",", "")) if likes else None),
            "comments": int(comments.group(1).replace(",", "")) if comments else 0,
            "images": list(dict.fromkeys(imgs)),
            "documents": docs,
            "videos": list(dict.fromkeys(videos)),
            "possibly_reshare": reshare,
        })
    out.sort(key=lambda p: p["date"], reverse=True)
    return out


def download(url, dest):
    if dest.exists():
        return True
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        dest.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        return True
    except Exception as e:  # media links expire; record and move on
        print("  image failed:", dest.name, e, file=sys.stderr)
        return False


def main():
    s = (OUT / "raw-company.html").read_text(encoding="utf8")
    company = about(s)
    feed = posts(s)
    img_dir = OUT / "images"
    img_dir.mkdir(exist_ok=True)
    for p in feed:
        p["image_files"] = []
        for i, u in enumerate(p["images"]):
            name = f"{p['date'][:10]}_{p['activity_id']}_{i + 1}.jpg"
            if download(u, img_dir / name):
                p["image_files"].append(f"images/{name}")
    for key, name in [("logo_url", "logo.jpg"), ("cover_url", "cover.jpg")]:
        if company.get(key):
            download(company[key], img_dir / name)
    (OUT / "company.json").write_text(json.dumps(company, ensure_ascii=False, indent=2), encoding="utf8")
    (OUT / "posts.json").write_text(json.dumps(feed, ensure_ascii=False, indent=2), encoding="utf8")

    md = [f"# Abstraxn on LinkedIn", "",
          f"Source: https://www.linkedin.com/company/abstraxn (public, logged-out view)  ",
          f"Captured: {datetime.now(timezone.utc).date()}", ""]
    md += ["## Company", ""]
    for k in ["tagline", "subline", "followers", "website", "industry", "size", "headquarters", "organizationType", "foundedOn", "specialties"]:
        if company.get(k):
            md.append(f"- **{k}:** {company[k]}")
    md += ["", "## About", "", company.get("description") or "", ""]
    if company["people_listed"]:
        md += ["## People shown on the page", ""] + [f"- {p['text']} ({p['url']})" for p in company["people_listed"]] + [""]
    md += [f"## Posts ({len(feed)})", ""]
    for p in feed:
        md += [f"### {p['date'][:10]} · {p['likes']} likes · {p['comments']} comments", "",
               p["url"], "", (p["text"] or "_(no text captured)_"), ""]
        for f in p["image_files"]:
            md.append(f"![]({f})")
        if p["documents"] or p["videos"]:
            md.append(f"_Attachments: {len(p['documents'])} document(s), {len(p['videos'])} video(s)_")
        md.append("")
    (OUT / "linkedin.md").write_text("\n".join(md), encoding="utf8")
    print(f"company fields: {[k for k, v in company.items() if v]}")
    print(f"posts: {len(feed)}, with text: {sum(1 for p in feed if p['text'])}, images: {sum(len(p['image_files']) for p in feed)}")


if __name__ == "__main__":
    main()
