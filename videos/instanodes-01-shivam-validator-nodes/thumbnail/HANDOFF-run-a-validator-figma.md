# Handoff — build "Run a Validator. Keep Your Keys." thumbnails in Figma

Written for: a future Claude Code session (with the Figma MCP connected) that will place 3 already-designed InstaNodes/Shivam YouTube thumbnails into Figma. The raster designs are done and approved-pending; this task is only to rebuild them as live Figma frames.

## Why this exists
The thumbnails were fully designed and rendered (HTML + headless Chrome) in session `99e9c252-9447-475a-8104-c9ad319eb790`, but the **Figma MCP server disconnected mid-session** and could not be reconnected, so they were never placed in the file. Everything needed to build them in Figma is listed below.

## Target Figma location
- File: **SM-Antier**, key `n46ZiWXF47RxjwMNOFYwgc`
- URL: https://www.figma.com/design/n46ZiWXF47RxjwMNOFYwgc/SM-Antier?node-id=1354-2
- Page: **"YouTube Thumbnails"** = node `1354:2`
- The existing InstaNodes/Shivam thumbnails live in section **`1860:486`** (frames `1860:487`=V1 split, `488`=V2 light, `489`=V3 "You keep your keys.", `490`=product card). **Verify these node ids with `get_metadata` first** — the file has been edited since.
- Place the new set in a **new section below `1860:486`** (one row of three 1280×720 frames, 1400px apart horizontally). Name it `Run a Validator · InstaNodes YT`.

## The copy (verbatim — do not paraphrase)
- Headline, two sentences: **"Run a Validator."** then **"Keep Your Keys."**
- Accent only the payoff ("Keep Your Keys." / "Keep your keys.") in InstaNodes violet.
- Eyebrow labels are category descriptors (not claims): "Instanodes · Validator nodes" (V1, V3), "One-Click validator nodes" (V2 — this is the video's own title phrase).
- OPEN QUESTION for Rohit/Alok: the film's own line is "Instanodes runs the validator. You keep your keys." He asked for "Run a Validator. Keep Your Keys." as the thumbnail headline — used verbatim. Confirm before finalizing.

## Assets (all on this machine)
Working dir: `C:\Users\Rohit-ATR456\Abstraxn-YouTube\videos\instanodes-01-shivam-validator-nodes\thumbnail\`
- **Photo plates** (graded room + sharp cut-out Shivam, NO type), 2560×1440:
  `rv_plate_v1.png`, `rv_plate_v2.png`, `rv_plate_v3.png`
  - If missing, regenerate: `cd` to the thumbnail folder and run `python -I -X utf8 rv_plates.py` (needs `rv_src_a/b.png` + `rv_cut_a/b.png`, which are committed).
  - These are the Figma **image fills**. Upload via `upload_assets`, set scaleMode FILL.
  - NOTE: V1's navy panel+seam and V3's off-white panel are NOT baked into the plate — build them as Figma vectors (below). V2's dark right-side fade IS baked into its plate.
- **Lockup** (antier | instanodes): clone the lockup group from an existing Shivam frame in `1860:486`. If not clonable, rebuild from SVGs in `../film/assets/`: `antier-full-white.svg` + `instanodes.svg` (dark frames) or `antier-full.svg` + `instanodes-ink.svg` (light frame). antier first, then a thin divider, then instanodes.
- **Font:** Inter (already in the file / loadable).
- Finished reference renders (what each frame must match): `rv_out/{v1,v2,v3}.jpg` and `E:\Downloads\InstaNodes - Shivam - Run a Validator Keep Your Keys\`.

## Type system (all frames)
- Headline `h1`: Inter **weight 800**, letter-spacing **-3.5%**, line-height **0.96**.
- Eyebrow: Inter **weight 700, 20px**, letter-spacing **+16%**, UPPERCASE.
- Lockup: top-right, antier logo height **46px**, gap **22px** to divider to instanodes.

## Colors
- Accent violet on dark: **#B48CFF** · violet ink on light: **#8C2EFF**
- Antier blue (seam): **#0C9EDA**
- V1 navy panel gradient (180°): **#05305E** 0% → **#022446** 46% → **#011430** 100%
- V3 light panel **#F7F6F1**, edge rule **#8C2EFF**
- Eyebrow color: V1 **#7FA8E6**, V2 **#8FB0EA**, V3 **#8C2EFF**
- Ink headline (V3): **#0D0D10**; white headline (V1/V2): **#FFFFFF**

## Per-frame build (coordinates are frame-local, 1280×720)

### V1 — Split dark  (fill = rv_plate_v1.png)
- Feather rect: x648, y0, w60, h720 — linear-gradient 90° rgba(2,36,70,0) → rgba(2,36,70,.9)
- Panel rect: x706, y0, to right edge, h720 — navy gradient above
- Seam (3 thin vertical bars, w2, full height): x697 #8C2EFF @90% · x706 #0C9EDA @75% · x713 #8C2EFF @45%
- Lockup (white) top-right (right:56, top:50)
- Eyebrow "Instanodes · Validator nodes" at x760, y150, #7FA8E6
- h1 "Run a / Validator." (2 lines) at x758, y196, **82px**, #FFFFFF
- h1 "Keep Your / Keys." (2 lines) at x758, y410, **82px**, #B48CFF

### V2 — Dark hook  (fill = rv_plate_v2.png; fade is baked in)
- Lockup (white) top-right
- Eyebrow "One-Click validator nodes" at x712, y168, #8FB0EA
- h1 "Run a / Validator." at x710, y214, **90px**, #FFFFFF
- h1 "Keep your keys." (1 line) at x710, y452, **66px**, #B48CFF

### V3 — Light panel  (fill = rv_plate_v3.png)
- Panel rect: x694, y0, to right edge, h720, #F7F6F1
- Edge rule rect: x694, y0, w6, h720, #8C2EFF
- Lockup (light, antier original colours) top-right
- Eyebrow "Instanodes · Validator nodes" at x748, y168, #8C2EFF
- h1 "Run a / Validator." at x746, y214, **80px**, #0D0D10
- h1 "Keep Your / Keys." at x746, y430, **80px**, #8C2EFF

## After building
- Screenshot each frame; compare to `rv_out/*.jpg` (should match within a few px).
- Run the **antier-design-qa** subagent on the three frames before showing Rohit (fileKey + the three node ids + this doc as the content source).
- Recommended pick: **V1 (split dark)**, then V3.

## Source of truth for exact layout
`rv_render.py` (committed) contains the precise HTML/CSS these coordinates were taken from. If anything here is ambiguous, read that file.
