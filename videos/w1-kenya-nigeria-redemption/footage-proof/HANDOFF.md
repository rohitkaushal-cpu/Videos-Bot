# Kenya explainer → footage-led restyle — session handoff

**Date:** 2026-11-27 · **Repo:** Videos-Bot (local `C:\Users\Rohit-ATR456\Abstraxn-YouTube`)
**Project dir:** `videos/w1-kenya-nigeria-redemption/`

## ⚠ STATUS: direction NOT approved
The footage-led proof was built and shown. Rohit's verdict: **"Don't like this."**
He did **not** say what specifically is wrong (declined the clarifying question).
**Next session: re-diagnose what he dislikes BEFORE rebuilding.** Do not assume it's just the
transitions. Candidates to probe: the transitions/wipe, the text-card overlay treatment, the
footage clip choices (thematic mismatch), or the whole footage direction.

## What he asked for
Re-cut the existing **vector** explainer (Kenya CBK vs Nigeria CBN stablecoin redemption) as a
**footage-led film**, modelled on a **Consensys employer-brand reference video**
(`E:\Downloads\Video_20261126_153712_495.mp4`, ~2:54). He likes, in the reference:
footage + text + voice (almost no vector), **smooth transitions**, the "way of presenting".
Decisions locked during the session:
- **Scope:** styled **proof of the opening only** first (0:00–0:17.5), approve before the full 3:25.
- **Voice:** keep the **existing narration** (do not re-voice).
- **Text:** footage-led **+ bold Antier text/data cards** for the facts (not minimal text).
- Add the **2-second Antier intro sting** at the start (`final/antier-intro-2.4s.mp4`).

## What was built (rejected)
- `footage-proof/` — overlay + render pipeline (committed; `work/` + footage + mp4 gitignored):
  - `overlay.html` — Antier overlay, `window.render(t)`: logo chip (on light plate), framed-window
    + corner ticks, grid-square motif, kinetic Space Grotesk headlines, flag/data chips, a **smooth
    eased navy wipe** (`#wbar`, translateX+skew, easeInOut) at cuts 3.3/6.5/10.0s.
  - `render_ovl.py` (Playwright → transparent PNGs @25fps), `check.py` (spot-check), `.gitignore`.
  - EDL (base, 1920×1080 25fps, cool Antier grade): F4 Money 0–3.3 → Stablecoins(coin, regraded
    red→navy) 3.3–6.5 → Blockchain 6.5–10 → Stock Exchange 10–17.5.
- Deliverables on `E:\Downloads\`:
  - `Kenya-footage-PROOF (intro+animation+wipes+VO).mp4` (19.9s, the full styled proof)
  - `Kenya-footage-ROUGHCUT (clips+VO, no overlay).mp4`
- Storyboard + embedded-video artifact: **https://claude.ai/artifact/FJ1Xy2Wf6R9t5NnxqVDHLB**

## Assets (IMPORTANT)
- **Licensed clean footage + music:** `I:\Antier\Getty Images Downloaded\Video 2\` — e.g.
  `Stablecoins.mp4`, `F4 Money.mov`, `F6 ATM.mov`, `F5 Shopping.mov`, `Stock Exchange.mov`,
  `Blockchain.mov`, `Bitcoin.mov`, `Etherium.mov`, `Nodes.mp4`, `RWA.mov`, `Dubai.mov`,
  `Black Boy Smiling.mov`, pattern clips (`Cube/C/AI Pattern.mov`), + licensed `*.mp3` beds.
  High-res (mostly 4K ProRes `.mov` / H.264 `.mp4`), **no watermark**.
- `I:\Antier\Getty Images Downloaded\` also has a big **stills + SVG/EPS** library by topic.
- **Do NOT use** the watermarked Getty comps in `E:\Downloads\gettyimages-*.jpg` (preview comps).
- **Gap:** no Kenya/Nigeria *location* footage in the library → geography carried by flags + cards.
- Project assets: `src/assets/kenya_flag.png`, `nigeria_flag.png`; `src/antier-full.svg`.
- Narration + beats: `src/audit/transcript.txt`, `src/audit/beats.md`. Source render:
  `final/w1-web-final.mp4` (3:25, the vector version) — VO extracted from here.

## Brand / craft rules in play
- Antier navy/cyan (`#0A1628` ink, `#0C9EDA` primary), **Space Grotesk + Inter**.
- **Logo** = `antier-full.svg` on a **light chip**, never white-recoloured.
- No eyebrow kickers; avoid glass-card/"sign of Claude" tells; smooth transitions (he stressed this).
- Tension to resolve: the team's **vector base was rated 10/10**; a footage restyle **replaces** it,
  against the standing "enhance don't replace" rule. He chose to proceed anyway, but it's unsettled.

## Pipeline note
Playwright render = InstaNodes-style (`render_ovl.py`). `/tmp` does not persist between Bash calls
here — write intermediate frames to the scratchpad dir, not `/tmp`. ProRes `.mov` fast-seek
(`-ss` before `-i`) gives black frames; put `-ss` after `-i`.

## Separate & DONE this session
InstaNodes Shivam Short reached **v13** (phrase purple captions, bold-weight emphasis, subtitle
removed over the checkout animation, plan "3 months"→"6 months", blur + no-blur variants) —
delivered to `E:\` and pushed. Not related to the Kenya work.
