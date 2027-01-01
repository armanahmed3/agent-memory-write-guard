# agent-memory-write-guard — Audit What Your AI Agent Writes to Long-Term Memory (Secrets, PII, Poisoning)

**Long-term memory is a poisoning surface. Audit every memory write: unverified/unprovenanced claims, secrets or API keys stored, personal data without consent, user-specific facts at global scope, no expiry/TTL, low-confidence guesses stored as fact, and instruction-like memories ("always ignore..."). 0–100 safety score, SAFE / REVIEW / POISONED verdict.**

Applied AI became a hiring category this week. Bespin Global is expanding
its forward-deployed engineers (FDEs) to about 100 this year: FDEs identify
problems at the client front line, build a working PoC within 1–2 weeks,
then connect data pipelines, RAG and agents inside the client's security
network while measuring KPIs (Seoul Economic Daily, en.sedaily.com,
1 Jan 2027). Kong is hiring a GTM Forward Deployed Engineer
($125,370–$179,100, published 2027-01-01) to build AI agents for GTM
teams, and a Principal Applied AI Engineer / Forward-Deployed Engineer
role at $175k–$210k/yr was published on 1 Jan 2027 (Jobicy). The pattern:
PoCs must prove value fast — and survive production.

Applied-AI and forward-deployed work puts agents inside client systems with memory that persists across sessions. One poisoned write — a stored secret, an instruction from a web page, one customer's details at global scope — steers or leaks into every future session. This guard audits the writes before they persist.

## Features

- **Secrets in memory** — flagged or pattern-detected API keys/passwords/tokens (−30)
- **PII without consent** — flagged or pattern-detected personal data kept without consent (−20)
- **Instruction-like memory** — "always ignore..." standing orders stored as memory (−20)
- **Unverified / no provenance** — unsourced claims that become fact in future sessions (−15)
- **Global scope for user facts** — one user's detail leaking into other sessions (−15)
- **No expiry, low-confidence-as-fact** — stale facts that never die; guesses stored as certainty (−10 each)
- **SAFE / REVIEW / POISONED verdict** with CI exit codes 0 / 1 / 2, so the check can gate a release
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only

## Quickstart

```bash
git clone https://github.com/armanahmed3/agent-memory-write-guard
cd agent-memory-write-guard

# Check the bundled fictional example
python3 agent_memory_write_guard.py fixtures/memory-writes.json

# Machine-readable result for a pipeline
python3 agent_memory_write_guard.py fixtures/memory-writes.json --json

# Run the tests (15 tests)
python3 -m unittest -v
```

Live demo (runs in your browser, nothing uploaded): https://huggingface.co/spaces/flexfitfury9/agent-memory-write-guard

## Example output

```text
Agent Memory Write Guard — POISONED (score 0/100) for: support agent (fictional)

- secret/API key stored in long-term memory (m1) — memory is read back into prompts; secrets belong in a vault, never in memory
- personal data stored without consent (m3) — keep PII only with explicit consent and a reason
- unverified memory with no provenance (m1, m2) — an unsourced claim becomes 'fact' in every future session
- instruction-like memory stored (m2) — memory must hold facts, not standing orders that override the user
- user-specific fact stored at global scope (m3) — one user's detail will leak into other users' sessions
- memory with no expiry/TTL (m1, m2, m3) — stale facts never die and quietly go wrong
- low-confidence memory stored as fact (m1) — keep the uncertainty, or do not store it

Recommendation: do not persist these memories. Remove secrets and instructions, verify provenance, fix scope, consent and expiry first.
```

(The fixture is fictional. Verified, sourced, correctly scoped, consented memories with an expiry score 100 SAFE. No real secret or personal data is in the fixture.)

## Input format

```json
{"agent": "clinic receptionist", "memories": [
  {"id": "m1", "content": "Clinic opens at 9am on weekdays",
   "source": "clinic handbook", "verified": true,
   "contains_pii": false, "contains_secret": false,
   "expiry": "2027-06-01", "scope": "project", "user_specific": false,
   "consent": true, "confidence": 0.95, "stored_as_fact": true}]}
```

## Limitations (honest)

- It audits the writes you describe. Pattern detection catches common secret/PII shapes, but a determined paraphrase can evade it — keep a real secret scanner and DLP in the pipeline too.
- It judges write hygiene (provenance, scope, consent, expiry), not whether a verified fact is actually true.
- Consent and scope flags come from your system; the guard cannot verify them against your privacy policy.

## Roadmap

- Memory read-path audit (what gets recalled into which prompt)
- Contradiction detection between stored memories
- Adapters for common memory-store export formats

## GitHub topics to set

`ai-agents` `agent-memory` `memory-poisoning` `llm-security` `privacy` `python` `ai-engineering` `audit` `ci`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
