# Troubleshooting & FAQ - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/ai/troubleshooting  

> Common Agent Kit errors — MCP 401, agent_id, x402 payment required, interaction policy -32404, funding, and signing.

---

Quick fixes for the issues integrators hit most often. For credential definitions, see Credentials cheat sheet.
​
MCP returns 401 Unauthorized
Symptoms: tools/list or tools/call fails with missing/invalid credentials. Checks:
- Header is Authorization: <api-key> or X-API-Key: <api-key> — no Bearer prefix unless your client adds it consistently.
- Key is the application API key from Agentic Stack → Overview (not a wallet accessKey).
- Key matches the same application you created agents under.
- Key is not expired or rotated in the dashboard without updating env / mcp.json.
Message: Invalid API key — validation failed against Kong; re-copy from Overview. Message: Missing credentials — no header sent; fix MCP client or curl -H.
​
No active agents exist for this app
Symptoms: Wallet tools fail; discovery may still work. Cause: Agents are created via createAgent (SDK) or REST POST /agents, not from the dashboard UI alone. Fix:
- Run SDK quickstart once for a test user.
- Confirm the agent appears under All agents and status is Active.
- Retry MCP with agent_id if you have multiple agents.
​
Multiple active agents — pass agent_id
Symptoms:
Multiple active agents exist for this app. Pass agent_id in tool arguments (or X-Agent-Id header) to select which agent to use.
Cause: Application API key with more than one active agent; MCP cannot pick safely. Fix: Add to every wallet tool call:
{ "agent_id": "<uuid-from-all-agents>" }
Or send header X-Agent-Id: <uuid> on the MCP HTTP request. Production tip: One agent per end-user identity; always pass agent_id explicitly instead of relying on “most recent agent” dev behavior.
​
agent_id does not match customer API key
Symptoms: 403 Forbidden when using a per-agent API key as Authorization. Cause: agent_id in arguments refers to a different agent than the key is bound to. Fix: Omit agent_id when using per-agent agent.apiKey, or pass the matching UUID only.
​
No agents exist — create via REST first
Symptoms: No agents exist for this app. Create an agent via REST before calling MCP tools. Fix: Call createAgent before wallet MCP tools. discover_services / get_service / tools/list do not need agents.
​
paid_fetch returns payment required (-32402)
Symptoms: First paid_fetch call returns JSON-RPC error -32402 or a paymentRequired object — not a bug. Cause: The HTTP API requires x402 payment before returning data. Fix:
- Treat as success path: parse accepts[] from the response.
- On your backend, sign paymentPayload with the agent’s accessKey (x402 payments).
- Retry tools/call with paymentPayload at the top level of params (sibling to name / arguments).
IDE note: Cursor alone cannot sign unless you run a local Node script with stored accessKey.
​
Insufficient funds / transfer preflight fails
Symptoms: transfer or signing fails; balance tools show low native balance. Fix:
- Call get_wallet_address for the agent’s EVM address.
- Fund that address with native gas on the target chain (ETH on Base, etc.).
- For token transfers, ensure token balance on the same chain.
​
transfer returns unsigned transaction — nothing broadcast
Symptoms: MCP returns unsigned_transaction_ready or similar; chain state unchanged. Expected: Agent Kit does not submit transactions. Your backend must sign with accessKey and broadcast (see AgentSigningService in the sample backend API).
​
accessKey lost after createAgent
Symptoms: Cannot sign; only have application API key. Cause: wallet.accessKey is shown once at agent creation. Fix: There is no dashboard “reveal access key.” Create a new agent (or follow your product’s key-rotation flow) and store the new key encrypted immediately.
​
Claude / ChatGPT connector shows wrong or generic icon
Symptoms: Connector works, but the sidebar shows an old logo, generic MCP triangle, or globe instead of the Abstraxn icon. Cause: The client fetches branding from your MCP host (/favicon.png, OAuth logo_uri, or MCP initialize → serverInfo.icons). If Kong returns 401 on favicon paths, or the connector cached an icon from an earlier failed fetch, you see a placeholder. Fix:
- Confirm public favicon (no API key):
curl -sS -D - -o /dev/null "https://abstraxn.com/icon.png" # Expect: HTTP 200, content-type: image/png
- Confirm OAuth metadata includes logo_uri → https://abstraxn.com/icon.png:
curl -sS "https://agent-kit.abstraxn.com/.well-known/oauth-authorization-server" | jq '.logo_uri'
- Ask infra to bypass Kong key-auth on GET /favicon.ico and GET /favicon.png (see External agents — Connector icon).
- Disconnect and re-add the connector in Claude or ChatGPT so the client refetches branding.
​
Cursor does not show MCP tools
Checks:
- url ends with /mcp and uses "transport": "http".
- Authorization header value is the raw application API key.
- Restart Cursor after editing config.
- Run 5-minute smoke test with the same key — if curl works but Cursor does not, the issue is IDE config.
​
Dashboard Tools page empty or errors
Checks:
- Application selected in the sidebar dropdown.
- Agent Kit provisioned for that app (created with application).
- API key in Overview matches the app you are viewing.
​
Interaction policy denied (-32404)
Symptoms: MCP JSON-RPC error -32404 with message: "Interaction policy denied" and data.interactionPolicy.violations[]. Cause: An enabled interaction policy with hardBlock: true blocked the tool call — for example recipient on a blacklist, amount over max, or contract not whitelisted. Fix:
- Inspect violations[].reason and violations[].policyName in the error payload.
- List policies for the agent: listInteractionPolicies(agentId) (interaction policies).
- Update or disable the blocking policy, or adjust the tool arguments (recipient, amount, contract) to comply.
- For shadow testing, set hardBlock: false on a policy — violations are logged but calls proceed.
Common reasons: recipient_blacklisted, native_amount_above_max, contract_not_whitelisted, method_not_whitelisted.
​
Spend policy denied (-32403)
Symptoms: MCP JSON-RPC error -32403 on a paid or restricted tool. Cause: Agent spend policy blocked the action (x402 budget exceeded). Interaction policies are evaluated first — if you see -32403, interaction policy already passed. Fix: Review updateSpendPolicy settings (x402 payments), plan limits (Pricing), and dashboard activity logs for the agent.
​
FAQ
​
Can I call MCP from the browser?
No. Keep the application API key and accessKey on your server. The frontend should call your JWT API only (Full-stack app integration).
​
Do I need both application API key and per-agent apiKey?
No. Most apps use only the application API key + agent_id per user. Per-agent keys are optional for stricter scoping.
​
Which tools need agent_id?
With an application API key, any tool that acts on a specific agent wallet needs a resolved agent — pass agent_id when you have multiple agents. Whether a tool requires agent_id is defined in its inputSchema from tools/list or the dashboard Tools page.
​
Can I test x402 without a backend?
You can run discover_services from curl or Cursor. paid_fetch payment completion requires backend signing with accessKey.
​
Still stuck?
- Re-run the smoke test and note the exact error message.
- Compare env vars to Credentials.
- Contact Abstraxn support with app id, agent id (if any), and redacted error text.
