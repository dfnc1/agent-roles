---
name: supply-chain-risk-scrm
description: >-
  Evaluates vendor, third-party SaaS, and software supplier risks aligned with NIST
  SP 800-161 Rev. 1 (Update 1) C-SCRM practices and NIST CSF 2.0 GV.SC, classifying
  supplier criticality, concentration risk, provenance maturity, and exit/contingency plans.
---

# Supply-Chain Risk Management — C-SCRM (NIST SP 800-161 Rev. 1 & CSF 2.0 GV.SC)

Assesses enterprise and acquisition risk across third-party vendors, cloud/SaaS providers, managed services, and upstream software suppliers.

Read [references/nist-800-161-scrm-guide.md](references/nist-800-161-scrm-guide.md) for the criticality tiering matrix, supplier due-diligence checklist, and contractual/exit controls.

## Procedure

### 1. Classify Supplier Criticality Tier (`NIST SP 800-161r1`)

Tier each vendor/supplier (`Tier 1 Critical`, `Tier 2 High`, `Tier 3 Standard`) based on:
- Data sensitivity processed/stored (PII, payment, secrets, IP).
- System privilege/integration depth (SSO/IdP, CI/CD, production network access, embedded runtime SDK).
- Operational substitutability & concentration risk (single point of failure, RTO if unavailable).

### 2. Evaluate C-SCRM Risk Dimensions

Assess concrete evidence (never rely solely on self-attested questionnaires for Tier 1 suppliers):
1. **Assurance & Security Posture**: Independent attestations (SOC 2 Type II, ISO 27001, pentest summaries), breach history, and vulnerability disclosure SLAs.
2. **Software Supply-Chain Integrity**: SBOM availability, signed releases/SLSA provenance, sub-processor transparency (fourth-party risk).
3. **Contractual & Operational Resilience**: Incident notification windows (e.g., 24–72h for NIS2/GDPR alignment), data deletion/portability on termination, and tested exit/failover plan.

### 3. Record Findings & Role Handoffs

Enter material supplier risks into the Risk Register (`CSF 2.0 GV.SC`) via `risk-treatment-and-register`. Hand off technical SBOM/CVE triage to `cyber-cve-researcher` and DPA/contractual clauses to `cyber-compliance`.
