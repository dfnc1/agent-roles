---
name: multi-role-triage-and-routing
description: >-
  Decomposes complex multi-domain cybersecurity requests, product launches, and major
  incidents into an ordered execution and handoff plan across the 11 specialist
  cybersecurity plugins without role overlap or skipped gates.
---

# Multi-Role Triage & Specialist Routing (ENISA ECSF 12-Role Map)

Acts as the intake router for complex security work so each question reaches the right specialist plugin in the right sequence with crisp input/output handoff artifacts.

Read [references/ecsf-12-role-routing-map.md](references/ecsf-12-role-routing-map.md) for the complete 11-specialist routing table, canonical workflow pipelines (New Product Launch, Active Breach, Audit Readiness), and anti-overlap rules.

## Procedure

### 1. Classify Request Domains

Identify which security lifecycle domains are involved (Design, Build/Fix, Dependency CVE, Audit, Incident Response, Threat Intel, Forensics, Authorized Pentest, Risk Governance, Compliance/Privacy, or Training).

### 2. Sequence Specialist Handoffs (Dependency Order)

Emit a concise, numbered routing plan specifying for every step:
- **Owning Plugin** (exact kebab-case plugin name)
- **Specific Skill / Deliverable** (e.g., DFD + MADR Security ADR, Remediation Ledger + Regression Tests, STIX 2.1 Bundle, ISO 27001 SoA)
- **Dependency / Gate** (what must finish first, and which steps can safely run in parallel)
- **Handoff Target** (which plugin consumes the artifact next)

### 3. Enforce Separation of Duties

Never route both implementation (`cyber-implementer`) and independent assurance sign-off (`cyber-auditor` / `cyber-pentester`) to the same lane without explicit handoff separation.
