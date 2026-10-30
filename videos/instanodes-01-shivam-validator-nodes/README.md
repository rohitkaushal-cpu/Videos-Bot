# InstaNodes: One-Click validator nodes (Shivam Pandya)

A 1:48 talking-head film (v3) for InstaNodes. Shivam Pandya (Product Manager, InstaNodes) explains why running a validator is hard, the two usual options (a DevOps team or a custodian), and the InstaNodes third way: InstaNodes runs the validator, the customer keeps the keys. It closes on AgenticRPC and x402. Built on the Tokel Prashant pipeline (`../tokel-prashant-when-it-fails/`), extended to cut across many camera clips.

Delivered as `E:\Downloads\InstaNodes - Shivam Pandya - One-Click validator nodes (v4).mp4` (+ `.srt`, also in `final/`).

## v11 (2026-10-30)
Rohit: the x402 scene's "402" badge reads "x402". Log badges get one width (72 px) so the rows stay aligned.

## v10 (2026-10-30)
Rohit's v9 feedback: smooth the side-to-front angle change (0:17), audio "sharp and distorted" on every device, "Instanodes" with a small n.
- **Angle changes**: all six side/front cuts (10.7, 17.6, 26.9, 28.9, 42.4, 48.2 s) dissolve over 0.6 s on real handles from both
  cameras (comp.py `handles()`), with both pictures framed so his face sits at one point and size, travelling from the old framing
  to the new. The "three musts" stack dips out and back on the open side; statements that held to a cut fade with the picture.
