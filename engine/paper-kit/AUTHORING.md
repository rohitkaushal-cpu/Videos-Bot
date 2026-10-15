# Authoring a paper reel (script + scenes), up to the layout test

A paper reel folder `reels/paper-<name>/` needs three files you write, then two commands. The voice and the final render are run separately by the GPU queue: **do not run `roheit_voice.py`, `finish.py`, `render.py` or `audio.py`.**

Read these first: `paper-kit/paper_base.js` (the engine: every helper you can call), then the newest complete example `paper-siyah/lines.json` + `paper-siyah/story.js` + `paper-siyah/POST-TO-INSTAGRAM.md`. More helper ideas: `paper-zerodha/story.js` (headset agent, chart, coins, barrier, counter), `paper-nirma/story.js` (cycle, packet, price cards, podium), `paper-flipkart/story.js` (office building `hq`, delivery bike, box, laptop), `paper-starlink-story/story.js` (rocket, globe, satellites), `paper-lijjat/story.js` (crowds, terrace).

## 1. `lines.json`: the script

A JSON array of rows: `[scene, Devanagari text spoken by the voice, Roman Hinglish caption, pause after in seconds]`.

- 12 to 16 rows, about 55 to 80 seconds. One or two short sentences per row.
- **Devanagari column** is what the voice reads: spell every number as Hindi words (`दो हज़ार छब्बीस`, `साढ़े तीन लाख`, `तीन सौ`), transliterate English and brand names as they are said (`फ़्लिक्स बस`, `टेस्ला`, `बैटरी स्मार्ट`). No digits, no Latin letters.
- **Roman column** is the on-screen caption. Write numbers without commas so they stay one token: `15 hazaar`, `2.5 lakh`, `800 crore`, `2026`.
- **Numbers the cloned voice gets wrong.** It says Hindi "बत्तीस" (32) as 22 and "उनतालीस" (39) as 49 on every take. Any number ending in 32 or 39 must be written English-style in the Devanagari column, the way it is said in Hinglish: `ट्वेंटी थर्टी टू` (2032), `फ़ोर थाउज़ंड थर्टी नाइन` (4039), `टू थाउज़ंड टू हंड्रेड थर्टी नाइन` (2239). The same happened with "उनहत्तर" (69), heard as 79 (Taasha Craft, Oct 2026: fixed with `सिक्सटी नाइन`); treat every "उन..." number (29, 39, 49, 59, 69, 79, 89) as risky and confirm it in the listen-back. If a number matters and you are unsure, prefer the English-style spelling. Foreign names read letter by letter or with a digit also need care: `बेइन कैपिटल` (Bain Capital), `एइट वी सी` (8VC).
- Rows with the same scene label must be next to each other. Scene labels are your own (hook, who, ..., lesson, end).
- What has worked on this account (views, Oct 2026): a price or money hook on something everyone uses (a Rs 99 bus ticket, Rs 500 to co-own a taxi platform, the electricity bill), a famous name, or a local founder's personal struggle. "Startup X raised Y crore" stories sat at the floor: keep funding to one row at most and never make it the hook.
- Story shape: a contradiction or surprising fact in row 1; who and when; the turn; a callback to the hook; one `Lesson:` row; a final row that is a **question unique to this reel** for comments.
- Never use the word "kahaniyon" and never end with a stock "follow karo" line. No em dashes anywhere; use a colon, comma or full stop.

## 2. `story.js`: the scenes

Canvas is 1080 x 1920 (`W`, `H`, `CX` = 540). The file defines your own drawing helpers, `init(words, amp, fps)` and `const SCENE = { label(ts) {...}, ... }` with one function per scene label, in order.

`init` pattern (copy from paper-siyah):
```
loadLines(words);
scenesFromLabels(['hook', 'who', ..., 'end']);      // every scene label, in order
A.x = wordAt(lineIndex, 'word');                      // time when that caption word is spoken
A.y = LINES[lineIndex].s;                             // start of a line (.e = end)
cue('pop', A.x, 0.7);                                 // sound: pop slap thud chime slide tick2 marker sputter stretch
return { end: END, scenes: SCN, sfx: SFX, T };
```
`wordAt(line, w, nth)` matches the caption token lowercased with everything except a-z and 0-9 removed (`"Flipkart."` -> `flipkart`, `"15"` -> `15`). If the word is not found it falls back to the line start, so pick words that really are in that caption row.

