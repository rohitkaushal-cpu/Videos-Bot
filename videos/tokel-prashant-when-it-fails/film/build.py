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
    "FONT": base64.b64encode((A / "SpaceGrotesk-latin.woff2").read_bytes()).decode(),
    "FONT_OUTFIT": base64.b64encode((A / "Outfit-latin.woff2").read_bytes()).decode(),   # the Tokel platform's UI font
    "HOUSE1": "data:image/jpeg;base64," + base64.b64encode((A / "house1@2x.jpg").read_bytes()).decode(),  # platform sample photo
    "ANTIER_NAVY": svg("antier-navy.svg", recolor={"#0A1628": "#022446"}),
    "ANTIER_WHITE": svg("antier-white.svg"),
    "ANTIER_FULL": svg("antier-full.svg"),
    "TOKEL_NAVY": svg("tokel-lockup-navy.svg"),
    "TOKEL_WHITE": svg("tokel-lockup-white.svg", "t"),
    "TOKEL_WHITE2": svg("tokel-lockup-white.svg", "t2"),
    "ANTIER_FULL_WHITE": svg("antier-full.svg", recolor={"#022446": "#FFFFFF"}),   # with tagline; the dot stays cyan
    "TOKEL_NAVY2": svg("tokel-lockup-navy.svg", "t2", recolor={"#001489": "#022446"}),   # end card: same navy as the Antier logo (Rohit's reference)
    "MARK_WHITE": svg("tokel-mark-white.svg"),
    "TIMELINE": json.dumps(tl, ensure_ascii=False),
}
h = (HERE / "index.src.html").read_text(encoding="utf8")
for k, v in rep.items():
    h = h.replace("{{" + k + "}}", v)
assert "{{" not in h, re.findall(r"\{\{\w+\}\}", h)
(HERE / "index.html").write_text(h, encoding="utf8")
print("built", len(h) // 1024, "KB")
