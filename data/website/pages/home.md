# Abstraxn | Superpowers for AI Agents & Web3 Infrastructure

Source: https://abstraxn.com/  

> Identity, wallets, payments, and policy. One SDK for autonomous agents. Enterprise-grade embedded wallets and Web3 infrastructure built for Agentic AI.

---

NEXUS Top 50KYIKnow Your Intent is live
# Intent authorizationauthorization
for AI agents
Set what an agent may spend. Prove who it is. Check both before it pays, and keep a receipt anyone can verify.
Build your agentView demo
Authority Gate
p50 34ms · region ap-south-1 · v2.4.1
Workspace
Decision streamPreceptsAgentsReceipts
Policy
Business ceilingAllowlists
12,904CHECKED · 24H
12,131ALLOWED
691DENIED
34msP50 DECISION
### Decision stream
live · 6 in the last 12s
TIMEAGENTACTIONVERDICTLAT
14:22:07agt_7f3cBlinkit · groceries ₹420ALLOW31ms
14:22:05agt_1a90HDFC Bank · NEFT ₹18,500ALLOW28ms
14:22:04agt_4b81Uniswap · swap $340ALLOW33ms
14:22:01agt_2d55Bajaj Finance · loan EMI ₹8,400DENY34ms
rule: commitment_shape · recurring commitment not authorised · retry as one_off ≤ ₹1,140
14:21:58agt_7f3cZomato · food ₹380ALLOW26ms
14:21:55agt_9e02api.unknown-host.io · api call $0.04DENY22ms
rule: host_not_allowed · destination not on the allowlist for this precept
Effective precept
prc_4b81v2 · sealed
₹1,140.00
remaining this period
resets 01 Sep · 00:00 IST
denial payload-32403
{ "decision": "deny", "rule": "commitment_shape", "passed": ["amount", "category"], "retry_if": { "shape": "one_off" }, "receipt": "0x2b91…4e08" }
KYI · Know Your Intent
## Identity tells you who. Intent tells you what they authorised.
KYC verifies the customer. KYT monitors the transaction. KYA identifies the agent. None of the three carries a rule an agent can actually be stopped by. Know Your Intent is the process that produces one.
Identity
Spend control
PeopleBoth solved
KYC
Who is the person?
Regulated, mature
KYT
What was this payment?
Reviews after settlement
AgentsHalf solved
KYA
Which agent is acting?
Identity, not authority
?No equivalent exists
AI agent authorization closes the gap between knowing who acts and controlling what they spend.
See how Precepts work
## One platform, every agent layer.
Agent interfaceIdentity LayerWallet StackDiscovery LayerAgent AuthorizationKYIPayments LayerSettlement Layer
Authorization · KYI
### Every payment checked against a Precept.
AI agent authorization that runs before the money moves, not in a log you read afterwards.
A Precept is signed spend authority bound to an agent identity: a cap, a period, an allowlist, an expiry. Know Your Intent is the process that produces it. Someone says what their agent may spend, they confirm the structured rules, and every action after that is checked against what they confirmed. Allow, deny, or route to a human in the loop, under 50 ms, with a signed receipt every time including every refusal.
See how Precepts work
Explore KYI Architecture
Agent interface
Identity Layer
Wallet Stack
Discovery Layer
Payments Layer
Settlement Layer
## Not a store. An economy.
Autonomous agents discover and pay for 50+ services via x402, on-chain, with zero human intervention. An economy built for machines to transact in.
#### 2Captcha
CAPTCHA solving API · reCAPTCHA, Turnstile, hCaptcha, image captchas, and more...
2 endpoints
tempo
#### AgentMail
AgentMail provides email infrastructure for AI agents. Create inboxes, send and receive emails...
2 endpoints
tempo
#### AgentPhone
AgentPhone provides virtual phone numbers and SMS infrastructure for AI agents...
2 endpoints
tempo
#### Alchemy
Alchemy Agentic Gateway provides API keyless access to Alchemy's Node JSON-RPC, NFT, Prices...
2 endpoints
tempoBase
#### Allium
Allium is the enterprise blockchain data platform powering analytics, engineering, and accounting.
2 endpoints
tempo
#### Anthropic
Claude AI chat completions (Sonnet, Opus, Haiku) via native Anthropic Messages API...
2 endpoints
tempo
#### Apollo
Apollo is a sales intelligence and engagement platform providing access to a database of contacts.
2 endpoints
tempo
#### Auor
Current and historical exchange rates, flight offer search, and IP address lookup data.
2 endpoints
tempo
#### AviationStack
Real-time and historical flight tracking, airports, airlines, and schedules.
2 endpoints
tempo
#### Browserbase
Pay-per-use cloud browser sessions via x402. Create browser sessions with WebSocket access.
2 endpoints
tempoBase
#### Browser Use
AI-powered browser automation · run tasks in a cloud browser with LLM agents.
2 endpoints
tempo
#### BuiltWith
Technology detection and website profiling · discover what technologies websites use...
2 endpoints
tempo
## The Settlement layerbeneath everything
01
### Embedded Wallets
Provision an ERC-4337 smart wallet for every user and every agent the moment they sign in. Built on our WaaS layer with secure enclave key management, passkey and social recovery, EIP-7702 upgrade paths, and no seed phrases anywhere in the flow. One address signs across Ethereum, Base, Arbitrum, and Polygon. Keys never leave the enclave, never touch your servers, never sit in a CSV. Onboard a non-crypto user in seconds, then let an agent transact from the same wallet without a second signer. The wallet layer behind our $5B+ in routed volume.
02
### Bundler
Aggregate UserOperations from your users and agents and post them to the ERC-4337 EntryPoint in a single bundle. A managed account abstraction bundler so your team doesn't run a mempool, a relayer pool, or a sequencer integration. Atomic execution lands every op together or reverts the lot. Pre-flight simulation rejects failing ops before they pay gas. Deterministic estimates, automatic retries on reorgs, and MEV-aware submission across Ethereum, Base, Arbitrum, and Polygon. Scales from one agent to a fleet with no code changes.
03
### Paymaster
Sponsor gas for your users and agents, charge it in USDC or any ERC-20, or split sponsorship by transaction class. Per-agent budgets, daily caps, contract allowlists, and method-level rules enforced at signing time, not after the fact. Stablecoin settlement lets agents transact across Ethereum, Base, Arbitrum, and Polygon without ever holding native gas. Every sponsored op is logged against the policy that approved it, so finance reconciles spend down to the call. Update rules from the dashboard with no contract redeploys. An ERC-4337 paymaster wired into 50+ pre-integrated services and counting.
04
### Relayer
Submit signed transactions for users and agents across Ethereum, Base, Arbitrum, Polygon, and every supported chain from one endpoint. Concurrent nonce management, automatic gas bumping, and replacement-by-fee keep transactions moving through congestion and reorgs. Stuck transactions are detected and resubmitted without manual intervention. Hot wallets are funded, rotated, and monitored on our side, so you never operate a relayer pool. 99.9% submission success across 100k+ transactions and $5B+ in routed volume.
## The Settlement layerbeneath everything
01
### Embedded Wallets
Provision an ERC-4337 smart wallet for every user and every agent the moment they sign in. Built on our WaaS layer with secure enclave key management, passkey and social recovery, EIP-7702 upgrade paths, and no seed phrases anywhere in the flow. One address signs across Ethereum, Base, Arbitrum, and Polygon. Keys never leave the enclave, never touch your servers, never sit in a CSV. Onboard a non-crypto user in seconds, then let an agent transact from the same wallet without a second signer. The wallet layer behind our $5B+ in routed volume.
02
### Bundler
Aggregate UserOperations from your users and agents and post them to the ERC-4337 EntryPoint in a single bundle. A managed account abstraction bundler so your team doesn't run a mempool, a relayer pool, or a sequencer integration. Atomic execution lands every op together or reverts the lot. Pre-flight simulation rejects failing ops before they pay gas. Deterministic estimates, automatic retries on reorgs, and MEV-aware submission across Ethereum, Base, Arbitrum, and Polygon. Scales from one agent to a fleet with no code changes.
03
### Paymaster
Sponsor gas for your users and agents, charge it in USDC or any ERC-20, or split sponsorship by transaction class. Per-agent budgets, daily caps, contract allowlists, and method-level rules enforced at signing time, not after the fact. Stablecoin settlement lets agents transact across Ethereum, Base, Arbitrum, and Polygon without ever holding native gas. Every sponsored op is logged against the policy that approved it, so finance reconciles spend down to the call. Update rules from the dashboard with no contract redeploys. An ERC-4337 paymaster wired into 50+ pre-integrated services and counting.
04
### Relayer
Submit signed transactions for users and agents across Ethereum, Base, Arbitrum, Polygon, and every supported chain from one endpoint. Concurrent nonce management, automatic gas bumping, and replacement-by-fee keep transactions moving through congestion and reorgs. Stuck transactions are detected and resubmitted without manual intervention. Hot wallets are funded, rotated, and monitored on our side, so you never operate a relayer pool. 99.9% submission success across 100k+ transactions and $5B+ in routed volume.
### Q1. What is agentic commerce?
Agentic commerce is commerce where the buyer is software. An AI agent discovers a product or service, decides to buy it, and pays for it, with no person at the checkout. What separates it from ordinary automation is that the agent chooses. That is also what makes authorization the hard part: someone has to decide in advance what the agent may spend, and something has to check that before the money moves.
### Q2. What are agentic payments?
Agentic payments are payments initiated by an AI agent rather than a person. The agent is delegated spending authority, discovers a priced service, and settles per call rather than per invoice. Protocols such as x402 and AP2 handle the mechanics. The unsolved part is not how an agent pays. It is what that agent was authorised to pay for.
### Q3. How do autonomous AI agents execute secure financial transactions?
By separating three things that are usually treated as one. Identity proves which agent is acting. Authorization proves what that agent was permitted to do. Settlement moves the money. The agent presents a Precept, a signed spend authority carrying a cap, a period, an allowlist and an expiry, and every proposed payment is checked against it before anything is requested. Every decision, including every refusal, is sealed as a receipt.
### Q4. What is agentic commerce compliance?
It is the question of who is accountable when software spends money. KYC verifies the customer, KYT monitors the transaction, and KYA identifies the agent. None of the three records what the person actually authorised that agent to do. Know Your Intent produces that record: structured rules the account holder read and confirmed, signed, and checked on every action.
### Q5. What is agentic checkout?
Agentic checkout is a checkout built for a machine buyer. There is no cart interface and no human confirmation at the moment of purchase, so the approval has to happen earlier. The person confirms a set of spending rules once, and the checkout enforces them, clearing anything inside those rules and denying or escalating anything outside them.
### Q6. What is Know Your Intent?
Know Your Intent is the process that closes the gap between identifying an agent and controlling what it spends. A person states what their agent may do, KYI compiles that into structured rules they confirm, seals them as a Precept, and checks every proposed action against it before execution. Every decision, including every refusal, produces a receipt anyone can verify without trusting Abstraxn. Banks are already required to determine whether a transaction was authorised. KYI is the first mechanism that works when the actor is software, not a person.
FAQs
## Common Questions
Q1. What is agentic commerce?
Q2. What are agentic payments?
Q3. How do autonomous AI agents execute secure financial transactions?
Q4. What is agentic commerce compliance?
Q5. What is agentic checkout?
Q6. What is Know Your Intent?
## What does your agent do on day one?
From the first UserOperation to the first agent transaction. Every layer, handled.
Get StartedDocumentation
