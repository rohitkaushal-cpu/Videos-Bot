# Video engine (starter)

Copied from `Marketing-Bot/reels/` on 2026-10-15, at the state of the 10-14 "premium paper engine" commit.

| Folder | What |
|---|---|
| `paper-kit/` | The paper cut-out engine (`paper_base.js`, premium camera/parallax/texture layer `paper_premium.js`, audio mastering, lint/number/voice audits). Read `AUTHORING.md` and `PREMIUM.md` |
| `example-subscription-age/` | A complete reel: `lines.json` -> voice -> `build_html.py` -> `render.py` (Playwright frames) -> `audio.py` (mix) |

**What has to change for YouTube** (do this after the reference videos are in `references/`):
- The canvas is **1080x1920 vertical**; long-form needs 1920x1080 (keep 9:16 for Shorts).
- Captions, the `@roheit.ai` handle and Hinglish rules are Instagram-specific; swap in Abstraxn branding (`brand/`, `docs/BRAND.md`).
- The visual style (paper cut-out) is Rohit's Instagram look. The Abstraxn style comes from the references.
- Paths in the docs say `reels/...`; here, videos live in `videos/<name>/`.
