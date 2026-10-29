# InstaNodes

**What it is:** Antier's Web3 infrastructure product. It offers managed RPC endpoints on 50+ chains, dedicated nodes on 28+ chains, validator nodes on 9+ proof-of-stake networks, rollups and appchains. The validator offer is non-custodial: InstaNodes runs the beacon and validator clients, and signing happens at the customer's own signer.
**Site:** instanodes.io. The app is at app.instanodes.io (One-Click deploy at /app/one-click, behind a login).
**Name:** the logo is set in capitals (INSTANODES). The site body writes "Instanodes", while Rohit's script writes "InstaNodes". Films use **InstaNodes** in captions and copy. Still to confirm with the team.

## Look (from the live site, 2026-10-28)
- Ink **#0D0D10**, body text #3A3A40, muted #76767E.
- Violet **#8C2EFF** for buttons, links and the highlighted phrase.
- Warm off-white **#F4F3EE** / #FAFAF7 for panels. Success green #0F7A4A.
- Logo: a gradient cube from **#5730FF** to **#FA5EFF** with a sphere, plus the INSTANODES wordmark (white in the SVG; recolour it to ink on light backgrounds). File: `instanodes.svg` (from instanodes.io/images/logos/).
- Type: **Inter** (UI and body), **JetBrains Mono** (labels and numbers, spaced capitals), **Newsreader** serif (display headlines, with the violet phrase in the serif).
- The site motif is a violet dot-matrix world map and an isometric grid of violet tiles.

## Facts on the site (usable with a source)
- 99.95% uptime SLA. p99 latency under 100 ms. Failover under 500 ms. SOC 2 Type II.
- "Deploy your node in under 5 minutes" (site). Shivam's script says the dedicated URL comes "in under 10 minutes". Which one is right? Flag it until the team confirms.
- Validator page: 0 slashing events since 2022, EIP-3076 slashing-protection DB, doppelgänger detection, lease-gated failover. Strictly non-custodial: "Your keys never leave you."
- Minimum stake and unbonding per network (validator page): Ethereum 32 ETH (exit queue + ~27 h), Solana no minimum (1 epoch, ~2 days), Cosmos Hub no minimum (21 days), Polkadot nominate or 10K DOT (24-48 h), Avalanche 2,000 AVAX (fixed term, 14 days to 1 year), Celo 10K CELO (3 days), Polygon PoS no minimum (80 checkpoints, ~2-4 days).
- Live banner: One-Click Autheo validator deployment (stake THEO).
- AgenticRPC and x402 are not on the site yet. They come from Shivam's script only.

## Films
- "Shivam Pandya on One-Click validator nodes" (camera film, Antier co-brand, built 2026-10-28 on the Prashant pipeline). Sources: `videos/instanodes-01-shivam-validator-nodes/`.
