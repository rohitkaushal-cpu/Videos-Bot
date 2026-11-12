---
name: antier-design-qa
description: Audit an already-built Antier Figma page against every locked design rule (CTA banners, image placeholders, capitalization, spacing, locked components, section variation) and fix mechanical violations found. Use this whenever the user asks to "audit this page", "check for mistakes", "verify the page", "QA pass", "review this Antier page", "check compliance", "make sure nothing's wrong", "I don't want any mistakes", or wants a second-opinion check on a page built by antier-design-bot before it ships. This is the verification companion to antier-design-bot — antier-design-bot builds/edits pages, this skill checks finished work against the same rule set with fresh eyes. Always read the current project docs before auditing since rules get added over time; do not rely on a memorized checklist.
---

# Antier Design QA

The verification companion to `antier-design-bot`. That skill builds and edits Antier Figma pages; this skill re-checks a page against every rule that's been locked in, independent of whatever context built it.

**Why this exists as its own skill, not just a step inside antier-design-bot:** self-checking in the same context that did the build is weak — you're anchored on your own assumptions about what's already correct. A fresh read of live Figma state, done without the baggage of "I already fixed that," catches drift a builder won't reflexively re-inspect (e.g. spacing that silently regressed between passes, a casing rule that got half-applied). Run this as an independent pass, ideally via the `Agent` tool with a fresh context, rather than folding it into the same session that just finished building.

## 0. Before auditing anything

1. **Read the current project docs in full** — `claude/antier-corrections-and-rules.md` and `claude/antier-design-bot-system.md` in the "Antier Website Bot" project (via `project_read`). These are the dated, authoritative source of every ruling — this checklist below is a snapshot and WILL go stale as new rules get added. If a doc mentions a rule not listed here, audit against the doc, not this file.
2. **Load the `figma-use` skill guidance** before any `use_figma` call (mandatory prerequisite — see that skill's own rules on page-switching, return values, and incremental steps).
3. **Identify the target:** file key, page ID, and frame node ID for the page under audit. Don't guess — ask if not given.
4. Read the live Figma state directly (`get_metadata`, `use_figma` read-only scripts, `get_screenshot`) — never trust node names, prior conversation history, or assumed prior fixes as ground truth. A prior "fix" may not have persisted.

## 1. Checklist — verify each item against live state, not memory

**CTA banners.** Every CTA banner must be exactly 1440×480 (fixed, not content-hugged). Each must show a real photograph fill (genuine `imageHash`, not a gradient) with only a translucent gradient overlay on top for legibility — no opaque gradient blocking the photo. No two CTA banners on the same page should reuse the same photo tile.

**Image placeholders.** Any non-CTA image slot with no real asset yet (Hero, Intro, etc.) should be a plain placeholder box: light grey fill (~`#ECEFF6`), dashed ~2px border (~`#B5C2D9`), rounded corners matching the slot, centered Inter Medium ~20px text reading exactly "add your image" (lowercase, no punctuation). Flag anything that's a custom vector diagram or a leftover gradient instead.

**Capitalization — two distinct rules, verify both and verify they don't overlap:**
- Card/list-item titles and every button/CTA label → Title Case (major words capitalized, small connectors like with/for/a/to/into/on lowercase).
- True H1/H2 section headings, CTA-banner headings, and body paragraphs → strict sentence case: literally only the very first character of the entire text block capitalized, everything else lowercased — including proper nouns, the brand name, and acronyms (e.g. "antier," "erp," "crm," "api" all lowercase mid-line). This is stricter than normal sentence case; don't "correct" it back to normal capitalization — verify the literal rule.
- Exemptions — leave untouched even if casing looks inconsistent: nav items, FAQ question labels, testimonial names/quotes, and text inside locked shared-component instances (Footer, Form-CTA, Site Header, Site FAQ).
- Read every text node on the frame, not just the sections checked in a prior pass — capitalization drift can appear anywhere.

**Spacing.** Spot-check against the locked tokens: 130px between major sections, 50px section-heading-to-card-grid, 20px heading-to-subtext, ~162px of air above the Hero H1 (130px section gap + 32px internal padding), 50px card-grid gaps with 447px (3-up) or 695px (2-up) card widths, 30px/37px card padding. Measure programmatically (read actual `x`/`y`/`itemSpacing`/`padding` values) — don't eyeball a screenshot.

**Locked components.** Check whether Footer, FAQ, and testimonials are real Figma `INSTANCE` nodes of the locked components (Footer `5678:9809`, FAQ `5575:9533`, testimonials `5655:6833`), and if instanced, whether they point at the CURRENT locked component (not a superseded one, e.g. old Footer id `5934:2`). Report status — do not attempt the instance swap as part of a QA pass unless separately asked; it's a larger, distinct task.

**Section/card design variation.** Report whether the page repeats the same card-grid treatment across most/all content sections, or shows a genuine mix (bordered grid, borderless columns, accent list, icon cluster, dark band, process list, centered statement). Report only — retrofitting variety into an existing page is a separate task, not a QA fix.

## 2. What to fix vs. what to only report

**Fix directly, in the same pass:** capitalization violations (both rules and their overlap), CTA banner sizing/photo/fill-order issues, image placeholder styling drift, and small spacing corrections (a value a few px off, a wrong gap that's a one-line property change). Screenshot before and after every fix to confirm it worked and nothing else broke (no clipped text, no overlapping elements).

**Report only, do not attempt to fix in a QA pass:** locked-component instance swaps (hand-built → real instance) and section/card design-variation retrofits. These are structural redesign work, not verification fixes — flag them clearly so the user can decide to run them as a separate task.

**If a fix would require large structural rework** to correct (not a one-line property change), report it instead of attempting it — don't let a "quick audit" turn into an unscoped redesign.

## 3. Deliverable format

Report back:
- A pass/fail table for each checklist category.
- Exactly what was found wrong and what was fixed, with node IDs, for anything touched.
- Confirmation of what was deliberately left untouched (locked-component status, section-variation status) and why.
- Screenshot evidence for anything that couldn't be safely auto-fixed.

Be exhaustive rather than quick — if the user is asking for a QA pass at all, they've usually already said (in one form or another) that they don't want any mistakes slipping through.

## 4. After the audit

Log any newly-discovered issue (not just fixes) into `claude/antier-corrections-and-rules.md` as a new Pass entry, and update "Still outstanding" if the audit surfaced something not previously tracked (e.g. a component instance bound to a superseded main component). Don't over-generalize a single audit finding into a new standing rule without confirming scope with the user first — same caution that applies in antier-design-bot.
