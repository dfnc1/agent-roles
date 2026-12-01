# ENISA ECSF / NIST SP 800-53A Rev. 5 Control Assessment Template

Use this template when synthesizing source-code (`security-audit`), secrets (`secrets-hygiene-audit`), and configuration (`config-hardening-audit`) findings.

## NIST SP 800-53A Rev. 5 Determination Rubric

| Determination | Meaning | Evidence Requirement |
|---|---|---|
| **Satisfied** | Control objective met across all in-scope artifacts examined/tested. | Concrete artifact/test evidence cited; no unresolved material gap in scope. |
| **Other than Satisfied** | One or more control objectives failed or showed material weakness. | Linked canonical finding ID(s) (`AUD-NNN`) with `file:line`, config key, or commit SHA. |
| **Not Assessed (Requires Interview / Runtime)** | Control cannot be established from repository artifacts alone. | Explicit list of interview questions or runtime checks required to close the gap. |

## Standard Control Family Mapping (Reference)

| Control Area | NIST SP 800-53A Rev. 5 | OWASP ASVS 5.0.0 | OWASP Top 10:2025 / CI/CD |
|---|---|---|---|
| Access Control & Trust Boundaries | AC-3, AC-6 | `v5.0.0-8.2.*`, `v5.0.0-8.3.*` | `A01:2025`, `CICD-SEC-2` |
| Secrets & Credential Management | IA-5, SC-12, SC-28 | `v5.0.0-13.3.1`, `v5.0.0-13.3.2` | `A02:2025`, `A04:2025`, `CICD-SEC-6` |
| Secure Configuration & Container Hardening | CM-6, CM-7 | `v5.0.0-13.1.1`, `v5.0.0-13.2.*` | `A02:2025`, `CICD-SEC-7` |
| CI/CD Pipeline & Supply-Chain Integrity | SA-10, SI-7, SR-3 | `v5.0.0-13.1.*`, `v5.0.0-15.1.*` | `A03:2025`, `CICD-SEC-4`, `CICD-SEC-8` |
| Input Validation & Injection Defense | SI-10 | `v5.0.0-1.2.*`, `v5.0.0-2.2.*` | `A05:2025` |
| Cryptography & Data Protection | SC-8, SC-13, SC-28 | `v5.0.0-11.1.*`, `v5.0.0-12.1.*` | `A04:2025` |
| Logging, Auditability & Redaction | AU-2, AU-3, AU-9 | `v5.0.0-16.1.*`, `v5.0.0-16.4.*` | `A09:2025`, `CICD-SEC-10` |

---

## Report Skeleton

