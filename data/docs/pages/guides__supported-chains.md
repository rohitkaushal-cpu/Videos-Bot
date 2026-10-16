# Supported Chains - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/supported-chains  

---

Abstraxn AI agents operate on a broad set of EVM-compatible chains. Below is a list of production-ready mainnets and their corresponding testnets, each identified by chain ID and slug for use in SDK config, RPC routing, or agent initialization.
​
Mainnets
Chain / NetworkChain IDSlug
Ethereum1ethereum
BNB Chain (BSC)56binance
Polygon (PoS)137polygon
Avalanche (C-Chain)43114avalanche
Optimism10optimism
Arbitrum One42161arbitrum
Arbitrum Nova42170arbitrum-nova
Base8453base
Celo42220celo
Zora7777777zora
Mantle5000mantle
Berachain80094berachain
Blast81457blast
Bob60808bob
Gnosis Chain100gnosis
Linea59144linea
Moonbeam (Polkadot)1284moonbeam
OP BNB204opbnb
Scroll534352scroll
Sei1329sei
​
Testnets & Previews
NetworkChain IDSlug
Goerli (Ethereum)5goerli
Base Sepolia84532base-sepolia
Optimism Sepolia11155420optimism-sepolia
Arbitrum Sepolia421614arbitrum-sepolia
Polygon Amoy80002polygon-amoy
Zora Sepolia999999999zora-sepolia
Mantle Sepolia5003mantle-sepolia
Blast Sepolia168587773blast-sepolia
Bob Sepolia808813bob-sepolia
Celo Alfajores44787celo-alfajores-testnet
​
Why It Matters
- Uniform UX across chains — agents behave identically regardless of network
- Consistent SDK config — use chain IDs or slugs to route intent and execution
- Gas-optimized routing — choose lower-cost chains for actions; fall back to Ethereum when needed
- Future expansion — we keep pace with emerging EVM chains; want one added? Let us know.
