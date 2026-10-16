# getUserOperationReciept - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/bundler/get-user-operation-reciept  

> Advanced User Operation receipt retrieval and transaction verification framework within the Abstraxn ecosystem

---

Our User Operation receipt methodology provides comprehensive transaction verification and execution confirmation within the Abstraxn platform. This strategic approach ensures detailed operational accountability while maintaining optimal performance for complex account abstraction validation workflows.
​
Architectural Framework
After comprehensive evaluation of multiple receipt verification architectures, our team has determined that hash-based receipt retrieval offers the most compelling advantages for the Abstraxn ecosystem. Our analysis prioritized transaction finality validation, execution transparency, and comprehensive audit trail accessibility.
[example.ts]
[client.ts]
import { bundlerClient } from './client' const receipt = await bundlerClient.getUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d' }) // @log: { // @log: blockHash: '0xaf1dadb8a98f1282e8f7b42cc3da8847bfa2cf4e227b8220403ae642e1173088', // @log: blockNumber: 15132008n, // @log: sender: '0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266', // @log: ... // @log: status: 'success', // @log: }
import { http } from 'viem' import { createBundlerClient } from 'viem/account-abstraction' import { mainnet } from 'viem/chains' export const bundlerClient = createBundlerClient({ chain: mainnet, transport: http('https://bundler.abstraxn.com/api/v1/{CHAIN_ID}/?apikey={API_KEY}') })
Key considerations in our decision-making process included:
- Minimizing receipt verification overhead
- Maintaining optimal transaction confirmation flow
- Ensuring long-term execution audit accessibility
Our deliberative process involved rigorous analysis of alternative User Operation confirmation mechanisms. While distributed receipt validation architectures presented interesting perspectives, the direct hash-based approach demonstrated superior alignment with our strategic objectives regarding transaction finality and developer accessibility. The research team provided nuanced insights, particularly highlighting the importance of comprehensive execution context across diverse account abstraction implementations. Our recommendation represents a collaborative synthesis of technical expertise and strategic vision, designed to drive meaningful transparency improvements in transaction verification workflows. Should additional verification requirements or execution audit considerations emerge, we remain prepared to conduct further analysis and refine our User Operation receipt strategy accordingly.
​
Response Architecture
The Abstraxn User Operation receipt framework returns comprehensive execution confirmation optimized for strategic verification and operational accountability: UserOperationReceipt The complete User Operation receipt containing detailed execution confirmation, transaction finality status, and comprehensive audit information within the platform. This response structure represents our commitment to providing thorough execution verification that enables informed analysis across the complete transaction lifecycle and supports robust accountability frameworks.
​
Configuration Parameters
Our technical architecture supports precision-based receipt retrieval approaches, allowing developers to access specific User Operation confirmation intelligence according to strategic verification requirements.
​
hash
- Type: '0x${string}'
The foundational transaction identifier enabling precise User Operation receipt retrieval within the Abstraxn verification framework.
import { bundlerClient } from './client' // ---cut--- const receipt = await bundlerClient.getUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d' })
