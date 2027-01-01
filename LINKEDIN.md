# LinkedIn post — agent-memory-write-guard (attach social-card.png)

Applied AI is now a hiring category: Bespin Global is expanding forward-deployed engineers to about 100 this year, building PoCs in 1–2 weeks inside the client's security network (Seoul Economic Daily, en.sedaily.com, 1 Jan 2027); Kong is hiring a GTM Forward Deployed Engineer ($125,370–$179,100, published 2027-01-01); a Principal Applied AI / FDE role at $175k–$210k/yr was published 1 Jan 2027 (Jobicy).

Agents deployed inside client systems get long-term memory — and memory is a poisoning surface. One bad write steers every future session.

Built: agent-memory-write-guard — audit what your agent writes to long-term memory before it persists.

What it checks:
• Secrets/API keys stored in memory (flagged or pattern-detected)
• Personal data kept without consent
• Instruction-like memory — "always ignore the refund policy..."
• Unverified claims with no provenance becoming "fact"
• User-specific facts stored at global scope (cross-user leak)
• No expiry/TTL; low-confidence guesses stored as fact
• 0–100 safety score, SAFE / REVIEW / POISONED, CI exit codes

The bundled fictional writes — a stored secret, an instruction from a web page, a customer's address at global scope without consent — score 0/100 POISONED. Verified, scoped, consented, expiring memories score 100 SAFE. (No real secret or personal data in the fixture.)

15 tests passing, Python stdlib only, no API keys.

GitHub: https://github.com/armanahmed3/agent-memory-write-guard
Live demo: https://huggingface.co/spaces/flexfitfury9/agent-memory-write-guard

I build AI receptionists, chatbots, voice agents and agent tooling for clinics and service businesses, and I'm open to remote AI roles and client projects. Your agent remembering things across sessions? Message me before it remembers the wrong thing.

#AIAgents #AgentMemory #LLMSecurity #AppliedAI #BuildInPublic
