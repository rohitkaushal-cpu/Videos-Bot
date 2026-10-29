---
name: antier-enterprise-films
description: Make Antier (and Tokel) YouTube films in the formats SAP's channel (youtube.com/@SAP) uses, measured from 11 of its videos. Covers seven formats (brand film, product overview, kinetic agent use case, narrated explainer, "What is X?" expert talking head, presenter-led product explainer, customer story) and one Short format, each with a measured spec, a beat template, and how to rebuild it in Antier's own brand with our pipelines. Use whenever Rohit asks for an Antier video "like SAP", picks a format, sends an SAP link, or asks what video to make next for Antier.
---

# Antier enterprise films (formats learned from SAP)

Measured on 2026-10-28 from 11 SAP videos. The method was shot detection (scene > 0.28), Whisper transcripts, EBU R128 loudness and one frame per shot. Numbers per video are in `references/sap-measured.json`. The sources, sheets and transcripts are in `references/sap-channel/` at the repo root: `dl/`, `out/<name>/shots.jpg`, `out/<name>/transcript.txt`, and `videos.txt` (the latest 200 uploads).

**Before building, read** `products/antier.md`, plus `products/tokel.md` for a Tokel film.

## Rules
1. **Take the grammar, never the look.** SAP's look is its own: the Joule purple gradients, the blob shapes, the SAP wedge, "Bring out your best." Antier's version uses Antier's palette and Antier's own motif instead:
   - Palette: ink #0A1628, blue #0B76DA / #0C9EDA, white, the logo navy #022446.
   - Motif: the logo's **grid of squares plus a circle entering from outside**. It replaces SAP's wedge as the wipe, transition and end-card pattern.
