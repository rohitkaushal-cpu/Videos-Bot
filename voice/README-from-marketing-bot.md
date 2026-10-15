# Roheit Voice

Rohit's cloned voice. **Use it for the voiceover of every @roheit.ai reel.**

| File | What it is |
|---|---|
| `roheit-ref.wav` | **Voice B (from 2026-10-11).** 10.6 s of Rohit, cut from 0:18 to 0:29 of his Ganesh puja reel (`roheit-source-ganesh-reel.wav`): demucs voice separation, light denoise, high-pass, mud cut, 24 kHz. Picked by Rohit from three windows (A, B, C); B had the closest pitch to his real voice (178 Hz vs 174 Hz) and speaker similarity 0.952 |
| `roheit-ref-old-2026-10-06.wav` | The old 12 s reference (from the blockchain-infra recording). Similarity to his real voice only 0.824 and pitched too deep (146 Hz) |
| `roheit-source-ganesh-reel.wav` | The 39 s source the reference was cut from (Instagram audio, so nothing above ~12 kHz) |
| `roheit_voice.py` | Generates a reel's voiceover from `lines.json`, picks the best of several takes per line, aligns caption words, writes `voice.mp3` + `words.json` |

## Use

```
cd reels/<reel>
python ../voice/roheit_voice.py --clarity --takes 6        # defaults: --exag 0.55 --cfg 0.4 --temp 0.7 (voice B settings)
python ../voice/roheit_voice.py --redo 4,12                # redo lines that sound wrong
```

`lines.json` rows: `[scene, Devanagari text, Roman Hinglish caption text, pause after]`. Scenes `hi` and `outro` are spoken in English, as is any line with empty Devanagari text. An optional 5th field overrides what is spoken while the captions keep the 3rd.

## Notes

- Runs locally on the NVIDIA RTX 3060 (Chatterbox Multilingual + faster-whisper). Nothing is uploaded.
- Chatterbox only uses about 10 s of the reference, so a clean, expressive 10 s matters more than a long one. A clean phone recording in a quiet room (or the original video file instead of the Instagram copy) would make it crisper still.
- Since 2026-10-11 each line is levelled to the same loudness with 10/30 ms fades at the joins, and every paper reel's `audio.py` masters the final mix to -14 LUFS (was -16).
- "Web3" is spoken as "वेब थ्री"; written as `Web3` the model says "web teen".
