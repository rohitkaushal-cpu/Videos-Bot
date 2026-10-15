# Abstraxn: business model

Compiled 2026-10-15 from abstraxn.com (57 pages in `data/website/`), the Abstraxn LinkedIn page (`data/linkedin/`), the TOKEN2049 trifold (`data/existing/`) and the YouTube channel (`data/youtube/`). Every claim below is the company's own; nothing has been independently verified. Numbers marked **(claim)** should be checked before they go into a video.

## In one line

Abstraxn sells the infrastructure an AI agent needs to act with money, namely identity, a wallet, payment rails and spend policy. Its headline product is **KYI (Know Your Intent)**, which checks every agent payment against limits a human confirmed and leaves a signed receipt. Developers pay a monthly subscription that scales with wallets, signatures, apps and agents.

## Who they are

| | |
|---|---|
| Parent | Antier ("our parent team at Antier", LinkedIn 2026-09-25). Several team emails are on antiersolutions.com |
| Founded / HQ | 2022, Mohali (LinkedIn) |
| Size | 2-10 employees (LinkedIn), self-owned |
| People named | Ankit Bhatia (co-founder, Abstraxn), Karan Bhai (Antier), Shashi Pal Singh (COO, Antier), Prashant Hooda (listed on the LinkedIn page). On YouTube, Sandeep Jaiswal and Abhishek Upadhyay present the "Build Your Own Agent" episodes |
| Audience size | 358 LinkedIn followers, 25 YouTube subscribers |
| Recognition | TOKEN2049 Singapore NEXUS Top 50 startup |

## What they sell: the "four powers"

An agent needs four things to act on its own, and Abstraxn sells all four:

| Power | Product | Built on |
|---|---|---|
| **Identity** | Identity Layer: verifiable, discoverable agent IDs | ERC-8004 |
| **Wallet** | Embedded Wallets / Wallet-as-a-Service: non-custodial smart accounts, passkeys, OAuth, email, no seed phrases, keys in secure enclaves (TEEs) | ERC-4337, EIP-7702 |
| **Payments** | Payments Layer: per-call pay for APIs and tools, settled on-chain in USDC | x402, MPP |
| **Policy** | **KYI · Agent Authorization**: caps, periods, allowlists and pause points, checked before signing | Precepts |

These sit on two layers:

- **Settlement Layer**: Bundler, Paymaster (gas sponsorship, or fees paid in USDC or any ERC-20), Relayer, Smart Accounts and WaaS. Chains: Ethereum, Base, Arbitrum and Polygon. The Web3 Stack demo also shows a Solana paymaster.
- **Agent Layer**: a deployment dashboard, pre-integrated MCP servers, the Agent Kit, the Agent Interface (agents reachable in ChatGPT, Claude, Cursor and other MCP tools) and the Discovery Layer (search the x402 Bazaar, call paid APIs through `discover_services` / `paid_fetch`).

### KYI, the lead story

- **The problem it names:** KYC verifies the customer, KYT monitors the transaction and KYA identifies the agent, but none of the three records what a person *authorised* an agent to do. "The questions are the same. The actor is not."
- **How it works:** the person writes the rules in plain English, "the way they'd brief a new controller". KYI reads them back as exact rules for the person to confirm. The confirmed rules are sealed as a **Precept**, which is signed spend authority with a cap, a period, an allowlist and an expiry. Every payment is checked first and gets **allow, deny or ask a human** in under 50 ms **(claim)**, with a signed receipt every time, refusals included.
- **Proof:** receipts can be verified without trusting Abstraxn, and there is an open-source Warrant Auditor (YouTube, 2026-09-30).
- **Use cases they have published:** supplier payments / accounts payable (LinkedIn series "KYI in practice", 2026-10-13), shopping agents, enterprise agent security questionnaires and India's UPI agentic payments (the Reserve Pay and Razorpay/NPCI pilot market map).

## How they make money

**1. Subscription (self-serve SaaS), from abstraxn.com/pricing**

