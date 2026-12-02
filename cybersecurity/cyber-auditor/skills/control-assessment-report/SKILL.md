---
name: control-assessment-report
description: >-
  Synthesizes verified findings from source-code security audits, secrets hygiene
  audits, and configuration hardening audits into a formal ENISA ECSF and NIST SP
  800-53A Rev. 5 cybersecurity control assessment report. Use when compiling an
  audit report, control determination matrix, or executive remediation roadmap.
---

# Control Assessment Report

Produces an independent, citation-backed cybersecurity audit report aligned with **ENISA ECSF** (*Cybersecurity Auditor*) and **NIST SP 800-53A Rev. 5** by synthesizing verified evidence from:

1. **Source-code security reviews & SAST**: Global `security-audit` skill outputs (Cloudflare `findings.json`, `REPORT.md`, `NEEDS-VALIDATION.md`, `coverage-ledger.json`, or Guidance Mode verified findings), global `differential-review` / `variant-analysis` / `fp-check` results, normalized SARIF from `opengrep` (via global `sarif-parsing`), and `codebase-memory-mcp` call-chain evidence.
2. **Secrets hygiene**: Verified results from `secrets-hygiene-audit` (`secrets_scan.py` + optional offline `betterleaks`/`gitleaks` + manual control checks, masked previews only).
3. **Configuration & CI/CD hardening**: Verified results from `config-hardening-audit` (`config_audit.py` + optional `zizmor` / `trivy config` SARIF + global `agentic-actions-auditor` + manual baseline checks).

Read [references/assessment-template.md](references/assessment-template.md) for the exact report structure, control mapping table, and NIST SP 800-53A determination rubric before writing the report.

## Synthesis Rules

1. **Evidence-gated inclusion**: Include only findings backed by concrete evidence (`file:line`, config key, or commit SHA) and a verified control gap or trust-boundary violation. Keep Cloudflare `needs_validation` items in a separate **Pending Verification** section—never merge unconfirmed items into confirmed findings.
2. **Deduplicate across streams**: When the same underlying flaw appears in multiple streams (for example, a secret in a Dockerfile flagged by both `secrets-hygiene-audit` and `config-hardening-audit`), merge into one canonical finding ID (`AUD-001`, `AUD-002`, ...) and retain all evidence locations and rule citations.
3. **Separate `prod` vs. `non-prod`**: Keep production runtime/pipeline findings distinct from `non-prod` (tests, fixtures, mocks, docs, local dev) in both summary counts and finding tables.
4. **Honest NIST SP 800-53A Rev. 5 assessment methods**:
   - **Examine**: Source code, IaC, CI/CD workflows, container definitions, `.gitignore`, docs.
   - **Test**: Deterministic offline checks and sandboxed local reproductions only.
   - **Interview**: Organizational governance, live cloud IAM, incident response, key rotation cadence, and runtime monitoring. **Never mark a control `Satisfied` if required operational or interview evidence was not observed**—mark it `Not Assessed (Requires Interview)` or `Other than Satisfied` with the exact gap.
5. **Versioned standard tagging**: Tag every finding with applicable versioned identifiers:
   - OWASP ASVS 5.0.0 (`v5.0.0-X.Y.Z`)
   - MITRE CWE (`CWE-NNN`)
   - OWASP Top 10:2025 (`A01:2025`–`A10:2025`)
   - OWASP Top 10 CI/CD Security Risks (`CICD-SEC-1`–`CICD-SEC-10`) where applicable
6. **Strict secret redaction**: Verify before emitting the report that **zero** raw secret values appear anywhere in the text.
7. **Scope boundary handoff**: Never fabricate dependency CVE counts or SCA results. Include an explicit **Out-of-Scope Handoff** note directing dependency CVE/OSV/KEV/EPSS/SSVC/OpenVEX assessment to `cyber-cve-researcher`.

## Output Delivery

- By default, present the report directly in Markdown following [references/assessment-template.md](references/assessment-template.md).
- If the user explicitly asks to write the report to disk, save it outside the target repository (or to a user-approved gitignored path) to preserve read-only audit independence.
