# EP3 "Trust" — how a store knows your agent is legit

Third Abstraxn "Agentic Commerce, Explained" episode. Picks up where EP2 (Discover) ends:
EP2 answered "how does an agent find what to buy"; EP3 answers "how does a store trust the agent
that showed up". Same cast, same hand-drawn cream look, same pipeline as EP2.

## Status (read this first)
- **Script is written and locked to the source doc** — see [TIMELINE.md](TIMELINE.md). 11 scenes
  (E3-S0..S10), verbatim dialogue, cards and receipts from the storylines doc.
- **Not built yet. Do not render until Rohit approves the script.** That is his standing rule for
  new episodes: script review first, then build.
- One flagged deviation already in the script: the title drops the "· EP 3" tag, matching the call
  Rohit made on EP2 (he had us remove "· EP 2"). Confirm he still wants that before the title scene.

## The build template is EP2, not a blank page
EP2 "Discover" is the finished, team-approved reference for look, grammar, pipeline and QA. Build
EP3 by copying the EP2 `film/` folder and re-scripting the stage, not from scratch.

- EP2 stage + pipeline: [`../abstraxn-02-discover/film/`](../abstraxn-02-discover/film/)
- EP2 pipeline doc (run order, what each script does): [`../abstraxn-02-discover/film/README.md`](../abstraxn-02-discover/film/README.md)
  — it includes `preview.py` (watch/scrub the film live at localhost, no render) and `proof.py`
  (fast or single-scene render). Iterate in those, full-render once at the end. Copying the EP2
  `film/` folder brings both tools along.
- EP1 reference (the design truth EP2 was rebuilt against): [`../../references/ep1/`](../../references/ep1/)
  — `ANALYSIS.md`, `transcript.json`, contact sheets. The full EP1 mp4 and the EP1 Remotion source
  are **not** in the repo (they live on Rohit's local drive); ask him if you need them. The three
  voice reference clips cut from EP1 *are* committed, at `film/voice-ref/`.

## Setup from a clean clone
1. **Render env** (CPU is fine):
   `python -m venv .venv && .venv\Scripts\pip install -r requirements.txt && python -m playwright install chromium`
2. **Voice env** (separate, at repo root, gitignored — recreate it):
   `python -m venv .venv-voice && .venv-voice\Scripts\pip install chatterbox-tts faster-whisper soundfile numpy scipy`
   Voices are **cloned from EP1** via Chatterbox off `film/voice-ref/{sam,pip,nar}-ref.wav`. On a
   CPU box run it with `CUDA_VISIBLE_DEVICES=""`, and keep the `torch.inference_mode()` + per-line
   `gc.collect()` already in `gen_voice.py` (without them the clone OOM-crashes with a bare exit 4).
3. The EP1 music bed and SFX are committed at `film/audio/ep1/` — `comp.py` reads them from there.

## Standing rules Rohit has locked (EP3 must honor all of these)
These were all fought for on EP2. Do not reintroduce them as "fixes".
- **Match EP1 exactly**: character proportions, palette, talking animation, staging, end card, SFX,
  music. Pip = paper head, dark screen face, green antenna bulb, **no mouth** (the antenna bulb
  pulses when he speaks). Sam = black stick figure, dot eyes, line/ellipse mouth that opens on his
  own voice only.
- **Never cover a face** with a bubble, prop or text. Bubbles anchor *above* the head and grow up
  (EP1 Bubble rule: `y = anchor.y - tail - height`). Rebuilding the bubble system is what finally
  stopped the face-covers — keep it.
- **Lip-sync is a per-frame mouth track** derived from each voice clip's envelope (the `mouth`
  string in `timeline.json`), not a generic blink. Sam's mouth and Pip's bulb both read from it.
- **No blur and no dim** anywhere. The team rejected both the Gaussian blur *and* the grayscale/
  opacity dim behind cards. The `.toback` layer gets the paper-rough filter only, nothing else.
- **No "capsule" pills** behind scene labels (Rohit called them "a sign of Claude"). Labels are
  plain editorial mono.
- **Sam sits on the couch** in the home scenes. Standing Sam was tried and rejected.
- **No em dashes** in any on-screen text or caption. Colon, comma or parentheses instead.
- **Protocol facts are time-sensitive.** TIMELINE.md lists the ones to re-verify at primary source
  the week you render (Web Bot Auth, Visa TAP / Intelligent Commerce, Mastercard Agent Pay,
  ERC-8004 status). Do not lock them from memory.
- **Every render goes through the `video-unit-tester` agent before Rohit sees it.** Repo rule.

## EP2 feedback
EP2 is delivered (latest cut: seated Sam, blur/dim removed, lip-sync mouth track, "On it" said once).
If Parth has notes on EP2, drop them here or send them to Rohit; they get triaged root-cause-first,
batched, verified on stills, and rendered once (not patched screenshot by screenshot).
