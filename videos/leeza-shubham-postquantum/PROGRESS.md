# Leeza & Shubham — Post-Quantum Security interview

Antier YouTube (builder's-POV). Host **Leeza**, expert **Shubham Gupta**. ~15 min (891s).

## Status (2026-12-09)
- **Look locked** via the review artifact (claude.ai artifact, slug `b32b7040-8cb4-4e34-b394-7207037415bc`). Rohit iterating on it.
- **Sample** (42s) rendered and approved for colour + caption style → `final/sample_v2.mp4`.
- **Full video: NOT rendered yet.** Next session renders the full cut applying the locked treatments.

## Source footage (on E:, NOT in git — too large)
`E:\Videos\Leeza and Shubham\`
- Front/IMG_1094.MOV — 2-shot, 3840x2160, HLG (arib-std-b67), 893.72s = **master clock** (= `main_front.wav`, = transcript times).
- Side/IMG_0149.MOV — **Shubham single**, 3840x2160, **bt709 (already SDR)**, 893.18s.
- Side/IMG_0238.MOV — **Leeza single**, 3840x2160, HLG, 893.33s.
- **Side/IMG_0150.MOV — ENDING RESHOOT (Rohit 2026-12-10, "use this one for the ending")**. Shubham single, 3840x2160, HEVC **bt709 (SDR, scale only, NO libplacebo)**, **91.08s**, centered framing. Standalone reshoot — NOT part of the synced multicam (its own audio/clock), so treat as a separate insert for the closing segment; do not apply the 893s sync offsets to it. OPEN: which exact close beats it fills and whether Leeza's sign-off (close_leeza) stays before/after it.

## Camera sync (audio cross-correlation, self-test = 0, sub-frame)
`side_time = front_time + offset`:
- IMG_0149 (Shubham): **offset = −0.398s** → read at `T − 0.398`
- IMG_0238 (Leeza): **offset = +1.479s** → read at `T + 1.479`
- Front IMG_1094: offset 0.
Clocks don't drift over 15 min (durations within 0.5s), so one offset per file holds throughout.

## Colour (LOCKED — matches VLC player, Rohit approved)
libplacebo on the **HLG** sources only (front 1094, Leeza 0238):
`libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:tonemapping=bt.2446a`
IMG_0149 is already bt709 → scale only. **No creative grade, no zscale+hable** (rejected: darkened/desaturated).

## Audio (Rohit 2026-12-10: "take care of background music, voice")
- `main_front.wav` (front, 893.7s) = master.
- `clean_full.wav` built: `highpass=80, afftdn=nf=-25, acompressor, loudnorm I=-16:TP=-1.5:LRA=11`. (On E:, not git.)

### Music bed — SAME track as the Shivam film (Rohit's pick), LOCKED
- Source = the published **Antier/Tokel video `Vts7Hg7In2w`**, music stem separated with Demucs
  (htdemucs, two-stems=vocals) → `references/r3/sep/htdemucs/a48/no_vocals.wav`. Identical source to
  `instanodes-01-shivam-validator-nodes/music`. Regenerate with `python -I -X utf8 music/fetch_stem.py`
  (downloads + separates; the raw stem is NOT committed — too large, E:/cleanup rules).
- Fit to length: `python -I -X utf8 music/antier_bed.py [LEN]` → `music/antier_bed.wav`. Shivam's film
  was 1:48 so it only removed a span; this film is ~15 min, so the ~164s stem is **looped** across a
  rhythm+chroma self-matched seam with 0.8s equal-power crossfades (intro once at top, real outro once
  at the end, 2.5s fade under the end card). Needs `film/timeline.json` END or a CLI length.
- **Mix levels (from Shivam `final.py`, keep):** bed sits **~12 dB under the voice** in pauses and
  **ducks a further 10 dB** while anyone speaks; carve the voice's consonant band out of the bed
  (`PeakFilter(3000,-5), PeakFilter(1200,-2.5)`) so captions/ASR stay clean. Music carries the intro
  sting and the end card (no voice there), ramping over 0.6s.
- Licence: the Antier film's music bed licence is **unconfirmed** (same flag as Shivam) — confirm before publishing.

### Voice chain — reuse the Shivam/Prashant pipeline
- ClearerVoice **MossFormer2_SE_48K** denoise, soft pause expander, EQ fitted to the SAP presenters.
- If a mic hard-clips (front mic did on Shivam v10): **Janssen AR declip**, keep the ClearerVoice input
  under 1.0 so it doesn't re-clip; a high shelf cancels the compressor's +4 dB > 5 kHz "sharp" sound.
- Measure each speaker's skin-tone R/G before grading (don't reuse another speaker's selectivecolor).
- Final loudnorm I=-16:TP=-1.5 for YouTube.

## Animation (motion spec for the render — storyboard shows the static frames)
- **Question card:** navy base with a luminous blue sweep from top-left (the "wipe"), a large ghosted
  question number, keyword in cyan. The old hard cyan accent bar is removed ("sign of Claude"). In motion
  the sweep animates L→R over 0.4s; number and headline settle after.
- **UI/graphic cards:** slide in over the footage; rows/chips stagger up; meters/counabers count up.
- **Showcase line (`.kline`) / stat (`.bstat`):** large display type animates on the footage (no pill) —
  used for a thesis line (e.g. nodes beat "The whole network has to move. / not one wallet") or a stat
  (quantum beat "~100 / qubits today"). Distinct from the small navy subtitle pill = ordinary dialogue.
- **Lower thirds:** navy box + cyan accent key in; **b-roll:** clips PLAY (looped), logo top-LEFT.
- **Front 2-shot** cut in for rhythm on a **soft cross-dissolve**; use it regularly to break the singles.

## Editorial spine (from `edit_plan.json` + manual read of transcript)
Cold open (Shubham VO 0–31 "every wallet protected by a maths problem") → Leeza intro → **10 interviewer questions** (each = question card on 0.4s blue wipe) → thank-you close.
Question starts (front/transcript clock, approx): 52, 148, 257, 421, 506, 597, 662, 704, 765, 830.
**~8 graphic beats** (only where a visual earns it): cold-open statement; secp256k1/every-L2 **wallet-vulnerability UI** (60/40); "save now, decrypt later" **statement card**; **NIST ML-DSA/SLH-DSA** algos; **Ethereum-2030 / BIP-361** roadmap; **ERC-4337** migration (InstaNodes); **~1000-qubit / 10-year Q-day** stat; **founders this-week** checklist.

## Locked treatments (Rohit's decisions — apply exactly)
- Caption pill: Inter Medium, white on navy rounded pill, centred bottom (Shivam/Prashant style). **No em dashes.**
- **40/60 split = InstaNodes layout** (Rohit 2026-12-10, ref image: InstaNodes "Your node"/"One-Click Nodes"): two panels on a near-black (#0b0d11) frame, BOTH **rounded (16px)**, **even margin all around (~3-4%) + a gutter between**, equal heights. UI panel LEFT 37%, person RIGHT 54% (his eyeline into the card). (This supersedes the earlier full-bleed-square version; the earlier "no round corners/no margin" note was about the uneven black void, not this even-margin layout.) White panel content vertically centered. Caption over the person (nav pill, centered on right panel). Brand chip top-right inside the person panel.
- **Cards are product-grade (InstaNodes bar), all 8 done** (2026-12-10): every card uses a **three-zone fill** so no white voids at top/bottom and card height is NOT reduced — `.uhead` pinned top (brand mark + headline + trust chips, + meter on wallet), `.umid` flex:1 content centered, `.ufoot` pinned bottom (meta line on a #FAFBFC band). Real CTA **button** where there's an action (wallet). See card()/hdr() in build_storyboard.py. This is the locked card spec for the render.
- **It's a VIDEO**: b-roll beats PLAY (short looped clips in the storyboard: broll_quantum.mp4 amber, broll_nodes.mp4 cyan). In the final render all graphics are motion — cards slide in, callouts animate.
- **Showcase callout style ≠ subtitle** (Rohit 2026-12-10): when we SHOW a stat/point, use the big kinetic display callout (62px, cyan keyword, left cyan bar, no pill) — distinct from the small navy subtitle pill. See `.bstat` in build_storyboard.py.
- **No Antier logo inside the product UI** (frame's top-left brand chip carries Antier). Wallet avatar = neutral `0x`, not personal initials.
- Stray hand of the other person → **slow zoom-push transition** or cut to 2-shot. **No permanent tight crop, no over-zoom.** Base framing stays natural (~1.05x max).
- **Statement card = full-frame navy** (cyan eyebrow, last line cyan). **No big text over the person.**
- **Intro = 2.4s Antier logo sting only, no title-text card** → straight cut to cold open.
- **End card = ANIMATED** (`assets/antier-endcard-animated.mp4`, frame draws in around antier logo → antier.com), not the static PNG.
- Brand bar: white chip top-left, Antier logo + tagline. **No top-right URL chip.**
- Lower third: navy box + cyan accent. **Names/titles still to confirm** — placeholder "Shubham Gupta / Head of Blockchain, Antier" + host "Leeza". (Transcript also: Shubham = "post-quantum engineer at InstaNodes".)
- Transitions (Rohit 2026-12-10: wipe is the QUESTION signature, don't reuse it elsewhere):
  - Question card → **0.4s blue wipe** (keyword in cyan). Locked, questions only.
  - Into a UI/graphic card → **card slides in** over the footage.
  - Into b-roll or statement card → **quick dip to navy**.
  - Interview answers → **hard cut** (invisible, natural).
- Graphic beats expanded to 32 scenes (Rohit: "if the two people are talking about something, show a graphic to keep interest"). Added:
  `crypto` card (public/private one-way maths + Shor) during Answer 01; `quantum` b-roll (amber Getty + "~100 today / tens of thousands needed" stat) at "it's real"; `hybrid` card (classical+PQ=one signature) during the why-hybrid answer; `nodes` b-roll breather in the Q8–Q10 question run. Total 8 UI cards + 3 b-roll graphics.

## Graphics map (2026-12-10) — two layers
**Layer A — code/data UI cards (I build these; already in storyboard, 60/40 split):**
`wallet` (secp256k1+Ed25519 vulnerable → ML-DSA/SLH-DSA ready → migrate CTA), `nist` (FIPS 203/204/205),
`eth` (roadmap + BIP-360), `erc` (ERC-4337 smart account / InstaNodes), `qday` (~1,000 logical qubits),
`founders` (3-step checklist). Real SVG icons, exposed→safe zones, no wrap orphans. These carry every concrete claim.

**Layer B — Getty b-roll cutaways (1.5–3s), from `I:\Antier\Getty Images Downloaded\Video 2\`:**
Reviewed. Best fits (most are dark-bg, drop in clean):
- `Nodes.mp4` — cyan particle network. **Already on-brand.** Cold open ("every wallet…"), InstaNodes/network beats.
- `Cube Pattern.mov` — blue cubes forming a block. **On-brand.** Intro atmosphere + section transitions (0.5s).
- `Quantum Computing.mov` — real dilution-fridge "chandelier" (amber). The quantum-machine shot for Q-day / "quantum era" beats. **KEEP AMBER as-shot (Rohit, 2026-12-10) — no cyan grade; it reads as "the machine".**
- `Blockchain.mov` — crystalline network (purple-white). "cryptography/blockchain" abstract; treat to navy/cyan.
- `Etherium.mov` — rotating ETH octahedron (pink stone). Ethereum-roadmap transition; treat to navy/cyan.
- `Bitcoin.mov` / `Bitcoin Splash.mov` — if BTC/secp256k1 needs a visual beat.
Abstract loops for transitions: `AI Pattern.mov`, `C Pattern.mov`, `AW1–8.mov`.
Rules: **sparingly**, colour-treated to navy/cyan where off-brand, never behind a concrete claim (UI card wins there),
cutaway only to hide a splice or breathe between sections. **Confirm Getty licensing before publishing.**

Where b-roll lands (front/transcript clock): cold open 0–31 (Nodes/Cube) · Q2 ~2:28 quantum basics (Quantum Computing) ·
"save now decrypt later" (Blockchain, under statement card) · Ethereum/BIP-360 ~5:xx (Etherium) · Q-day (Quantum Computing) ·
section wipes between questions (Cube/AW, 0.5s). Everything else stays on the speakers + UI cards.

## Next steps
1. Hand-tune `edit_plan.json` EDL editorially (the heuristic over-used Shubham single / over-placed UI beats).
2. Design the ~8 UI graphics as PNGs (reuse the wallet-vulnerability UI from the review artifact).
3. Render full graded multicam body per EDL (libplacebo on HLG cams), composite captions + question cards + 60/40 UI beats + lower thirds + intro + animated end card + cleaned audio.
4. Deliver full-video review artifact. Then cut 3–4 shorts.

## Content fixes (editing-only, NO re-record) — apply during the cut
Fact-check artifact: slug `5cc533d8-71ba-4216-9e28-f49c26997126`.

> **HOLD the two audio micro-cuts for v1 (Rohit, 2026-12-10).** Do NOT splice Shubham's
> words in the first full render. Rohit will show Shubham the video and get his approval
> before any content cut. For v1: fix everything in GRAPHICS only (the list below),
> keep ALL spoken audio verbatim, caption verbatim. Re-enable the two cuts only after
> Shubham signs off.

Two audio micro-cuts (on word boundaries, splice hidden under a cutaway/graphic) — **ON HOLD, see note above**:
1. **Cut "Solana also uses that"** (Q3, ~5:07). Solana uses Ed25519, NOT secp256k1. Result:
   "Ethereum also uses the same secp256k1 curve, and every L2 — Arbitrum, Base — uses the same cryptography." Hide splice under the wallet-vulnerability UI.
2. **Cut "things that take a minute will be within milliseconds"** (Q2, ~3:11). Quantum ≠ general speedup. Keep the general point; never use this beat in a Short.
Everything else = fix in GRAPHICS only, keep audio verbatim:
- BIP number graphic → **BIP-360** (he says 361).
- NIST graphic → **"NIST standards — FIPS 203/204/205, 2024"** (he says "early phases").
- Ethereum roadmap graphic → **"Ethereum's 2030 agenda"**, not a guarantee.
- Wallet-vulnerability UI → **secp256k1 (BTC/ETH) + Ed25519 (Solana) — all ECC, all quantum-breakable**; frame threat as "a quantum computer running Shor's".
- Never put "~1000 years" as a hard figure on screen.
Captions must match the FINAL edited audio (never caption a cut clause). Verify each micro-cut sounds clean; if not, cover fully with the graphic.
