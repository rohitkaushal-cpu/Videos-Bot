# Premium paper reels: camera, depth, light, transitions, sound

The premium engine is opt-in. Classic reels (`setup_reel.py`) are untouched and look exactly as before. A premium
reel is written exactly like a classic one (read `AUTHORING.md` first: lines.json, story.js, captions rule, facts),
then adds a few calls to say what sits at which depth, where the camera should lean in, and which transition to use.

Files in `paper-kit/`:

| file | what it does |
|---|---|
| `paper_premium.js` | loaded after `paper_base.js`, before `story.js`. Replaces `render`, `paper`, `sheet`, `floor`, `handle` and wraps `scenesFromLabels` at runtime. Adds `layer`, `onLayer`, `cam.focus`, `cam.shot`, `cut`, `trans`, `scrap`, `PREMIUM` settings. |
| `setup_premium.py` | like `setup_reel.py`, but `reel.html` also loads `paper_premium.js`, and `audio.py` is a copy of `audio_premium.py`. |
| `audio_premium.py` | the premium soundtrack (copied into the reel as `audio.py`). |
| `test_premium.py` | stills of every transition (25/50/75 %) and every camera focus peak -> `review/premium_sheet.jpg`. |

`render.py`, `finish.py`, `test_stills.py`, `sheet.py` and `lint_reel.py` work unchanged (lint adds a few premium checks
when the reel is premium).

## Commands (from `reels/`)

```
python paper-kit/setup_premium.py paper-<name> paper-<name>-reel.mp4
python paper-kit/lint_reel.py paper-<name>
python paper-kit/test_stills.py paper-<name>      # per-scene stills, must end with errors: []
python paper-kit/test_premium.py paper-<name>     # transitions + camera close-ups (add --real once words.json exists)
```
After the voice exists, `finish.py` (or `render.py` then `audio.py`) works as for classic reels. An 85 s reel renders in about
1.5 minutes (10 parallel workers) and the premium mix takes about 1.5 minutes.

## 1. Depth layers

Every scene is drawn through a virtual camera. Layers move by different amounts, so a camera move gives parallax, and
cast shadows grow longer and softer with height, so pieces read as cut paper at different heights.

| layer | depth | use it for |
|---|---|---|
| `back` | 0.55 | the sheet. `sheet()` goes here by itself. |
| `floor` | 0.85 | the floor strip. `floor()` goes here by itself. |
| `mid` | 1.0 | **default**: people, bottles, buildings, props. Every scene starts on `mid`. |
| `fg` | 1.15 | tags, cards, stickers, tiles, stamps: things "taped on top". Longer, softer shadow. |
| `near` | 1.4 | dust/flecks (drawn automatically) and optional `scrap()` out-of-focus paper at the frame edge. |

Switch with `layer('fg')` at the **top level** of a scene function (not inside your own `ctx.save()/translate` block,
because `layer()` resets the transform). `onLayer('fg', () => {...})` draws one block and goes back to the previous layer.
A story that never calls `layer()` still works: sheet and floor sit behind, everything else is on `mid`.

Typical scene: `sheet(...)`, `floor(...)`, props on `mid`, then `layer('fg')` and the tags/cards. Drawing order still decides what covers what.

## 2. Camera

Each shot (a scene, or one sheet of a scene when you use `cut()`) gets a slow automatic move (push-in, drift left/right,
gentle pull-out, rise), sine-eased, at most about 6 % zoom and 20-25 px of pan, so nothing ever lurches. The camera never
shows past the sheet's edges. Captions and the `@roheit.ai` handle are drawn in screen space: never moved or zoomed.

In `init`, after `scenesFromLabels(...)`:

```js
cam.focus(x, y, zoom, at, dur)   // lean toward (x, y) and zoom from time `at` (use wordAt), hold `dur` s, ease back
cam.shot(at, 'still')            // change the automatic move of the shot running at time `at`:
                                 // 'push' | 'pull' | 'driftL' | 'driftR' | 'rise' | 'still'
```
- `zoom` 1.04 to 1.10 is the useful range (lint warns above 1.15). Each focus adds a soft "swish" to the sound.
- The focus point moves only about a third of the way to the centre; zoom grows from the pivot at y 820, so things near y 1400 stay above the captions.
- **Zoom pushes edge items outward.** If a scene has tags near x < 120 or x > 960, use zoom 1.04 or `cam.shot(at, 'still')` and no focus. Always check `test_premium.py`: every focus peak is on the sheet.
- One focus per key number or emphasis word is plenty (the demo uses 9 in 85 s).

## 3. Transitions

Hard cuts are gone. Each new scene enters with a paper-world transition starting at the scene's start (0.25 s before its first word), lasting 0.42 to 0.6 s:

| kind | look | sound |
|---|---|---|
| `slide` | new page slides in from the right, its edge casting a shadow on the old page | airy sweep + scrape + soft landing |
| `rise` | new page rises from below | same |
| `tear` | old page torn away upward along a ragged line with a white fibre edge and shadow | dense paper tear |
| `whip` | fast camera whip-pan to the next page, with smooth horizontal motion blur | panned whip whoosh |
| `turn` | old page swings toward the viewer in perspective (like a page turn), shaded, revealing the new one | air push + flutter + flap |

