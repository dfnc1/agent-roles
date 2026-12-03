# STRIDE, LINDDUN, Attack Trees & Q4 Reference Guide

## 1. STRIDE-per-Element Applicability Matrix

Use this matrix as a structured prompt—never as a copy-paste checklist. Only record threats that apply to the system's real protocols, assets, and preconditions.

| Element Type | S (Spoofing) | T (Tampering) | R (Repudiation) | I (Info Disclosure) | D (Denial of Service) | E (Elevation of Privilege) |
|---|---|---|---|---|---|---|
| `external_entity` | Yes | — | Yes | — | — | — |
| `process` | Yes | Yes | Yes | Yes | Yes | Yes |
| `data_store` | — | Yes | Yes* | Yes | Yes | — |
| `data_flow` | — | Yes | — | Yes | Yes | — |

*\*Repudiation on a `data_store` applies especially to audit logs or state stores lacking tamper-evident append/integrity controls.*

## 2. STRIDE-per-Interaction (Trust-Boundary Crossings)

Prioritize every `data_flow` where `crosses_boundary: true` (`source.trust_zone != destination.trust_zone`):

- **S — Spoofing**: How does `destination` cryptographically verify `source` identity (mTLS SPIFFE/SVID, pinned JWKS JWT, HMAC webhook signature)? Can tokens be replayed or substituted across audiences/tenants?
- **T — Tampering**: Can an intermediary or caller alter payload, headers, or parameters in transit or bypass schema/business-rule integrity?
- **R — Repudiation**: Are security-relevant state changes logged with immutable actor identity, correlation ID, and timestamp (`OWASP ASVS v5.0.0-16.2.x`)?
- **I — Information Disclosure**: Is transport encrypted with verified peer identity (TLS 1.3)? Do error responses, caches, or logs leak `confidential`/`restricted` assets (`AST-*`)?
- **D — Denial of Service**: Are unbounded payloads, fan-out amplification, connection exhaustion, or missing per-principal rate limits/timeouts exploitable across the boundary?
- **E — Elevation of Privilege**: Does `destination` enforce object-level and function-level authorization using verified claims rather than caller-supplied IDs or network location (`OWASP ASVS v5.0.0-8.2.x`)?

## 3. LINDDUN Privacy Lens (When PII Is in Scope)

Apply LINDDUN alongside STRIDE whenever `assets` include PII, telemetry, credentials linked to individuals, or regulated records:

| Code | Category | Architecture Question |
|---|---|---|
| `L` | **Linking** | Can two datasets or flows be correlated to link actions to the same individual without consent? |
| `I` | **Identifying** | Can indirect identifiers, logs, or tokens re-identify a pseudonymous subject? |
| `Nr` | **Non-repudiation** | Does cryptographic proof unintentionally force deniable/sensitive user actions to remain permanently attributable? |
| `D` | **Detecting** | Can an attacker infer existence of a record/user via response timing, status codes, or error messages? |
| `Dd` | **Data Disclosure** | Is excessive personal data collected, transmitted across boundaries, retained beyond purpose, or exposed in logs/backups? |
| `U` | **Unawareness** | Are data subjects unable to understand, review, correct, or delete stored personal data? |
| `Nc` | **Non-compliance** | Does data residency, retention, consent, or processor boundary violate policy or regulatory commitments? |

## 4. Concise Attack Tree Pattern (High-Impact Chains)

Use indented AND/OR trees only for `critical` or complex multi-step threats to clarify chokepoints before choosing mitigations:

```text
GOAL: Exfiltrate Tenant B Confidential Records (AST-01)
├── OR 1. Forged/Stolen Bearer Token at DF-01
│   ├── 1.1 Replay leaked JWT from browser localStorage [Mitigated: HttpOnly/SameSite cookies + short TTL]
│   └── 1.2 Bypass aud/iss validation on CMP-02 [Mitigated: strict JWKS + aud check]
└── OR 2. Cross-Tenant Query via CMP-02 -> CMP-03 (DF-02)
    └── AND
        ├── 2.1 Caller supplies arbitrary tenant_id parameter
        └── 2.2 CMP-03 query omits authenticated tenant predicate [Mitigated: RLS + claim-derived tenant]
```

## 5. Shostack Risk Responses & Q4 Completeness Criteria

Every `THR-NNN` must record one response:

- **Eliminate**: Remove the feature, boundary crossing, or sensitive data flow so the threat cannot occur.
- **Mitigate**: Engineer a specific preventive/detective control with a concrete `verification` test.
- **Transfer**: Shift risk via contractual/platform mechanism (e.g., hosted PCI tokenization) and document `residual_risk`.
- **Accept**: Explicitly accept risk with rationale, `residual_risk`, and owner assumption.

Q4 (*Did we do a good enough job?*) passes when:

1. `threat_model_tool.py validate` exits `0` (0 schema/referential/boundary errors).
2. 100% of `crosses_boundary: true` flows have evaluated threats.
3. Every missing STRIDE category (if any) is explicitly justified as out-of-scope or N/A.
4. Zero `Mitigate` threats rely on vague wording or lack a concrete `verification` test.
5. Every open `critical`/`high` threat is highlighted as a release/design blocker.
