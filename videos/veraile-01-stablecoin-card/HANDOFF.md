# Veraile Stablecoin Card — Video 1 — Session Handoff

**Written for:** the next Claude Code session (or a human) picking this up. Last worked 2026-12-11.
Everything below is current state, exact paths, and what's left. Read `products/veraile.md` and the
project memory `~/.claude/projects/C--Users-Rohit-ATR456/memory/veraile-stablecoin-card-video.md` too.

---

## 1. What this is

- **Product:** Veraile — Antier's white-label **stablecoin card** platform (B2B2C). Legal entity Antier Solutions Pvt Ltd.
- **Video 1:** solo talking-head explainer. Expert **Shubham Attri** (Product & Delivery, Veraile).
- **Channel:** posts on **Antier's YouTube** (@antierofficial) — so it is **co-branded** (Antier + Veraile).
- **Quality bar:** the finished **InstaNodes "Shivam Pandya" film** (`E:\Downloads\Instanodes - Shivam Pandya - One-Click validator nodes (v11).mp4`, 108s). Tight framing, statement callouts, 60/40 product-UI splits, clean captions, co-brand bar, face-matched dissolves.
- **Title (locked by Rohit):** "Turn a stablecoin balance into everyday spending".
- **Repo:** `C:\Users\Rohit-ATR456\Abstraxn-YouTube` → `github.com/rohitkaushal-cpu/Videos-Bot` (push as Rohit Kaushal, no asking — standing rule). Project folder: `videos/veraile-01-stablecoin-card/`.

## 2. Script (34 lines, verbatim — the source of truth)

In `match.py` `SCRIPT[]` and `work/match.json`. Two audiences: cardholder story first, then the business pitch
(white-label, control, speed-to-market). Pivot at line 15 ("The card is built for any business…").

## 3. Branding — LOCKED (Rohit, 2026-12-11)

Co-brand like the Shivam film:
- **Both logos** (Antier full + Veraile) in the top bar AND end card.
- **On-screen furniture = Antier brand**: captions, lower-third, statements, end card → navy `#0A1628`, cyan `#0C9EDA` emphasis, Antier logo.
- **Product UI = Veraile brand**: Carbon `#24282D` / panel `#131518`, citron `#D2EE2B` card + dark console.
- **Opener = Antier house animation** Rohit is sending (the 1:09 navy/squares/cyan-dot clip; use the short sting). **STILL NOT RECEIVED as a file** — only ever shown as a screenshot. A 3s placeholder sting is drawn in the overlay. `assets/antier-intro-2.4s.mp4` is a trim stand-in.
- **Compliance line:** keep Shubham's VO verbatim ("…already built in…"); caption/UI softened — show "transaction screening and sanctions checks" **without** the "built-in" badge. (Site actually says you *connect the compliance providers you use* — "built in" overstates it.)
- Fonts: **Inter Tight** (display), **Inter** (body), **JetBrains Mono** (labels). No em dashes anywhere on screen.
- This overrides the old "never mix Antier navy/cyan into a Veraile film" note, by Rohit's explicit instruction.

## 4. Footage (on E:, keep it on E:)

