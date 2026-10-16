# Ecdsa kernel smart account - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/accounts/smart-accounts/ecdsa-kernel-smart-account  

---

::::warning Note: This implementation is maintained & distributed by permissionless.js. :::: To implement the Kernel (ZeroDev) Smart Account, you can use the toEcdsaKernelSmartAccount module from permissionless.js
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
import { toEcdsaKernelSmartAccount } from 'permissionless/accounts' import { client } from './client.js' import { owner } from './owner.js' const account = await toEcdsaKernelSmartAccount({ client, owners: [owner], version: '0.3.1', })
[client.ts]
import { http, createPublicClient } from 'viem' import { mainnet } from 'viem/chains' export const client = createPublicClient({ chain: mainnet, transport: http(), })
[owner.ts (Private Key)]
import { privateKeyToAccount } from 'viem/accounts' export const owner = privateKeyToAccount('0x...')
::::
​
Returns
SmartAccount<EcdsaKernelSmartAccountImplementation>
