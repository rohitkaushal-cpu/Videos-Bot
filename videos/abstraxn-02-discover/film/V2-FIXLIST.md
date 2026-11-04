# EP2 Discover — v2 fix list (from team review, 4 Nov 2026)

> **SHIP (verification critic, pass 2):** all PDF items + Rohit's screenshot defects + the critic's 3 blockers FIXED, no covered faces, no overlaps/clipped text, -19 LUFS. Bubble engine rebuilt to EP1's anchor-above-and-grow-up rule. Open: 4:5 cut, animated boil.


Status: ☐ to do · ◐ in progress · ☑ done. Reference = EP1 source project + Visual Identity guide.
**v2 built, QA PASS, delivered `E:\Downloads\Abstraxn EP2 - Discover (v2 rebuilt).mp4` (2:29, -18.9 LUFS).**

## Must fix
- ☑ **1. Pip design** — rebuilt exactly from EP1 `Pip.tsx`: paper head + dark screen-face, paper eyes only, **no mouth**; neutral/happy/worried/frozen/spiral expressions from the eyes.
- ☑ **2. Talking animation** — Sam's mouth toggles open/closed every 4 frames while his line plays; Pip's bulb pulses while his line plays. Driven by the real VO in/out times (verified: closed at 2.00s, open at 2.14s).
- ☑ **3. S3 Find congested** — split into two beats: (a) cluttered site + Pip spinning; (b) cut to the back, door OUTSIDE the site frame, Pip beside it, nothing overlapping.
- ☑ **4. S3 back-door card** — clutter ghosts to 35% on the cut; the card Pip pulls is a readable structured list (RunHaus store profile / sells / supports / search /mcp / agent-card.json). No chat look.
- ☑ **5. MCP socket** — redrawn as a plain wall socket (two prong slots + ground hole), no face.
- ☑ **6. Product-feed wide shot** — 3 shopfronts → PRODUCT FEED van → AI APP, Sam/Pip dimmed.
- ☑ **7. KYI badge** — green cube mark drops onto Pip's antenna; label beside it at 22px, clear of everything.
- ☑ **8. KYI restage** — mandate card top-centre, Pip + cart, 23px receipts, green check line animates mandate→cart before each stamp, big stamps.
- ☑ **9. DENY receipt** — now: decision: deny / rule: vendor / **passed: per_order** / version: 2 / receipt: 0x5e2a…c41b.
- ☑ **10. Bubble/caption overlap (S8)** — KYI label + caption fade out before the final exchange (one focus at a time); Pip's bubble above Pip.

## Should fix
- ☑ **11. Green discipline** — palette EP1-exact; green only for Pip bulb, bubble tails, active rail, ALLOW, KYI, connectors.
- ☑ **12. Scale** — characters rebuilt to EP1 staging proportions; labels readable.
- ☑ **13. Recap transition** — six-layer stack finishes shrinking to the rail ~0.3s before "Back already?".
- ☑ **14. End card** — EP1 version: white cube mark only (no wordmark), Figtree title, "Next:" line, abstraxn.com green, waving Sam + Pip doodles.

## Before sending v2 (PDF checklist)
- ☑ Compared Pip + Sam stills side by side with Episode 1 — characters match (work/_ep1compare.jpg).
- ☑ v2 re-checked against the PDF verbatim: fixed gaps the first pass missed — item 11 (promo buttons were still green → grey), item 6 (unlabelled shops → labelled RunHaus/Sole Shack/DealDen + PRODUCT FEED van + AI APP + "catalog · daily" crate + chars cleared), item 1 (added frozen glitch + used it in S7), item 7 (added click sound), item 8 (Pip was in the top-left corner → restaged Pip + cart in the middle), item 4 (card text now matches suggested content), item 14 (sizes → 64/32/30).
- ☐ 16:9 + 4:5 QA checklist — 16:9 done; 4:5 not built.
- ☐ Watch 4:5 on a phone — 4:5 not built.

## Plus (my additions using the EP1 source)
- ☑ **Palette** → EP1 exact (#FAFAF7 / #171717 / #3ECF8E / #E5484D).
- ☑ **Audio** → EP1's real music.mp3 + EP1's exact SFX at the spec beats (comp.py).
- ☑ **Voice** → re-cloned from EP1's clean dry vo files (memory-leak fix: torch.inference_mode + gc; l13 redone clean). QA: all 17 lines PASS.
- ☐ **4:5 phone cut** — pending (needs a responsive re-layout of the 1920×1080 stage; flagged to Rohit).

## Keep (team confirmed working)
Script/VO/voices, protocol cards + dim, silence beat, faceless kiosk, Discover map, 2:29 runtime.
