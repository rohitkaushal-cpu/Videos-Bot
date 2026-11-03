# EP2 "Discover" — Video 1 (team-guided, EP1 style)

The team-base cut: Pip + Sam, hand-drawn cream paper, green only for meaning, exactly EP1's look.
Rebuilt after Rohit's feedback on the first draft (voices, music, animation, composition, "talking to a robot not reading news").

## Pipeline (run in order, from this folder)
1. `../../../.venv-voice/Scripts/python.exe -I gen_voice.py` — VO. **Voices are cloned from EP1 itself**: `voice-ref/{sam,pip,nar}-ref.wav` were cut from `E:\Downloads\ep1-16x9.mp4` and Chatterbox clones them for the new lines. Conversation-first script (Sam and Pip talk; the narrator only states one-line card facts). Writes `work/voice.wav`, `timeline.json`, `captions.srt`.
2. `python -I render_full.py` — renders `film.html` frame-by-frame (6 Playwright workers) to `renders/video.mp4`.
3. `python -I comp.py` — mixes VO + sidechain-ducked music bed + SFX (synced to the timeline: scene-cut whooshes, card-drop pops, mandate chime, deny/allow tones) + a rain bed under the opening, muxes to `renders/final.mp4`, masters to -14 LUFS.
4. `python -I qa_lines.py` — checks specs, loudness and that every scripted line is actually spoken.

Then run the `video-unit-tester` agent before Rohit sees it (repo rule).

## film.html (the stage)
Time-driven: `init(timeline)` resolves every element's reveal time from the real VO line times (`data-cue`), so cards/bubbles land exactly when the voice names them; `render(t)` draws each frame. Everything animates in `render(t)` (no CSS animation — it would desync the frame capture): type-on bubbles, card drops (easeOutBack), grey-out focus on the standing character behind cards, animated rain, Pip bob + antenna pulse, catalog scan line, stamp slams, scene slide-transitions, gentle camera drift. One speech bubble shows at a time (auto-hide at the next line); cards accumulate like EP1.

## Scenes
S0 home/rain cold open · S1 title + question · S2 DISCOVER intro · S3 FIND (UCP profile, A2A card) · S4 SEARCH (MCP, product feeds) · S5 ASK (agent-to-agent + kiosk) · S6 recap map · S7 found vs trusted (the gap) · S8 AGAIN WITH KYI (mandate, deny/allow receipts) · S9 dark end card.

## Open / to verify
- Voice timbre vs EP1 is a clone, not the original engine — Rohit to approve the sound.
- `references/ep1/ANALYSIS.md` lists time-sensitive protocol facts; re-verify before publish.
