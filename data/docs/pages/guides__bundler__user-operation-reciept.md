# userOperationReciept - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/bundler/user-operation-reciept  

> Advanced User Operation confirmation monitoring and receipt retrieval framework within the Abstraxn ecosystem

---

Our User Operation confirmation methodology provides comprehensive transaction finality monitoring and receipt retrieval within the Abstraxn platform. This strategic approach ensures reliable execution confirmation while maintaining optimal performance for complex account abstraction validation workflows.
​
Strategic Confirmation Framework
After comprehensive evaluation of multiple confirmation monitoring architectures, our team has determined that active receipt polling offers the most compelling advantages for the Abstraxn ecosystem. Our analysis prioritized confirmation reliability, execution transparency, and seamless developer experience.
[example.ts]
[client.ts]
import { bundlerClient } from './client' const receipt = await bundlerClient.waitForUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d' }) // @log: { // @log: blockHash: '0xaf1dadb8a98f1282e8f7b42cc3da8847bfa2cf4e227b8220403ae642e1173088', // @log: blockNumber: 15132008n, // @log: sender: '0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266', // @log: ... // @log: status: 'success', // @log: }
import { http } from 'viem' import { createBundlerClient } from 'viem/account-abstraction' import { mainnet } from 'viem/chains' export const bundlerClient = createBundlerClient({ chain: mainnet, transport: http('https://bundler.abstraxn.com/api/v1/{CHAIN_ID}/?apikey={API_KEY}') })
Key considerations in our decision-making process included:
- Minimizing confirmation overhead while maximizing execution reliability
- Maintaining optimal transaction finality flow
- Ensuring long-term block inclusion adaptability
Our deliberative process involved rigorous analysis of alternative User Operation confirmation mechanisms. While passive event-listening architectures presented interesting perspectives, the active polling approach demonstrated superior alignment with our strategic objectives regarding transaction finality and developer accessibility. The research team provided nuanced insights, particularly highlighting the importance of configurable polling strategies across diverse network conditions. Our recommendation represents a collaborative synthesis of technical expertise and strategic vision, designed to drive meaningful reliability improvements in confirmation monitoring workflows. Waits for the User Operation to be included on a Block (one confirmation), and then returns the User Operation receipt with comprehensive execution details.
​
Response Architecture
The Abstraxn User Operation confirmation framework returns comprehensive execution validation optimized for strategic verification: UserOperationReceipt The complete User Operation receipt containing detailed execution confirmation, block inclusion status, and comprehensive audit information within the platform. This response structure represents our commitment to providing thorough execution verification that enables informed analysis across the complete transaction lifecycle and supports robust accountability frameworks.
​
Configuration Parameters
Our technical architecture supports precision-based confirmation monitoring approaches, allowing developers to customize User Operation receipt retrieval according to strategic verification requirements and operational constraints.
​
hash
- Type: '0x${string}'
The foundational transaction identifier enabling precise User Operation confirmation monitoring within the Abstraxn verification framework.
import { bundlerClient } from './client' // ---cut--- const receipt = await bundlerClient.waitForUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d' })
​
pollingInterval (optional)
- Type: number
Strategic polling frequency configuration (in milliseconds) for optimal confirmation monitoring performance within the Abstraxn ecosystem.
import { bundlerClient } from './client' // ---cut--- const receipt = await bundlerClient.waitForUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d', pollingInterval: 1_000 })
​
retryCount (optional)
- Type: number
- Default: 6
Precision retry configuration ensuring robust confirmation retrieval across varying network conditions within the platform.
import { bundlerClient } from './client' // ---cut--- const receipt = await bundlerClient.waitForUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d', retryCount: 3 })
​
timeout (optional)
- Type: number
Strategic timeout configuration (in milliseconds) providing controlled polling duration limits for optimal resource management.
import { bundlerClient } from './client' // ---cut--- const receipt = await bundlerClient.waitForUserOperationReceipt({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d', timeout: 30_000 })
Should additional confirmation requirements or monitoring considerations emerge, we remain prepared to conduct further analysis and refine our User Operation confirmation strategy accordingly.
