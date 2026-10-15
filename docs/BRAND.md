# Abstraxn brand and style guide

Sources: abstraxn.com/brand-kit (official), the site's CSS tokens, site screenshots in `brand/site-screens/`, the TOKEN2049 trifold, and our own thumbnail rulings. Exact values are in `brand/palette.json`.

## 1. Official brand kit (abstraxn.com/brand-kit)

**Logos** (`brand/logos/`)

| File | Use |
|---|---|
| `abstraxn-logo-light.svg` | On light backgrounds (black wordmark) |
| `abstraxn-logo-dark.svg` | On dark backgrounds (white wordmark) |
| `abstraxn-icon-512.png`, `favicon.svg`, `apple-touch-icon.png` | App icon / small sizes |
| `logo.png` | CDN raster logo |

The mark is a green triangle (#3ECF8E with a #68F4B5 gradient) breaking into tiles.

**Their rules:** use the logos in their original form; keep clear space; do not stretch, distort or rotate; do not change colours or add effects; no busy or low-contrast backgrounds.

**Colours**

| Token | Hex | Role |
|---|---|---|
| Brand | `#72E3AD` | Primary accent, CTAs |
| Brand Text | `#0A6B47` | Readable brand green on light |
| Ink | `#171717` | Primary text |
| Ink Muted | `#6B6B6B` | Secondary text |
| Surface | `#FFFFFF` | Light backgrounds |
| Surface Dark | `#0A0A0A` | Dark backgrounds |
| Border / Border Dark | `#E7E7E5` / `#3A3A3A` | Dividers |

**Type:** Figtree for all UI and headings (weights 400-700), JetBrains Mono for labels, code and data. Both are in `brand/fonts/` (OFL).

## 2. How the site actually looks (`brand/site-screens/`)

- **Dark first.** The default view is #0A0A0A with light ink; light mode exists.
- **Headlines:** large Figtree, sentence case, with one word in brand green ("Intent **authorization** for AI agents") or a two-tone split, muted grey then white ("Identity tells you who. **Intent tells you what they authorised.**").
- **Small mono labels** with a green dot ("● KYI · KNOW YOUR INTENT"), letter-spaced.
- **Product truth on screen:** dashboard mockups with real-looking data (decision stream, ALLOW/DENY verdicts, ₹ amounts, latency in ms, JSON denial payloads, `-32403`).
- **Diagrams:** thin-line cards on dark, a 2x2 KYC/KYT/KYA/KYI grid with the KYI cell glowing green, and an isometric stack of layers.
- Pill buttons: solid green primary, outlined secondary.

## 3. Print and event system (TOKEN2049 trifold)

Cream `#F2F0E9`, deep green-black `#0B1D16` and logo green `#3ECF8E`. The display face is a heavy condensed grotesque (Archivo), with giant "KYC / KYT / KYA / KYI" letters, numbered question lists, and highlight bars behind key phrases ("Can you prove it was allowed to?").

## 4. Copy voice (LinkedIn + site)

- Short declaratives. Plain words. A problem stated through a real role (CFO, finance head, risk team).
- Contrast lines: "Speed was never the question. Control was." / "Not a store. An economy."
- `→` for step lists, and a closing question to the audience.
- Claims are scoped honestly ("Abstraxn states this rather than implying a control it cannot enforce").
- Our house rules still apply on top: no em dashes in on-screen copy, run copy through `anti-ai` / `humanizer`, and invent no facts.

## 5. Open decision: which palette do the videos use?

| Option | Palette | Notes |
|---|---|---|
| A. Brand kit (website) | #0A0A0A + #72E3AD + Figtree | Matches what viewers see when they click through. Recommended for the videos |
| B. Antier theme | navy #0A1628 + blue #0C9EDA + cream | Your 2026-10-06 ruling for the Part 1/3 thumbnails |
| C. Print (trifold) | #0B1D16 + cream + #3ECF8E | Event collateral |

**Recommendation: A.** It is the palette Abstraxn publishes as official, and a YouTube viewer lands on the dark-green site next. The Antier blue makes the channel read as an Antier sub-brand. Your 10-06 ruling stands until you change it.
