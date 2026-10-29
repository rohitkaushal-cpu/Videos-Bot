---
name: video-critic-gauntlet
description: Independent critic loop and quality bar for finished videos. The builder never judges its own render: a fresh critic reviews the actual pixels and audio each round, checks the previous report item by item (FIXED / PARTLY / STILL PRESENT), and keeps a ledger until the cut reaches the bar. Use when reviewing, critiquing or signing off any film, explainer, ad or Short, and from the video-unit-tester agent.
---

# Video critic gauntlet

Adapted from echris6/motion-video-kit (MIT, commit e4b1c00, see LICENSE). The references are copied unchanged.

- `references/gauntlet.md`: the loop. Builder is never the judge, use a fresh critic every round, fix the biggest gap first, verify each round, keep a ledger.
- `references/quality-bar.md`: what has to hold before a cut ships, measured and by eye, plus the checks critics missed and clients caught.
- `references/critic-prompts.md`: fill-in prompts for the storyboard, component, full-film and verification critics. Send each to a fresh agent, and keep your own reasoning out of it.
- `scripts/frozen-time.sh <mp4> [threshold]`: near-frozen samples at 10 fps.
- `scripts/loudness.sh <mp4>`: integrated loudness, loudness range, true peak, and short-term loudness each second.
- `scripts/contact-sheet.sh`: contact sheet.

The scripts call `ffmpeg` from the PATH. On this machine that means the winget build, at `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin`.

## House adjustments (this repo)

- The bar's "-14 LUFS" applies to every film here. Rohit's masters are -14 LUFS and -1 dBTP.
- "Hold over 0.6 s" does not apply to a talking head on camera, which naturally holds framing. It does apply to graphics, UI scenes and animation.
- Rohit's own rulings, listed in `.claude/agents/video-unit-tester.md`, come before the general bar wherever they differ.
