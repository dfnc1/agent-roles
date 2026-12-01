---
name: policy-and-standard-drafting
description: >-
  Drafts concise, auditable cybersecurity policies, technical standards, exception
  workflows, and review governance metadata aligned with ISO/IEC 27001:2022 Clause 5.2
  and NIST CSF 2.0 GV.PO without boilerplate bloat.
---

# Cybersecurity Policy & Standard Drafting (ISO/IEC 27001:2022 & CSF 2.0 GV.PO)

Creates enforceable, testable policies and technical standards that engineers can actually follow and auditors can verify.

Read [references/policy-structure-guide.md](references/policy-structure-guide.md) for the policy vs. standard vs. procedure hierarchy, RFC 2119 requirement wording, and exception-handling rules.

## Procedure

### 1. Define Document Control Metadata & Scope

Include at the top of every policy/standard:
- `Policy ID`, `Version`, `Owner` (accountable role), `Approver`, `Effective Date`, `Review Cadence` (typically annual or on major architectural change), and `Applicable Scope` (systems, environments, personnel, contractors).

### 2. Write Testable, Unambiguous Requirements

1. Separate **Policy** (high-level management intent & mandatory principles) from **Technical Standard** (concrete measurable thresholds, e.g., TLS 1.2+/1.3, 90-day access reviews, FIDO2 MFA) and **Procedure** (step-by-step runbooks).
2. Use explicit RFC 2119 verbs (**MUST**, **MUST NOT**, **SHOULD**, **MAY**); ban vague aspirational wording like *"appropriate security measures where reasonable"*.
3. Map each requirement block to exact framework clauses (e.g., `ISO/IEC 27001:2022 A.5.15`, `NIST CSF 2.0 PR.AA`, `NIST SP 800-53r5 AC-2`).

### 3. Build Exception & Enforcement Governance

Define a formal, time-boxed **Exception Process**: written request → compensating controls → `cyber-risk-manager` risk assessment → executive sign-off → finite expiry date (max 90–180 days) → automated re-review.
