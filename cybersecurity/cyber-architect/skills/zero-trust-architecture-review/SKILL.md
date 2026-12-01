---
name: zero-trust-architecture-review
description: >-
  Evaluates system architectures against NIST SP 800-207 Zero Trust tenets (PE/PA/PEP
  separation and implicit trust zone minimization) and NIST SP 800-160 Vol. 1 Rev. 1
  SecDOP design priority (eliminate, alter, engineer controls).
---

# Zero Trust & Systems Security Engineering Review

Evaluates a proposed or existing architecture against **NIST SP 800-207** (*Zero Trust Architecture*) and **NIST SP 800-160 Vol. 1 Rev. 1** (*Engineering Trustworthy Secure Systems*) to shrink implicit trust zones and prioritize structural risk elimination over bolt-on controls.

Read [references/zta-secdop-checklist.md](references/zta-secdop-checklist.md) for the full 7-tenet rubric, logical component mapping (PE/PA/PEP), and SecDOP decision ladder.

## When to Use

- Reviewing network segmentation, service-to-service authentication, identity planes, admin access, or multi-tenant isolation.
- Hardening a Q1 DFD before finalizing Q3 Security ADRs.

## Procedure

### 1. Map Logical Zero Trust Components (NIST SP 800-207)

Using the Q1 Decomposition Ledger (`TZ-*`, `CMP-*`, `DF-*`), identify where the architecture places:

- **Policy Engine (PE)**: Decides whether a subject/workload may access a specific resource based on policy and telemetry.
- **Policy Administrator (PA)**: Establishes or terminates the communication path and issues session-scoped credentials/tokens.
- **Policy Enforcement Point (PEP)**: Enables, monitors, and terminates every connection between subject and resource without bypass paths.
- **Control Plane vs. Data Plane**: Verify management/policy traffic is isolated from application data flows.
- **Implicit Trust Zone**: Identify the smallest boundary within which traffic is trusted without re-authentication; flag flat VPCs, shared DB credentials, or trusted internal subnets where lateral movement is unchecked.

### 2. Score Against the 7 NIST SP 800-207 Tenets

Evaluate each tenet (Tenets 1–7 in [references/zta-secdop-checklist.md](references/zta-secdop-checklist.md)) as `Aligned`, `Partial`, `Gap`, or `Not Assessed (Operational)` with concrete evidence referencing `CMP-*`, `DF-*`, and `TZ-*` IDs.

### 3. Apply NIST SP 800-160 Vol. 1 Rev. 1 SecDOP Priority

For every architectural gap or high-severity threat, evaluate design options in strict priority order before prescribing operational controls:

1. **Eliminate**: Remove the unnecessary interface, stored secret, ambient privilege, or trust-boundary crossing entirely.
2. **Alter**: Restructure the architecture to reduce exposure or blast radius (e.g., split admin/tenant planes, introduce micro-segmented PEPs, replace static secrets with short-lived workload identity/SPIFFE, isolate untrusted parsers in sandboxes).
3. **Engineer Controls**: Where elimination or alteration is infeasible, specify layered preventive, detective, and resilient controls with fail-closed behavior and verifiable acceptance tests.

## Output Format

1. **ZTA Logical Plane Mapping**: Table mapping `PE`, `PA`, `PEP`, Control Plane, Data Plane, and Implicit Trust Zone to concrete `CMP-*` / `TZ-*` IDs.
2. **7-Tenet Assessment Table**: `Tenet | Status | DFD Evidence (CMP/DF/TZ) | Architectural Gap | SecDOP Recommendation (Eliminate / Alter / Engineer)`.
3. **Top Structural Refactors**: Prioritized list of highest-leverage design changes ready to become MADR 4.0.0 Security ADRs via `security-adr-requirements`.

## Scope Boundary

- Stay at architecture and trust-boundary design level; never edit production source code or IaC directly.
- Defer live IaC/Kubernetes/Dockerfile hardening audits to `cyber-auditor` and dependency CVEs to `cyber-cve-researcher`.
