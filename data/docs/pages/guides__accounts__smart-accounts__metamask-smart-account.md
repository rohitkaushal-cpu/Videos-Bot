# Metamask smart account - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/accounts/smart-accounts/metamask-smart-account  

---

::::warning Note: This implementation is maintained & distributed by MetaMask Delegation Toolkit. :::: MetaMask Smart Account has two types of implementations, each offering unique features and use cases. See Hybrid Smart Account and Multisig Smart Account to learn more about the implementations. To implement MetaMask Smart Account, you can use the toMetaMaskSmartAccount function from delegation toolkit.
​
Install
::::code-group
[pnpm]
pnpm add @metamask/delegation-toolkit
[npm]
npm install @metamask/delegation-toolkit
[yarn]
yarn add @metamask/delegation-toolkit
[bun]
bun add @metamask/delegation-toolkit
::::
​
Usage
::::code-group
[example.ts]
import { Implementation, toMetaMaskSmartAccount, } from "@metamask/delegation-toolkit" import { client } from './client.js' import { owner } from './owner.js' const account = await toMetaMaskSmartAccount({ client, implementation: Implementation.Hybrid, deployParams: [owner.address, [], [], []], deploySalt: "0x", signatory: { account: owner }, })
[client.ts]
import { http, createPublicClient } from 'viem' import { mainnet } from 'viem/chains' export const client = createPublicClient({ chain: mainnet, transport: http(), })
[owner.ts (Private Key)]
import { privateKeyToAccount } from 'viem/accounts' export const owner = privateKeyToAccount('0x...')
::::
​
Returns
SmartAccount<MetaMaskSmartAccountImplementation<TImplementation>>
​
Parameters
See Parameters
