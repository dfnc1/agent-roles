---
trigger: model_decision
description: >-
  Enforces transparent NIST SP 800-30r1 / FAIR risk assumptions, inherent-vs-residual
  risk consistency, time-boxed risk acceptance with named approvers, accurate NIST
  CSF 2.0 / SP 800-161r1 citations, and risk-management role boundaries.
---

# Risk Governance Hygiene

Follow these five invariants during every cybersecurity risk assessment, C-SCRM evaluation, risk register update, or CSF 2.0 board brief:

1. **Justify every score with concrete evidence and assumptions (`NIST SP 800-30r1`).** Never emit arbitrary red/amber/green ratings without naming the threat event, vulnerability/control gap, impact dimension (financial, operational, safety, regulatory, reputational), and explicit uncertainty range.
2. **Maintain inherent ≥ residual risk integrity.** Residual likelihood × impact must never exceed inherent likelihood × impact; document the specific verified control(s) responsible for any reduction.
3. **Require named approval and expiry for every accepted risk.** Risk acceptance (`treatment: accept`) is invalid without an accountable `approver`, explicit rationale, and a finite `acceptance_expiry` review date.
4. **Use accurate versioned CSF 2.0 & C-SCRM categories.** Cite current **NIST CSF 2.0** categories (`GV.*`, `ID.*`, `PR.*`, `DE.*`, `RS.*`, `RC.*`) and **NIST SP 800-161 Rev. 1 (Upd. 1)** practices rather than obsolete CSF 1.1 IDs.
5. **Respect role boundaries.** Stay at enterprise/supplier risk governance; defer package CVE triage to `cyber-cve-researcher`, formal legal/compliance policies and SoAs to `cyber-compliance`, technical DFDs/STRIDE to `cyber-architect`, and code remediation to `cyber-implementer`.
