# Coinbase smart account - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/accounts/smart-accounts/coinbase-smart-account  

---

The toCoinbaseSmartAccount implementation references the Coinbase Smart Wallet contract.
​
Usage
[example.ts]
[client.ts]
[owner.ts (Private Key)]
[owner.ts (Passkey)]
import { toCoinbaseSmartAccount } from 'viem/account-abstraction' import { client } from './client.js' import { owner } from './owner.js' const account = await toCoinbaseSmartAccount({ client, owners: [owner], version: '1.1', })
import { http, createPublicClient } from 'viem' import { mainnet } from 'viem/chains' export const client = createPublicClient({ chain: mainnet, transport: http(), })
import { privateKeyToAccount } from 'viem/accounts' export const owner = privateKeyToAccount('0x...')
import { createWebAuthnCredential, toWebAuthnAccount } from 'viem/account-abstraction' // Register a credential (ie. passkey). const credential = await createWebAuthnCredential({ name: 'Wallet' }) // Create a WebAuthn owner account from the credential. export const owner = toWebAuthnAccount({ credential })
Tip: You can use a Passkey (WebAuthn) to sign User Operations. Check the owner.ts (Passkey) tab.
​
Returns
SmartAccount<CoinbaseSmartAccountImplementation>
​
Parameters
​
client
- Type: Client
Client used to retrieve Smart Account data.
const client = createPublicClient({ chain: mainnet, transport: http(), }) const account = await toCoinbaseSmartAccount({ client, owners: [owner], version: '1.1', })
​
owners
- Type: (LocalAccount | WebAuthnAccount)[]
Owners of the Smart Account. Can be a Local Account or a WebAuthn Account (Passkey)
const account = await toCoinbaseSmartAccount({ client, owners: [privateKeyToAccount('0x...')], })
​
ownerIndex (optional)
- Type: number
Index of the owner to use for signing messages & User Operations.
const account = await toCoinbaseSmartAccount({ client, owners: [privateKeyToAccount('0x...'), privateKeyToAccount('0x...')], ownerIndex: 1, version: '1.1', })
​
nonce (optional)
- Type: bigint
Nonce to use for the Smart Account.
const account = await toCoinbaseSmartAccount({ client, owners: [owner], nonce: 1n, version: '1.1', })
​
version
- Type: '1.1' | '1'
- Default: '1'
Version of the Smart Account to use.
Version bumps DO contain breaking changes.
const account = await toCoinbaseSmartAccount({ client, owners: [owner], version: '1', })