The default order varies by itself (slide, tear, whip, turn, rise, ...). Change one with `trans('<scene label>', 'whip')`.

A sheet switch **inside** a scene (`if (ts < LINES[k].s - 0.15) {...} else {...}`) is still a hard cut unless you declare it:
```js
cut(LINES[1].s - 0.15, 'rise');   // same time as the if-branch; old sheet is held while it leaves
```
Transitions closer than 0.9 s to the previous one are skipped. They only change pictures: word timings and captions are not touched.

## 4. Texture and light (automatic)

- `paper()` now uses a 768 px paper texture (mottling, pulp fibres, specks) blended with soft-light, so grain shows both lighter and darker and colours stay rich; plus an embossed cut edge (light rim top-left, shade rim bottom-right) on every solid cut-out. Torn edges are unchanged.
- A warm key light from the top-left with gentle falloff, and a vignette, drawn over the scene but under the captions. The light and shadow direction move slightly opposite to the camera.
- Fine moving film grain, and a few paper flecks and dust motes on the `near` layer.
- Tune or switch off per reel in `story.js`: `PREMIUM.dust = false; PREMIUM.grain = 0.05; PREMIUM.light = 0.8; PREMIUM.vignette = 0.8;`

## 5. Premium sound (`audio.py` from `audio_premium.py`)

- **Voice**: the same clarity chain as the classic `audio.py` (high-pass, mud cut, presence, de-esser, compression), mono, centred.
- **Music**: 96 BPM warm stereo bed: detuned pad, kalimba plucks, round bass, light percussion (soft kick, shaker, rim). A new chord loop per scene; plucks and drums follow each scene's energy (sound cues per second); lesson and end scenes are calm; a resolving chord at the end.
- **Foley**: every `cue()` gets random pitch (about +-2 semitones) and level (+-2.5 dB); pops get a paper tick; paper sounds are crinkle textures. Transitions and camera focus moves bring their own matched, panned whooshes.
- Soft stereo room tone, stereo width on music and foley only.
- **Mix** (demo): music about 25 dB under the voice while he speaks, about 20 dB under in gaps; room tone 52 dB under.
- **Master**: two-pass `loudnorm` (I=-14, TP=-1.5, LRA=11, linear) after an oversampled peak limiter, so the AAC file measures -14.0 LUFS and stays below -1.5 dBTP.
- **Per-reel mix options** (optional `audio_settings.json` in the reel folder; without it the mix is the default):
  `{"fx_speech_db": -4.0, "music_max_db": -22.0}` = foley and whooshes 4 dB lower while he speaks (measures about 3 dB lower
  on the speech RMS, gaps unchanged), and music held at least 22 dB under the voice during speech. Used by `paper-pulse`.
- Your `cue()` kinds are the same as in the classic reel (pop slap thud chime slide tick2 marker sputter stretch paper).

## Example

```js
function init(words, amp, fps) {
  loadLines(words);
  scenesFromLabels(['hook', 'price', 'lesson', 'end']);
  A.rs = wordAt(0, '99'); A.bus = wordAt(1, 'bus');
  cue('chime', A.rs, 1); cue('pop', A.bus, 0.7);
  cut(LINES[1].s - 0.15, 'rise');          // hook has two sheets: animate the switch
  trans('lesson', 'turn');                 // pick the page turn into the lesson
  cam.focus(CX, 760, 1.08, A.rs - 0.1, 1.5); // lean in on the Rs 99 sticker
  return { end: END, scenes: SCN, sfx: SFX, T };
}
const SCENE = {
  hook(ts) {
    if (ts < LINES[1].s - 0.15) {
      sheet(P.cream, 1); floor(1330, '#E3D3B8');       // back + floor layers, automatically
      person(220, 1290, 0.9, { mood: 'wow' });          // mid (default)
      layer('fg');                                      // tags float above
      tag('Rs 99 ka ticket', CX, 300, { size: 90, font: BF(800, 90), col: P.yellow });
      const p = ts > A.rs - 0.1 ? pop(ts, A.rs - 0.1, 0.4) : 0;
      if (p > 0) tag('Rs 99', CX, 760, { size: 130, font: BF(800, 130), col: P.green, ink: P.white, s: clamp(p) });
    } else { /* second sheet, same pattern */ }
  },
  // ...
  end(ts) {
    sheet(P.peach, 15); sticky(CX, 760, 1.6, P.yellow, '', -0.04, 131);
    /* question ink lines */
    handle(ts, LINES[LINES.length - 1].e + 0.4);       // drawn fixed on screen, not moved by the camera
  },
};
```

Demo: `paper-campa-cola-premium/` (same script and voice as `paper-campa-cola/`, story.js adapted with layers, 5 cuts, 2 `trans`, 9 focus moves and one `cam.shot`).
