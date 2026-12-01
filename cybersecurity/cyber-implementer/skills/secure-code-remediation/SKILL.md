---
name: secure-code-remediation
description: >-
  Implements minimal, CWE root-cause code fixes for application security vulnerabilities
  (access control, injection, cryptography, input validation, authentication, SSRF, and
  path traversal) aligned with NIST SP 800-218 SSDF PW.5 and OWASP Top 10 Proactive
  Controls 2024 without band-aid filtering or behavioral regressions.
---

# Secure Code Remediation (SSDF PW.5 & OWASP Proactive Controls)

Eliminates concrete software vulnerabilities at their **MITRE CWE root cause** while preserving legitimate functionality and minimizing diff surface.

Read [references/cwe-remediation-patterns.md](references/cwe-remediation-patterns.md) for concrete vulnerable-vs-fixed patterns mapped to OWASP Top 10 Proactive Controls 2024 (`C1`, `C2`, `C3`, `C7`, `C10`) and high-frequency CWEs.

## Prerequisites

- At least one concrete target finding, CWE/ASVS requirement, Security ADR, or code path to remediate.

## Procedure

### 1. Map Blast Radius Before Editing

1. For existing codebases, query global `codebase-memory-mcp` (`search_graph`, `trace_path`, `get_code_snippet`, `check_index_coverage`) to identify:
   - Entry points feeding untrusted input into the vulnerable sink.
   - All callers and sibling endpoints sharing the same vulnerable pattern (fix the shared helper or every affected sibling—do not leave duplicate copies vulnerable).
   - Existing middleware, validators, auth helpers, and test files to reuse (`SSDF PW.4`).
2. Confirm the exact **CWE ID** and **root cause** (for example, string-concatenated SQL `CWE-89`, missing object/tenant ownership check `CWE-639`, unvalidated outbound URL `CWE-918`, path traversal `CWE-22`, weak password hashing `CWE-916`, insecure deserialization `CWE-502`).

### 2. Apply Root-Cause Fix (No Band-Aids)

Choose the structural defense from [references/cwe-remediation-patterns.md](references/cwe-remediation-patterns.md):

- **Access Control (`C1` / `CWE-285`, `CWE-639`, `CWE-862`)**: Enforce server-side default-deny authorization and bind every resource query/mutation to the authenticated principal and tenant ID—never trust client-supplied `user_id`, `role`, or `tenant_id` fields.
- **Injection (`C3` / `CWE-89`, `CWE-78`, `CWE-79`, `CWE-94`)**: Use parameterized/prepared SQL queries, `argv`-list subprocess execution with `shell=False` (never shell string interpolation), context-aware output encoding / auto-escaping templates, and allowlist-validated dynamic identifiers (sort columns, table names).
- **Path Traversal (`C3` / `CWE-22`)**: Reject null bytes and absolute paths, resolve canonical path (`Path.resolve()` / `filepath.Clean` + `EvalSymlinks`), and verify containment inside the expected base directory (`is_relative_to` / `os.path.commonpath`).
- **SSRF (`C10` / `CWE-918`)**: Restrict schemes (`https` only unless explicitly required), enforce an explicit host allowlist where possible, resolve DNS and block loopback, link-local (`169.254.0.0/16`, `fe80::/10`), RFC 1918 private, CGNAT, and multicast ranges *at connection time* (or re-validate on every redirect and disable automatic redirects).
- **Cryptography & Secrets (`C2` / `CWE-327`, `CWE-330`, `CWE-916`)**: Use Argon2id (or scrypt/bcrypt with modern cost) for passwords, AEAD (`AES-256-GCM` / `ChaCha20-Poly1305`) with fresh random CSPRNG nonces for encryption, HMAC/Ed25519 for integrity, constant-time comparison (`hmac.compare_digest` / `crypto.timingSafeEqual`) for secrets/tokens, and CSPRNG (`secrets` / `crypto.randomBytes`) for security tokens.
- **Authentication & Sessions (`C7` / `CWE-287`, `CWE-384`, `CWE-613`)**: Rotate session IDs on login/privilege change, verify explicit JWT algorithms/issuer/audience/expiration (reject `alg: none` and key-confusion), and invalidate tokens on logout/password reset.
- **Exception & Error Handling (`C3` / `CWE-209`, `CWE-755`)**: Fail closed on exceptions, return generic client error payloads without stack traces or internal SQL/host details, and log structured diagnostics internally.

### 3. Verify Minimal Diff & Hand Off to Regression Testing

1. Inspect `git diff` to ensure zero unrelated refactors, zero weakened assertions/linters, and zero literal secrets.
2. Immediately run `security-regression-testing` to add automated negative (exploit) + positive (legitimate) tests and verify all existing tests pass before marking the item `verified`.

## Scope Boundary

- Do not write system-wide threat models or new Security ADRs from scratch (`cyber-architect`), issue independent compliance audits (`cyber-auditor` + global `security-audit`), or author CVE/KEV/SSVC/OpenVEX reports (`cyber-cve-researcher`).
