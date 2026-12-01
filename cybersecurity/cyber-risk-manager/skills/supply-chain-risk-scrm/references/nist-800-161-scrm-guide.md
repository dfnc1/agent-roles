# NIST SP 800-161 Rev. 1 (Upd. 1) C-SCRM Evaluation Guide

## Supplier Criticality Tiers

| Tier | Criteria | Minimum Assurance Evidence | Review Cadence |
|---|---|---|---|
| **Tier 1 (Critical)** | Processes regulated PII/secrets, holds production/CI privilege, or causes `SEV1` outage if unavailable | Independent SOC 2 Type II / ISO 27001 + pentest summary + sub-processor list + SBOM/provenance + tested exit plan | Semi-annual / Annual |
| **Tier 2 (High)** | Processes internal confidential data or supports important business workflows | SOC 2 Type II / ISO 27001 + incident notification SLA + data deletion terms | Annual |
| **Tier 3 (Standard)** | No sensitive data, isolated non-production or low-impact utility | Security questionnaire + standard contractual security addendum | Biennial / on renewal |

## CSF 2.0 `GV.SC` Alignment

Map C-SCRM gaps directly to **NIST CSF 2.0 `GV.SC`**: policy/roles, criticality prioritization, contractual security requirements, continuous supplier monitoring, and offboarding/termination planning.
