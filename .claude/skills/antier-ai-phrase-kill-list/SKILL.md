---
name: antier-ai-phrase-kill-list
description: Audit and clean any Antier or Antier AI text so it does not read as machine-generated, then restore the human markers a clean-but-flat draft is missing. Use this whenever a draft needs a final QA pass before it ships, or whenever the user asks to "check this for AI slop", "audit this draft", "does this sound AI", "scan against the kill list", "clean this post", "remove the AI tells", "humanize this", "why does this read as ChatGPT", or wants a written piece checked for banned words, banned openers, negative parallelism, rule-of-three cadence, em dashes, aphorism punchlines, fake-practitioner phrasing, low burstiness, fractal summaries, or uniform positivity. Trigger it for LinkedIn posts, comments, articles, carousels, exhibit captions, web copy, and any deliverable aimed at institutional buyers. This is the enforcement checklist, run at audit time on finished text. For deciding how the voice should sound in the first place, use antier-institutional-voice instead.
---

# Antier AI Phrase Kill List

The scanning and cleaning pass for Antier content. A single machine tell costs a page its credibility with a senior reader, so every draft is scanned against this before it ships.

## The one principle underneath the whole list

Every banned item is a way of **performing** authority instead of **demonstrating** it. The invented time of day, the boardroom, "the real question", the poster line: each is a shortcut to sounding like someone who has been in the room. A reader who has actually been there recognises the shortcut, and once they do, every claim on the page is discounted.

This means the file bans the **move**, not only the printed phrase. When a draft contains a new variant that performs the same move, it is banned too, even if it is not listed below. When in doubt, cut the phrasing and add a fact.

## The second principle: clean is not the same as human

**A flat, tell-free text is still AI-shaped.** Stripping banned words yields something inoffensive and still obviously generated, because the tells were never the disease. They were symptoms of prose with no rhythm variation, no specificity, no opinion, and no unresolved edges. Every audit is therefore two passes:

1. **Subtract** the tells, steps 1 to 13 below.
2. **Add** the human markers, the repair section. An audit that stops after subtracting has done half the job, and it is the half that leaves drafts reading like a corporate brochure.

Density convicts, not any single item. One rule of three is a sentence. Four rules of three, a signposted conclusion, and twenty em dashes is a machine.

## How to run an audit

Work in this order. The early steps are mechanical; the late ones need judgment. Report findings the way the user works: a one-line verdict per issue, the fix, and a short note on what the tell was, so they learn the pattern. If a section is already clean, say so rather than inventing edits.

Start by running `scripts/scan_tells.py` on the draft. It handles the mechanical layer, including .docx via pandoc, and returns a tell score with a burstiness read. Then work the judgment layer by hand.

