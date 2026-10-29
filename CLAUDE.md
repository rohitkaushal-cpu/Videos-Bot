# Videos Bot: rules for sessions in this repo

This repo (renamed from Abstraxn-YouTube on 2026-10-28) holds every video Rohit builds with Claude Code, for three products: **Abstraxn, Tokel and Antier**.

- **First step on any video:** decide which product it is for and read `products/<product>.md` (and `products/README.md` for the shared rules). Never mix one product's palette, type or voice into another's film, except the agreed Antier | Tokel co-brand.
- Each video also keeps its own rules in its folder README (for example `videos/tokel-prashant-when-it-fails/README.md`).
- New video folders: `videos/<product>-<nn>-<slug>`.
- Every render goes through the `video-unit-tester` agent before Rohit sees it.

The rules below are for Abstraxn videos.


- Read `docs/BUSINESS-MODEL.md`, `docs/BRAND.md` and `references/` before scripting or designing anything.
- Facts come only from `data/` (Abstraxn's own site, LinkedIn, trifold). Do not invent numbers, customers or features. Items marked **(claim)** need Rohit's OK before they go on screen.
- Voice: always Voice B (`voice/roheit-ref.wav`) at 1.12x, mastered to -14 LUFS. English lines leave the Devanagari column empty.
- No em dashes in any on-screen text or captions. Run scripts through the `anti-ai` / `humanizer` skills.
- Palette: open decision (see BRAND.md section 5). Do not build final videos until Rohit picks.
- References set the style; never copy a reference's layout.
- Self-review every render (look at frames, score it, fix it) before showing Rohit.
- Git: commit as Rohit Kaushal (local config is set). Push to `rohitkaushal-cpu/Videos-Bot` (private).
