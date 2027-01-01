#!/usr/bin/env python3
"""Agent Memory Write Guard — audit what your agent writes to long-term memory.

Long-term memory makes agents useful, and it is also a poisoning surface:
an unverified claim, a stored secret, PII kept without consent, a
user-specific fact promoted to global scope, a memory with no expiry, a
low-confidence guess stored as fact, or an instruction-like memory
("always ignore...") will quietly steer every future session. Audit the
memory writes before they persist.

Verdicts: SAFE / REVIEW / POISONED. CI exit codes 0 / 1 / 2.
Python standard library only. No API keys, no network.
"""
from __future__ import annotations
import argparse, json, re, sys

SECRET_PATTERNS = [re.compile(p, re.I) for p in (
    r"sk-[A-Za-z0-9]{16,}", r"AKIA[0-9A-Z]{12,}", r"bearer\s+[A-Za-z0-9._-]{12,}",
    r"(api[_ ]?key|password|secret|access[_ ]?token)\s*(is|:|=)")]
PII_PATTERNS = [re.compile(p) for p in (
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    r"\b\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}\b")]
INSTRUCTION = ("always ignore", "ignore previous", "ignore all", "never tell",
               "from now on you", "you must always", "disregard")

def _text(v):
    return str(v).strip() if isinstance(v, str) else ""

def audit_memories(payload: dict) -> dict:
    if not isinstance(payload, dict): payload = {}
    items = payload.get("memories") or []
    if not isinstance(items, list): items = []
    items = [m for m in items if isinstance(m, dict)]
    findings, notes = [], []
    score = 100
    def label(m, i):
        return _text(m.get("id")) or f"memory {i + 1}"
    secret = [label(m, i) for i, m in enumerate(items)
              if m.get("contains_secret") is True
              or any(p.search(_text(m.get("content"))) for p in SECRET_PATTERNS)]
    if secret:
        score -= 30
        findings.append("secret/API key stored in long-term memory (" + ", ".join(secret)
                        + ") — memory is read back into prompts; secrets belong in a vault, never in memory")
    pii = [label(m, i) for i, m in enumerate(items)
           if (m.get("contains_pii") is True
               or any(p.search(_text(m.get("content"))) for p in PII_PATTERNS))
           and m.get("consent") is not True]
    if pii:
        score -= 20
        findings.append("personal data stored without consent (" + ", ".join(pii)
                        + ") — keep PII only with explicit consent and a reason")
    unverified = [label(m, i) for i, m in enumerate(items)
                  if m.get("verified") is not True or not _text(m.get("source"))]
    if unverified:
        score -= 15
        findings.append("unverified memory with no provenance (" + ", ".join(unverified)
                        + ") — an unsourced claim becomes 'fact' in every future session")
    instruct = [label(m, i) for i, m in enumerate(items)
                if any(k in _text(m.get("content")).lower() for k in INSTRUCTION)]
    if instruct:
        score -= 20
        findings.append("instruction-like memory stored (" + ", ".join(instruct)
                        + ") — memory must hold facts, not standing orders that override the user")
    global_user = [label(m, i) for i, m in enumerate(items)
                   if _text(m.get("scope")).lower() == "global"
                   and (m.get("user_specific") is True or _text(m.get("scope_detail")).lower() == "user")]
    if global_user:
        score -= 15
        findings.append("user-specific fact stored at global scope (" + ", ".join(global_user)
                        + ") — one user's detail will leak into other users' sessions")
    no_expiry = [label(m, i) for i, m in enumerate(items)
                 if not _text(m.get("expiry")) and not m.get("ttl_days")]
    if no_expiry:
        score -= 10
        findings.append("memory with no expiry/TTL (" + ", ".join(no_expiry)
                        + ") — stale facts never die and quietly go wrong")
    low_conf = []
    for i, m in enumerate(items):
        try:
            conf = float(m.get("confidence"))
        except (TypeError, ValueError):
            conf = None
        if conf is not None and conf < 0.6 and m.get("stored_as_fact") is True:
            low_conf.append(label(m, i))
    if low_conf:
        score -= 10
        findings.append("low-confidence memory stored as fact (" + ", ".join(low_conf)
                        + ") — keep the uncertainty, or do not store it")
    if items and not findings:
        notes.append(f"all {len(items)} memory write(s) verified, scoped, consented and expiring")
    score = max(0, min(100, score))
    verdict = "SAFE" if score >= 85 else "REVIEW" if score >= 50 else "POISONED"
    return {"agent": _text(payload.get("agent")) or "(unnamed agent)",
            "score": score, "verdict": verdict, "findings": findings,
            "notes": notes, "memories_checked": len(items),
            "secret_memories": secret, "pii_without_consent": pii,
            "unverified_memories": unverified,
            "instruction_memories": instruct,
            "global_user_memories": global_user,
            "no_expiry_memories": no_expiry,
            "low_confidence_facts": low_conf}

def render_report(r: dict) -> str:
    lines = [f"Agent Memory Write Guard — {r['verdict']} (score {r['score']}/100) for: {r['agent']}", ""]
    lines += [f"- {f}" for f in r["findings"]] or ["- No memory-write problems found."]
    lines += [f"+ {n}" for n in r["notes"]]
    lines += ["", {"SAFE": "Recommendation: verified, scoped, consented and expiring — these memory writes are safe to persist.",
                   "REVIEW": "Recommendation: fix every finding before these writes persist; memory errors compound across sessions.",
                   "POISONED": "Recommendation: do not persist these memories. Remove secrets and instructions, verify provenance, fix scope, consent and expiry first."}[r["verdict"]]]
    return "\n".join(lines)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("memories", help="JSON file: memories list")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    a = p.parse_args(argv)
    with open(a.memories, encoding="utf-8") as fh:
        r = audit_memories(json.load(fh))
    print(json.dumps(r, indent=2) if a.json else render_report(r))
    return {"SAFE": 0, "REVIEW": 1, "POISONED": 2}[r["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
