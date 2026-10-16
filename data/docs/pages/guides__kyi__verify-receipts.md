# Verify Receipts - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/kyi/verify-receipts  

> How auditors verify Warrant decision receipts without an Abstraxn account.

---

A receipt is proof that Warrant evaluated an action and returned ALLOW or DENY. Auditors can verify receipts without trusting Abstraxn servers alone.
​
What auditors need
- Receipt JSON — shared by whoever ran check() (from logs, export, or API)
- Warrant public key — from GET /v1/warrant/keys/receipt or published hex
No Abstraxn API key is required for basic offline verification.
​
Verification layers
StepWhat it provesNeeds network?
Ed25519 signatureReceipt was signed by Warrant; payload not tamperedNo
Merkle proofReceipt belongs to a published batch treeNo (proof on receipt)
ReceiptLog (on-chain)Batch was anchored on-chainYes (chain RPC)
MandateRegistry (optional)Mandate hash matches on-chain recordYes (chain RPC)
​
Using @abstraxn/warrant-verifier
Install:
npm install @abstraxn/warrant-verifier
Package: npm @abstraxn/warrant-verifier Verify a saved receipt file:
npx warrant-verify receipt.json --public-key=./public.key
Or use the library in Node:
import { verifyReceiptJson } from '@abstraxn/warrant-verifier'; const result = verifyReceiptJson(receipt, publicKeyBytes); console.log(result.valid, result.verdict);
​
On-chain verification (optional RPC)
After offline Ed25519 + Merkle checks, auditors can confirm anchors on-chain using the same package — no Warrant API calls:
import { verifyMandateOnchain, verifyReceiptOnchain, verifyMerkleProof, receiptLeafBytes32, canonicalize, } from '@abstraxn/warrant-verifier'; // Offline Merkle (no RPC) const leaf = receiptLeafBytes32(canonicalize(unsignedReceipt)); const merkleOk = verifyMerkleProof({ leaf, proof: receipt.onchain.proof, root: receipt.onchain.root, }); // MandateRegistry — mandate hash matches on-chain record const mandate = await verifyMandateOnchain({ rpcUrl: process.env.RPC_URL!, mandateRegistry: '0x9f13744Cd7ca5b7851Aa21C9607617a83904A3b5', mandateId: 'mnd_sha256:…', contentHashHex: '…', chainId: receipt.onchain.chainId, }); // ReceiptLog — batch root published on-chain const anchored = await verifyReceiptOnchain({ rpcUrl: process.env.RPC_URL!, receiptLog: '0x65eDCae32a92eCCC47b7f0CBa06f2F924ce3A45E', leaf, proof: receipt.onchain.proof, batchId: receipt.onchain.batchId, root: receipt.onchain.root, chainId: receipt.onchain.chainId, });
Contract addresses and supported chains: On-chain.
​
Understanding results
- verdict=ALLOW + valid signature — Warrant allowed this action under policy
- verdict=DENY + valid signature — Warrant blocked it; receipt is still authentic
- Invalid signature — tampered receipt or wrong public key
DENY is a normal business outcome, not a verification failure.
​
On-chain fields on the receipt
After the batch worker runs, receipts include:
{ "onchain": { "chainId": 84532, "status": "confirmed", "leafHash": "0x…", "batchId": "1", "proof": ["0x…"], "root": "0x…", "txHash": "0x…" } }
Verification uses chainId to pick the right RPC (Base Sepolia vs Polygon Amoy).
​
For compliance teams
- Collect receipt JSON from agent logs or exports
- Verify Ed25519 offline
- Confirm Merkle + ReceiptLog for long-term audit trail
- Optionally match mandate hash on MandateRegistry
​
Next step
On-chain — supported chains and contract roles.
