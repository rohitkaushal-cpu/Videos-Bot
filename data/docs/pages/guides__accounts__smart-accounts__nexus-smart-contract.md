# Nexus smart contract - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/accounts/smart-accounts/nexus-smart-contract  

---

Note: This implementation is maintained & distributed by permissionless.js.
To implement Biconomy’s Nexus Smart Account, you can use the toNexusSmartAccount module from permissionless.js
​
Install
[pnpm]
[npm]
[yarn]
[bun]
pnpm add permissionless
npm install permissionless
yarn add permissionless
bun add permissionless
​
Usage
[example.ts]
[client.ts]
[owner.ts (Private Key)]
import { toNexusSmartAccount } from 'permissionless/accounts' import { client } from './client.js' import { owner } from './owner.js' const account = await toNexusSmartAccount({ client, owners: [owner], version: '1.0.0' })
import { http, createPublicClient } from 'viem' import { mainnet } from 'viem/chains' export const client = createPublicClient({ chain: mainnet, transport: http(), })
import { privateKeyToAccount } from 'viem/accounts' export const owner = privateKeyToAccount('0x...')
​
Returns
SmartAccount<NexusSmartAccountImplementation>
