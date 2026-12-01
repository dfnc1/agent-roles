# Security Regression Testing Patterns

Reference aligned with **NIST SP 800-218 SSDF v1.1 (`PW.8`, `RV.3.3`)** and **OWASP SAMM (*Implementation — Defect Management*)**.

## Paired Negative + Positive Test Matrix

Every security fix must ship with at least one **negative (abuse-case)** test proving the attack is rejected and one **positive (legitimate-flow)** test proving normal usage still works.

| CWE / Control | Negative Test (Must Block / Reject) | Positive Test (Must Succeed) |
|---|---|---|
| **CWE-89** SQLi | Input `' OR 1=1 --` or `1; DROP TABLE users;--` returns no unauthorized rows and leaves tables intact | Valid input with apostrophe (e.g., `O'Connor`) queries and returns exact match |
| **CWE-639** IDOR / Authz | Tenant A requests or mutates Tenant B's resource ID → `403` or `404` and Tenant B's record is unchanged | Tenant A requests/mutates its own resource ID → `200` with expected payload |
| **CWE-22** Path Traversal | `../../etc/passwd`, `%2e%2e/secret`, absolute `/etc/passwd`, null byte `\x00`, or escaping symlink → rejected (`400`/`ValueError`) | Nested relative path inside allowed root (`reports/2026/summary.csv`) resolves and reads cleanly |
| **CWE-78** Command Injection | Filename/arg containing `; id`, `$(whoami)`, `` `id` ``, or leading `-flag` never executes shell commands or injects flags | Normal filename with spaces or unicode is handled safely via `argv` + `--` |
| **CWE-918** SSRF | `http://169.254.169.254/latest/meta-data/`, `https://127.0.0.1/`, `https://[::ffff:127.0.0.1]/`, or redirect to private IP (mocked DNS) → blocked | Allowlisted HTTPS host resolving to mocked global IP succeeds |
| **CWE-327 / CWE-330** Crypto | Two encryptions of identical plaintext produce distinct ciphertexts/nonces; tampered ciphertext/tag raises auth error; password hash is not plaintext/MD5/SHA-1 | Encrypt → decrypt round-trip returns exact plaintext; valid password verifies |
| **CWE-347** JWT / Auth | Token with `alg: none`, wrong issuer/audience, expired `exp`, or altered signature → `401` | Valid signed token within window with expected `iss`/`aud` → `200` |
| **SSDF PW.9** Fail-Closed Defaults | Missing required secret env var or `DEBUG=true` in production → startup raises config error without printing secret value | Valid env var >= min length starts cleanly |
| **OWASP C8** Security Headers | Response checked for `X-Content-Type-Options: nosniff`, `Content-Security-Policy`, `Strict-Transport-Security`, and `HttpOnly; Secure; SameSite` on session cookies; untrusted CORS `Origin` not reflected | Allowlisted CORS origin receives expected header |
| **OWASP C9** Safe Security Logs | Auth failure / denial emits structured event with `event`, `outcome`, `actor_id`, `request_id`; injected `\nFAKE_LOG` is escaped; Authorization header/password/token never appear in captured log output | Expected audit metadata is present and JSON-parseable |

## Remediation Ledger Schema (`scripts/remediation_verify.py`)

```json
{
  "schema_version": "1.0",
  "project": "Billing API",
  "source_inputs": [
    "ADR-001 (cyber-architect)",
    "AUD-2026-01 (cyber-auditor)"
  ],
  "items": [
    {
      "id": "REM-001",
      "source_ref": "AUD-001",
      "source_type": "audit",
      "cwe": "CWE-89",
      "severity": "critical",
      "status": "verified",
      "root_cause": "User-supplied search filter concatenated directly into SQL WHERE clause in invoice_repo.py.",
      "fix_summary": "Replaced string interpolation with SQLite parameterized query (?) and allowlisted sort columns.",
      "changed_files": [
        "src/invoice_repo.py"
      ],
      "regression_test": {
        "file": "tests/test_invoice_security.py",
        "command": "pytest -q tests/test_invoice_security.py",
        "negative_case": "SQL injection payload \"' OR 1=1 --\" returns zero rows instead of dumping all tenants.",
        "positive_case": "Legitimate customer name \"O'Connor\" returns the matching invoice.",
        "result": "pass"
      },
      "standards": [
        "NIST SP 800-218 SSDF PW.5",
        "OWASP Proactive Controls C3"
      ]
    }
  ]
}
```

## Validation Rules Enforced by `remediation_verify.py`

1. `id` must be unique (`REM-NNN`); `cwe` must match `^CWE-[1-9]\d*$`.
2. `status` must be `planned | implemented | verified | blocked`; `severity` must be `critical | high | medium | low`.
3. `fix_summary` is checked against band-aid anti-patterns (e.g., bare regex filtering, suppressing warnings, skipping tests).
4. Any item marked `verified` MUST include non-empty `changed_files`, `regression_test.file`, `regression_test.command`, `regression_test.negative_case`, `regression_test.positive_case`, and `regression_test.result == "pass"`.
5. Passing `--check-paths <repo_root>` verifies every referenced changed file and test file exists within `<repo_root>` without path traversal.
