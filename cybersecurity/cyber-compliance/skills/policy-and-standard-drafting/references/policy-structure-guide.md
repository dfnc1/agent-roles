# Auditable Policy Structure Guide

## Document Hierarchy

1. **Policy**: Concise (1–3 pages), stable management mandate (e.g., *Access Control Policy*, *Cryptographic Policy*, *Vulnerability Management Policy*).
2. **Standard**: Concrete, verifiable technical baselines (e.g., *Argon2id password hashing*, *14-day critical patch SLA*, *90-day quarterly IAM review*).
3. **Procedure / Runbook**: Step-by-step operational execution linked to team tooling.

## Mandatory Policy Sections

1. **Document Control Table**: ID, Version, Owner, Approver, Effective Date, Next Review Date, Related Frameworks.
2. **Purpose & Scope**: Exactly who and what is covered (plus explicit exclusions).
3. **Mandatory Statements (`MUST` / `MUST NOT`)**: Numbered, verifiable clauses (`POL-AC-01`, `POL-AC-02`, ...).
4. **Roles & Responsibilities**: Accountable owner vs. implementing teams (`cyber-implementer`) vs. independent verifier (`cyber-auditor`).
5. **Exceptions & Deviations**: Time-boxed approval process with compensating controls and expiry.
6. **Compliance Verification & Enforcement**: Exact evidence artifacts collected to demonstrate adherence.
