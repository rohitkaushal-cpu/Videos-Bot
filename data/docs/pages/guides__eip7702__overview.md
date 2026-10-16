# EIP-7702 Overview - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/eip7702/overview  

> What EIP-7702 is and why it matters for Abstraxn

---

EIP-7702 introduces a revolutionary transaction type (Type 0x04) that enables your account, an EOA, to act like a smart contract by assigning a delegation designator. This designator embeds 0xef0100 || contractAddress in your code slot, redirecting execution to that contract whenever your EOA is invoked. It unlocks powerful capabilities like batching (Bundling), gas sponsorship (Relaying), multi-sig, passkeys, and more, all while keeping your familiar address and key.
​
Why It Matters
- Upgrades without migration: Your users keep their existing EOA. No address change or fund transfers needed.
- Smart account features: batch transactions, sponsored gas, custom auth, and passkey support become native.
- Designed for coexistence: with ERC-4337’s abstract architecture; they complement each other perfectly.
​
EIP-4337 vs EIP-7702 at a Glance
FeatureEIP-4337EIP-7702
Smart account modelExternal smart wallet using EntryPointEOA delegates to smart contract via designator
Migration requiredYes, EOAs must become SCAsNo, EOAs remain same address
InfrastructureOff-chain bundlers/EntryPoint/PaymasterOn-chain native execution once supported by wallets
Best use caseRich palettes today (multi-sig, custom flows)Lean, backward-compatible UX enhancement, low friction
​
Security & UX Considerations
- Trust required: Delegation gives execution power over your EOA. Only delegate to vetted, trusted contracts.
- Control remains: Your private key still governs the account—preserving flexibility but requiring strong custody.
- Wallet adoption is key: Until wallets support 7702, none of this matters in production environments.
​
TL;DR
EIP-7702 is Ethereum’s first on-chain account abstraction step—letting EOAs gain smart account powers without migration. Post-Pectra 2025, EOAs can delegate behavior securely and with seamless UX. When paired with ERC-4337 and Abstraxn, this unlocks the next frontier of conversational, developer-friendly Web3. Let me know when you’re ready to walk through integration steps, demos, or deeper technical breakdowns!
