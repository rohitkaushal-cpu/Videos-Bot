# Thirdweb - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/accounts/smart-accounts/thirdweb  

---

::::warning Note: This implementation is maintained & distributed by permissionless.js. :::: To implement Thirdweb Smart Account, you can use the toThirdwebSmartAccount module from permissionless.js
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
import { toThirdwebSmartAccount } from 'permissionless/accounts' import { client } from './client.js' import { owner } from './owner.js' const account = await toThirdwebSmartAccount({ client, owner, })
[client.ts]
import { http, createPublicClient } from 'viem' import { mainnet } from 'viem/chains' export const client = createPublicClient({ chain: mainnet, transport: http(), })
[owner.ts (Private Key)]
import { privateKeyToAccount } from 'viem/accounts' export const owner = privateKeyToAccount('0x...')
::::
​
Returns
SmartAccount<ThirdwebSmartAccountImplementation>
