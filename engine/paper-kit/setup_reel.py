"""Give a paper reel folder its build/render/audio scripts from the kit.

python setup_reel.py <folder name> <output mp4 name>
"""
import pathlib
import shutil
import sys

KIT = pathlib.Path(__file__).parent
REELS = KIT.parent
name, out = sys.argv[1], sys.argv[2]
d = REELS / name
for f in ("render.py", "sheet.py", ".gitignore"):
    shutil.copy(REELS / "fde-paper" / f, d / f)
b = (REELS / "fde-paper" / "build_html.py").read_text(encoding="utf-8")
b = b.replace('(HERE / "scenes.js").read_text(encoding="utf-8")',
              '(HERE.parent / "paper-kit" / "paper_base.js").read_text(encoding="utf-8") + "\\n" + (HERE / "story.js").read_text(encoding="utf-8")')
(d / "build_html.py").write_text(b, encoding="utf-8")
a = (REELS / "fde-paper" / "audio.py").read_text(encoding="utf-8").replace('"fde-paper-reel.mp4"', f'"{out}"')
(d / "audio.py").write_text(a, encoding="utf-8")
print(name, "ready", "paper_base.js" in b)
