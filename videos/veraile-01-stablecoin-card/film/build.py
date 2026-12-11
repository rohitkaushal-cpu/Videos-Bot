"""Inline fonts, logos and timeline.json into index.src.html -> index.html (one self-contained page)."""
import base64
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
A = HERE / "assets"


def in_mark():
    """The cube mark exactly as in the official instanodes.svg: its two faces, the sphere (with its own transform) and the
    gradients, wordmark paths dropped, viewBox cropped to the mark. Nothing is redrawn or re-positioned."""
    s = (A / "instanodes.svg").read_text(encoding="utf8")
    keep = [m for m in re.findall(r"<(?:path|ellipse)[^>]*/>", s) if not re.search(r'd="M(?:[6-9]\d|[12]\d\d)\.', m)]
    defs = re.search(r"<defs>.*</defs>", s, re.S).group(0)
    return '<svg viewBox="0 0 51 51" fill="none" xmlns="http://www.w3.org/2000/svg">' + "".join(keep) + defs + "</svg>"


def svg(name, cls="", recolor=None):
    s = (A / name).read_text(encoding="utf8")
    s = re.sub(r'\s(width|height)="[^"]*"', "", s, count=2)          # size from CSS, keep the viewBox
    for a, b in (recolor or {}).items():
        s = s.replace(a, b)
    return s.replace("<svg", f'<svg class="{cls}"' if cls else "<svg", 1)


tl = json.load(open(HERE / "timeline.json", encoding="utf8"))
rep = {
    "FONT": base64.b64encode((A / "Inter-latin.woff2").read_bytes()).decode(),          # InstaNodes: Inter for film type and UI
    "FONT_MONO": base64.b64encode((A / "JetBrainsMono-latin.woff2").read_bytes()).decode(),  # spaced-caps labels and numbers
    "ANTIER_WORD_WHITE": svg("antier-navy.svg", recolor={"#0A1628": "#FFFFFF"}),     # wordmark only; the i dot stays cyan
    "ANTIER_FULL": svg("antier-full.svg"),                                       # v5: the original colour logo with its tagline
    "ANTIER_FULL_WHITE": svg("antier-full.svg", recolor={"#022446": "#FFFFFF"}),   # with tagline; the dot stays cyan
    "IN_DARK": svg("instanodes.svg", recolor={'fill="white"': 'fill="#0D0D10"'}),  # the SVG ships with a white wordmark
    "IN_LOGO": svg("instanodes.svg"),                                             # official, untouched (white wordmark)
    "IN_MARK": in_mark(),
    "TIMELINE": json.dumps(tl, ensure_ascii=False),
}
h = (HERE / "index.src.html").read_text(encoding="utf8")
for k, v in rep.items():
    h = h.replace("{{" + k + "}}", v)
assert "{{" not in h, re.findall(r"\{\{\w+\}\}", h)
(HERE / "index.html").write_text(h, encoding="utf8")
print("built", len(h) // 1024, "KB")
