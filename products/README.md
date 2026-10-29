# Products

Every video in this repo is for one of three products. Pick the product first, then read its file before scripting, designing or testing anything.

| Product | What it is | File | Videos so far |
|---|---|---|---|
| **Abstraxn** | Agentic finance: KYI (Know Your Intent), signed mandates and receipts for AI agent payments | [abstraxn.md](abstraxn.md) | 01 The Email, 02 Meet your agent, 03 Cowork, 04 One workflow, EP1 Agentic Commerce (reference) |
| **Tokel** | Antier's institutional RWA tokenization platform (ERC-3643) | [tokel.md](tokel.md) | Prashant Hooda "What happens when it doesn't" |
| **InstaNodes** | Antier's Web3 infrastructure: RPC, dedicated nodes, non-custodial validators, AgenticRPC | [instanodes.md](instanodes.md) | Shivam Pandya on One-Click validator nodes |
| **Antier** | The parent company: blockchain and AI development services | [antier.md](antier.md) | none yet (Antier co-brands the Tokel and InstaNodes films) |

## Rules for all three
- Each product keeps its own palette, type, logo and voice. Never mix them inside one film, except an agreed co-brand lockup (Antier | Tokel).
- Facts come only from the product's own sources. Unsourced or time-sensitive claims are flagged, not shown.
- No em dashes on screen or in captions. No eyebrow kickers, no watermark.
- Masters: 1920x1080 30 fps, h264 yuv420p, AAC 48 kHz, -14 LUFS, -1 dBTP. Shorts and Reels are 1080x1920.
- Every render goes through `video-unit-tester` (and `video-qa` for Abstraxn HTML films) before Rohit sees it.
- Hand-off files go to `E:\Downloads`.

## New video folders
Name new folders `videos/<product>-<nn>-<slug>`, for example `videos/abstraxn-05-discover` or `videos/antier-01-company-film`. The older folders keep their names, because their pipelines use relative paths.