| Plan | Monthly | Annual (25% off) | Wallets | Signatures / mo | Apps · agents |
|---|---|---|---|---|---|
| Starter | $99 | $74/mo | 500 | 1,000 | 1 · 10 |
| Growth | $399 | $299/mo | 5,000 | 10,000 | 3 · 100 |
| Scale (most popular) | $799 | $599/mo | 10,000 | 20,000 | 5 · 500 |
| Enterprise | Custom | paid yearly in advance | Unlimited | from $0.005/signature | up to 10 · unlimited |

A 6-month plan saves 12%. Every plan includes the Agent Kit, x402, passkeys, OAuth, email auth, multi-chain wallets, key import/export and native AA (EIP-7702). Enterprise adds SMS auth, custom email templates, custom rate limits and SLAs.

The metered units are **wallets, monthly signatures, apps and agents**. Revenue grows as a customer's agents and users transact more.

**2. Usage (per call).** Kit-priced MCP tools charge per call over x402, for example `get_token_price` at $0.001 per call. Agents "pay when they use tools and APIs, not on a flat monthly API plan."

**3. Enterprise / sales-led.** "Contact sales" for volume pricing, plus live demos booked at events.

## Customers and partners

- **Wallets and payments running for:** Black Tie, Blockmaze, Libertum, Riven (TOKEN2049 trifold).
- **Working with:** Turnkey, SKALE (trifold).
- **Buyers they write for:** developers building agents and dApps (self-serve plans, docs, the "Build Your Own Agent" series); finance and operations leaders letting agents pay (the KYI content); risk and compliance teams ("who authorised it, within what limits, can you prove it").

## Traction claims (verify before use)

- $5B+ routed volume; 99.9% submission success across 100k+ transactions **(claim, homepage)**
- 50+ x402 services agents can discover and pay for **(claim)**
- KYI decisions in under 50 ms; the demo dashboard shows a p50 of 34 ms **(claim / demo data)**

## Go-to-market

- **Content-led SEO:** 37 blog posts (education plus build-along tutorials) and a 6-question agentic-commerce FAQ on the homepage.
- **LinkedIn:** carousel series and thought-leadership posts (the authorization gap, KYI in practice).
- **Events:** TOKEN2049 Singapore (NEXUS Top 50, booth, KYI trifold, live demos), Korea Blockchain Week 2026 (pamphlet), Global Fintech Fest Mumbai 2026 (presented alongside Antier's Tokel).
- **YouTube:** 15 videos, mostly screen-recorded product demos (see `docs/CHANNEL-AUDIT.md`).
- **Self-serve funnel:** dashboard.abstraxn.com, docs.abstraxn.com, GitHub (Abstraxn-Labs), Medium (@AbstraxnAI), X (@AbstraxnX).

## What this means for the videos

1. **KYI is the story; the wallet stack is the proof.** The positioning has moved from "Web3 wallets / account abstraction" to "intent authorization for AI agents". New videos should lead with the authority question ("your agent moved the money: can you prove it was allowed to?") and bring in wallets, gas and seed phrases as supporting detail.
2. **There are two audiences, so plan two formats.** Developers need build-alongs, where the existing EP 1-4 series works and gets the most views. Finance, risk and business leaders need short explainers with no code.
3. **The best hooks are already written.** "Speed was never the question. Control was." / "Identity tells you who. Intent tells you what they authorised." / the bank-details-change scam that KYI stops (AP carousel slide 5).

## Inconsistencies in Abstraxn's own material (flagged, not fixed)

- **Pricing:** the comparison note says "Paymaster and relayer are available on Scale and above", but the Growth card lists "Paymaster & Relayer included", the table ticks them for Growth, and the Scale card does not list them.
- **TOKEN2049 dates and booth:** LinkedIn says "7-8 Oct, Booth MB89"; the event page says "October 6-9, Booth MB4 89".
- **Thumbnail series copy:** "No Seed Phrase. No Gas Token. Part 1/3" (Oct 6) is wallet-stack messaging, while the site and LinkedIn now lead with KYI. Decide whether the series stays on the wallet story or moves to KYI.
- Old print material uses the trifold green #3ECF8E; the website brand colour is #72E3AD (see `docs/BRAND.md`).
