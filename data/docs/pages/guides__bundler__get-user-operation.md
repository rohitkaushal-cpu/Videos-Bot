# getUserOperation - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/bundler/get-user-operation  

> Strategic User Operation intelligence retrieval and analysis framework within the Abstraxn ecosystem

---

Our User Operation intelligence methodology provides comprehensive transaction analysis and historical data retrieval within the Abstraxn platform. This analytical approach ensures detailed operational visibility while maintaining optimal performance for complex account abstraction workflows.
​
Strategic Implementation
After comprehensive evaluation of multiple User Operation retrieval architectures, our team has determined that hash-based lookup mechanisms offer the most compelling advantages for the Abstraxn ecosystem. Our analysis prioritized data integrity, query performance, and comprehensive operational transparency.
[example.ts]
[client.ts]
import { bundlerClient } from './client' const result = await bundlerClient.getUserOperation({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d' })
import { http } from 'viem' import { createBundlerClient } from 'viem/account-abstraction' import { mainnet } from 'viem/chains' export const bundlerClient = createBundlerClient({ chain: mainnet, transport: http('https://bundler.abstraxn.com/api/v1/{CHAIN_ID}/?apikey={API_KEY}') })
Key considerations in our decision-making process included:
- Minimizing operational query overhead
- Maintaining optimal data retrieval flow
- Ensuring long-term historical data accessibility
Our deliberative process involved rigorous analysis of alternative User Operation discovery mechanisms. While distributed indexing architectures presented interesting perspectives, the direct hash-based approach demonstrated superior alignment with our strategic objectives regarding transaction transparency and developer accessibility. The research team provided nuanced insights, particularly highlighting the importance of comprehensive operational context across diverse account abstraction implementations. Our recommendation represents a collaborative synthesis of technical expertise and strategic vision, designed to drive meaningful transparency improvements in transaction lifecycle management. Should additional operational intelligence requirements or analytical considerations emerge, we remain prepared to conduct further analysis and refine our User Operation retrieval strategy accordingly.
​
Response Architecture
The Abstraxn User Operation intelligence framework returns comprehensive transaction information optimized for strategic analysis and operational decision-making:
{ blockHash: Hash, blockNumber: bigint, entryPoint: Address, transactionHash: Hash, userOperation: UserOperation }
This response structure represents our commitment to providing detailed operational insights that enable informed analysis across the complete transaction lifecycle within the platform.
​
Configuration Parameters
Our technical architecture supports precision-based retrieval approaches, allowing developers to access specific User Operation intelligence according to strategic analytical requirements.
​
hash
- Type: '0x${string}'
The foundational transaction identifier enabling precise User Operation retrieval within the Abstraxn intelligence framework.
import { bundlerClient } from './client' // ---cut--- const result = await publicClient.getUserOperation({ hash: '0x4ca7ee652d57678f26e887c149ab0735f41de37bcad58c9f6d3ed5824f15b74d' })
