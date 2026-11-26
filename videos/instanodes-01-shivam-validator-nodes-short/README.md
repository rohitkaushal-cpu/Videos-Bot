# InstaNodes · Shivam Pandya — YouTube **Short** (vertical 9:16)

Vertical Short cut of the InstaNodes validator-node pitch, in SAP-Shorts grammar, InstaNodes-branded
(ink `#0D0D10`, violet `#8C2EFF`, off-white `#F4F3EE`; Inter / JetBrains Mono / Newsreader).
Sibling of the landscape film in `../instanodes-01-shivam-validator-nodes/`.

- **Format:** 1080×1920, 30fps, ~55s, −14 LUFS. Camera top 70% / docked UI sheet bottom 30% on the product + agentic beats.
- **Pipeline:** `edit.py` (HLG→709 camera cut + voice chain → `renders/camera.mp4`, `work/voice.wav`, `work/plan.json`)
  → `timeline.py` (`film/timeline.json`) → `film/build.py` (inlines fonts/SVG/timeline → `film/index.html`)
  → `render.py all` (Playwright → transparent overlay PNGs) → `comp.py`/`final.py` (composite + master → `renders/final.mp4`) → `qa.py`.

## v13 (current) — remove the subtitle during the animation (Rohit feedback)
- Reverses v12's on-screen subtitle over the UI split: Rohit asked to remove the subtitle while the
  checkout animation plays. Render gate back to `(!sp&&onCam)`; the two `hi` captions replaced by the
  single empty-html SRT carrier, so the words stay in the `.srt` but nothing is drawn over the sheet.
- Kept from v12: plan fix (6 months, no "3 months"). Kept from v11: lighter base + bold purple emphasis.
- NOTE: this conflicts with Ayush's earlier "add it above the animation" request; Rohit's instruction won.
- Duration 56.67s. Delivered in BOTH picture treatments (same captions/audio, composite-only diff):
  - `E:\Downloads\InstaNodes - Shivam Pandya - Short (v13 no-blur).mp4` (+ `.srt`) — `WB_BLUR=0`.
  - `E:\Downloads\InstaNodes - Shivam Pandya - Short (v13 blur).mp4` (+ `.srt`) — `WB_BLUR=1 BOARD_SIGMA=16`
    (light board blur + rembg person matte; board softens, Shivam/logo/captions stay sharp).
- Verified blur frames (30s/33s): whiteboard handwriting unreadable, subject sharp, captions sharp.

## v12 — subtitle above the checkout sheet + plan fix (Ayush feedback)
- Feedback: (1) 00:19-00:25 subtitle was missing (hidden behind the docked UI sheet) — add it ABOVE the
  animation; (2) the checkout animation showed a "3 months" plan that doesn't exist — plans are only
  1 month, 6 months, annual.
- Subtitle: added two timed captions over the UI split, flagged `hi` so they render above the sheet
  (`#cap.hi{top:980px}`, 66px). Render gate changed from `(!sp&&onCam)` to `onCam` so a flagged caption
  can show during a split; `hi` class raises it. Text verbatim to audio; "validator node is running for
  you" in bold purple. Same two-beat split carried into the SRT.
- Plan: `index.src.html` seg `3 months` -> `6 months` (id seg3 kept; cursor still clicks the middle).
- Picture blur-off (v8 base). Duration 56.67s.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v12 no-blur).mp4` (+ `.srt`).
- NOTE: the agentic flow split (00:41-00:51, "pay each other... x402") is the same case — still no
  on-screen subtitle over that animation. Can add it the same way if wanted.

## v11 — bold weight on the purple words (Rohit feedback)
- Feedback: in the marked script the emphasis is bold AND purple, but in v10 every caption line was
  the same heavy weight (800), so the purple words didn't read as bold — no weight contrast.
- Fix in `film/index.src.html`: base caption `#cap l` dropped 800 -> 600 (semibold regular), and
  `#cap v` pinned to `font-weight:800` (was `font:inherit`). So non-emphasized text is lighter and the
  purple emphasis reads bold against it, matching the message. Inter is a variable font (100-900) so
  both weights render true. Legibility verified on bright frames (white office, whiteboard).
- Picture still blur-off (v8 base). Overlay re-rendered, `WB_BLUR=0 final.py`. Duration 56.67s.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v11).mp4` (+ `.srt`).

## v10 — phrase-level purple captions, blur off (Rohit feedback)
- Feedback: "the text marked in bold → purple" (screenshot marked whole phrases, not single keywords),
  and "skip the blur part". So this reverses v8's keyword-only decision: `<v>` now wraps the full bolded
  phrases in `timeline.py` `CAPS` (cost you part of the money you staked / every hour of the day /
  sign a block twice / never signed up for that job / One-Click Nodes / We never take control of your keys /
  or your tokens / data + and trade-off + dashboard / agentic commerce + agentic RPC / pay each other + x402 /
  InstaNodes official website). Wording kept verbatim to Shivam's audio — only the emphasis colour changed.
  "AI agents" and the opening "validator" are no longer purple (not bolded in the feedback).
- Note: "validator node is running for you" has no caption (checkout UI scene), so it stays as-is.
- Picture = v8 base (no whiteboard blur, `WB_BLUR=0`); whiteboard reads sharp again. Audio reused.
  Rebuilt overlay (`render.py all`) → `WB_BLUR=0 final.py`. Duration 56.67s. `qa.py` ALL CHECKS PASS.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v10).mp4` (+ `.srt`).

## v9 — light whiteboard blur variation (Shivam feedback)
- Sibling of v8: identical captions/audio, but the whiteboard behind Shivam is lightly blurred so the
  handwriting/digits aren't readable. "Less" blur per feedback: covers the text, reads as a natural
  defocus, not a heavy frost. v8 (no blur) stays the alternate deliverable.
