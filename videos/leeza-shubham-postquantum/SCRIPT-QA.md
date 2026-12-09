# Full script — Q&A (Leeza & Shubham, Post-Quantum Security)

Lightly cleaned from the ASR transcript for readability; **verbatim** source is `full_transcript.txt`.
Timestamps are the front/master clock (seconds). ASR fixes noted in [brackets].

---

### COLD OPEN — Shubham (VO)  `0:01–0:31`
"Every wallet on blockchain is protected by one thing — a maths problem. It can't be solved today, maybe not in a year, maybe not in a thousand years. What a quantum computer is trying to change is a different equation. Maybe it's not happening this year, but in the near future — and it's a current, hot topic within the crypto industry."

### INTRO — Leeza  `0:31–0:49`
"Hi everyone, welcome to today's session. We have Shubham Gupta — head of the blockchain department at Antier, and our post-quantum engineer at InstaNodes. Hi Shubham, welcome to the session."
**Shubham:** "Hi Leeza." — **Leeza:** "Hope you're doing well." — **Shubham:** "I'm doing good, how are you?"

---

### Q1 — Leeza  `0:52`
"There's a lot of buzz around post-quantum. What are your thoughts on post-quantum computing — why is everyone in the crypto industry talking about it?"

**Shubham `1:02`:** "Post-quantum, briefly, is a high-level maths problem — as you said in your intro, every cryptography is a maths problem. The cryptographies currently in place in banking and crypto are those maths problems. With current mathematics and infrastructure, it would take around a thousand years to break any cryptography — for the banking world, the crypto world, crypto wallets, the blockchain ecosystem, validators, delegators, everyone. For the crypto world, it is right now the time to move to the post-quantum world."
**Leeza:** "So you're saying we need a step beyond blockchain — add another layer, the quantum layer. The world is moving towards AI, but we need to introduce quantum computing too."

### Q2 — Leeza  `2:28`
"There's a saying that quantum computing is going to impact the real system. Is it the real thing, or just a word out there?"

**Shubham `2:40`:** "No, it's the real thing right now. If we go to Google's and Microsoft's reports — Google has already built around 100 physical qubits in their last report. Microsoft is working on it too. Every big player is already moving towards a post-quantum world. It's not the current threat, but it's going to happen in the near future."
**Leeza:** "So will it impact the way AI is impacting now, or be a smooth transition?"
**Shubham `3:11`:** "This is the AI era. After this, we have the quantum era. Quantum will make everything lightning fast — things that take a minute will be within milliseconds. Just like people now use ChatGPT instead of Googling, it'll be an easier transition to quantum. I think that's a positive change."

### Q3 — Leeza  `4:05`
"Is it only Bitcoin that's exposed to quantum computing, or other areas too?"

**Shubham `4:15`:** "It's not only Bitcoin. If I go a little technical — Bitcoin uses the secp256k1 [ASR: 'SEP26K1'] curve. That curve takes hundreds or thousands of years to break any Bitcoin private key. But with post-quantum algorithms, that'll be within days or minutes. Every industry uses cryptography similar to it. Ethereum also uses the same secp256k1 curve, Solana uses it, and every L2 — Arbitrum, Base — uses the same cryptography. So every wallet in the market is vulnerable. And there's a term in post-quantum: **save now, decrypt later.** If we move to post-quantum in the near future but keep the same private keys, they can be decrypted later if you're not on post-quantum-safe algorithms."

### Q4 — Leeza  `5:40`
"In your thoughts, is the industry doing anything about it?"

**Shubham `5:48`:** "Yes, the industry is moving. Globally — not just blockchain — NIST (National Institute of Standards and Technology) has issued algorithms: SLH-DSA and ML-DSA. These are post-quantum-safe. They're in early phases — more development and testing is needed — but they're there, and the market is already using them. Many blockchains are moving: Ethereum has an agenda to be fully post-quantum resistant by 2030, so no quantum attack on Ethereum after 2030. Avalanche is moving too. There's BIP-361 proposed on Bitcoin for this post-quantum threat. Everyone is moving towards post-quantum security."

### Q5 — Leeza  `7:01`
"How prepared are you for the shift? Will it be quick, or take its own pace?"

**Shubham `7:10`:** "I wouldn't say quick or slow — it's about how you do it. For us, we're analyzing every system where there can be a break after the post-quantum world. Everyone needs to identify where their system is vulnerable and change it — plan what to change, which algorithms to use, whether to develop our own or use NIST-approved ones. For InstaNodes, we've built post-quantum-secure signatures for Ethereum using smart contracts / smart accounts — ERC-4337 [ASR: 'ERC4331']. InstaNodes has taken the initial steps."

### Q6 — Leeza  `8:26`
"What does building for the quantum world actually involve?"

**Shubham `8:32`:** "Say you have a crypto wallet — it has private keys and public keys. What we need to secure is the private keys. We need to identify how to move those private keys to post-quantum algorithms. That has to happen at the chain level — if your wallet supports Ethereum, Ethereum needs that post-quantum algorithm securing your funds when the quantum world is real. We need to identify every place that can be threatened. Google has already built physical and logical qubits — to break a Bitcoin or Ethereum address it'll take around 1,000 logical qubits. Everyone's moving towards that."

### Q7 — Leeza  `9:57`
"There's a term — hybrid. Why not just switch to the new algorithm? Why hybrid right now?"

**Shubham `10:04`:** "That's a really good question. The current post-quantum algorithms are really new — no one knows how they'll impact the system. So the current approach is hybrid: in the near future, when we have a real testing environment, we'll decide which algorithm is best for us. Right now there's no real testing environment, so everyone's moving to hybrid — so they'll know how it behaves when post-quantum is really live."

### Q8 — Leeza  `11:02`
"Can other projects take learnings from this for their own projects when it comes to quantum?"

**Shubham `11:14`:** "Definitely. What everyone needs to do right now is be educated. Post-quantum isn't now, but it's a reality in the near future that will impact every ecosystem in the market."

### Q9 — Leeza  `11:44`
"Is there a mantra or roadmap they need to follow — or just be aware — for a smoother transition to quantum?"

**Shubham `11:58`:** "That's the mantra I mentioned: know your system completely, in and out. If you're using RSA or any cryptography algorithm, know its vulnerabilities — is it something we need to change, or will it be less impactful. You need to know your system in and out to be really prepared. [On Shor's algorithm — it can break signatures. (ASR garbled here.)]"

### Q10 — Leeza  `12:44`
"If Q-day is years away, why should any project start acting today?"

**Shubham `12:53`:** "Yes, Q-day is years away — but not that far, with the advancement of AI and researchers. If I predict, the quantum world could be within 10 years. Why we need to move now is that same threat: save now, decrypt later. An attacker who wants to drain your money will save your public data now; that can be decrypted with post-quantum within seconds once it's here. So we need to move now to be secure later."

### Q11 (close) — Leeza  `13:48`
"Last question — what do you think founders need to do this week?"

**Shubham `13:55`:** "Founders need to understand their complete ecosystem — where they use cryptography, how everything happens. They need to know whether they're moving anything to post-quantum cryptography — that's the right thing to do. Many systems use cryptography but aren't that vulnerable to the post-quantum world — they can still be a victim. Founders need to know they're doing the right thing for their current ecosystem."

### CLOSE — Leeza  `14:35`
"Thank you, Shubham, thank you for today. Hope everyone had an insightful session on what quantum and post-quantum is. If you want to know more, we'll have more sessions around it — stay in touch with us. Thank you for today."
**Shubham:** "Thank you."
