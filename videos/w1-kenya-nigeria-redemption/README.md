# W1 — Kenya (CBK) vs Nigeria (CBN) stablecoin redemption explainer

Enhancement of the team's finished explainer (`w1-full-v2.mp4`, kept as-is — the 10/10 motion-graphics base).

## Scope (what we change; everything else stays the team's)
1. Logo → real Antier logo + tagline, moved **top-left**.
2. Text format → Antier type treatment.
3. Original flags → correct Kenya + Nigeria national flags.
4. 2-second Antier intro sting on the front (from the InstaNodes opener, co-brand trimmed).
5. Leading bullet dots removed before every pill label.

> The dots/pills/flags/text are baked into the team's render — they can only be changed cleanly in the **team's source project**. The gallery frames are the target-design spec for that edit.

## Contents
- `src/team/` — the 39-screen annotatable **gallery spec** (`index.html` / `embed.html`), edited frames in `frames/` (logo top-left + dots removed), `dedot.py` (cyan-dot remover), rasterised logos.
- `src/audit/` — full narration `transcript.txt` + `beats.md` (every on-screen beat with timings).
- `src/plate/`, `src/assets/` — enhanced savanna plate, real flag crops, dome strip, coin, logo.
- `src/scenes_savanna.html`, `shoot_sav.py` — the enhanced still-slide build (reference).
- `final/antier-intro-2.4s.mp4` — the Antier intro sting.
- `final/w1-team-plus-intro-landscape.mp4` — team video with the Antier intro prepended (non-downgrade enhancement).

## Web (16:9) cleanup — status 2026-11-25
- `final/w1-web-final.mp4` — cleaned web version (3:25, 1920×1080, 6138 frames, team audio copied bit-for-bit).
  All approved changes in: no cyan dots, pills redrawn as 4px-radius boxes (88px tall, 30px side padding, one label size),
  Kenya/Nigeria flags inside their boxes, aligned edges, real Antier logo + tagline top-left, end card = logo + tagline + antier.com,
  envelope lines to the corners, Nigeria flag on small flag icons only, "One coin product…" caption as a frosted box.
- Scripts in `src/team/`: `clean_video.py` (per-frame pipeline, `video` / `test` modes), `capsules.py` (pill → box redraw),
  `dedot_video.py` (dot finder), `stream.py` (work in progress: look-ahead templates for fades), `tpl_*.npz` flag templates, `endcard_src.png`.
- **Open:** short flashes of the old capsule / doubled label during fades at 0:49–0:51, 1:40, 2:00, 2:33, 2:47–2:50.
  `stream.py` is the fix in progress (CBN-permission fade-in and Kenya cross-fade still ghost).
- **Next:** mobile (9:16) version.
