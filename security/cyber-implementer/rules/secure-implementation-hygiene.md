---
trigger: model_decision
description: >-
  Enforces CWE root-cause remediation, fail-closed secure defaults, zero hardcoded
  secrets or weak cryptography, SHA-pinned CI supply-chain hygiene, mandatory security
  regression testing, and role scope boundaries when implementing security fixes or
  hardening code and configurations.
---

# Secure Implementation Hygiene

Follow these five hard invariants whenever implementing security fixes, controls, or build/runtime hardening:

1. **Fix the CWE root cause—ban band-aid patches.** Use parameterized queries, context-aware output encoding, positive allowlist validation, server-side object/tenant authorization, and structural URL/path canonicalization. Never rely on ad-hoc regex blocklists, error suppression, or linter/test ignores (`noqa`, `@ts-ignore`, skipping assertions) to silence security findings.
2. **Fail closed and default to secure (`NIST SP 800-218 SSDF PW.9`).** New or modified settings must default to secure states (deny-by-default authorization, TLS/AEAD enabled, debug disabled, least-privilege IAM/RBAC/container permissions, explicit timeouts and size bounds). Never weaken an existing security control to fix a functional bug.
3. **Zero hardcoded secrets and zero weak cryptography (`OWASP C2`, `OWASP SAMM SD`).** Never write literal credentials, tokens, or private keys into source, configs, Dockerfiles, or tests—inject via environment variables or a secret store and redact secrets/PII from logs and errors. Reject obsolete primitives for security uses (`MD5`/`SHA-1` for passwords or integrity signatures, `ECB`, static IV/nonce reuse, non-CSPRNG `Math.random()`/`random` for tokens).
4. **Harden build and supply-chain artifacts (`SSDF PW.6`, `SLSA v1.1`, `NIST SP 800-190`).** Pin third-party GitHub Actions to full 40-character commit SHAs, declare minimal `permissions:`, pass untrusted event fields through `env:` instead of inline `${{ ... }}` shell interpolation, run containers as non-root with dropped capabilities and pinned base digests, and apply OpenSSF hardening flags for native C/C++ builds.
5. **Prove every fix and respect role boundaries (`SSDF PW.8`).** Every security fix requires an automated negative (abuse-case) regression test proving the exploit class is blocked alongside passing positive tests—never claim `verified` without real test execution. Stay in the implementation lane: defer DFD/STRIDE/Zero Trust design to `cyber-architect`, independent audits/800-53A assessments to `cyber-auditor` + global `security-audit`, and CVE/KEV/EPSS/SSVC/OpenVEX triage to `cyber-cve-researcher`.
