# React Quickstart - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/kyi/react-quickstart  

> MandateForm and Readback — structured mandate UI with deterministic English readback.

---

Use @abstraxn/warrant-react when owners need a structured mandate form in your React app — amount caps, allowlists, category blocks — plus a deterministic English readback (never LLM-generated). Pair it with @abstraxn/warrant on your backend to seal the mandate after the owner reviews and signs.
​
Prerequisites
- React 18+
- Dashboard setup — KYI Framework on for your app
- Backend route that calls createMandate() with your application API key (never expose that key in the browser)
​
Install
npm install @abstraxn/warrant-react @abstraxn/warrant
Package: npm @abstraxn/warrant-react (peer: @abstraxn/warrant)
​
MandateForm + Readback
The form collects structured fields only — owners never type free-text policies. On submit you receive { domain, rules, readback }.
import { MandateForm } from '@abstraxn/warrant-react'; export function CreateMandatePage() { return ( <MandateForm initial={{ domain: 'web3', amountMaxPerAction: 100, currency: 'USD', categoryDenylist: '', counterpartyAllowlist: '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913', }} submitLabel="Review & continue" onSubmit={async ({ domain, rules, readback }) => { // 1. Owner reviews readback (also shown live in the form) console.log(readback); // 2. Owner signs mandate hash — wallet / passkey in your app const owner_signature = await signMandateHash(rules); const owner_pubkey_ref = 'eip155:84532:0xYourOwner…'; // 3. Seal on your backend (application API key stays server-side) await fetch('/api/mandates', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ agent_id: 'agent_web3_demo', principal_id: '0xYourOwner…', domain, rules, owner_signature, owner_pubkey_ref, }), }); }} /> ); }
Never put your application API key in client-side code. createMandate() must run on a trusted backend. See SDK quickstart for the server-side Warrant client.
​
Backend route (example)
import { Warrant } from '@abstraxn/warrant'; const admin = new Warrant({ apiKey: process.env.ABSTRAXN_API_KEY!, // apiUrl optional — defaults to https://api-warrant.abstraxn.com }); export async function POST(req: Request) { const body = await req.json(); const mandate = await admin.createMandate(body); return Response.json({ id: mandate.id, apiKey: mandate.apiKey }); }
​
Standalone Readback
Show a deterministic summary anywhere in your UI:
import { Readback, mandateReadback } from '@abstraxn/warrant-react'; import type { RuleSet } from '@abstraxn/warrant'; const rules: RuleSet = { rules: [{ type: 'amount_max_per_action', value: 100, currency: 'USD' }], }; const text = mandateReadback(rules, 'web3'); return <Readback text={text} />;
​
Component reference
​
<MandateForm />
PropTypeDefaultDescription
onSubmit(payload) => void | Promise<void>—Receives { domain, rules, readback }
initialPartial<MandateFormValues>food / INR defaultsPrefill form fields
submitLabelstring'Review & continue'Submit button label
disabledbooleanfalseDisable inputs / submit
type MandateFormValues = { domain: string; amountMaxPerAction: number; currency: string; categoryDenylist: string; // comma-separated counterpartyAllowlist: string; // comma-separated };
​
<Readback />
PropTypeDescription
textstringOutput of mandateReadback()
​
mandateReadback(rules, domain)
Builds a stable English paragraph from a RuleSet. Same rules always produce the same string — suitable for owner review before signing.
​
Design rules
- Structured fields only — no free-text policy rules
- Deterministic readback — template sentences, not an LLM
- Agent never sees rules — runtime only gets ALLOW / DENY / ESCALATE via check()
​
Next steps
- SDK quickstart — seal mandates and call check()
- How it works — full product flow
- Verify receipts — auditor path
