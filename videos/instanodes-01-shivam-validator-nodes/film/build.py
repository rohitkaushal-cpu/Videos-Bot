"""Inline fonts, logos and timeline.json into index.src.html -> index.html (one self-contained page)."""
import base64
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
A = HERE / "assets"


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
    "FONT_SERIF": base64.b64encode((A / "Newsreader-latin.woff2").read_bytes()).decode(),    # the site's display serif
    "ANTIER_NAVY": svg("antier-navy.svg", recolor={"#0A1628": "#022446"}),
    "ANTIER_FULL_WHITE": svg("antier-full.svg", recolor={"#022446": "#FFFFFF"}),   # with tagline; the dot stays cyan
    "IN_DARK": svg("instanodes.svg", recolor={'fill="white"': 'fill="#0D0D10"'}),  # the SVG ships with a white wordmark
    "IN_WHITE": svg("instanodes.svg", "t"),
    "IN_WHITE2": svg("instanodes.svg", "t2"),
    "MARK_WHITE": svg("in-mark-white.svg"),
    "TIMELINE": json.dumps(tl, ensure_ascii=False),
}
h = (HERE / "index.src.html").read_text(encoding="utf8")
for k, v in rep.items():
    h = h.replace("{{" + k + "}}", v)
assert "{{" not in h, re.findall(r"\{\{\w+\}\}", h)
(HERE / "index.html").write_text(h, encoding="utf8")
print("built", len(h) // 1024, "KB")
