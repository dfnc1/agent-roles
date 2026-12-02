---
name: security-regression-testing
description: >-
  Writes automated positive and negative (abuse-case) security regression tests proving
  that remediated CWEs and implemented controls block exploit paths without breaking
  legitimate workflows, and validates evidence in a remediation ledger via
  remediation_verify.py (NIST SP 800-218 SSDF PW.8 and OWASP SAMM Defect Management).
---

# Security Regression Testing & Verification Evidence (SSDF PW.8)

Proves with repeatable automated tests that every implemented security fix or hardening control actually blocks the targeted attack class and preserves expected functionality.

Read [references/regression-test-patterns.md](references/regression-test-patterns.md) for language-agnostic test templates covering authz/IDOR, SQL/command injection, path traversal, SSRF, crypto invariants, fail-closed defaults, and security headers.

## Procedure

### 1. Design Paired Negative + Positive Test Cases

For every remediation item (`REM-001`, `REM-002`, ...), write BOTH:

1. **Negative / Abuse-Case Test (Exploit Blocked)**:
   - Sends a realistic malicious or unauthorized input targeting the exact CWE (e.g., cross-tenant object ID for `CWE-639`, `' OR 1=1 --` for `CWE-89`, `../../etc/passwd` for `CWE-22`, `http://169.254.169.254/latest/meta-data/` for `CWE-918`, `alg: none` JWT for `CWE-347`, missing required secret at startup for `PW.9`).
   - Asserts the control **rejects/blocks** the attempt with safe status code, safe generic error body (no stack trace/secret leak), and no unauthorized state mutation.
2. **Positive / Legitimate-Flow Test (No Regression)**:
   - Confirms authorized users and valid edge-case inputs (e.g., names with apostrophes like `O'Connor` for parameterized SQL, valid nested paths inside the allowed root, valid allowlisted HTTPS URL) still succeed.
3. **Keep tests deterministic & offline**: Mock external network/cloud endpoints and DNS resolution in unit/integration tests so CI runs fast and reliably without external connectivity or real credentials.

### 2. Execute Tests & Capture Real Evidence

1. Run the newly added security regression tests AND the repository's existing test suite using the project's native runner (`pytest`, `npm test`, `go test`, `cargo test`, `ctest`, etc.).
2. Never claim `pass` or `verified` without actually executing the test command and observing exit code `0`. If tests cannot run in the current environment, mark the item `implemented` (or `blocked`) and explain what could not be executed.
3. **Optional post-patch variant sweep (when `opengrep` is installed)**: Pair global `variant-analysis` and `opengrep` (`opengrep scan -e '<pattern>' -l <lang> <scope>` or a custom YAML rule) against the touched module to confirm zero remaining sibling instances of the remediated CWE before closing the fix.

### 3. Maintain & Validate the Remediation Verification Ledger

When tracking multi-finding remediations (from `cyber-auditor`, `cyber-architect` ADRs, or `cyber-cve-researcher`), record structured evidence and validate it offline:

```bash
RV_CLI="$HOME/.gemini/config/plugins/cyber-implementer/scripts/remediation_verify.py"
[ -f "$RV_CLI" ] || RV_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-implementer/scripts/remediation_verify.py"

# Initialize a starter ledger (refuses to overwrite without --force)
python3 -B "$RV_CLI" init remediation-ledger.json --project "<Project Name>"

# Validate schema, CWE IDs, anti-bandaid checks, path existence, and test evidence
python3 -B "$RV_CLI" validate remediation-ledger.json --check-paths . --json

# Render deterministic Markdown verification summary
python3 -B "$RV_CLI" render remediation-ledger.json --format markdown
```

Exit criteria before closing a remediation task:
- `remediation_verify.py validate` returns **0 errors**.
- Every `verified` item lists real `changed_files`, exact `cwe`, concrete root-cause `fix_summary`, paired `negative_case` + `positive_case`, exact `command`, and `result: "pass"`.
- Any item still lacking a passing test remains `implemented` or `blocked`—never silently upgraded to `verified`.

## Scope Boundary

- Focus on automated regression tests proving implemented fixes and controls work. Defer exploratory penetration testing to `cyber-pentester` and independent control/compliance sign-off to `cyber-auditor`.
