# Agent Kit + Warrant - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/kyi/agent-kit-integration  

> Gate Agent Kit MCP tools with Warrant check() before transfers run.

---

This guide shows how to combine Agent Kit (agents, MCP, wallets) with Warrant (policy before action). Pattern: wrap sensitive MCP tools (e.g. transfer) so warrant.check() runs first. On DENY, the tool never executes.
​
Who this is for
Teams building a chat agent that can move funds or call paid MCP tools, with spend rules enforced before execution.
​
Architecture
​
Two products, two keys
ProductKeyUsed for
Agent KitABSTRAXN_API_KEYCreate agent, MCP tools, wallets
WarrantWARRANT_MANDATE_API_KEYcheck() for that mandate only
You still create the mandate with the application key. Runtime check() uses the mandate key.
​
Environment
# Agent Kit ABSTRAXN_API_KEY=<application API key> # Warrant WARRANT_MANDATE_API_KEY=<from createMandate — once> WARRANT_AGENT_ID=agent_web3_demo # Optional — override API host (SDK default: https://api-warrant.abstraxn.com) # WARRANT_URL=https://api-warrant.abstraxn.com
WARRANT_AGENT_ID must match the agent_id on the sealed mandate (can differ from Agent Kit’s internal agent UUID).
​
Step 1 — Seal a mandate
Create a web3 mandate with rules (example: max $100, allowlisted USDC address). See SDK quickstart. Store the returned mandate.apiKey as WARRANT_MANDATE_API_KEY.
​
Step 2 — Wrap the MCP transfer tool
The idea: intercept transfer before it calls MCP.
import { Warrant } from '@abstraxn/warrant'; const warrant = new Warrant({ apiKey: process.env.WARRANT_MANDATE_API_KEY!, }); function wrapTransferWithWarrant(tools, { agentId }) { const transfer = tools.transfer; const originalExecute = transfer.execute; return { ...tools, transfer: { ...transfer, execute: async (args, options) => { const decision = await warrant.check({ agent_id: agentId, domain: 'web3', action_type: 'transfer', value: { amount: Number(args.amount), currency: 'USD' }, counterparty: { id: String(args.to), type: 'evm_address' }, }); if (decision.verdict !== 'ALLOW') { return { blocked: true, verdict: decision.verdict, reasons: decision.reasons, receipt_id: decision.receipt_id, }; } return originalExecute(args, options); }, }, }; }
On DENY, return a structured result to the LLM — do not call MCP.
​
Step 3 — Wire into your agent
Typical flow with Agent Kit:
- AgentKitClient + MCP client loads tools
- Convert MCP tools to AI SDK format
- wrapTransferWithWarrant(tools, { agentId })
- Pass wrapped tools to streamText() / your chat loop
​
Example project
Abstraxn ships a full example: abstraxn-agent-examples/examples/09-warrant-gated-transfer It includes:
- Chat UI with Agent Kit
- Warrant gate on transfer (lib/warrant-gate.ts)
- Demo prompts for ALLOW and DENY
​
Demo prompts (after setup)
PromptExpected
Transfer 50 USDC to allowed addressALLOW → transfer runs
Transfer 150 USDC (over $100 limit)DENY — amount rule
Transfer to 0x000…deadDENY — counterparty rule
On DENY the agent explains verdict, reasons, and receipt_id — MCP never runs.
​
Extend to other tools
Same pattern for any irreversible MCP tool:
- Map tool args → Warrant NormalizedAction (domain, action_type, value, …)
- Call check() in the wrapper’s execute
- Only call the real tool on ALLOW
Examples: food order checkout, paid API paid_fetch, custom write tools.
​
Related docs
- Agent Kit overview
- SDK quickstart
- How it works
