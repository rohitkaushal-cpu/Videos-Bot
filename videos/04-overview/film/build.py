"""Build film/index.html from index.src.html: inline the real Abstraxn mark (both facets + halftone trail) as an SVG symbol."""
import re
from pathlib import Path

HERE = Path(__file__).parent
svg = (HERE.parents[2] / "brand/logos/abstraxn-logo-light.svg").read_text(encoding="utf8")
paths = re.findall(r"<path[^>]*/>", svg)[:5]
mark = "\n".join(paths).replace('fill="#3ECF8E"', 'fill="url(#mkA)"', 1).replace('fill="#68F4B5"', 'fill="url(#mkB)"', 1)
mark = mark.replace("url(#paint0_linear_700_5459)", "url(#mkFold)").replace("url(#paint1_linear_700_5459)", "url(#mkDots)")
src = (HERE / "index.src.html").read_text(encoding="utf8")
(HERE / "index.html").write_text(src.replace("{{MARK}}", mark), encoding="utf8")
print("built index.html")