`E:\Videos\Shubham Attri\`
- **Front (used):** `IMG_1120`–`1133` — 4K (3840×2160) **HLG** (arib-std-b67), mixed 30/60 fps. The cut uses **1124, 1125, 1126** only.
- **Second angle:** `Second angle\IMG_0157`–`0165` + `2nd video.MOV` — BT.709 SDR, mixed 4K/1080p. Couch + "antier" wall behind him.

### IMPORTANT finding about the second angle
It is **NOT a synced second camera** and **NOT a clean read of the script**. Front = desk; side = couch — two
separate sessions. Side transcripts (`work/clips_side.json`) are fragments/chatter ("Yes ma'am", "Thank you",
"OK?", "Hold it one more time"), several clips fully silent (0158, 0164, 2nd). `match_both.py` scored every line
against both angles: **all side scores 0.16–0.44** → cannot be lip-synced/intercut like Shivam's two cameras.
**Use the couch angle only as establishing shot + short cutaway B-roll** (silent/neutral stretches, under
full-screen statements or at act breaks). Front carries all synced dialogue. **This decision was pending Rohit's
confirmation** (an AskUserQuestion was put up, options: (a) establishing+cutaway B-roll [recommended], (b) front
only, (c) couch as one lower-third insert) — Rohit pivoted to asking about InVideo before answering. **Still open.**

## 5. Pipeline built (all in the project folder)

Run everything with `python -I -X utf8 <script>`. **libplacebo is only on the SYSTEM ffmpeg**
(`C:/Users/Rohit-ATR456/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin/ffmpeg.exe`),
NOT on imageio-ffmpeg. Standing rule: HLG→709 via `libplacebo=tonemapping=bt.2446a:colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p` (never zscale+hable).

| Script | Does | Output | State |
|---|---|---|---|
| `clips.py` | Transcribe 12 front clips (faster-whisper small.en), waveform islands + word times | `work/clips.json` | ✅ done (268 islands) |
| `clips_side.py` | Same for the 10 side clips (each carries own audio) | `work/clips_side.json` | ✅ done |
| `match.py` | Map each of 34 script lines → best FRONT take (token-overlap) | `work/match.json` | ✅ done (all ≥0.86; hook "just one card" clean in 1126) |
| `match_both.py` | Score each line vs BOTH angles, assign angle per beat (front for UI beats) | `work/match_both.json` | ✅ ran → all 34 front (side too low to sync) |
| `edit.py` | Cut 34 lines, HLG→709 libplacebo, tight crop `crop=2200:1238:820:300`, −14 LUFS voice chain | `renders/camera.mp4` | ✅ done (150.3s, 1920×1080, graded) |
| `timeline.py` | Build film spine from `match.json` (captions, statements, UI beats, xfades) | `film/timeline.json` | ✅ done (2:39; 63 caption chunks, 7 statements, 12 UI beats, 18 xfades) |
| `film/index.src.html` | **Overlay engine** — frame-exact `window.render(t)`, Antier furniture + Veraile UI, both logos | — | ✅ authored |
| `film/build.py` | Inline fonts + logos + timeline → `film/index.html` | `film/index.html` | ✅ works (214 KB) |
| `render.py` | Playwright render overlay to transparent PNGs (`all`) or stills | `work/ovl/*.png` | ⚠️ `all` mode untested for Veraile; `stills` mode calls comp.py which needs adapting |
| `stills2.py` | **Lean verification compositor** — overlay over real graded camera (full frame / left inset for splits) | `renders/stills2/` | ✅ works — this produced the look-book |
| `comp.py` | Full compositor (push + split geometry + dissolves) — **copied from Shivam, NOT yet adapted** | — | ❌ expects `edl.json`/`faces`/`SPLIT_T`; needs rewrite for front-only Veraile |
| `final.py` | Master/mux (from Shivam) | — | ❌ not adapted |

### Voice chain (in edit.py, −14 LUFS, Shivam v10)
`adeclip,highpass=f=75,afftdn,equalizer 280/120/3200,highshelf 9000,deesser,acompressor,loudnorm I=-14:TP=-1.5:LRA=7`

## 6. Verified result (this is the proof the treatment works)

**Real frame look-book artifact:** https://claude.ai/artifact/264SVjTbFHqyCvyVCK1MzL
12 composited frames across the whole film on the real graded footage — intro sting, hook statement,
title, lower-third, Veraile UI splits (card/wallet/spend/controls/tiers/admin), business statements, end card.
Full-res copies: `E:\Downloads\Veraile-Card-frames\`. Rated Shivam-grade. (Earlier edit-plan + animatic
artifacts also exist — see memory.)

Rohit rejected the FIRST attempt (a flat ffmpeg-subtitle burn) as "shit". The look-book above is the corrected,
Shivam-grade direction and has NOT yet been signed off — that's the next gate.

## 7. Remaining work to finish the real film

1. **Get Rohit's call** on the second angle (section 4) and sign-off on the look-book look.
2. **Get the real Antier opener file** (still a screenshot only). Drop on E:, then prepend via comp or set INTRO.
3. **Adapt `comp.py`** for front-only Veraile: drop the face-morph/edl.json/preroll machinery; keep the 60/40
   split-into-left-inset (ease over SPLIT_T), a gentle 3% push per shot, and **cross-dissolves at the 18 xfades**
   (`work/plan.json` has per-shot frame counts; `timeline.json` has `xfades`+`XF_D`). Optionally fold couch B-roll
   in as cutaways if Rohit okays it.
4. **Render overlay** (`render.py all`) → `work/ovl/*.png`, then composite to a master, music bed ducked
   (`music/bed.wav` = the Shivam bed), −14 LUFS.
5. **QA gate (required):** run the `video-unit-tester` agent / `video-critic-gauntlet` before Rohit sees it.
6. Hand over to `E:\Downloads`.

## 8. On InVideo (why it was parked)

Rohit asked to make this in **InVideo** (invideo.io; there's also an `invideo` MCP connector `mcp.invideo.io`
in his claude.ai connectors). Two blockers:
- The **invideo MCP connector is NOT connected to this Claude Code session** (its tools don't load; needs
  authorizing for Claude Code via claude.ai connector settings or `/mcp` in an interactive session).
- InVideo is an **AI video generator** (AI voice + stock/AI footage from a script). It will **not** edit the real
  Shubham footage into the branded talking-head — it would make a synthetic lookalike. And the browser upload path
  caps at 10 MB vs the ~291 MB cut, so the footage can't be fed in from a browser session.
- **Fit:** InVideo is only sensible for a **separate, fully AI-generated teaser** of the same script (a social
  cutdown), not for Video 1 itself. If Rohit wants that teaser: authorize the connector, or drive invideo.io in
  the browser (logged-in session), feed it the script text, pick a template, export.

## 9. MakeMyClip (also evaluated, parked)

Cloned at `C:\Users\Rohit-ATR456\tools\makemyclip-editor`; run via `npx -y @makemyclip/editor <cmd>`. Doctor green
except bundled whisper-cli won't run (not needed — our own transcription is done). Its generic captions/presets
can't reach Shivam-grade, so it's not used for the final; the custom overlay is what hits the bar.

## 10. Quick start for the next session

```
cd C:/Users/Rohit-ATR456/Abstraxn-YouTube/videos/veraile-01-stablecoin-card
# everything up to the look-book is already built. To re-verify the look:
python -I -X utf8 film/build.py
python -I -X utf8 stills2.py 1.5 7 12 15.5 29 33 45 63 89 114 124 156   # -> renders/stills2/sheet.jpg
# then the real work is adapting comp.py (section 7.3) and rendering the full film.
```
