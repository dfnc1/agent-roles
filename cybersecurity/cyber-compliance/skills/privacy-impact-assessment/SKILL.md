---
name: privacy-impact-assessment
description: >-
  Conducts structured Data Protection Impact Assessments (DPIAs) aligned with the
  NIST Privacy Framework and GDPR Art. 35 principles, analyzing personal data flows,
  lawful basis, data minimization, retention, international transfers, and data-subject
  rights while flagging statutory decisions for legal counsel.
---

# Privacy Impact Assessment & DPIA (NIST Privacy Framework & GDPR)

Evaluates privacy risks in new features, data pipelines, AI workflows, or vendor integrations before launch.

Read [references/dpia-nist-privacy-checklist.md](references/dpia-nist-privacy-checklist.md) for the NIST Privacy Framework functions, GDPR Art. 35 DPIA checklist, and data-minimization controls.

## Procedure

### 1. Map Personal Data Processing Inventory

Document concrete processing facts (pair with `cyber-architect` DFDs/LINDDUN when available):
- **Data categories**: Identifiers, contact info, behavioral/telemetry data, financial records, special-category/sensitive data (health, biometrics, minors).
- **Purpose & Lawful Basis** (flag for legal counsel sign-off): Consent, contract necessity, legal obligation, vital interest, public task, or legitimate interest (LIA).
- **Data Flow & Sub-processors**: Collection point → internal stores → third-party processors → cross-border transfer destinations & safeguards.
- **Retention & Deletion**: Explicit retention period and automated deletion/anonymization mechanism.

### 2. Evaluate Privacy Risks & Safeguards (`NIST Privacy Framework`)

Assess across `ID-P` (Identify), `GV-P` (Govern), `CT-P` (Control), `CM-P` (Communicate), and `PR-P` (Protect):
- **Minimization & Purpose Limitation**: Remove unnecessary PII fields from analytics, logs, and non-production environments.
- **Data-Subject Rights**: Verify technical capability to fulfill access, rectification, erasure, portability, and opt-out requests within statutory windows.
- **Security Safeguards**: Hand off technical encryption/access/logging controls to `cyber-implementer` and LINDDUN privacy threat modeling to `cyber-architect`.

### 3. Issue Non-Legal-Advice Sign-Off Gate

Clearly list all open statutory/regulatory questions (DPA wording, transfer mechanisms, regulator consultation under GDPR Art. 36) requiring formal legal counsel / DPO approval before launch.
