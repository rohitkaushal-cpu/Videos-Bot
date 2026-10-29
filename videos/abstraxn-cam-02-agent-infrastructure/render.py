"""
Render film/index.html overlay frames via Playwright.

Modes:
  python render.py qa      → one PNG per scene (20 frames for review)
  python render.py full    → every 1/25s frame (for final composite)
  python render.py t=42.5  → single frame at given time

Output: work/frames/  (PNG, 1920×1080, transparent background)
        work/qa/      (scene keyframes for visual QA)
"""
import sys, json, pathlib, math, time

ROOT   = pathlib.Path(__file__).parent
TL_F   = ROOT / 'film' / 'timeline.json'
HTML_F = ROOT / 'film' / 'index.html'
FRAMES = ROOT / 'work' / 'frames'
QA_DIR = ROOT / 'work' / 'qa'

timeline = json.loads(TL_F.read_text())
total_dur = timeline[-1]['t'] + timeline[-1]['dur']

# ── parse args ────────────────────────────────────────────────────
mode = sys.argv[1] if len(sys.argv) > 1 else 'qa'
single_t = None
if mode.startswith('t='):
    single_t = float(mode[2:])
    mode = 'single'

FPS = 25

def frames_for_mode():
    if mode == 'single':
        return [single_t]
    if mode == 'qa':
        # one frame at the midpoint of each scene
        return [s['t'] + s['dur'] * 0.3 for s in timeline]
    if mode == 'full':
        n = math.ceil(total_dur * FPS)
        return [i / FPS for i in range(n)]
    raise ValueError(f"Unknown mode: {mode}")

times = frames_for_mode()
out_dir = QA_DIR if mode == 'qa' else FRAMES
out_dir.mkdir(parents=True, exist_ok=True)

print(f"Mode: {mode}  |  {len(times)} frames  |  output → {out_dir}")

# ── Playwright render ─────────────────────────────────────────────
from playwright.sync_api import sync_playwright

HTML_URL = HTML_F.as_uri() + '?render=1'

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        args=[
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--enable-font-antialiasing',
        ]
    )
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})

    # Load the page once
    page.goto(HTML_URL, wait_until='networkidle')

    # Wait for font
    page.wait_for_function("document.fonts.ready")

    start = time.time()

    for i, t in enumerate(times):
        # Set the scene
        page.evaluate(f"goto({t})")

        # Minimal settle — transitions are disabled in render mode
        page.wait_for_timeout(30)

        if mode == 'qa':
            scene_id = timeline[i]['scene'] if i < len(timeline) else f't{t:.2f}'
            fname = f"{i+1:02d}-{scene_id}-t{t:.2f}.png"
        elif mode == 'single':
            fname = f"single-t{t:.3f}.png"
        else:
            fname = f"frame_{i:06d}.png"

        page.screenshot(path=str(out_dir / fname),
                        full_page=False,
                        omit_background=(mode == 'full'))

        if i % 25 == 0:
            elapsed = time.time() - start
            fps_actual = (i + 1) / elapsed if elapsed > 0 else 0
            print(f"  {i+1}/{len(times)}  t={t:.2f}s  {fps_actual:.1f} f/s")

    browser.close()

elapsed = time.time() - start
print(f"\nDone: {len(times)} frames in {elapsed:.1f}s  ({len(times)/elapsed:.1f} f/s)")
print(f"Output: {out_dir}")
