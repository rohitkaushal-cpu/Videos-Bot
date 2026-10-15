"""Give a paper reel folder the PREMIUM build/render/audio scripts (camera, depth layers, light, transitions, richer sound).

python setup_premium.py <folder name> <output mp4 name>

Same as setup_reel.py, except reel.html loads paper_base.js + paper_premium.js + story.js and audio.py is a copy of
paper-kit/audio_premium.py. finish.py, render.py, sheet.py, test_stills.py and lint_reel.py work unchanged.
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
              '(HERE.parent / "paper-kit" / "paper_base.js").read_text(encoding="utf-8") + "\\n" + '
              '(HERE.parent / "paper-kit" / "paper_premium.js").read_text(encoding="utf-8") + "\\n" + '
              '(HERE / "story.js").read_text(encoding="utf-8")')
(d / "build_html.py").write_text(b, encoding="utf-8")
a = (KIT / "audio_premium.py").read_text(encoding="utf-8").replace('"premium-reel.mp4"', f'"{out}"')
(d / "audio.py").write_text(a, encoding="utf-8")
print(name, "premium ready", "paper_premium.js" in b, f'"{out}"' in a)