- Implemented in the REAL compositor so the layer order is correct: `comp.py` `board_blur()` softens the
  whiteboard on the CAMERA layer (per-shot ROI, feathered) minus a rembg person matte, BEFORE the overlay
  is composited -> logo / url / captions stay sharp on top; Shivam stays sharp (matte at his true edge,
  no erode/bite, no halo). Gated by env `WB_BLUR` (default 1; `WB_BLUR=0` reproduces v8).
- Board ROIs keyed by clip: standing clips 1057/1058/1060 -> board on his left; seated clips
  1062/1067/1069 -> board fills the upper background. Clip 1075 (wood-slat wall) has no board -> no blur.
  Light strength `BOARD_SIGMA=16`.
- Overlay frames reused from v8 (captions unchanged); only the composite changed. Duration 56.67s.
- Verified from `renders/final.mp4`: board text covered on every board shot, no blur on the agentic
  wood-wall shots, logo/url/captions sharp, Shivam never blurred; `qa.py` ALL AUTOMATED CHECKS PASS.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v9).mp4` (+ `.srt`).

## v8 — keyword-only violet captions + fixed line breaks (Shivam feedback)
- Feedback: (1) only specific words in purple, not the whole second line; (2) fix awkward caption
  line wraps. Whiteboard blur was explored (preview) but Rohit decided to leave it OUT of v8.
- Captions reauthored in `timeline.py` `CAPS`: `<v>` now wraps only Shivam's listed keywords
  (validator, money, InstaNodes, One-Click Nodes, keys, your tokens, agentic commerce, AI agents,
  agentic RPC, x402) and every line rebroken to fit the 956px caption column so nothing auto-wraps.
  Lines with no listed keyword (e.g. "every hour of the day", "on the dashboard") are all white.
- Engine: removed the per-keyword scale-pop/underline-sweep in `film/index.src.html` (it keyed off the
  first `<v>` only and would shift mid-line words); keywords are now clean violet text. Per-line
  stagger motion kept.
- Picture = v6 static frame; audio (voice + music bed + loudness) reused unchanged from v7, so only the
  caption overlay changed. Rebuilt overlay (`render.py all`) -> `final.py` -> `comp.py`. Duration 56.67s.
- Verified every caption from `renders/final.mp4`: keywords correct, no stray highlights, no line wrap,
  text verbatim to the voice; `qa.py` ALL AUTOMATED CHECKS PASS.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v8).mp4` (+ `.srt`).

## v7 — restore the clipped word "dashboard"
- Review: the VO said "dash", not "dashboard". Take 13 (clip 1069) ended at source 11.50s, which cut
  the soft "board" syllable (11.54-11.58s). Extended that take's `out` to 11.70s in `edl.json`; the
  word is now complete (verified: clean-voice transcript reads "dashboard." at 35.32-35.92s).
- This shifts the timeline ~0.2s (END 56.47 -> 56.67), so voice + picture were rebuilt. The original
  music bed was not saved, so it was recovered exactly from the v4 file with Demucs (`htdemucs`
  two-stem -> `no_vocals`) and fitted to the new length; committed as `music/bed.wav` so future edits
  do not need this recovery again. Keeps v6's locked static frame and v5's plain cuts.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v7).mp4` (+ `.srt`).

## v6 — simple, locked frame
- Per review: erase the zoom, keep it simple. Removed the per-shot push-in (`PUSH`) and the breathing
  wobble in `comp.py` `geometry()`; `z = shot_zoom(sh)` only, so each shot holds a static frame.
- Builds on v5, which removed the alternating punch-in zoom (`PUNCH = 0`) that read as a "transition"
  at each cut (first noticed right after "Run a validator yourself"). Cuts are plain; the deliberate
  tighter beats still come from the edl `"M"` framing (static, not zoom).
- Video rebuilt once (v5); v6 is a composite-only change. The v4 master audio (voice + music bed +
  loudness) is muxed back unchanged throughout, so only the picture motion changed. The committed
  `film/timeline.json` had gone stale (END 55.233 vs the real 56.47 after the "official website" edl
  fix) and was regenerated in v5.
- Deliverable: `E:\Downloads\InstaNodes - Shivam Pandya - Short (v6).mp4` (+ `.srt`).

## v4 — 10/10 pass + Antier co-brand
- More motion: caption cold-open punch + keyword underline-sweep; camera breathing zoom; product count-up (0→32 ETH),
  live-dot pulse, cursor press, "Node is live" success glow; agentic packet light-trail, node/x402 glow, typed-wipe log.
- **x402 is spoken** — the earlier cut truncated the word at 17.0s; take extended to 18.3s so "…a payment standard called x402"
  is in the VO, and the x402 pill pops in sync (`x402_at` in `film/timeline.json`).
- **Smooth cuts:** true **optical-flow morph** at every shot boundary (`comp.py` `morph_cam`): dense DIS flow both ways,
  pixels of each shot warped into the other so features move into place — no double-exposure ghost. `qa.py` scores every
  boundary and writes `work/qa/transitions.jpg` to eyeball (the real gate; the number alone can't tell warble from a cut).
- **Voice:** broadcast chain — two-pass tracked denoise, de-mud/de-box EQ, clarity exciter, de-ess, two-stage leveller.
- **End card:** InstaNodes lockup + "Your node. Your keys." + instanodes.io, then the full Antier logo (navy/cyan +
  tagline) on a light chip. (The "An Antier product" caption line was removed per review.)

Deliverable handed off to `E:\Downloads\InstaNodes - Shivam Pandya - Short (v4).mp4` (+ `.srt`).
Render frames, `.mp4`, per-clip wavs and caches are git-ignored (rebuildable).
