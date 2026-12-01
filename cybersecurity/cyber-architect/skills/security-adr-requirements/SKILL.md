---
name: security-adr-requirements
description: >-
  Turns validated threat model decisions and Zero Trust recommendations into numbered
  MADR 4.0.0 Security Architecture Decision Records with concrete Confirmation tests
  and a Mitigations-to-Requirements Matrix mapped to OWASP ASVS 5.0.0 and NIST SP
  800-218 SSDF PW.1.2.
---

# Security ADRs & OWASP ASVS 5.0.0 Requirements (Q3)

Answers Threat Modeling Manifesto **Q3 (*What are we going to do about it?*)** by recording durable architectural decisions in **MADR 4.0.0** format and mapping every mitigation to verifiable security requirements.

Read [references/madr-security-template.md](references/madr-security-template.md) for the exact MADR 4.0.0 Security ADR template and the verified **OWASP ASVS 5.0.0** chapter map (never cite legacy ASVS 4.0 `V1.x` architecture numbers under a 5.0 label).

## Prerequisites

- Validated threats (`THR-*`) from `threat-model-stride` and/or Zero Trust findings from `zero-trust-architecture-review`.

## Procedure

### 1. Select Decisions Worth an ADR

Author a numbered Security ADR (`ADR-SEC-001`, `ADR-SEC-002`, ...) for every architecturally significant security choice:

- Identity, authentication, session, or token architecture (`V6`, `V7`, `V9`, `V10`).
- Authorization and multi-tenant isolation model (`V8`, `V15`).
- Cryptographic and key/secret management design (`V11`, `V13`, `V14`).
- Trust-boundary placement, service-to-service transport, or Zero Trust PEP design (`V12`, `NIST SP 800-207`).
- Explicit risk acceptance (`Accept`) or transfer (`Transfer`) for `high`/`critical` threats requiring sign-off.

### 2. Author Each MADR 4.0.0 Security ADR

Follow [references/madr-security-template.md](references/madr-security-template.md):

- Include explicit YAML metadata (`status`, `date`, `decision-makers`, `threats-addressed`, `risk-response`, `asvs-level`, `standards`).
- Compare at least two realistic options (including a stronger SecDOP *Eliminate/Alter* option where feasible).
- Specify **Consequences** (Good, Bad, and explicit **Residual Risk**).
- Write a concrete **`Confirmation`** section detailing how engineering or QA will verify the decision automatically or via design/integration tests (aligned with **NIST SP 800-218 SSDF `PW.1.2`** and **`PW.2.1`**). Ban vague confirmations like *"verified in code review"*.

### 3. Build the Mitigations-to-Requirements Matrix

Compile a single traceability table covering every `THR-NNN` from the threat model:

`Threat ID | Target (CMP/DF/TZ) | Shostack Response | Concrete Requirement & Enforcement Point | ADR ID | OWASP ASVS v5.0.0 / SSDF Reference | Verification Test`

Verify that:

- Every `OWASP ASVS v5.0.0-X.Y.Z` citation matches the 5.0.0 chapter structure (specifically using `V15` for Secure Coding & Architecture and chapter `.1` sections for domain architecture requirements—never v4.0 `V1.x` architecture labels).
- Every `Mitigate` row has a concrete, testable verification criterion and matches `<model.json>` cleanly (`threat_model_tool.py validate` exits `0`).

## Write Contract & Scope Boundary

- Write ADR Markdown files only when the user asks to save them (e.g., `docs/adr/ADR-SEC-001-*.md`); never edit production source code.
- Hand off implementation verification (SAST, secrets, config, NIST SP 800-53A assessment) to `cyber-auditor` + global `security-audit`, and dependency CVE remediation to `cyber-cve-researcher`.
