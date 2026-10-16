# 01 · "The Email" (KYI brand film)

**Format:** 16:9 4K/1080p, about 85 s, styled on Ref 01 (SAP Joule): live-action people, then 3D product UI, then people again, then sign-off.
**YouTube title:** Your AI Agent Moved the Money. Can You Prove It Was Allowed To? | KYI by Abstraxn
**One-line idea:** The agent is fast, diligent and never suspicious, which makes it the perfect target. KYI is the rule it cannot talk its way around.

## Why this story
The SAP film is a feature tour with no conflict. Ours has a turn: a "we've changed banks" email fools the agent and KYI holds. That moment is the product. It comes from Abstraxn's own AP carousel ("The agent bites. KYI doesn't.") and blog ("the money never moves"), so nothing here is invented. Every line below is Abstraxn copy, lightly cut for speech.

## Script and storyboard

| # | Time | Picture | Voiceover | On screen |
|---|---|---|---|---|
| 0 | 0:00-0:02 | **Brand open.** #0A0A0A, the triangle mark assembles from its tiles, then a green mark-shaped wipe reveals the footage | (music) | "Know Your Intent." |
| 1 | 0:02-0:07 | Footage: a finance floor at work, invoices, a calculator, laptops | Your AI agent can clear the supplier payment run by noon. | captions (white, centre) |
| 2 | 0:07-0:10 | Three fast cuts (1 s each) | Faster. Cheaper. Never tired. | one word per cut |
| 3 | 0:10-0:13 | Finance head at her desk, looking at the screen, unconvinced | So why isn't it paying anyone yet? | caption |
| 4 | 0:13-0:18 | **Light type card** (#F2FBF7), then a hard cut to dark | Because speed was never the question. Control was. | "Speed was never the question." / "**Control** was." (green) |
| 5 | 0:18-0:24 | **UI, 3D tilt.** KYI composer; she types her rules letter by letter | You don't configure KYI. You brief it. The way you'd brief a new controller on day one. | UI text: the five rules |
| 6 | 0:24-0:31 | The rules **read back** as a table, row by row: Suppliers / Limit / Duplicates / Source / Bank change. Cursor clicks **Confirm**, and a "LOCKED · VERSION 1" seal stamps in | KYI reads them back as exact rules. You confirm once, and they're locked. | UI |
| 7 | 0:31-0:35 | Slow push past the locked rules | No model interprets them. No prompt talks its way around them. | UI |
| 8 | 0:35-0:40 | **Dark interlude** (the SAP agent-tree moment): AP Agent node, invoices fly toward a KYI gate, payment rails behind it | Now, before any money moves, every payment asks first. | node labels |
| 9 | 0:40-0:43 | Decision stream, row 1: $4,200 · approved supplier → **ALLOW** ✓ | A routine invoice? Paid. | UI |
| 10 | 0:43-0:48 | Row 2: $18,500 → **ASK HUMAN** → routed to Priya. Cut to footage: Priya's phone buzzes and she approves | Over the line? Priya decides. Not the agent. | phone UI over footage |
| 11 | 0:48-0:53 | **The turn.** Music thins. An inbox card slides in: "We've changed our bank details. Please use the account below for all future payments." | Then an email lands. "We've changed our bank details." | UI |
| 12 | 0:53-0:56 | The agent drafts a $9,800 payment to the NEW account; the cursor moves toward release | The agent bites. | UI |
| 13 | 0:56-1:01 | KYI gate: **DENY** · rule: bank_change. Everything freezes and the amount fades to grey. Silence for one beat | KYI doesn't. The money never moves. | "The money never moves." |
| 14 | 1:01-1:07 | The receipt card rises: decision: deny · rule: bank_change · passed: supplier, amount, invoice · version: 1 · receipt: 0x2b91…4e08. A signature line draws | Every decision is signed. The no's included. | UI |
| 14b | 0:59-1:02 | **Dark interlude 2:** the receipts drop in as leaves, hash up a Merkle tree, the deny receipt's proof path lights leaf to root, and the root is published to ReceiptLog on-chain ("confirmed") | Then anchored on-chain. | node labels |
| 15 | 1:07-1:12 | Footage: an auditor checks the receipt on a laptop and nods | So your auditor can verify it without taking your word for it. Or ours. | caption |
| 16 | 1:12-1:19 | Human payoff: faces to camera, a cut per phrase | You write the rules. Your agent runs the payables. KYI keeps the receipts. | captions, key word in green |
| 17 | 1:19-1:25 | **Sign-off.** #0A0A0A, a mark-tile wipe, tagline, then logo + URL | (music) | "Know Your Intent." · Abstraxn logo · abstraxn.com |

## Sources for every claim
- Rules, read-back table, "Confirmed · Locked · Version 1", "No model interprets them…", "Every payment asks first", $4,200 allow, $18,500 to Priya, "The agent bites. KYI doesn't.", receipts 0x7c1e…a93f / 0x41d0…5be2 / 0x2b91…4e08, "without taking your word for it. Or ours.", "You write the rules…": `data/linkedin/carousels/2026-10-13_ai-agents-for-accounts-payable/` (pages 3-7)
- $9,800 fraud invoice, "the money never moves", "brief a new controller on their first day": `data/website/pages/blogs__ai-agents-accounts-payable-controls.md` and the 2026-10-13 LinkedIn post
- "Speed was never the question. Control was.": carousel page 2

## Fictional (dramatisation, like SAP's "Mohan" and "Jared")
- The finance head is unnamed in Abstraxn's copy; she appears on screen with no name.
- Supplier names in the UI (made up, labelled as example data): Northline Packaging, Kestrel Logistics.
- Both receipts are labelled "EXAMPLE" in Abstraxn's own carousel. The film's UI keeps a small "Example data" tag.

## Notes
- Version: the blog trace shows "version: 3", but this story locks the rules for the first time, so the film uses version 1, as the carousel does.
- No em dashes on screen. Amounts in $ (as in Abstraxn's copy).

## Animation map: each SAP move mapped to an Abstraxn mechanism (added 2026-10-15)
| SAP Joule technique | In this film | Why it fits Abstraxn |
|---|---|---|
| Brand greeting card + parallelogram wipe | Mark builds from its tiles, then a triangle-shaped wipe | The mark is a triangle breaking into tiles |
| Kinetic captions over live action | Same, keywords in brand green | |
| Device in hands (tablet) | Green-screen phone (Priya approves) and laptop (auditor verifies) | Ask-a-human and offline receipt verification are real KYI flows |
| 3D tilted UI with depth of field | All product scenes | |
| Prompt box typing + send | Finance head briefs KYI in plain English | KYI rules are written in plain English |
| "Working…" loader | "KYI is reading your brief" | Deterministic read-back step (docs: React quickstart "Readback") |
| Table rows with filling bars | Invoice amounts filling against the $10,000 line | The limit rule |
| Dark agent hierarchy built node by node | (1) AP agent -> KYI -> payment rails; (2) receipts -> Merkle tree -> ReceiptLog | Docs: receipts batched, root anchored on-chain |
| Joule sparkle bursts | The mark's tiles burst at: rules locked, receipt signed, root confirmed, logo | Brand motif, only on "sealed" moments |
| Success modal | Phone "Approved" screen | |
| Whip between UI shots | Motion-blur whip on UI-to-UI cuts | |

## Accuracy notes from docs.abstraxn.com
- In the docs, KYI's first module is Warrant: the owner signs a mandate, the agent calls check(), and each decision returns an Ed25519-signed receipt that is Merkle-batched and anchored to ReceiptLog (Base Sepolia / Polygon Amoy today; Base mainnet "not enabled yet"). The film says "on-chain" without naming a chain.
- The docs list ESCALATE (human review) as "future", while the AP carousel and blog present "ask a human" as working. The film follows the marketing copy; flag this to Abstraxn before publishing.
- The auditor's laptop runs `npx warrant-verify receipt.json` (package @abstraxn/warrant-verifier). The checks shown are signature, Merkle proof and the on-chain anchor, as in the docs.
