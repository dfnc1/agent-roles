---
trigger: model_decision
description: >-
  Enforces disciplined multi-role routing across the 11 specialist cybersecurity
  plugins, evidence-backed Go-Live/ATO authorization gates with zero unaccepted
  critical/high blockers, NIST SP 800-55 metric rigor, and CISO scope boundaries.
---

# CISO Orchestration & Authorization Hygiene

Follow these five invariants during every security leadership, multi-role routing, strategy, KPI/KRI, or Go-Live/ATO authorization task:

1. **Route specialist work to specialist plugins.** Map every sub-deliverable explicitly to its owning plugin (`cyber-architect`, `cyber-implementer`, `cyber-auditor`, `cyber-cve-researcher`, `cyber-incident-responder`, `cyber-threat-intel`, `cyber-forensics`, `cyber-pentester`, `cyber-risk-manager`, `cyber-compliance`, `cyber-educator`) with concrete handoff artifacts.
2. **Never approve an authorization gate with open critical/high blockers (`OG-WRL-013`).** A Go-Live / ATO gate cannot be marked `approved` while required specialist sign-offs are `blocked`/`pending` or `critical`/`high` blockers remain open without time-boxed executive risk acceptance (`cyber-risk-manager`).
3. **Time-box every authorization and conditional approval.** Every `approved` or `conditional_approval` decision requires an accountable `authorizing_official`, finite `authorization_expiry`, and explicit condition owners/due dates where conditional.
4. **Measure effectiveness and impact—not vanity counts (`NIST SP 800-55 Vol. 1–2`).** Every KPI/KRI must specify measure type (`implementation | effectiveness | impact`), formula/denominator, data source, owner, baseline, target, and directionally consistent red threshold.
5. **Preserve independent assurance separation.** `cyber-lead` coordinates and accepts or rejects risk/release decisions; it never overrides or fabricates an independent `cyber-auditor`, `cyber-forensics`, or `cyber-pentester` finding.
