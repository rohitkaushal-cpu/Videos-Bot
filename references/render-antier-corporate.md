# Ref: Antier corporate / capabilities film ("Render.mp4")

Source file: **E:\Downloads\Render.mp4** (Rohit's hand-off, 2026-12-04) · **2:03 · 1920×1080 · 30 fps · AAC** (narration + music).
Made by Claude Code in another session. It is Antier's flagship capabilities film, **cut as a pitch to Ethiopia ("Digital Ethiopia 2030")**. Rohit's brief: *"I want to make the videos like this."* This is now the **Antier long-form benchmark** (the enterprise-film companion to the SAP `ref01` Joule study).

Browse: `render-antier-corporate/frames/` (32 beats), `contact-0-60s.png`, `contact-60-120s.png`, `transition-study.png`. Interactive teardown artifact: claude.ai/artifact/RcywB5WpGq5z99SgPLFdaP.

## Measured
- ~**300 narration words over ~118 s ≈ 150 wpm** — one continuous VO, confident, never rushed.
- Voiceover-led: the VO is the spine, on-screen text is short support, music under throughout.
- Pacing ~**3–6 s per shot** (faster in montages, slower on the exec interview and the Ethiopia portraits).

## Structure (5 acts)
| Time | Act | Beat |
|---|---|---|
| 0:00–0:21 | **Who Antier is** | gold-logo cold open → "engineering behind the systems a nation runs on" → HQ India, since 2011, 700+ experts, India·UAE·Australia·USA → one accountable team (exec interview) |
| 0:22–0:49 | **What they do** | delivery stepper (Strategy→Design→Build→Secure) → AI → Blockchain (glass cube) → RWA (land/commodities/bonds) → digital platforms → Eyesline/IoT → products built & run (logo grid) |
| 0:50–1:01 | **Proof** | 1,500+ projects → trusted by → CMMI Level 3 · ISO 9001:2015 |
| 1:02–1:29 | **India track record** | map glow → SAIL → state exams on EduBlock Pro → citizen AI agents → ML for health → hospital systems |
| 1:30–2:03 | **Ethiopia pitch** | "is Ethiopia" (portraits) → national digital ID, mobile money, young workforce → land, city revenue, banks, degrees → "Building with Ethiopia, for Digital Ethiopia 2030" → end card |

Full per-beat table (on-screen text + VO line + technique) is in the teardown artifact above.

## What they used (production stack)
- **After Effects** for the motion graphics (glass cube, map glow, node-line stepper, bar chart, every lower-third); **Premiere** for the cut + grade. The 3D cube / ID card point to **Element 3D or C4D**.
- **Footage:** a real Antier shoot (office b-roll + the executive interview) + **licensed stock** (commodities, hospital aerial, city, the Ethiopia portrait faces) + **designed UI mockups** for the product demos (Citizen Services Portal, mobile-money app).
- **Logo cold open:** real filmed footage of the **gold antier signage** on the office wall — not CG.
- **Type:** geometric sans headlines (brand font, Space Grotesk / Gilroy family), tracked-out caps labels, custom antier wordmark; **one cyan keyword** per white headline.
- **Colour:** flat **navy (#0A1F44) + cyan (#0C9EDA) + white**, no gradients/glows on the type. The India-map nodes are **warm gold** (the one warm accent).
- **Audio:** one male narrator (Indian English, AI or pro) over a cinematic corporate music bed; soft whoosh / impact hits on cuts.

## The 12 signature motion devices (reusable)
1. Gold-logo cold open (real signage, slow push)
2. Word-reveal lower-third: white headline + **cyan keyword** + thin `—` dash sublabel
3. **Node-line stepper** — dots joined by a line that draws left→right
4. 3D glass cube / ID card with connector spokes
5. Map glow — country map, city nodes radiating light
6. Logo node-grid — product logos in a connected grid
7. Count-up stats — big mono numbers tick up (700+, 1,500+, 5,000+)
8. Animated bar chart — bars grow up on cue
9. Cyan **box-reveal end card** — thin glowing rectangle draws on around the logo
10. Radial-ripple backgrounds behind graphics scenes
11. Framed-footage cards — b-roll inside a rounded card beside the text
12. Slow push-in (Ken Burns) inside every footage shot

## Transition catalogue (ALL transitions used)  ← captured 2026-12-04
See `transition-study.png` (6 zones, 7 frames each).
1. **Cross-dissolve** — the default shot-to-shot. Fast (~0.3 s) on b-roll; **slow (~0.8 s)** on the Ethiopia portrait close-ups (`90–92s`, faces dissolving on black).
2. **Clock spin-blur whip** (`~24.7–25.9s`) — a literal motion-blurred spinning clock face (12 o'clock, red second hand) bridges the keyboard-stepper shot into the AI section, landing on the VO "around the clock". A diegetic whip transition.
3. **Light-streak / warp wipe** (`~62.6s`) — bright horizontal light rays sweep in and resolve into the glowing **India map**.
4. **Dip-to-dark + particle fade-up** (`~46.5s`) — scene dips to near-black, then the antier wordmark + content fade up from a particle field. Used into brand / section scenes.
5. **Dip-to-white / light-leak bloom flash** (`~114.3s`) — a bright frame on a key cut, into the end card.
6. **Box draw-on reveal** (`~114.6–115.2s`) — the cyan rounded rectangle draws on around "antier" for the end card.
7. **Light sweep / glow across an object** (`~46s`) — a specular sweep over the Eyesline device before the cut.
8. **Graphic draw-ons as the transition into a graphics scene** — the stepper line, the map nodes radiating, the bar chart growing, the cube rotating in all double as the entrance.
9. **Scale into a framed card** — b-roll scales into a rounded card (SAIL, ML, exams).
10. **Soft cyan flash** on ordinary cuts — a low-intensity version of (5) that punctuates most transitions.

## Craft to take
- VO-first: write + lock the narration, then cut picture to it. Short on-screen text, one idea at a time.
- The navy/cyan motion-graphics system above (we reproduced it in `videos/antier-02-genius-act`), the stepper, count-ups, map glow, box-reveal end card.
- Real/own footage where possible; frame stock inside cards so it reads as designed, not stock.
- The transition set above — especially the clock-whip for a time beat and the light-streak into a hero graphic.

## NOT to take
- **The logo treatment. ⚠ Render breaks Rohit's standing logo rule.** It uses the **white antier wordmark top-left and a white end card (no tagline)**. Rohit's rule (2026-10-29, `products/antier.md`): always the **original `antier-full.svg` with the "Trust Empowering Intelligence" tagline, in navy #022446 + cyan dot, on a light field — never the white recolour or wordmark-without-tagline.** When we build like Render, replace the white logo with `antier-full.svg` on a light chip, and rebuild the end card the same way. (Our `antier-02-genius-act` cut currently copied the white treatment — fix on the next render.)
- **The Eyesline framing. ⚠ unresolved.** The VO calls Eyesline "**our IoT arm**" (a subsidiary). A prior project note had **Eyesline as Antier's *parent*** (telematics, Mohali). These conflict — do not repeat either on screen until Rohit confirms the real relationship. See `products/antier.md` watch-outs.
- Unverified claims: 700+ experts, 1,500+ projects, 2,000+ clients, CMMI L3, 5,000+ IoT assets, "since 2011" — all **(claim)**; need Rohit's approved figures before they go on screen (per CLAUDE.md).
- The Ethiopia-specific copy and the glossy 3D everywhere — match effort to the brief, don't catalogue.

## Pipeline to make ours like it (on our tooling)
1. Lock script + VO → 2. shot list (beat → footage + graphic + transition) → 3. gather footage (own shoot / licensed stock / AI stills animated) → 4. build the motion-graphics system (HTML → Chrome overlay engine, or AE) → 5. VO + music + SFX → 6. composite + grade → 7. `video-unit-tester` before Rohit sees it.

**Account reality (2026-12-04):** our free Magnific does **images only**. AI video generation, music, SFX and voiceover >500 chars are **paid or 0-free-today (reset 00:00 UTC)**. Free stock returns no video clips. So without an upgrade: animated photographic stills + the HTML graphics system, voiceover/music deferred to the reset or a paid plan. Chosen VO voice when audio unlocks: **Ace Elliott Lambert** (Magnific voice id 1213, confident Indian-English narrator).

Rule (repo): references set the style; never copy a reference layout-for-layout.
