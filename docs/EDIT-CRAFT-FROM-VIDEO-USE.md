# Edit craft borrowed from video-use

Source: [browser-use/video-use](https://github.com/browser-use/video-use) (MIT, commit 43cfc56, 2026-10-08), reviewed 2026-10-30.

We kept the rules and checks that raise the quality of our films. We did not take its renderer, grade presets, caption style or animation engines, because ours already go beyond them:
- **Renderer:** theirs is 1080p, CRF 20-22, 8-bit.
- **Grades:** theirs are simple `eq` and `curves` presets. Ours are measured per speaker.
- **Captions:** theirs are 2-word UPPERCASE Helvetica.
- **Animations:** HyperFrames and Remotion do the same job as our HTML → Chrome overlays.

## Tools added to `scripts/`

| Script | What it catches |
|---|---|
| `cut_check.py --mp4 <render> --film-dir <project>` | A stray or flash frame anywhere in the film. Intro or end card more than 8 dB off the body. Ranks the 3 cuts to listen to first. Writes `cuts_sheet.jpg`: 8 frames and the waveform around every cut. |
| `font_check.py <film/index.html>` | A web font that silently fell back to a system face, or a weight that Chrome synthesises (faux bold). |
| `transcribe_scribe.py <clip>` | Optional. ElevenLabs Scribe gives word-level verbatim transcripts with fillers and (laughs). It needs `ELEVENLABS_API_KEY`, which is paid and which Rohit has not supplied yet. It fixes Whisper mishearing product terms ("x402") and the 8 min per clip on CPU. |

First run, on the Instanodes Shivam v11 render:
- **cut_check:** 31 cuts, no flash frames. Sections: intro -17.1, body -14.1, end card -19.6 LUFS-S.
- **font_check:** found JetBrains Mono 700 in use with only a 400-600 face loaded, so Chrome draws it as faux bold.

## Rules worth keeping (check them when editing)

1. **Cut at word boundaries and pad the edges by 30-200 ms.** For example, 50 ms before the first kept word and 80 ms after the last. Prefer silences of 400 ms or more. A pause under 150 ms is mid-phrase and not safe to cut.
2. **Use a 30 ms audio fade at every segment boundary**, otherwise you hear a pop.
3. **Every cut must work on picture and sound together.** Never decide them separately.
4. **Keep the reactions.** After a punchline or emphasis, extend past it to include the beat.
5. **Land the payoff on the word.** Start a reveal `reveal_duration` before the spoken payoff word, so the landing frame hits the word.
6. **Never reveal two new things at once.** Show one thing, pause, then the next.
7. **Hold the last frame of a graphic for at least 1 s** before it cuts away.
8. **Sound effects:** use fewer. Tie each one to something visible, and start the file at its attack time *before* the contact frame, so the hit lands on the frame. About 8 effects in 18 s reads as designed; about 20 reads as generic.
9. **Music:** duck it 12-15 dB under speech, and ramp it out before an end card instead of letting its tail decay under the CTA.
10. **Measure the audio; don't assume it.** Report integrated loudness and true peak, plus the level per section (dialogue, music-only, end card). We cannot listen, so say that in the hand-off.
11. **Use a critic who roasts.** For anything that gets published, a fresh agent gets the render, the EDL and the reference films, and returns a verdict and ranked problems with timecodes. We already do this through `video-critic-gauntlet`.
12. **Cache transcripts per source.** Never re-transcribe a file that has not changed.
