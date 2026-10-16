# Light smart account - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/accounts/smart-accounts/light-smart-account  

---

::::warning Note: This implementation is maintained & distributed by permissionless.js. :::: To implement Alchemy’s Light Account, you can use the toLightSmartAccount module from permissionless.js
​
Install
::::code-group
[pnpm]
pnpm add permissionless
[npm]
npm install permissionless
[yarn]
yarn add permissionless
[bun]
bun add permissionless
::::
​
Usage
::::code-group
[example.ts]
import { toLightSmartAccount } from 'permissionless/accounts' import { client } from './client.js' import { owner } from './owner.js' const account = await toLightSmartAccount({ client, owner: owner, version: '2.0.0', })
[client.ts]
import { http, createPublicClient } from 'viem' import { mainnet } from 'viem/chains' export const client = createPublicClient({ chain: mainnet, transport: http(), })
[owner.ts (Private Key)]
import { privateKeyToAccount } from 'viem/accounts' export const owner = privateKeyToAccount('0x...')
::::
​
Returns
SmartAccount<LightSmartAccountImplementation>
