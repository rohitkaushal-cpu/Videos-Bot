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

## Audio
- `main_front.wav` (front, 893.7s) = master.
- `clean_full.wav` built: `highpass=80, afftdn=nf=-25, acompressor, loudnorm I=-16:TP=-1.5:LRA=11`. (On E:, not git.)

## Editorial spine (from `edit_plan.json` + manual read of transcript)
Cold open (Shubham VO 0–31 "every wallet protected by a maths problem") → Leeza intro → **10 interviewer questions** (each = question card on 0.4s blue wipe) → thank-you close.
Question starts (front/transcript clock, approx): 52, 148, 257, 421, 506, 597, 662, 704, 765, 830.
**~8 graphic beats** (only where a visual earns it): cold-open statement; secp256k1/every-L2 **wallet-vulnerability UI** (60/40); "save now, decrypt later" **statement card**; **NIST ML-DSA/SLH-DSA** algos; **Ethereum-2030 / BIP-361** roadmap; **ERC-4337** migration (InstaNodes); **~1000-qubit / 10-year Q-day** stat; **founders this-week** checklist.

## Locked treatments (Rohit's decisions — apply exactly)
- Caption pill: Inter Medium, white on navy rounded pill, centred bottom (Shivam/Prashant style). **No em dashes.**
- **60/40 split** (not 50-50): person on larger 60%, product UI on 40%. UI on the side the speaker faces (his eyeline into frame). Floating cards on black, InstaNodes-grade.
- **No Antier logo inside the product UI** (frame's top-left brand chip carries Antier). Wallet avatar = neutral `0x`, not personal initials.
- Stray hand of the other person → **slow zoom-push transition** or cut to 2-shot. **No permanent tight crop, no over-zoom.** Base framing stays natural (~1.05x max).
- **Statement card = full-frame navy** (cyan eyebrow, last line cyan). **No big text over the person.**
- **Intro = 2.4s Antier logo sting only, no title-text card** → straight cut to cold open.
- **End card = ANIMATED** (`assets/antier-endcard-animated.mp4`, frame draws in around antier logo → antier.com), not the static PNG.
- Brand bar: white chip top-left, Antier logo + tagline. **No top-right URL chip.**
- Lower third: navy box + cyan accent. **Names/titles still to confirm** — placeholder "Shubham Gupta / Head of Blockchain, Antier" + host "Leeza". (Transcript also: Shubham = "post-quantum engineer at InstaNodes".)
- Transitions = SAP-restrained: hard cuts on sentence ends, 0.4s blue wipe only on question cards, keyword in cyan.

## Quantum stock footage (optional, Rohit asked)
Getty clips at `I:\Antier\Getty Images Downloaded\Video 2\` (Quantum Computing.mov, qubit/Ethereum). Verdict: use **sparingly, colour-treated to navy/cyan**, 1.5–3s cutaways at ~4 spots (cold open, "Google ~100 qubits", "quantum era lightning fast", section transitions). **Confirm licensing** before publishing. Prefer code UI over stock for concrete claims.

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
