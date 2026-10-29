# EP1 "Agentic Commerce, Explained" (reference for the Abstraxn series)

Source: `E:\Downloads\ep1-16x9.mp4`, 3:31, 1920x1080, 30 fps, made with Remotion 4.0.536.
Working files here: `transcript.json` (Whisper), `sheet01-03.jpg` (a frame every 2 s), `frames/`, `full/` (key frames at full size).

## What it is

An explainer cartoon. A stick-figure user asks a small robot agent ("Pip") to buy running shoes: "size 10, under $120". The film follows that one purchase through the six steps of agentic commerce and names the protocols at each step. Then it reveals the gap: no protocol checks the whole order against what the user asked for. KYI (Know Your Intent, by Abstraxn) closes that gap.

## Structure (timecodes)

| Time | Beat |
|---|---|
| 0:00 | Cold open. The user on a sofa says "Pip, get me running shoes. Size 10. Under $120." Pip: "On it!" |
| 0:07 | Title, handwritten: "How does an AI agent *actually* buy something?" (subtitle: Agentic commerce, explained, EP 1) |
| 0:11 | The question is asked in-world ("Wait. How do you even do that?"). "Six steps. Each has its own rules." The stack of six steps builds, with the caption "Protocols: shared rules so agents and businesses understand each other." |
| 0:24-2:22 | Six chapters, each built the same way: a chapter pill (`1 / DISCOVER`), a progress rail on the left, a short user/Pip exchange with a joke, then protocol cards stacking on the right |
| 2:22 | Payoff diagram: the six rows with every protocol as a pill, linked by lines. "They don't compete for one slot. They're parts of one purchase." |
| 2:40 | The turn. "Nice. So which one checked you stayed under $120?" "Each one checks its own part, in its own format." Locks appear. "So nobody checks the whole order." |
| 2:52 | Rewind ("◀◀ AGAIN, WITH KYI"). The KYI mark lands on Pip's antenna. Signed mandate card: "Stores: RunHaus, Sole Shack. Max $120 per order." |
| 3:05 | Trail Runner PRO at $135: DENY with a receipt. Trail Runner at $112: ALLOW with the same receipt. Caption: "One signed mandate, checked before every agent payment. A signed receipt for every allow, and every deny." |
| 3:14 | Closing joke: "Even the no's?" "Especially the no's." |
| 3:23 | Dark end card: Abstraxn mark, "Agentic Commerce, Explained.", "Next: how agents find what to buy.", abstraxn.com, the two characters small at the bottom |

The six chapters and the protocols each one names:

| # | Step | The joke | Protocols on cards |
|---|---|---|---|
| 1 | Discover | "How did you find those stores?" "I asked. In languages they speak." | MCP, A2A, UCP |
| 2 | Trust | "They thought you were a bot." "I AM a bot. A verified one." | Visa TAP, Web Bot Auth, ERC-8004 |
| 3 | Authorize | "You carry proof I said yes?" "Signed. So nobody argues later." | Google AP2, Visa Intelligent Commerce, PAP (Sierra + Meta) |
| 4 | Checkout | "Every store, its own checkout?" "Two standards want to fix that." | ACP (Stripe, OpenAI, Meta), Google UCP |
| 5 | Pay | "You paid a website one cent?" "Machines pay machines. All day." | x402, MPP (Stripe + Tempo), Mastercard Agent Pay for Machines |
| 6 | Settle | "And how does the store get paid?" "Settling isn't one protocol." | Where the money lands: stablecoins on-chain, card networks, bank accounts |

## Visual system

- **Ground:** warm off-white paper (about #F8F8F5) for the whole film. Only the end card is dark (#181818).
- **Characters:** a hand-drawn stick figure (the user) and Pip, a black visor robot whose antenna light is green. Both idle-bob and have a soft ground shadow. Their faces change expression (eyes squint into ^^ when Pip is pleased).
- **Line:** wobbly hand-drawn strokes on every box, door, shop and row (a jittered SVG path, not a straight rectangle).
- **Type, three voices:**
  - handwritten (speech bubbles, title, mandate card)
  - mono (chapter pills, the rail, product tags, protocol names)
  - sans (protocol card body text, end card)
- **Colour:** close to monochrome. Abstraxn green is used only for meaning: the active rail item, Pip's antenna, the signed-mandate dot, the KYI mark and ALLOW. Red appears once, for DENY.
- **Protocol card:** grey fill with a dark outline. Mono name, grey "Created by … · now at …" line, then a one-line plain-English job. Some carry a tag at top right that maps them to a step.
- **Focus:** when cards come in, the characters fade to grey behind them, so the eye goes to the card.
- **Motion:** speech bubbles type on letter by letter. Cards drop and stack. A rewind effect marks the turn. Small props tell each step (a telescope and shops, a door with a "RunHaus" sign, a cashier at a desk, a "Dining API" sign, a funnel into a vault).

## Audio

From the transcript, the dialogue carries the jokes and a narrator reads the protocol cards. I have not checked yet whether the voices are TTS or recorded, or whether there is music.

## Why it works (keep these)

1. **One concrete errand runs the whole film.** "Size 10, under $120" is set in the first 5 s and pays off at 2:40. Without it, 15 protocol names would be a list.
2. **Each chapter opens with a joke before the jargon.** The user asks the viewer's question, Pip answers in 6 words, then the cards explain.
3. **The product enters only after the problem is proven.** KYI shows up at 2:52, after "nobody checks the whole order". It is an answer, not an ad.
4. **The deny is the hero.** "Especially the no's" is the brand line.
5. **A series hook is built in:** the six steps, plus "Next: how agents find what to buy".

## What I would fix in the next episodes

- **Too dense for one viewing.** 15+ protocol names in about 2 minutes, and the card body text is about 22 px, unreadable on a phone. Use at most 2 cards on screen, and make the body text 32 px or more.
- **The payoff diagram is crowded.** The link lines cross over the pills.
- **The title subtitle and the "Created by" lines are tiny grey.** Either readable or gone.
- **KYI arrives at 82% of the runtime.** Fine for EP1. In single-step episodes, plant the gap earlier.
- **Facts need checking per episode.** Specific claims (PAP "announced Oct 2026", AP4M, MPP from Stripe and Tempo, who founded the Agentic AI Foundation) are time-sensitive. Each needs a source before a re-use.

## Series plan this sets up

The end card promises EP2 "how agents find what to buy". The natural series is one episode per step, each 2-3 min, same cast, same errand style, each ending with the KYI check that applies to that step:

| Ep | Topic | Where KYI comes in |
|---|---|---|
| 2 | Discover: how agents find what to buy (MCP, A2A, UCP) | allowed stores in the mandate |
| 3 | Trust: proving a bot is a good bot (TAP, Web Bot Auth, ERC-8004) | the mandate is signed by the user, not just the agent |
| 4 | Authorize: what "I said yes" means (AP2, VIC, PAP) | the mandate itself, its versions (v2) |
| 5 | Checkout: one cart, many stores (ACP, UCP) | per-order caps |
| 6 | Pay: machines paying machines (x402, MPP, AP4M) | per-payment checks on micropayments, "Paid data services under $1" style rules |
| 7 | Settle: where the money lands | the receipt trail |
| Shorts | Each chapter's joke + one card, cut to 9:16 at 30-45 s | |

Other shapes: "When it goes wrong" episodes (the fake bank email of Film 01 told in this cast), and a "Pip vs a prompt injection" episode.

To build these here, the engine choices are:
- rebuild the look in our HTML frame-render pipeline (Film 01/04, Tokel)
- or work in the Remotion project the original came from, if Rohit has it