2. **Never copy a reference's layout shot for shot.** Never use SAP footage, music or names.
3. **Facts come from Antier.** SAP scripts lean on figures ("up to 90%", "37% reduction"). Antier figures need a source, or they stay out.
4. **Antier logo = the original logo with its tagline, in original colours, every time** (`antier-full.svg`: navy #022446, cyan dot, "Trust Empowering Intelligence"). Use it on white or light fields: intro, end card, top bar, co-brand lockups. Never use a white recolour or the bare wordmark. See `products/antier.md`.
5. House rules apply: no em dashes, no small-caps kickers, no glass-card dashboards, -14 LUFS, and `video-unit-tester` before Rohit sees anything.

## What all SAP formats share
- **Hook in the first sentence, no logo first.** Speech starts at 0-1 s in 8 of the 9 voiced films. The opening line names a tension: "Organizations are under pressure to move faster, yet...", "Emissions are no longer just an environmental metric...". Logo stings come only at the very end, except in the R1-type "What is" films (1.5 s sting).
- **One sentence per shot** in narrated films. The median shot is 1.3-3.3 s, and each on-screen phrase is 2-5 words taken from the line being spoken.
- **Problem, then turn, then product, then proof, then close.** A typical turn is "But understanding is only part of the story." The product is named at 25-45% of the runtime, never in the first line.
- **Trust beat.** Every AI film has a "but can you trust it?" moment answered with governance, oversight and boundaries. This suits Antier's "Trust Empowering Intelligence" exactly.
- **End card:** logo plus tagline plus one URL, on the brand field, 3-10 s.
- **Speech pace:** 113-152 wpm. Explainers are slow (113-125), presenters faster (140-152).

## The formats

| # | Format | SAP example | Length | Cuts/min | Median shot | Voice | Loudness |
|---|---|---|---|---|---|---|---|
| 1 | Brand film (cinematic) | Autonomous Enterprise: The Beginning of Better | 60 s | 16 | 2.0 s | narrator, 140 wpm | -16 LUFS, LRA 6 |
| 2 | Product overview (UI, music only) | Joule Work: The New UI for AI, Overview | 93 s | 16 | 2.3 s | none | -14 LUFS, LRA 7 |
| 3 | Agent use case (kinetic type) | Accounting Accruals Agent | 86 s | 16 | 3.0 s | none, type carries it | -19 LUFS |
| 4 | Narrated explainer (stock + type) | How Joule Agents and Assistants Work / Agentic AI Explained | 160-245 s | 19-20 | 1.5-2.1 s | narrator, 113-125 wpm | -15 to -18.5 LUFS |
| 5 | "What is X?" expert (R1) | What Is Carbon Accounting? | 183 s | 6 | 2.8 s (talking shots run long) | presenter, 140 wpm | -13 LUFS |
| 6 | Presenter-led product explainer | What is Joule Work? Explained by an SAP Expert | 131 s | 16.5 | 2.9 s | presenter, 152 wpm | -23 LUFS (too quiet) |
| 7 | Customer story | How Wipro Transforms HR | 167 s | 13 | 3.3 s | 3-4 client speakers, 113 wpm | -17 LUFS |
| S | Recap Short (9:16) | Every SAP AI Announcement in 2 Minutes | up to 140 s | 8 | 6.6 s | presenter | -24 LUFS (too quiet) |

Where SAP masters too quiet (-23/-24), we still master to -14.

### 1. Brand film, 60 s
- **Shape:** historical montage → "today" → product moment → tagline card. The idea is that every big leap was met with doubt, and this is the next one (with a light joke).
- **Antier:** a montage of how trust has been built over time (seals, ledgers, the bank vault, the blockchain) → Antier's "Trust Empowering Intelligence". Cinematic stock or AI imagery, one narrator, and an end card with the full Antier logo plus tagline.
- **Build:** HTML frame engine with stock clips (Film 01 pipeline). Narration in Voice B or a hired voice.

### 2. Product overview, 90 s, music only
- **Shape:** alternate a big type line on a brand-gradient field ("People express goals.", "AI gets them") with the product UI flying in. One idea per card, and the cursor and typing are animated.
- **Antier/Tokel:** best fit is a Tokel platform overview using the real UI from Rohit's screenshots. This is exactly Abstraxn Film 04's pipeline (`videos/04-overview/`) re-skinned.

### 3. Agent use case, 80-90 s, kinetic type
- **Shape:** the pain told in fragments of type ("time-consuming and complex...", "...that every accountant", "wants a better way") → "Introducing the X Agent" → agent chat UI steps → 3 benefit words → closing claim → product name pill → URL pill. No voice.
- **Antier:** one per Antier AI or blockchain product, for example an RWA compliance agent or a stablecoin treasury agent. It cuts straight to 9:16.

### 4. Narrated explainer, 2.5-4 min
- **Shape:**
  1. tension
  2. "But..." turn
  3. what the category does (4 verbs, each as a word on footage)
  4. "Consider..." a concrete scenario
  5. the trust question
  6. "Take finance." a second scenario
  7. product as the orchestrator
  8. close: "The future of X isn't about replacing people"
- **Visual grammar:** stock footage with a brand-shaped mask sweeping in from one side carrying 1-3 words. Big cropped type cards. Short UI inserts. Aerial and city B-roll on the scenario beats.
- **Antier:** "Tokenization explained", "What institutions need before going on-chain", "Stablecoin rails explained". Footage from Pexels, with the mask shape taken from the Antier grid-and-circle mark.

### 5. "What is X?" expert, 2.5-3 min (the R1 format, already used for Tokel)
- **Shape:**
  1. 1.5 s sting
  2. title card ("What is carbon accounting?")
  3. presenter definition with a bullet callout
  4. three navy question cards: "Who's affected?", "Why does it matter?", "What do you need to do?"
  5. each card answered with a one-line callout box ("Estimates won't survive an audit")
  6. product mention in an inset frame
  7. end card
- The last letters of each question are in the accent colour. Presenter on plain light grey, logo mark top-left.
- **Antier:** a series. "What is ERC-3643?", "What is MiCA?", "What is a tokenized fund?", "What is proof of reserves?" Antier experts on camera. The Prashant film pipeline (`videos/tokel-prashant-when-it-fails/`) already does this.

### 6. Presenter-led product explainer, about 2 min
- **Shape:** the presenter on a soft brand-gradient backdrop (keyed), opening on a question to camera ("All of your business contacts in one place, is that really possible? Yes."). Then a title card, then "How does it work?", then UI close-ups, typed prompts, and the presenter again between features, closing on a two-line claim.
- **Antier:** an Antier product lead in front of a green screen, keyed onto the Antier field. Needs a green-screen shoot. Our `device.py` keying code from Film 01 covers the compositing.

### 7. Customer story, about 3 min
- **Shape:** brand sting, then the client exec speaking (name and role lower third in the client's colour), B-roll of their office, 3-4 speakers, big stat callout blocks ("37% reduction in time to hire", "Fully realised in 13 months"), and an end card with both logos.
- **Antier:** needs a willing client and real numbers. Ask Rohit for a client before scripting. Never invent a client or a stat.

### S. Shorts
SAP's top Shorts are event recaps by a presenter ("Every announcement in 2 minutes") and cut-downs of the overview films. **Antier:** cut every format 2-4 film into a 30-45 s vertical. A TOKEN2049 or event recap fits this slot.

## Recommended first Antier film
Make **format 5, "What is X?"** first. The pipeline exists and it reuses an Antier expert on camera. Follow it with **format 3** (no voice, no shoot) for a fast series of Shorts. Format 1 is the flagship once the brand line is agreed.

## Build checklist
1. Pick the format and product, and read the product file.
2. Script against the beat template. Keep words per minute in the format's range. Every figure needs a source. Check for no em dashes, then run humanizer.
3. Storyboard one line per shot, with the on-screen words taken from the spoken line.
4. Build with the matching pipeline (table above), in Antier's palette and motif.
5. Run `video-unit-tester` and fix to PASS, then hand over to `E:\Downloads`.