```markdown
# Cybersecurity Control Assessment Report

- **Target:** `<repo-name / path>`
- **Source Ref:** `<commit SHA and clean/dirty worktree status>`
- **Assessment Date:** `<YYYY-MM-DD>`
- **Auditor Role:** Independent Read-Only Cybersecurity Auditor (ENISA ECSF)
- **Methodology:** NIST SP 800-53A Rev. 5 (*Examine / Interview / Test*)
- **Input Streams:**
  - Source Code: `<security-audit Guidance/Full run ref or "Not run">`
  - Secrets Hygiene: `<secrets_scan.py flags & optional tools>`
  - Config Hardening: `<config_audit.py & optional tools>`

## 1. Executive Summary

Brief 3–5 sentence summary of overall security posture, highest-impact `prod` risks, and key coverage boundaries.

| Severity | Production (`prod`) | Non-Production (`non-prod`) | Total |
|---|---:|---:|---:|
| Critical | 0 | 0 | 0 |
| High | 0 | 0 | 0 |
| Medium | 0 | 0 | 0 |
| Low | 0 | 0 | 0 |

## 2. Scope, Assessment Methods, and Coverage Limits

- **In Scope:** `<directories, subsystems, config types, git history depth>`
- **Examine:** `<artifacts examined>`
- **Test:** `<offline scanners / sandboxed checks executed>`
- **Interview:** `<none conducted / topics requiring stakeholder interviews>`
- **Out-of-Scope Handoff (`cyber-cve-researcher`):** Third-party dependency CVE research, OSV/NVD/GHSA queries, CISA KEV, FIRST EPSS, CERT/CC SSVC triage, OpenVEX v0.2.0 statements, and SBOM SCA are explicitly excluded from this audit and should be executed with `cyber-cve-researcher`.

## 3. Control Determination Matrix (NIST SP 800-53A Rev. 5)

| Control Family / Objective | Method(s) | Determination | Evidence / Linked Findings |
|---|---|---|---|
| `AC-6` Least Privilege (Runtime & CI) | Examine, Test | Other than Satisfied | `AUD-001` |
| `IA-5` / `SC-12` Secrets Hygiene | Examine, Test | Other than Satisfied | `AUD-002` |
| `CM-6` Configuration Hardening | Examine, Test | Satisfied / Other than Satisfied | `<paths / AUD-NNN>` |
| `AU-2` / `IR-4` Operational Monitoring & IR | Interview | Not Assessed (Requires Interview) | See Section 6 |

## 4. Confirmed Findings (Deduplicated & Severity-Ranked)

### Production (`prod`) Findings

| ID | Severity | Title | Evidence (`file:line` / SHA) | Standards (`ASVS 5.0` / `CWE` / `OWASP` / `CI/CD`) |
|---|---|---|---|---|
| `AUD-001` | Critical | `<concise title>` | `<path:line>` | `v5.0.0-X.Y.Z`, `CWE-NNN`, `A0X:2025`, `CICD-SEC-N` |

#### `AUD-001`: `<Title>`
- **Severity / Scope:** `<Critical|High|Medium|Low>` / `prod`
- **Source Stream(s):** `<security-audit | secrets-hygiene-audit | config-hardening-audit>`
- **Evidence:** `<file:line, config key, or commit SHA; masked previews ONLY for secrets>`
- **Verified Risk / Trust Boundary Impact:** `<concrete affected principal, resource, or control failure>`
- **Standards:** `<OWASP ASVS v5.0.0-X.Y.Z; CWE-NNN; OWASP Top 10:2025; CICD-SEC-N>`
- **Remediation:** `<smallest effective fix + verification check>`

### Non-Production (`non-prod`) Findings

| ID | Severity | Title | Evidence (`file:line`) | Note |
|---|---|---|---|---|
| `AUD-010` | Low | `<fixture/dev finding>` | `<tests/...:line>` | Non-prod fixture; track hygiene separately |

## 5. Pending Verification (`needs_validation`)

List any items carried from `security-audit` `NEEDS-VALIDATION.md` or ambiguous static findings whose decisive evidence lives outside the repository, together with the exact blocker and safe validation step.

## 6. Interview & Operational Verification Checklist

Controls that cannot be verified statically from repository artifacts:
- [ ] **Key & Secret Lifecycle (`IA-5` / `SC-12`)**: Confirm whether masked exposures are active, rotation SLA, and secret manager RBAC.
- [ ] **CI/CD Governance (`SA-10` / `CICD-SEC-1`)**: Verify branch protection, required reviewers, signed commits, and OIDC trust policies on the Git host.
- [ ] **Runtime Enforcement (`CM-6` / `SI-4`)**: Verify cloud IAM policies, Kubernetes Pod Security Admission, and production logging/alerting pipelines.

## 7. Prioritized Remediation Roadmap

1. **Immediate (0–7 days — Critical / High `prod`):** Rotate exposed credentials, close public ingress / `pull_request_target` / privileged container exposures.
2. **Short-Term (8–30 days — Medium `prod` & CI/CD):** Pin GitHub Actions to 40-char SHAs, add explicit `permissions:`, enforce non-root container users and `.gitignore` hygiene.
3. **Structural (31–90 days — Governance & Automation):** Enable push protection / pre-commit secret scanning, admission control policies, and pair with `cyber-cve-researcher` for continuous dependency triage.
```
