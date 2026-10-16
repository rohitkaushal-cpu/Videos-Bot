# Abstraxn Overview - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/getting-started  

---

Welcome to Abstraxn—the complete Web3 infrastructure platform that simplifies blockchain interactions for developers and users. From secure wallet integration and AI-powered agents to advanced account abstraction, we provide everything you need to build seamless Web3 experiences without the complexity.
​
Wallet Integration
Abstraxn provides powerful wallet infrastructure to onboard users seamlessly:
- Social Logins: Let users sign in with Google, Twitter, Discord, GitHub, and more
- Email Authentication: Simple email-based wallet creation and login
- Passkey Support: Secure, passwordless authentication using WebAuthn
- Custom UI: Fully customizable wallet interface to match your brand
- Smart Account Integration: Built-in support for Safe, Kernel, ThirdWeb, and other smart account providers
- Multi-Chain Support: Works across 100+ EVM-compatible chains
Get started with our Wallet Quickstart Guide to integrate wallets in minutes.
​
The AI-First Experience
- Agentic Layer (Agent Kit)
Create an app (Agent Kit provisions automatically), copy your API key from Agentic Stack → Overview, install @abstraxn/agent-kit on your backend, and give each user an agent with a server wallet and MCP tools (including x402 paid APIs).
Start at Agentic Layer overview, then dashboard setup, 5-minute smoke test, SDK quickstart, ERC-8004 agent identity for on-chain registration, and full-stack app integration. See troubleshooting if MCP auth or agent_id errors appear.
- Agent Marketplace (coming soon)
Pick ready-made agents for tasks like trading, yield optimization, or NFT interactions.
- Agentic Framework (coming soon)
Build and orchestrate your own Web3 agents on top of our AI runtime.
​
Supporting Web3 Infrastructure (Behind the Scenes)
Our AI agents rely on a lean set of core infra capabilities—tools you used to offer, now seamlessly orchestrated: • Wallets
Onboard users with secure, easy-to-use wallets that integrate seamlessly with your application. Support for social logins (Google, Twitter, Discord), email authentication, and passkeys. Customize the wallet UI to match your brand and provide a smooth onboarding experience. • Relayer & Bundler
Batch and broadcast encrypted user operations securely via EIP-7702 flows. The bundler aggregates user operations into single on-chain transactions to optimize gas usage. • Paymasters
- Verifying Paymaster — Sponsor transactions from an off-chain balance
- ERC-20 Paymaster — Let users pay gas with tokens
Sponsor transaction fees so users enjoy gas-less experiences with flexible fee models.
• Smart Accounts & Signers
Safe, Kernel, ThirdWeb, etc. integrated with Dynamic, Web3Auth, Privy and more. • Plug & play SDK for EIP-7702 / bundler / paymaster orchestration
​
How It All Fits
Your users see only the AI layer—a natural, intuitive experience. Everything else—including gas sponsorship, bundling, smart wallet logic—happens automatically behind the scenes. Abstraxn = AI-driven UX + streamlined Web3 tooling
(no more forms, approvals, or juggling wallets)
​
Documentation at a Glance
SectionDescription
Getting StartedPlatform overview (this page), chains, pricing
Agentic LayerAgent Kit — dashboard, SDK, MCP tools, x402, reference apps
WalletsSecure wallet integration with social logins, email auth, and passkeys
Web3 InfraBundler, Relayer, Paymasters, Smart Wallets, Signers, SDK usage
QuickstartsCode examples, sample apps, embedding guides
ReferenceEndpoints, SDK API, configuration details
GuidesBest practices: security, performance, UX design
​
What’s Next for Developers
- Agentic Layer: Create an app, copy your API key, and follow Agent Kit overview if you are building agents with MCP and server wallets.
- Set up Wallets: Integrate secure wallet onboarding with social logins, email authentication, or passkeys.
- Extend with Infra: Enable gasless flows, bundler, paymaster, and smart accounts behind your product.
- Deepen with tools: Use our SDK to customize agent behavior, account flows, or add new wallet interfaces.
Coming Soon: Explore our Agent Marketplace and Agentic Framework to plug-and-play or build your own task-specific agents.
​
Why This Matters
- Superior UX: Users don’t need to learn Web3. They express intent.
- Faster adoption: Conversational interfaces reduce drop-offs and confusion.
- Developer-first: One SDK. One integration. Infinite agent-driven experiences.
​
Let’s Build Conversational Web3
Start with the Getting Started guide next—and see how a single line of code + your docs can unlock intelligent, action-oriented Web3 interactions via Abstraxn.