Drawing (all from `paper_base.js`): `sheet(col, seed)` first in every scene, optional `floor(y, col)`; `tag(text, x, y, {size, font: BF(800, size), col, ink, s, rot, tape})`; `tiles(text, x, y, size, [colours], ts, at, gap)`; `person(x, y, scale, {shirt, seed, mood: 'happy'|'sad'|'wow', armL, armR, laptop, flip, sit})`; `desk`, `building(x, y, w, h, col, seed, 'office'|'bank')`, `sticky`, `stamp(text, x, y, p, rot)`, `check`, `cross`, `marker(points, p, col, width)`, `paper(jagRect|jagPoly|jagCircle(...), colour, {sh, sy})`, `ink(text, x, y, font, colour, align, alpha)`, `handle(ts, at)`. Colours: `P.cream blue peach lav mint navy red green yellow pink sky orange white grey wood dark`, `INK`. Animation: `pop(ts, at, dur)` rises 0 to about 1 after time `at` (use `clamp(p)` as a scale), `eo(x)` easing, `lerp`, `clamp`, `jit`, `hash`, `STEP`.

Layout rules learned the hard way:
- **Captions cover roughly y 1500 to 1700. Keep everything you draw above y 1450.**
- `tiles()` draws white letters: never give it `P.white`, `P.yellow` or other pale tile colours.
- **The very first frame must already be busy**: at `ts` near 0 show a big title, a character and one object (use `pop(ts, 0.03, 0.4)`), not an empty sheet.
- When a scene has several rows, switch visuals with `if (ts < LINES[k].s - 0.15) { ... } else { ... }` so nothing piles up and no part of the scene sits empty for more than about a second.
- Do not stand a person behind a desk monitor; put the desk beside them.
- Tags need room: check long text at the size you chose still fits inside 1080 px.
- End scene: `sticky(CX, 760, 1.6, P.yellow, '', -0.04, 131)`, the question in three `ink` lines, then `handle(ts, LINES[last].e + 0.4)`.
- Brand names appear as plain text on paper tags or simple paper shapes. Do not imitate real logos.

## 3. Facts

- Use only facts from the research entry you were given. Prefer facts whose source was opened ([R]). A fact marked [S] (search summary only) may be used only if you open a source yourself and confirm it; otherwise leave it out.
- A number the company reported about itself gets "company ke mutabik" in the caption row or as a small tag on screen. Respect every flag in the research (things marked "do not use", conflicts, UNVERIFIED).
- Say plainly what the business is: a foreign company's India arm, a cooperative, or an older company that grew recently. Keep the tone neutral; no ridicule, no claims about people beyond the sources.

## 4. `POST-TO-INSTAGRAM.md`

Copy the structure of `paper-siyah/POST-TO-INSTAGRAM.md`: status line (NOT APPROVED, do not post), the item table, a fact table mapping each script claim to its source URL, what was left out and why, a caption draft in a code block (Hinglish, a comment question, 5 hashtags, no "kahaniyon"), and the rebuild commands.

## 5. Test, then hand over

From `reels/`:
```
python paper-kit/setup_reel.py paper-<name> paper-<name>-reel.mp4
python paper-kit/test_stills.py paper-<name>      # must end with: errors: []
```
Open `paper-<name>/review/test_sheet.jpg` and look at every still: fix JS errors, text hidden behind captions, overlapping tags, invisible tile letters, empty frames, people hidden behind objects. Re-run until it is clean. (The test fakes the word timings, so a label that is missing in one still may simply appear a moment later; check your `wordAt` words exist in the caption.)

When it is clean, create an empty file `paper-<name>/.ready`. That hands the reel to the GPU queue. Do not commit to git.
