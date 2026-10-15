# Voice: Roheit Voice B (Rohit's cloned voice)

Rohit asked for "the voice I use for Instagram (updated voice)". That is **Voice B**, the reference in use for every @roheit.ai reel since 2026-10-11. Copied here from `Marketing-Bot/reels/voice/` on 2026-10-15.

| File | What |
|---|---|
| `roheit-ref.wav` | **Voice B reference.** 10.6 s cut from 0:18-0:29 of Rohit's Ganesh puja reel; closest pitch to his real voice (178 Hz vs 174 Hz), speaker similarity 0.952 |
| `roheit-source-ganesh-reel.wav` | The 39 s source it was cut from |
| `roheit_voice.py` | Generator: Chatterbox Multilingual clone, several takes per line, faster-whisper picks the best take, writes `voice.mp3` + `words.json` |
| `README-from-marketing-bot.md` | The original notes (settings, the Web3 pronunciation fix) |
| `samples/voiceB-hinglish-pulse-2026-10-14.mp3` | What Voice B sounds like (a recent Hinglish reel) |
| `samples/OLD-voice-english-...-2026-10-08.mp3` | English reel made with the **old** reference; for comparison only |

The old reference (`roheit-ref-old-2026-10-06.wav`) was deliberately left out, so it can't be picked by mistake.

## Settings Rohit approved
- Defaults `--exag 0.55 --cfg 0.4 --temp 0.7`, run with `--clarity --takes 6`
- Playback speed **1.12x** (`SPEED` in the script, picked 2026-10-13)
- Lines levelled with 10/30 ms fades; the final mix is mastered to **-14 LUFS**
- "Web3" must be spelled `वेब थ्री` in the spoken column, or the model says "web teen"

## For Abstraxn (English)
Abstraxn videos are English. In `lines.json`, leave the Devanagari column empty and the line is spoken in English from the Roman column. Use the optional 5th field for pronunciation (e.g. `"K Y I"`, `"x four oh two"`, `"E R C eighty oh four"`).

**Not yet tested: Voice B has never voiced an English script.** The clone was tuned on Hinglish, and the only English sample used the old reference. The first job is a 3-line English test with technical terms, for Rohit to approve.

## Where it runs
It needs an NVIDIA GPU with ~6 GB free, plus `chatterbox-tts faster-whisper` and torch 2.6 cu124. It has been run on the RTX 3060 machine (the "GPU queue"). This machine has an RTX 2060 that already has 5.6 of its 6 GB in use, and chatterbox is not installed. Run the voice step on the GPU machine.

From a video folder: `python ../../voice/roheit_voice.py --clarity --takes 6`
