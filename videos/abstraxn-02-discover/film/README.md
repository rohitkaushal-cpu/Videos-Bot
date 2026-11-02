# EP2 "How Agents Find What to Buy" — animated film (draft)

Code-driven 2D explainer in the EP1 Abstraxn style (Pip + Sam, xkcd line art on cream, green for meaning). Landscape 1920x1080 @ 30fps. Built in our HTML + Playwright frame-render pipeline (not the camera pipeline), matchable to the other team's Remotion later.

## Pipeline
1. `gen_voice.py` — two-voice VO via **edge-tts** (Sam = en-US-Eric, Pip = en-US-Andrew +10Hz for a lighter synthetic feel, Narrator = en-US-Guy). Writes `work/voice.wav` (48k, loudnorm -16), `timeline.json` (scene + line times drive the whole film), `captions.srt`. Clips cached in `work/cl/`.
2. `film.html` — one time-driven 1920x1080 stage. `init(timeline)` then `render(t)` draws the frame at time t: picks the active scene, fades it in, runs data-driven reveals (`.r` = t0/dur/dy/dx/scale), Pip bob (`.bob`), and signature motions (`.zip` S0 exit, `.draw` S1 underline, stack build S2, `.vandrive` S4, `.slam` S8 stamps, `.kyidrop`/`.flash` S8, `.glitchwrap` S7 freeze).
3. `render_full.py` — 6 parallel Playwright workers screenshot each frame to JPEG -> x264 segs -> `renders/video.mp4`.
4. `comp.py` — mux video + voice, master to **-14 LUFS** -> `renders/final.mp4`.
5. `stills.py <times>` — quick contact sheet for review.

## Rules honoured (Rohit, 2026-11-02)
- Never cover a face: bubbles sit clear of Sam's and Pip's heads.
- Clean UI: no bubble over the rail, cards/props read properly.
- Quality upgrades vs EP1: human Sam / lightly-synthetic Pip, cold-open hook, >=32px card body, SRT captions. Story unchanged.

## Open / to finalise with Rohit
- **Voice**: these are edge-tts draft voices. Swap for the picked final voices (or the EP1 Remotion toolchain) before publish.
- **Runtime ~2:17** (tighter than EP1's 3:31). Can pace out to ~3:00 by slowing VO rate + longer holds if wanted.
- **Music**: shipped dry (like EP1). A subtle bed that dips at the S7 silence beat is a planned add.
- Re-verify the script's "confirm at primary" protocol facts before publish.
