# MADR 4.0.0 Security ADR Template & OWASP ASVS 5.0.0 Chapter Map

## 1. MADR 4.0.0 Security ADR Template

```markdown
---
status: proposed # proposed | accepted | rejected | deprecated | superseded by ADR-SEC-NNN
date: YYYY-MM-DD
decision-makers: [Security Architect, Tech Lead]
threats-addressed: [THR-001, THR-002]
risk-response: Mitigate # Mitigate | Eliminate | Transfer | Accept
asvs-level: L2 # L1 | L2 | L3
standards:
  - OWASP ASVS v5.0.0-8.2.1
  - OWASP ASVS v5.0.0-15.1.1
  - NIST SP 800-207 Tenet 6
  - NIST SP 800-218 SSDF PW.1.2
---

# ADR-SEC-NNN: <Short Imperative Decision Title>

## Context and Problem Statement

State the architectural context, the affected DFD elements (`TZ-*`, `CMP-*`, `DF-*`, `AST-*`), and the concrete threats (`THR-*`) driving this decision.

## Decision Drivers

- Security and privacy drivers (e.g., eliminate cross-tenant data disclosure on `DF-02`, satisfy `OWASP ASVS v5.0.0` Level 2).
- SecDOP priority (NIST SP 800-160 Vol. 1 Rev. 1): prefer eliminating or altering trust boundaries before adding operational controls.
- Operational constraints (latency budget, key rotation, failure mode).

## Considered Options

1. **Option 1 — <Eliminate / Alter / Chosen Design>**
2. **Option 2 — <Alternative Design>**
3. **Option 3 — <Status Quo / Baseline>**

## Decision Outcome

Chosen option: **Option 1**, because <concise justification linking threats, SecDOP priority, and drivers>.

### Consequences

- **Good**, because <concrete risk reduction and enforcement clarity>.
- **Bad**, because <trade-off, migration cost, or operational overhead>.
- **Residual Risk**: <explicit remaining exposure after implementing this decision, plus compensating detection or owner assumption>.

### Confirmation

Define concrete, repeatable verification criteria (NIST SP 800-218 SSDF `PW.1.2` / `PW.2.1`):

- **Design check**: <DFD / threat model invariant verified by `threat_model_tool.py validate`>.
- **Automated test**: <negative integration or policy test proving fail-closed enforcement, e.g., cross-tenant request returns HTTP 403>.
- **Operational telemetry**: <structured log/metric emitted on denial without leaking sensitive payloads>.

## Pros and Cons of the Options

### Option 1 — <Title>
- Good, because ...
- Bad, because ...

### Option 2 — <Title>
- Good, because ...
- Bad, because ...

## More Information

- Threat model ledger: `<path/to/threat-model.json>`
- Related ADRs / RFCs: ...
```

## 2. Verified OWASP ASVS 5.0.0 Chapter Map

Use exact `OWASP ASVS v5.0.0-X.Y.Z` references. In ASVS 5.0.0, legacy v4.0 `V1 Architecture, Design and Threat Modeling` was replaced by **V15 (Secure Coding and Architecture)** plus chapter-specific **`.1` documentation/architecture sections**—never cite v4.0 `V1.x` architecture numbers under a `v5.0.0` label.

| Chapter | OWASP ASVS 5.0.0 Topic | Typical Architecture / Design Scope |
|---|---|---|
| **V1** | Encoding and Sanitization | Context-aware output encoding, injection prevention, parser boundaries |
| **V2** | Validation and Business Logic | Schema validation, anti-automation, workflow/state-machine integrity |
| **V3** | Web Frontend Security | CSP, CORS, CSRF defense, framing, browser storage boundaries |
| **V4** | API and Web Service | API schema enforcement, GraphQL/REST/gRPC boundaries, content types |
| **V5** | File Handling | Upload isolation, storage separation, content validation, path safety |
| **V6** | Authentication | Credential lifecycle, MFA, phishing-resistant auth (`V6.1` docs/design) |
| **V7** | Session Management | Session binding, timeouts, revocation, cookie attributes (`V7.1`) |
| **V8** | Authorization | Deny-by-default PEP, object/tenant/function-level authorization (`V8.1`) |
| **V9** | Self-contained Tokens | JWT/PASETO signature validation, `iss`/`aud`/`exp` claims, key pinning |
| **V10** | OAuth and OIDC | Grant selection, PKCE, redirect URI validation, token audience scoping |
| **V11** | Cryptography | Approved algorithms, AEAD, key hierarchy, rotation (`V11.1`) |
| **V12** | Secure Communication | TLS 1.3, mTLS, certificate validation, egress controls (`V12.1`) |
| **V13** | Configuration | Secret storage separation, fail-closed defaults, service isolation (`V13.1`) |
| **V14** | Data Protection | Data classification (`AST-*`), minimization, retention, encryption at rest (`V14.1`) |
| **V15** | Secure Coding and Architecture | Threat modeling, trust-boundary architecture docs (`V15.1`), concurrency/safe design |
| **V16** | Security Logging and Error Handling | Tamper-evident audit events, log redaction, safe error boundaries (`V16.1`) |
| **V17** | WebRTC | Signaling authentication, TURN/STUN isolation, media encryption |

## 3. NIST SP 800-218 SSDF Traceability

- **`PW.1.1`**: Design software to meet security requirements and mitigate security risks (Q1–Q2 threat modeling).
- **`PW.1.2`**: Review software design to verify compliance with security requirements and risk information (Q3 requirements matrix & Confirmation tests).
- **`PW.2.1`**: Have a qualified independent reviewer review the software design against security requirements and risk information.
