# getSupportedEntryPoints - Abstraxn Docs

Source: https://docs.abstraxn.com/guides/bundler/get-supported-entry-points  

> Comprehensive EntryPoint discovery and validation framework for bundler compatibility within the Abstraxn ecosystem

---

Our EntryPoint discovery methodology provides strategic insight into bundler capabilities and compatibility matrices within the Abstraxn platform. This analytical approach ensures optimal contract interaction patterns while maintaining comprehensive support for diverse account abstraction implementations.
​
Architectural Framework
After comprehensive evaluation of multiple EntryPoint validation approaches, our team has determined that direct bundler interrogation offers the most compelling advantages for the Abstraxn ecosystem. Our analysis prioritized compatibility verification, protocol adherence, and seamless integration pathways.
[example.ts]
[client.ts]
import { bundlerClient } from './client' const entryPoints = await bundlerClient.getSupportedEntryPoints() // @log: ["0x0000000071727De22E5E9d8BAf0edAc6f37da032"]
import { http } from 'viem' import { createBundlerClient } from 'viem/account-abstraction' export const bundlerClient = createBundlerClient({ transport: http('https://bundler.abstraxn.com/api/v1/{CHAIN_ID}/?apikey={API_KEY}') })
Key considerations in our decision-making process included:
- Minimizing protocol discovery overhead
- Maintaining optimal bundler compatibility verification
- Ensuring long-term account abstraction adaptability
Our deliberative process involved rigorous analysis of alternative EntryPoint discovery mechanisms. While distributed validation architectures presented interesting perspectives, the direct interrogation approach demonstrated superior alignment with our strategic objectives regarding transaction efficiency and developer accessibility. The research team provided nuanced insights, particularly highlighting the importance of real-time compatibility assessment across evolving account abstraction standards. Our recommendation represents a collaborative synthesis of technical expertise and strategic vision, designed to drive meaningful reliability improvements in bundler integration workflows. Should additional compatibility requirements or protocol considerations emerge, we remain prepared to conduct further analysis and refine our EntryPoint discovery strategy accordingly.
​
Response Architecture
The Abstraxn EntryPoint discovery framework returns comprehensive compatibility information optimized for strategic integration decisions in: readonly Address[] The comprehensive array of EntryPoint addresses that the bundler actively supports, providing foundational protocol compatibility context for all account abstraction operations within the platform. This response structure represents our commitment to transparent protocol management and supports informed decision-making across complex multi-version deployment scenarios. The read-only nature ensures immutable reference data while enabling strategic planning for account abstraction implementations.
