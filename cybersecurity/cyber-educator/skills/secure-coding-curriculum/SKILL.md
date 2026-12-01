---
name: secure-coding-curriculum
description: >-
  Creates practical, hands-on defensive secure-coding workshops and synthetic
  code-review labs for developers grounded in OWASP Top 10 Proactive Controls 2024
  and NIST SSDF PW.5 without exposing production secrets or weaponized exploit material.
---

# Defensive Secure-Coding Curriculum & Labs (OWASP Proactive Controls 2024)

Equips software engineers to spot vulnerability root causes during PR reviews and write structural defenses by default.

Read [references/owasp-dev-workshop-guide.md](references/owasp-dev-workshop-guide.md) for the workshop blueprint, synthetic lab design rules, and PR-review checklist exercises.

## Procedure

### 1. Select High-Frequency Engineering Topics

Prioritize topics that reflect real team stacks and recurring findings from `cyber-auditor` / `cyber-implementer`:
- `C1` Access Control (multi-tenant BOLA/IDOR, default-deny guards)
- `C2` Cryptography & Secret Injection (Argon2id, AEAD, zero hardcoded secrets)
- `C3` Parameterized Queries, Path Canonicalization & Context-Aware Encoding
- `C5`/`C8`/`C9` Secure Defaults, HTTP Headers, and Safe Structured Logging
- `C10` SSRF Defenses & Outbound URL Allowlisting

### 2. Design Safe Synthetic Labs (Defensive-First)

Every workshop lab MUST include:
1. **Synthetic Toy Snippet** (completely fictional app, zero real customer/company secrets or production code).
2. **Conceptual Root-Cause Walkthrough** (why the anti-pattern breaks trust boundaries—no weaponized exploit payloads).
3. **Guided Remediation Exercise** (write the structural fix + paired positive/negative unit test).
4. **Clear Grading Rubric** (verifying root-cause elimination, zero band-aid regexes, and passing tests).
