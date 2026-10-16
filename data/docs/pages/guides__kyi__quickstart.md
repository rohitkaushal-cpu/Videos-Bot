# Quick Start - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/kyi/quickstart  

> Copy-paste env vars and run your first Warrant integration in minutes.

---

Get from zero to a working check() call in three steps.
​
Before you start
- Dashboard setup — KYI Framework On for your app
- Copy your application API key from the dashboard (Overview or app settings)
​
Step 1 — Install the SDK
Option A — clone the quickstart app (recommended for first run):
git clone https://github.com/Abstraxn-Labs/warrant-quickstart.git my-warrant-app cd my-warrant-app npm install cp .env.example .env npm run dev
The dashboard KYI Framework → Quick Start page uses the same template and pre-fills your API key in the .env block. Option B — add the SDK to an existing Node project:
npm install @abstraxn/warrant
Package: npm @abstraxn/warrant
​
Step 2 — Add environment variables
Create a .env file on your server (never commit real keys to git):
# Application key — create mandates (dashboard → your app → API key) ABSTRAXN_API_KEY=paste-your-application-api-key-here # Mandate key — fill AFTER createMandate (shown once) WARRANT_MANDATE_API_KEY=paste-mandate-api-key-after-create # Optional — override API host (defaults to https://api-warrant.abstraxn.com) # WARRANT_URL=https://api-warrant.abstraxn.com
VariableRequired?Where to get it
ABSTRAXN_API_KEYYesDashboard → your application
WARRANT_MANDATE_API_KEYYes (after create)Returned once from createMandate()
WARRANT_URLNoOverride only; SDK defaults to production
The SDK uses https://api-warrant.abstraxn.com when apiUrl is omitted. Set WARRANT_URL only for a custom host or local testing.
​
Step 3 — Create mandate, then check
A. Create mandate (application key):
import { Warrant } from '@abstraxn/warrant'; const admin = new Warrant({ apiKey: process.env.ABSTRAXN_API_KEY!, }); // See SDK quickstart for owner_signature + rules const mandate = await admin.createMandate({ /* … */ }); console.log('Save this mandate key:', mandate.apiKey);
B. Check before action (mandate key):
const warrant = new Warrant({ apiKey: process.env.WARRANT_MANDATE_API_KEY!, }); const decision = await warrant.check({ agent_id: 'my_agent', domain: 'web3', action_type: 'transfer', value: { amount: 50, currency: 'USD' }, counterparty: { id: '0x…', type: 'evm_address' }, }); if (decision.verdict !== 'ALLOW') { throw new Error('Blocked by Warrant'); } // proceed with transfer / tool call console.log('Receipt:', decision.receipt_id);
​
Checklist
- KYI Framework enabled in dashboard
- ABSTRAXN_API_KEY in server .env
- Mandate created with owner signature
- WARRANT_MANDATE_API_KEY saved securely
- check() called before irreversible actions
- DENY path does not run the real transfer/tool
​
What next?
GoalDoc
Full code walkthroughSDK quickstart
React mandate UIReact quickstart
Agent Kit + chat agentAgent Kit integration
Understand the flowHow it works
