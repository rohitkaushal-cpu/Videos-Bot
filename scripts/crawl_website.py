"""Crawl every URL in abstraxn.com/sitemap.xml and save each page as Markdown.

Usage: python -I -X utf8 scripts/crawl_website.py [urls.txt out_dir]   (defaults: abstraxn.com sitemap -> data/website)
Writes data/website/pages/<slug>.md, raw/<slug>.html, pages.json (index) and assets.txt.
The site is Next.js with server rendering, so the plain HTML already holds the copy.
robots.txt disallows /about, which is not in the sitemap, so it is never fetched.
"""
import html
import json
import re
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "website"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"
SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "header", "template"}
BLOCK = {"p", "div", "section", "article", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "table", "ul", "ol", "dt", "dd", "figcaption"}


class ToMarkdown(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.buf, self.skip, self.prefix = [], [], 0, ""
        self.images, self.links = [], []

    def flush(self):
        line = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        if line:
            self.lines.append(self.prefix + line)
        self.buf, self.prefix = [], ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP_TAGS:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in BLOCK:
            self.flush()
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.prefix = "#" * int(tag[1]) + " "
        elif tag == "li":
            self.prefix = "- "
        elif tag == "img" and a.get("src"):
            self.images.append({"src": a["src"], "alt": a.get("alt", "")})
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if not self.skip and tag in BLOCK:
            self.flush()

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def slug(url):
    path = re.sub(r"^https://[^/]+", "", url).strip("/")
    return path.replace("/", "__") or "home"


def meta(s, name):
    m = re.search(rf'<meta[^>]+(?:name|property)="{re.escape(name)}"[^>]+content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else None


def main():
    import sys
    global OUT
    if len(sys.argv) > 2:
        OUT = ROOT / sys.argv[2]
    urls = (Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "sitemap-urls.txt").read_text().split()
    urls = list(dict.fromkeys(u.rstrip("/") or u for u in urls))
    (OUT / "pages").mkdir(exist_ok=True)
    (OUT / "raw").mkdir(exist_ok=True)
    index, assets = [], set()
    for url in urls:
        name = slug(url)
        raw_path = OUT / "raw" / f"{name}.html"
        if not raw_path.exists():
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            raw_path.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            time.sleep(0.5)
        s = raw_path.read_text(encoding="utf8", errors="replace")
        body = re.search(r"<article[^>]*>(.*)</article>", s, re.S) or re.search(r"<main[^>]*>(.*)</main>", s, re.S)
        p = ToMarkdown()
        p.feed(body.group(1) if body else s)
        p.flush()
        lines = []
        for line in p.lines:  # drop consecutive duplicates (marquees, responsive copies)
            if not lines or lines[-1] != line:
                lines.append(line)
        ld = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S) if b.strip().startswith(("{", "["))]
        article = next((d for d in ld if isinstance(d, dict) and d.get("@type") in ("BlogPosting", "Article")), {})
        info = {
            "url": url,
            "file": f"pages/{name}.md",
            "title": meta(s, "og:title") or (re.search(r"<title>(.*?)</title>", s, re.S) or [None, None])[1],
            "description": meta(s, "description"),
            "published": article.get("datePublished") or meta(s, "article:published_time"),
            "author": (article.get("author") or {}).get("name") if isinstance(article.get("author"), dict) else None,
            "words": sum(len(l.split()) for l in lines),
            "images": [i for i in p.images if not i["src"].startswith("data:")],
        }
        for i in info["images"]:
            assets.add(i["src"])
        index.append(info)
        head = [f"# {info['title']}", "", f"Source: {url}  "]
        if info["published"]:
            head.append(f"Published: {info['published']}  ")
        if info["author"]:
            head.append(f"Author: {info['author']}  ")
        if info["description"]:
            head += ["", f"> {info['description']}"]
        (OUT / "pages" / f"{name}.md").write_text("\n".join(head + ["", "---", ""] + lines) + "\n", encoding="utf8")
        print(f"{info['words']:>5} words  {url}")
    (OUT / "pages.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf8")
    (OUT / "assets.txt").write_text("\n".join(sorted(assets)) + "\n", encoding="utf8")
    print(f"{len(index)} pages, {sum(i['words'] for i in index)} words, {len(assets)} image refs")


if __name__ == "__main__":
    main()
