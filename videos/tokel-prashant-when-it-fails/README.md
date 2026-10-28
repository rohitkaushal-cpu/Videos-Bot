# Tokel: "What happens when it doesn't" (Prashant Hooda)

A 2:25 talking-head film for the Antier/Tokel YouTube channel. Prashant Hooda (Lead, Delivery at Antier & Tokel) walks through three failure cases: a lost wallet, a legal freeze, and an issuer in trouble. The film is cut from camera footage with code, and the graphics are an HTML page rendered frame by frame.

Delivered as `E:\Downloads\Tokel - Prashant Hooda - when it fails (final v8).mp4` (+ `.srt`).

## Pipeline

```
python -I -X utf8 edit.py              # edl.json -> renders/camera.mp4 (HLG -> Rec.709, crops, side angle, clean voice)
python -I -X utf8 timeline.py          # graphics + captions anchored to spoken words -> film/timeline.json
python -I -X utf8 music/antier_bed.py  # music bed fitted to the film length
python -I -X utf8 music/score.py       # sound design -> music/sfx.wav
python -I -X utf8 film/build.py        # inline fonts, logos, photo, timeline -> film/index.html
python -I -X utf8 render.py all 6      # transparent overlay frames -> work/ovl/
python -I -X utf8 final.py             # mix + grade + composite -> renders/final.mp4, renders/final.srt
```

- `render.py stills 12.0 40.5 ...` renders single frames composited over the camera.
- `work/render_ranges.py 33.6-45.3` re-renders only the frames inside the given ranges, after a change local to one scene.

## Review gate (run before every hand-off)

| Script | Checks |
|---|---|
| `work/qa_frames.py` | Every mp4 frame against its overlay PNG: catches dropped or duplicated frames. It must print ALL FRAMES MATCH. |
| `work/check_text.py` | Re-transcribes the final mix and diffs it against the script (97% at v8). |
| `work/shake.py` | Text shimmer or jitter on holds. |
| `work/qa_transitions.py` | Wipe monotonicity. The 8 UI-scene wipes fail on this metric in every version, because the window lands over the navy; trust `qa_frames.py` for those. |
| `work/review.py` | Contact sheets from the delivered mp4. |

## Files

| Path | What |
|---|---|
| `edl.json` | Takes and framing cuts in source seconds, plus the side-angle sync (side = front + 2.4815 s) |
| `script.txt` | The script |
| `work/src_words.json` | Word times in source seconds. Re-cutting the EDL never needs a re-transcribe. |
| `film/index.src.html` | The graphics engine: intro, section cards, statements, captions, end card, and four product UI scenes |
| `film/assets/` | Space Grotesk (film type), Outfit (the Tokel platform's UI font), Antier/Tokel logos, platform sample photo |
| `references/` | SAP style references (analysis + shot sheets) and `STYLE-BRIEF.md` |

## Kept local (not in git)

- **Raw footage:** `F:\Antier YT Videos\Prashant Hooda\Raw Data\`. Front: `IMG_1042.MOV` (iPhone 13 Pro, 4K HLG). Side: `20261026_200406.mp4`.
- **Renders and frames:** `renders/`, `work/ovl/`, audio stems and wavs.
- **Music stem:** the music stem separated from the published Antier video, which `music/antier_bed.py` reads from `../references/r3/`. Its licence is not yet confirmed.
- **Working copy:** this pipeline also runs from `C:\Users\Rohit-ATR456\Antier-Video\prashant-tokel`.

## Decisions (Rohit)

**Picture**
- Crops: medium 85%, close 70%, never 50%.
- Pauses over 0.6 s are tightened at the cuts.
- His lip-lick at source 66.00-66.27 is cut out. Both cameras caught it.
- Skin grade: selectivecolor pulls magenta out of reds and yellows, at saturation 0.95. The HLG tonemap had turned his face red.

**Graphics**
- All animations are slow. No noise whooshes.
- A caption never repeats the words of an on-screen box.
- The UI scenes follow the real Tokel platform: Outfit, navy #001D6B on #F4F7FE, the white sidebar with the real nav, pill banners, tinted status pills, and the Sunset Gardens card. Sample data is illustrative.
- The intro is the logo lockup only, using the full Antier logo with "Trust Empowering Intelligence".
- Lower third: "Lead, Delivery at Antier & Tokel".
- Section cards hold until their last word has landed (last word + 1.65 s).
- The end card bookends the intro, on the navy field, with the contact block "91-9599922746 | 91-9988446060, karan.bhai@antiersolutions.com".

**Sound**
- Voice is enhanced but not changed (EQ only).
- Music sits 12 dB under the voice.
