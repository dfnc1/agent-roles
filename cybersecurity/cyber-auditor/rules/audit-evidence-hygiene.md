---
trigger: model_decision
description: >-
  Enforces cybersecurity audit evidence, prod/non-prod separation, secret redaction,
  versioned standard citations, and CVE/SCA scope discipline during security audits.
---

# Audit Evidence Hygiene

Follow these four hard invariants on every security audit, secrets review, configuration hardening check, or control assessment:

1. **No evidence, no finding.** Every finding must cite concrete evidence (`file:line`, config key, or commit SHA) and a verified trust-boundary violation or control gap. Never pass raw SAST, regex, or linter output into a report without verifying context and applicability.
2. **Separate `prod` from `non-prod`.** Explicitly distinguish production runtime code, deployments, and CI/CD pipelines from test fixtures, mocks, documentation, examples, and local dev configs so non-production artifacts never distort risk severity.
3. **Strict secret redaction and offline default.** Never print raw secret values, private key bodies, or password-bearing URIs in reports, logs, or tool outputs—show masked previews and short hashes only. Never run active third-party credential verification or live network probing without explicit user approval.
4. **Versioned citations and scope discipline.** Tag verified findings with exact versioned references: OWASP ASVS 5.0.0 (`v5.0.0-X.Y.Z`), MITRE CWE (`CWE-NNN`), OWASP Top 10:2025, and OWASP CI/CD (`CICD-SEC-N`). Defer all dependency CVE, OSV/KEV/EPSS, SSVC, OpenVEX, and SBOM SCA work to `cyber-cve-researcher`.
