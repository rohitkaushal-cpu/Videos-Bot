# fal AI-video pipeline — session handoff

**Date:** 2026-11-27 · **For:** making script-only videos for Antier YouTube (@antierofficial)

## The goal
Turn a **script (no footage, no presenter)** into a finished, high-quality Antier video.
Decided the real bottleneck is **generating visuals**, not an editor — so connect Claude to a
**generative** engine (**fal.ai**), not an NLE (CapCut/Descript/Resolve only *assemble*).
Reference videos the user linked (style targets):
- `youtube.com/watch?v=VwihwNwr9tg` — "How to build an AI-powered agent on monday.com in 60 seconds" (slick 60s product explainer)
- `youtube.com/watch?v=N35mkMZgk0Y` — "How to Make FREE AI Videos — Voice + Lip Sync — AI video kaise banaye" (AI video-gen tutorial)

## fal MCP setup — STATE
- **Added** to Claude Code **user** config:
  `claude mcp add --transport http --scope user fal https://mcp.fal.ai/mcp-relay`
  (written to `C:\Users\Rohit-ATR456\.claude.json`; existing servers preserved.)
- **Status in Claude Code session: `! Needs authentication`** — NOT usable yet.
  A connector card elsewhere showing "Connected / Sign-in required" is a *different surface*;
  this Claude Code session has its own auth and it has not completed.
- **To finish (user, interactive):** complete the fal sign-in (browser OAuth) so "Sign-in required"
  clears, then **reload/restart Claude Code**. Verify: `claude mcp get fal` should no longer say
  "Needs authentication".
- **Verify access (read-only, no paid media):** once authed, call `check_account_status` +
  `browse_models`. The server exposes **40 tools**:
  - interactive: `open_library`, `request_upload`, `show_media`
  - read-only: `browse_models`, `check_account_status`, `estimate_cost`, `get_generation_defaults`,
    `get_job_recipe`, `get_model_schema`, `get_pricing`, `get_submission`, …
  - write/delete: `run_model`, `submit_job`, `cancel_job`, `library_*`, `select_account`, …
- **Rules carried from setup:** keep API keys OUT of chat; do NOT generate paid media during setup;
  verify read-only first.

## The pipeline (once fal is live)
1. **Script → shot list + prompts** — Claude (no fal needed; can do now).
2. **Voiceover** — ElevenLabs (free tier) from the script. (Separate MCP/API, not set up yet.)
3. **Visuals, mixed:**
   - **FIRST: the user's own licensed 4K library** — `I:\Antier\Getty Images Downloaded\Video 2\`
     (Stablecoins.mp4, Blockchain.mov, F4 Money.mov, Stock Exchange.mov, F6 ATM.mov, RWA.mov,
     Nodes.mp4, Dubai.mov, Bitcoin.mov, Etherium.mov, Cube/C/AI Pattern.mov, + licensed `*.mp3` music).
     Clean, no watermark. Use these before generating anything.
   - **THEN: fal AI B-roll** only for shots the library can't cover (e.g. Kenya/Nigeria location,
     specific actions). Pick a model via `browse_models` (Kling / Veo / etc.); mind cost.
4. **Branding + assembly** — the user's existing **ffmpeg + Playwright Antier-overlay pipeline**
   (navy/cyan, Space Grotesk+Inter, logo-on-light-chip, framed window + grid motif). This is what
   makes it look Antier, not generic. fal/footage do NOT replace this layer.

## OPEN / do next
- **Which "Nigeria script"?** User said "I have a Nigeria script already" — confirm location:
  existing `videos/w1-kenya-nigeria-redemption/src/audit/transcript.txt` (Kenya+Nigeria CBK/CBN
  redemption explainer) OR a separate Nigeria-only script (get path, likely under `I:\Antier\`, or paste).
- Build the **shot-by-shot fal generation plan** (per shot: prompt, model, duration, aspect) +
  VO plan + assembly EDL. Can be drafted WITHOUT fal; execute once authed.
- Then: generate → assemble → Antier-brand → QA → deliver to `E:\Downloads`.

## Honest caveats (tell the user)
- **"Free" + "award-winning" rarely coexist in AI video.** Best engines (Veo 3, Sora 2) are paid;
  free tiers (Kling/Hailuo/Pika) have limits + artifacts; fal is cheap-per-clip, not free.
- **For a B2B blockchain brand, fully AI-generated footage often looks generic/uncanny.** The user's
  strongest asset is their motion-graphics style (the Kenya vector explainer was rated 10/10) + the
  licensed I: footage. Lean on those; use fal selectively.

## Related context
- Kenya footage-proof (earlier attempt, **rejected** "don't like this"): see
  `videos/w1-kenya-nigeria-redemption/footage-proof/HANDOFF.md`.
- Repo: Videos-Bot; commit as Rohit Kaushal; push without asking (git only).