1. **Em and en dashes.** Zero tolerance for Antier. Replace with commas, periods, or parentheses. Ranges written "six to nine months", never with a dash.
2. **Collaborative-assistant artifacts.** "I hope this helps", "Certainly, here is", unresolved placeholders like "[insert stat]", knowledge-cutoff disclaimers, `utm_source=chatgpt.com` in URLs, "Best regards" outside email. Any hit means the draft was never read before being pasted in.
3. **Vague attributions.** Every "reports suggest", "experts agree", "studies have shown" gets a named source and a date, or gets deleted. Anonymous attribution is worse than none.
4. **Verify every number.** The load-bearing number twice. One fabricated figure discredits every real one on the page.
5. **Banned openers.** Check the first word of every sentence and paragraph against the opener list (Most, When, In today's, Imagine, Here's the thing, Somewhere, Let's be honest).
6. **Banned verbs, adjectives, filler.** Scan the vocabulary lists. Each inflated adjective gets replaced by a number or deleted.
7. **Tier 2 clustering.** Words that survive alone convict in groups: comprehensive, significant, essential, critical, key, dynamic, innovative, powerful, vital, insights, perspective, framework, approach, strategy, challenges, opportunities, potential, resilience, sustainable. One is fine. Four in a paragraph is a machine. The script counts these.
8. **Fake-practitioner props.** the real question, no longer, nobody, plumbing, inflection point, boardrooms, any invented time of day, behind closed doors, the uncomfortable truth.
9. **Contractions.** Rephrase into a positive statement wherever possible. Use "does not" and "cannot" sparingly.
10. **Constructions.** Negative parallelism ("not just X but Y"), rule-of-three cadence, staccato fragments, aphorism punchlines, the floating "This", rhetorical questions (one per piece maximum, answered immediately).
11. **Structure and rhythm.** See the dedicated section below. Fractal summaries, signposted conclusions, listicle-in-a-trenchcoat, and low burstiness are the tells that survive a word-level clean.
12. **Hedging, both directions.** Confirm honest hedges exist where a practitioner would place them (roughly, typically, in most engagements, may not). Delete fake hedges (arguably, some might say, perhaps, potentially).
13. **Read it aloud.** Any sentence that sounds like a movie trailer, a poster, or an essay transition gets flattened into something a person would say across a table.

Then run the repair pass.

## Structure and rhythm tells

These survive a word-level clean, which is why drafts still read as generated after the vocabulary is fixed.

- **Low burstiness.** Uniform 15 to 20-word sentences, rectangular paragraphs. Force a spread: at least one sentence of six words or fewer *and* one of 25+ in any substantial piece. Rebreak any run of three sentences of similar length. The script reports sentence-length standard deviation; below 6 is a flag.
- **Fractal summaries.** Previews and recaps at every level ("In this section we'll…", "…as we've seen"). Delete all.
- **Signposted conclusion.** "In conclusion / Overall" plus restatement plus uplift ("Despite the challenges, the future is bright"). Delete; end on the last concrete point.
- **Executive Summary / Executive Checklist scaffolding.** Banned in Antier long-form. Three summary blocks bracketing an article is the clearest generated-document signature there is.
- **Pep-talk ending.** "As we move forward, embracing X will be key." Delete on sight.
- **Prompt echo.** "This essay will explore…" Delete.
- **Listicle in a trenchcoat.** "The first reason is… The second reason is…" Merge into flowing argument.
- **Uniform staccato.** "X is A. X is B. X is C." Combine into one sentence with a list, or vary the frames.
- **One-point dilution.** The same idea restated in new clothes across a paragraph.

## Content and voice tells

- **No concrete imagery.** If the first three sentences evoke nothing visible, inject a thing, place, number, or name.
- **Proper-noun avoidance.** "A client", "a tool", "a bank" become named things. Invented-character names cluster on Emily and Sarah; avoid both.
- **Uniform positivity.** Everything upbeat and certain. Measured against human writing, AI runs certainty +111 to 152% and positive emotion +69 to 133%. Let something be unresolved. The honest-objection section in an Antier long-form exists for this reason.
- **Both-sidesing.** Every claim auto-balanced by its counterpoint. Commit to a position.
- **Suspiciously tidy anecdotes.** Stories that serve the argument with perfect efficiency. Real stories have tangents.

## The highest-frequency bans (inline, so most audits need no lookup)

**Openers:** Most, When, In today's / In an era of / In the age of, Imagine, Picture this, It's no secret that, We all know, Here's the thing, Here's what most people miss, Somewhere, Let's be honest, Let's be clear.

**Verbs:** sits, hits, fits, shift / shifts, lands (as in "when the regulation lands"), unfolds, navigate, leverage, unlock, unleash, harness, empower, elevate, streamline, revolutionise, transform, disrupt, underscore, showcase, boast, delve, foster, utilize, facilitate, bolster, illuminate, embark, uncover, optimize, garner, resonate, synthesize, elucidate, transcend, reimagine, intertwine, grapple with, exemplify, underpin.

**Adjectives and nouns:** seamless, robust, cutting-edge, state-of-the-art, next-gen, world-class, best-in-class, industry-leading, future-ready, game-changer, game-changing, paradigm, era, dawn of, new frontier, tapestry, landscape (as metaphor), realm, journey (as metaphor), beacon, ecosystem (decorative), pivotal, crucial, vital, critical (as intensifier), testament, myriad, plethora, holistic, synergy, solutions (vague plural), innovative, vibrant, stunning, remarkable, incredible, intricate, meticulous, nuanced, transformative, groundbreaking, unparalleled, invaluable, multifaceted, indelible, poignant, profound, relentless, unwavering, unyielding, timeless, ever-evolving, fast-paced.

**Filler and connectives:** just, must, now (as filler), simply, actually, essentially, basically, ultimately, notably, indeed, arguably, clearly, obviously, importantly, furthermore, moreover, additionally, whilst, amongst, amidst, utilize, commence, endeavor, facilitate.

**Stock phrases:** in today's fast-paced world, it's important to note, it is worth noting, plays a pivotal role in, stands as a testament to, rich tapestry, navigate the complexities of, in conclusion, in summary, at its core, that being said, a key takeaway, paving the way for, valuable insights, deeper understanding of, shed light on, when it comes to, not only… but also, here's the kicker, look no further, deep-dive into, let's explore / unpack / break down.

**Props:** the real question, no longer, nobody / no one, plumbing, inflection point, boardrooms / meeting rooms / war rooms, invented times of day, behind closed doors, quietly, the uncomfortable truth, make no mistake, what nobody tells you, welcome to, enter [X], spoiler alert.

**Formatting:** no emoji, no checkmark or rocket icons, no ALL CAPS for emphasis, no bold-term-colon lists in prose, no Title Case headings or colon-split titles, no markdown residue (`**`, `##`) in contexts that do not render it, two hashtags maximum. Curly quotes pasted into plain-text contexts are a tell. Dropping the Oxford comma occasionally in casual registers reads human.

## The repair: human markers to add

Run after the subtraction pass, or the draft stays flat. Add, where the register allows:

- A number with texture ($6M to $25M, eleven platforms, 4 August, H1 2027)
- A named thing (a regulator, a bank, a specific rule, a real date)
- A parenthetical aside with a view in it
- "In our engagements" or "in our view", used once and honestly
- A sentence starting with And, But, or Because
- One single-sentence paragraph
- A mild complaint, a cost, or an edge left unresolved
- An irrelevant-but-true detail inside a real example
- A question the reader was genuinely asking, answered immediately
- Uneven list items, and a plain "is" where the machine would write "serves as"

**Antier exception:** the general humanization literature lists contractions as a human marker. Antier institutional copy bans them. The Antier rule wins. Likewise, the general guidance targets one em dash or fewer; Antier enforces zero.

## What NOT to do when fixing

- Do not swap every word for a stranger one. It is detectable.
- Do not scatter random typos. Errors must read as casualness, not carelessness, and only where the register tolerates them. In Antier institutional copy, that is nowhere.
- Do not scrub personality along with the tells. A flat, tell-free text is still AI-shaped.
- Do not invent real-sounding facts, statistics, or quotes. This is the failure mode that has cost the most: a fabricated market size survived three cleanup passes because each pass polished surface tells without checking facts.
- Do not shrink every long sentence. Humans write long sentences; they simply do not write *only* 18-word ones.

## When to load the full references

- `references/full-kill-list.md` for the complete Antier tables: every banned item with its reason and its human-fix replacement, the construction test cases, the closer bans, the hedging rules. Load for a deep line-by-line clean, when the user asks why a specific item is banned, or when a variant is borderline and the fix column is needed.
- `references/full-tells-list.md` for the exhaustive general detection vocabulary: the complete Tier 1 and Tier 2 lists, narrative clichés, and the full structural and formatting inventory. Load when a vocabulary audit needs the long tail.

For a routine QA pass, the inline lists above plus the script are enough.

## What good output looks like

Precision is the only thing that cannot be faked. A reserve attestation cadence, a named regulator, a six-to-nine-month path, eleven platforms delivered: these are what a practitioner has and a machine does not. After cleaning, the draft should carry counted, checkable proof in place of the phrasing that was removed, and it should have a rhythm a person would actually speak in.
