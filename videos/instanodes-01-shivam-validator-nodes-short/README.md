# InstaNodes · Shivam Pandya — YouTube **Short** (vertical 9:16)

Vertical Short cut of the InstaNodes validator-node pitch, in SAP-Shorts grammar, InstaNodes-branded
(ink `#0D0D10`, violet `#8C2EFF`, off-white `#F4F3EE`; Inter / JetBrains Mono / Newsreader).
Sibling of the landscape film in `../instanodes-01-shivam-validator-nodes/`.

- **Format:** 1080×1920, 30fps, ~55s, −14 LUFS. Camera top 70% / docked UI sheet bottom 30% on the product + agentic beats.
- **Pipeline:** `edit.py` (HLG→709 camera cut + voice chain → `renders/camera.mp4`, `work/voice.wav`, `work/plan.json`)
  → `timeline.py` (`film/timeline.json`) → `film/build.py` (inlines fonts/SVG/timeline → `film/index.html`)
  → `render.py all` (Playwright → transparent overlay PNGs) → `comp.py`/`final.py` (composite + master → `renders/final.mp4`) → `qa.py`.

## v4 (current — 10/10 pass + Antier co-brand)
- More motion: caption cold-open punch + keyword underline-sweep; camera breathing zoom; product count-up (0→32 ETH),
  live-dot pulse, cursor press, "Node is live" success glow; agentic packet light-trail, node/x402 glow, typed-wipe log.
- **x402 is spoken** — the earlier cut truncated the word at 17.0s; take extended to 18.3s so "…a payment standard called x402"
  is in the VO, and the x402 pill pops in sync (`x402_at` in `film/timeline.json`).
- **Smooth cuts:** short soft-cut crossfade at every shot boundary (`comp.py` `soften_cut`), live side kept moving.
- **Voice:** broadcast chain — two-pass tracked denoise, de-mud/de-box EQ, clarity exciter, de-ess, two-stage leveller.
- **End card:** InstaNodes lockup + "Your node. Your keys." + instanodes.io, then **"An Antier product"** with the full
  Antier logo (navy/cyan + tagline) on a light chip.

Deliverable handed off to `E:\Downloads\InstaNodes - Shivam Pandya - Short (v4).mp4` (+ `.srt`).
Render frames, `.mp4`, per-clip wavs and caches are git-ignored (rebuildable).