- **Voice**: the front mic recorded hard-clipped (~1,100 flat-topped runs per take, RMS -13.7 dBFS); v3's adeclip never fired.
  `work/voice_v10.py`: Janssen AR declip (3,244 runs) -> ClearerVoice (input kept under full scale) -> flat chain (no treble boost;
  shelf cancels the compressor's +4 dB above 5 kHz). 5-12 kHz now within 0.8 dB of the recording (v3 +6 dB); crackle at the clipped
  peaks -51 dB vs -39 dB. Pitch was never shifted (sync lag constant). Master limiter attack 1 -> 5 ms.
- **Spelling**: Instanodes everywhere in captions, statements, lower third, UI note, SRT and thumbnails (the logo SVG is untouched).
- Design tests 8/8 pass.

## v9 (2026-10-30)
- No tiles anywhere (Rohit: "the box animation looks cheap"): the opening's navy gives way to white through a circle grown from the mark's circle (white squares outside, a navy copy inside the circle, so no grey in-between); the lockup dissolves to camera with a slight push; the end card dips to navy. Tile sounds replaced by a soft swell.
- Top-bar Antier logo smaller (125 px vs InstaNodes 143 px) after he called it large; opening and end-card lockups stay equal width.
- Found in QA: a v7 comment had swallowed the line hiding the lockup squares before landing (the tiles had masked it).
- QA: design tests 14/14, -14.1 LUFS, peak -1.4 dB.
- Storyboard in Figma updated to v9 (frame 15917:30139).

## v8 (2026-10-29)
- End card: the centred navy card Rohit picked (white Antier with tagline | InstaNodes, "Infrastructure that never sleeps", rule, CTA, URL), animated in over the tile cover. No scale drift (it softened the logo: logo_exact 0.846 -> 0.968).
- Antier and InstaNodes are the same visible width everywhere: opening 620/621 px, end card 518/519 px, top bar 143/143 px (InstaNodes scaled up 3.2% for its SVG padding).
- Intro children were left 'visible' after the intro (latent; showed on non-sequential renders); now hidden explicitly.
- QA: design tests 14/14, -14.1 LUFS, peak -1.4 dB.

## v7 (2026-10-29)
- Opening: the house mark build from the Abstraxn film 0-3 s (navy, two white squares, cyan circle), then tiles to white and the mark flies into the v5 lockup; INTRO 3.6 s. End card = v5.
- Top bar like the Prashant film: logos and URL on white rounded plates.
- Sounds: sfx.wav had been stale since v4; final.py now rebuilds it from the timeline every run, and every sound sits on an action (clicks on cursor presses, ticks on rings/steps, tile cascades, landings).
- QA fixes: second square visible before its entrance; 3 black frames before the end card (last take extended 0.9 s); cut-off caption fragment; x402 ring over an unrisen row; caption "the node" -> "a node" (as spoken). The .srt now carries all 46 spoken lines.
- QA: design tests 14/14, -14.1 LUFS, peak -1.4 dB, speech match 94.3% (differences are transcriber spelling or his actual delivery), voice level across the 1053/1054 join -16.5 vs -16.8 dB.

## v6 (2026-10-29)
- **Side angle:** IMG_1054 has no side recording (side camera IMG_0013 ends 1 s after 1054 starts). The first half (intro to "under 10 minutes") is now take **1053** with its side camera IMG_0013 (offset +2.2995 s, existing side grade); the rest stays 1054 from "You create the keys". 1053 matches 1054 in level (speech -10.4 vs -9.9 dB, floor -51 vs -50 dB). It also says "I am", as the script does, so v5's first-word warp is off.
- **UI data from Shivam's screen recording** (Rohit: "our UI presentation is good, just pick the original data"): the app header and chips, the real network cards (APR and min stake), 1/6/12 Months, $250.00 then $219.00 x 6 = $1314.00, Charged today, Running since Oct 29 2026, Active, End Date 29/04/2027, 182 days, `chain.instanodes.io/eth-mainnet/?apikey=` with the key masked. The rules table uses the app's minimum stakes; waiting periods are still from instanodes.io. (`work/patch_v6_data.py`)
- `work/screen_extract.py` pulls blurred frames from the recording (email, billing address, Stripe chip, API key) for reference only; the frames are not in the repo.
- Whisper hallucinated stock phrases in 1053's pauses ("Thanks for watching", a fake URL); timeline.py filters them.
- QA: design tests 14/14 (voice_quality 3.00, worst window 2.70, both on the threshold), -14.1 LUFS.

## v5 (2026-10-29)
- White opener with the original Antier logo plus tagline, navy grid tiles that condense into the mark and cut to camera; new end card (statement + URL button, navy tile panel with InstaNodes). Top bar uses the original colour logos.

## v4 (2026-10-29)
- Intro and end card on Antier navy #022446 (Rohit: the light blue made the logos hard to read). The mark builds as white squares with the cyan circle.
- UI life (Rohit: "the UI looks static while Shivam talks"): a cursor that does what he says (picks Ethereum, picks 6 months, presses checkout, clicks Copy, points at each rules column), click ripples, a violet focus ring on what he names, breathing status dots, and a slow 6% push toward the focus, anchored at the top so the title bar never crops.
- QA: design 12/12, unit 12/13 (speech 94%, transcriber limits).

## v3 (2026-10-29, after Rohit's review of v2)
- One take: the whole cut is IMG_1054. IMG_1051 was recorded about 5 dB hotter with 29k clipped samples and a louder room, so v2 broke up from 0:18. The side angle is gone with it.
- Voice: float throughout, then ClearerVoice, then a light standard chain. No pause gating. Plain gain plus an oversampled peak limiter; loudnorm had fallen into its dynamic mode and squashed the voice. DNSMOS 3.05, every 10 s window 2.8 to 3.2 (v2: 2.58, worst 2.04).
- Intro: the Antier house opener (from E:/Videos/Ankit Bhatia/Vid 2 Raw Data/Abstraxn Agent Infrastructure.mp4, 0-3 s), rebuilt in vector. A giant square pulls back, the second meets it corner to corner, the cyan circle fills, then the squares fly into the t of the antier wordmark and the circle rolls into the i dot. The lockup holds, then a four-band push reveals live footage (comp.py preroll, so no frozen frame).
- Prashant-style motion: wipe cards (violet edge, ink panel, numeral); callouts and the lower third wipe on behind a violet edge. Top bar: antier | INSTANODES and www.instanodes.io. Split is 60/40. End card on Antier blue.
- QA: design tests 12/12 (adds camera_live and voice_quality); unit tests 12/13 (speech 94%: "I'm" vs script "I am", Whisper small hearing "It's taking a look").

## v2 (2026-10-29, after Rohit rated v1 2/10)
- SAP "What is" grammar. Flat ink intro and end cards, no blobs, no wipe bars. Callouts sit beside his face, placed from per-shot face boxes (`work/faces.py`). Product moments are 50/50 splits: `comp.py` eases the frame into a left inset, and the page draws the UI card on the right.
- Logos: the official `instanodes.svg`, untouched. v1's logo animation had wiped the sphere's own SVG transform.
- Voice: ClearerVoice MossFormer2_SE_48K denoise (`work/cv_denoise.py`, py3.12 venv), soft pause expander, EQ fitted to SAP presenters (`work/voice_v2.py`). Music bed ducks 10 dB and is carved at 1.2 and 3 kHz.
- QA: `scripts/video_design_tests.py` 11/11 PASS (`work/design-report.json`). Unit tests 11/13: the two FAILs are the flat-ink section cards read as black, and Whisper small hearing "InstaNodes" as "Insanad".
- Storyboard v2: `work/storyboard_v2.py` (stills + Figma plugin).
Figma storyboard: file QKW0G67TZjbvpMYwvmsUDh, frame 15917:30139 (https://www.figma.com/design/QKW0G67TZjbvpMYwvmsUDh/?node-id=15917-30139), updated to v9 on 2026-10-30 (22 beats, stills from the v9 render via `work/storyboard_v9.py`, uploaded into the board with the Figma MCP). The v1 board is kept beside it as 16148:30139.

Raw footage (not in the repo): `E:\Videos\Shivam Pandya\Raw Data for Video`. Front camera iPhone 13 Pro 4K HLG (IMG_10xx), side camera iPhone 16e 1080p SDR (IMG_00xx).

## Pipeline

The scripts expect to run from a project folder that also holds the raw-footage caches (`work/clips/`, `work/ovl/`, `renders/`). The original project folder is `C:\Users\Rohit-ATR456\Antier-Video\shivam-instanodes`.

```
python -I -X utf8 clips.py             # speech islands + word times per front clip, side-camera offsets -> work/clips.json
python -I -X utf8 work/match.py        # side camera colour match -> work/side_grade.txt
python -I -X utf8 work/faces.py        # face box per shot (YuNet) -> work/faces.json
work/venv312/Scripts/python work/cv_denoise.py; python -I -X utf8 work/voice_v2.py --measure   # v2 voice
python -I -X utf8 edit.py              # edl.json (multi-clip) -> renders/camera.mp4, work/plan.json, work/cut16k.wav
python -I -X utf8 words_cut.py         # word times on the final cut (whisper medium.en) -> work/cut_words.json
python -I -X utf8 timeline.py          # cards, UI scenes, statements, captions -> film/timeline.json
python -I -X utf8 music/antier_bed.py  # music bed fitted to the film length
python -I -X utf8 music/score.py       # sound design -> music/sfx.wav
python -I -X utf8 film/build.py        # inline fonts, logos, console UI, timeline -> film/index.html
python -I -X utf8 render.py all 6      # transparent overlay frames -> work/ovl/
python -I -X utf8 final.py             # mix + grade + composite -> renders/final.mp4, renders/final.srt
```

## Review gate

- `scripts/video_unit_tests.py` (repo root) on the final mp4: format, cadence, black/frozen, sync, loudness, speech vs script, srt rules. v1: all pass except speech 92.9%, which is small-model mishearing, not missing words.
- `work/qa_frames.py`: must print ALL FRAMES MATCH (3,253 frames at v1).
- `work/review.py`: contact sheets from the delivered mp4.

## Files

| Path | What |
|---|---|
| `edl.json` | 19 takes, mostly IMG_1054 (last full run) plus IMG_1051 for the options section and "keys safe"; framings M / C / M51 / C51 on the 4K front, S = side |
| `script.txt` | The cleaned script |
| `film/index.src.html` | Graphics engine: intro, lower third, 3 section cards, statements, "close" stack, captions, end card |
| `film/in_ui.css`, `in_ui.js`, `in_r.js` | The five console scenes: One-Click, Provisioning, keys boundary, network rules, AgenticRPC x402 |
| `film/assets/` | Inter, JetBrains Mono, Newsreader; InstaNodes and Antier logos |
| `work/site/` | instanodes.io screenshots the console scenes were styled from |
| `work/sb/` | The 17 storyboard stills used in Figma |

## Open flags (v1)

- Surname: "Pandya" (folder, lower third) vs "Pandiya" (script).
- "InstaNodes" (script, film) vs "Instanodes" (site body).
- "Under 10 minutes" (spoken) vs "under 5 minutes" (site).
- Console scenes are built in the site's style with illustrative data; the real app is behind a login. Network rules use real min-stake and unbonding figures from the site.
- AgenticRPC and x402 are not on the site yet.
- The music is the Antier film bed; licence unconfirmed.

## YouTube thumbnails (2026-10-30)
Four 1280x720 variations in `thumbnail/` (v1..v4.jpg), also in `E:\Downloads\InstaNodes - Shivam Pandya - YouTube thumbnails\` and on the SM-Antier Figma page "YouTube Thumbnails" (section 1860:486, frames 1860:487..490). V1 split panel (side angle, Antier navy panel), V2 light panel (original-colour Antier logo), V3 "You keep your keys." (side close-up), V4 the real "Your node" card from the film. Copy is verbatim from the film. Frames: side camera IMG_0013 at 59.92 s (take 1053) and front IMG_1054 at 99.00 s (4K, tone-mapped with the film grade); rembg isnet cutouts (a chair arm was erased from the side matte). `plates.py` builds the photo plates, `render.py` sets type and logos in HTML and shoots them with headless Chrome at 2x.
