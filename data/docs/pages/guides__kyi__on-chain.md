# On-Chain Anchoring - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/kyi/on-chain  

> Supported chains, contracts, and gas credits for Warrant on-chain records.

---

Warrant works off-chain first (mandates, Cedar rules, Ed25519 receipts). Optionally, hashes and receipt batches are anchored on-chain for long-term audit. You do not need to understand smart contracts to use Warrant — this page is for ops and auditors.
​
Supported chains
Configure per app in KYI Framework → Configuration:
NetworkChain ID
Base Sepolia84532
Polygon Amoy80002
Base mainnet is not enabled yet.
​
What gets written on-chain
ContractStoresWhen
MandateRegistryMandate id + content hashAfter mandate create / revoke
ReceiptLogMerkle root of receipt batchPeriodically (batch worker)
KeyRegistrySigning key referencesKey registration (optional)
Full mandate rules and PII stay off-chain in Postgres. Only hashes go on-chain.
​
Shared contract addresses
Same CREATE2 addresses on Amoy and Base Sepolia:
ContractAddress
MandateRegistry0x9f13744Cd7ca5b7851Aa21C9607617a83904A3b5
ReceiptLog0x65eDCae32a92eCCC47b7f0CBa06f2F924ce3A45E
KeyRegistry0x95655A411841a20fbc3fF698Ae2480741B540260
​
Gas credits
On-chain register and batch publish use Abstraxn’s relayer. Cost is deducted from your Paymaster gas credits (USD), same pool as Gas Sponsorship. If on-chain status stays pending in the dashboard:
- Check gas credit balance
- Wait for the batch worker (receipts batch every few minutes)
- Confirm the app receipt chain matches where contracts are deployed
​
Dashboard indicators
On All Mandates:
- Green on-chain dot — mandate registered or receipt batch confirmed
- Explorer link — view transaction on Base Sepolia or Amoy explorer
On Decisions modal — same for receipt batch txHash.
​
Receipt batching (simple)
- Many check() calls → signed receipts in database
- Worker groups receipts into a Merkle tree
- One transaction publishes the root to ReceiptLog
- Each receipt gets proof, batchId, txHash
Auditors verify: signature → Merkle proof → on-chain root. Use @abstraxn/warrant-verifier for offline Ed25519 checks and optional RPC helpers — see Verify receipts.
​
Next steps
- Verify receipts — auditor verification
- How it works — full product flow
