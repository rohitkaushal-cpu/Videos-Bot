"""Inline fonts (base64), mark SVGs (data URI) and timeline.json into index.src.html -> index.html.
    python -I -X utf8 film/build.py
"""
import base64
import json
from pathlib import Path

HERE = Path(__file__).parent
A = HERE / "assets"


def b64(p):
    return base64.b64encode(p.read_bytes()).decode()


def datauri_svg(p):
    return "data:image/svg+xml;base64," + b64(p)


fonts = f"""
@font-face{{font-family:'Inter';src:url(data:font/woff2;base64,{b64(A/'Inter-latin.woff2')}) format('woff2');font-weight:100 900;font-display:block}}
@font-face{{font-family:'JBM';src:url(data:font/woff2;base64,{b64(A/'JetBrainsMono-latin.woff2')}) format('woff2');font-weight:100 900;font-display:block}}
@font-face{{font-family:'Newsreader';src:url(data:font/woff2;base64,{b64(A/'Newsreader-latin.woff2')}) format('woff2');font-weight:200 700;font-display:block}}
"""

src = (HERE / "index.src.html").read_text(encoding="utf8")
tl = (HERE.parent / "film" / "timeline.json").read_text(encoding="utf8")
out = (src
       .replace("/*__FONTS__*/", fonts)
       .replace("__TIMELINE__", tl)
       .replace("__MARK_WHITE_LOCKUP__", datauri_svg(A / "instanodes.svg"))
       .replace("__MARK_INK_LOCKUP__", datauri_svg(A / "instanodes-ink.svg"))
       .replace("__MARK_GRADIENT__", datauri_svg(A / "in-mark-gradient.svg"))
       .replace("__MARK_WHITE__", datauri_svg(A / "in-mark-white.svg"))
       .replace("__ANTIER_FULL__", datauri_svg(A / "antier-full.svg")))
(HERE / "index.html").write_text(out, encoding="utf8")
print("wrote film/index.html", len(out), "bytes")
