"""Inline fonts, logos and timeline.json into index.src.html -> index.html (one self-contained page)."""
import base64
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
A = HERE / "assets"


def svg(name, recolor=None):
    s = (A / name).read_text(encoding="utf8")
    s = re.sub(r'\s(width|height)="[^"]*"', "", s, count=2)          # size from CSS, keep the viewBox
    for a, b in (recolor or {}).items():
        s = s.replace(a, b)
    return s


def b64(name):
    return base64.b64encode((A / name).read_bytes()).decode()


tl = json.load(open(HERE / "timeline.json", encoding="utf8"))
rep = {
    "FONT_BODY": b64("Inter-latin.woff2"),
    "FONT_DISP": b64("InterTight-latin.woff2"),
    "FONT_MONO": b64("JetBrainsMono-latin.woff2"),
    "ANTIER_FULL": svg("antier-full.svg"),                                   # original colour logo + tagline, on light
    "ANTIER_FULL_WHITE": svg("antier-full.svg", recolor={"#022446": "#FFFFFF"}),  # on dark; cyan dot stays
    "VERAILE_DARK": svg("veraile.svg"),                                      # carbon + citron, on light
    "VERAILE_LIGHT": svg("veraile.svg", recolor={"#24282D": "#F7F7F5", "#B7CF24": "#D2EE2B"}),  # on dark
    "TIMELINE": json.dumps(tl, ensure_ascii=False),
}
h = (HERE / "index.src.html").read_text(encoding="utf8")
for k, v in rep.items():
    h = h.replace("{{" + k + "}}", v)
assert "{{" not in h, re.findall(r"\{\{\w+\}\}", h)
(HERE / "index.html").write_text(h, encoding="utf8")
print("built", len(h) // 1024, "KB")
