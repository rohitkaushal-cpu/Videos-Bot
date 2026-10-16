# External wallet API reference - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/ai/external-wallet/api-reference  

> Agent Kit client config, methods, and types for external wallet mode.

---

​
Client config
interface AgentKitClientConfig { apiKey: string; wallet?: 'server' | 'external'; // 'external' for this guide baseUrl?: string; retryCount?: number; fetch?: typeof fetch; }
Set wallet: 'external' on the client, or pass wallet: 'external' on individual createAgent() calls. See External wallet overview.
​
Methods
MethodPurpose
createAgent()Create agent + save your address
createAgentDirect()Same as external create (addresses only)
prepareAgentIdentity()Build registry calldata (step 1)
confirmAgentIdentity()Persist tx after you sign (step 3)
registerAgentIdentityExternal()Prepare + your signTransaction + confirm
getAgentIdentity()Read stored ERC-8004 record
Identity methods are documented with examples in On-chain identity (external).
​
Types
- AgentKitWalletMode — 'server' | 'external'
- AgentKitWalletInfo — type, evmAddress, optional solanaAddress (no accessKey for external)
- RegisterAgentIdentityExternalInput — agentId, evmAddress, chainId, signTransaction, optional services
​
Related
- External wallet overview
- SDK quickstart — server wallet mode
- Credentials cheat sheet — when you need accessKey
