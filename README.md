# Videos Bot

Rohit's video workspace (renamed from Abstraxn-YouTube) for three products: **Abstraxn**, **Tokel** and **Antier**. Start at [products/README.md](products/README.md), which has one file per product with its look, voice, sources and watch-outs.

| Product | Video | Folder |
|---|---|---|
| Abstraxn | 01 "The Email" | `videos/01-the-email/` |
| Abstraxn | 02 "Meet your agent" | `videos/02-meet-your-agent/` |
| Abstraxn | 03 Cowork | `videos/03-cowork-v8/` |
| Abstraxn | 04 "One workflow, every layer" | `videos/04-overview/` |
| Abstraxn | EP1 "Agentic Commerce, Explained" (reference, analysed) | `references/ep1/` |
| Tokel (co-brand Antier) | "What happens when it doesn't" (Prashant Hooda) | `videos/tokel-prashant-when-it-fails/` |
| InstaNodes (co-brand Antier) | One-Click validator nodes (Shivam Pandya) | `videos/instanodes-01-shivam-validator-nodes/` |
| Antier | none yet | |

New folders are named `videos/<product>-<nn>-<slug>`.

## QA

| Tool | Use |
|---|---|
| `.claude/agents/video-unit-tester.md` | Tests any render piece by piece, fixes, re-renders and delivers the final file |
| `.claude/agents/video-qa.md` | Report-only review for the Abstraxn HTML films |
| `scripts/video_unit_tests.py` | Format, frames, black/frozen, loudness, dead air, speech vs script, subtitles |
| `scripts/cut_check.py` | Every cut on the render: flash frames, section loudness, cuts to listen to, `cuts_sheet.jpg` (idea from browser-use/video-use, MIT) |
| `scripts/font_check.py` | Web fonts that silently fell back, or a synthesised faux bold |
| `scripts/transcribe_scribe.py` | Optional ElevenLabs Scribe word-level transcript (needs `ELEVENLABS_API_KEY`); see `docs/EDIT-CRAFT-FROM-VIDEO-USE.md` |
| `.claude/skills/ffmpeg-skill/` | Platform delivery checks (`check.py --platform youtube --content`), contact sheets (kajisho5/ffmpeg-skill, MIT) |
| `.claude/skills/video-critic-gauntlet/` | Fresh-critic loop and quality bar (echris6/motion-video-kit, MIT) |

## Abstraxn

Workspace for videos on the Abstraxn YouTube channel ([@AbstraxnYT](https://www.youtube.com/@AbstraxnYT)): source data, brand, business context, voice and the video engine.

## Layout

| Path | What |
|---|---|
| `docs/BUSINESS-MODEL.md` | What Abstraxn sells, who buys, how it makes money, claims to verify, flagged inconsistencies |
| `docs/BRAND.md` | Brand kit, how the site looks, print system, copy voice, the open palette decision |
| `docs/CHANNEL-AUDIT.md` | The 15 existing videos and what worked |
| `brand/` | Official logos (SVG/PNG), `palette.json`, Figtree + JetBrains Mono fonts, site screenshots, OG image |
| `data/linkedin/` | Company page: `company.json`, `posts.json` (12 posts), `linkedin.md`, post images, 3 carousels (pages + PDFs + transcripts), 1 native video + captions |
| `data/website/` | All 57 sitemap pages as Markdown (`pages/`), raw HTML, `pages.json` index, site CSS |
| `data/youtube/` | Channel metadata and descriptions |
| `data/existing/` | TOKEN2049 trifold (PDF + text), NEXUS posts, the Oct 6 thumbnail set |
| `voice/` | Rohit's cloned voice (Voice B) and generator |
| `engine/` | Video engine starter (paper-kit + a complete example) |
| `references/` | Rohit's reference videos go here |
| `videos/` | One folder per video |
| `scripts/` | Re-runnable collectors |
| `.claude/skills/` | Writing and design skills for sessions in this repo |

## Refresh the data

```
python -I -X utf8 scripts/extract_linkedin.py        # after re-saving data/linkedin/raw-company.html
python -I -X utf8 scripts/fetch_linkedin_media.py    # carousels, video, reshares (signed URLs expire: run right after)
python -I -X utf8 scripts/crawl_website.py           # delete data/website/raw/ first to re-fetch
```

The LinkedIn page is fetched logged-out from `in.linkedin.com/company/abstraxn`, which shows the latest 12 posts only. Personal profiles return LinkedIn's block page logged-out.
