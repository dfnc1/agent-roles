# Cyber Implementer (`cyber-implementer`)

An Antigravity role plugin for hands-on security engineering aligned with **ENISA ECSF (*Cybersecurity Implementer*)**, **NIST NICE Framework v2.2.0 (`DD-WRL-003`, `DD-WRL-004`, `IO-WRL-006`)**, **NIST SP 800-218 SSDF v1.1 (`PW.4–PW.9`, `PS`, `RV`)**, **OWASP Top 10 Proactive Controls 2024 (`C1–C10`)**, **OWASP SAMM (*Implementation*)**, **SLSA v1.1**, the **OpenSSF Compiler Options Hardening Guide**, and **NIST SP 800-190**.

Strictly offline and key-free: zero extra MCP servers, zero external network calls, stdlib-only Python 3 verification tooling.

## Implementation Lifecycle

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Remediate Root Cause** | Fix code flaws at the CWE root cause with minimal, call-graph-verified diffs (`PW.5`, OWASP `C1–C3`, `C7`, `C10`) | `secure-code-remediation` |
| **2. Secure Defaults & Controls** | Wire reusable fail-closed controls, browser/HTTP headers, safe logging, and vault/env secret injection (`PW.4`, `PW.9`, OWASP `C5`, `C8`, `C9`) | `secure-defaults-and-controls` |
| **3. Build & Runtime Hardening** | Harden compiler flags (OpenSSF), CI/CD pipelines (SLSA v1.1), and container/K8s configs (NIST SP 800-190) (`PW.6`, `PS`) | `build-and-runtime-hardening` |
| **4. Regression Verification** | Write positive + negative (abuse-case) automated tests and validate evidence in a remediation ledger (`PW.8`, SAMM *Defect Management*) | `security-regression-testing` |

## Contents

- **Declarative Agent** (`agents/cyber-implementer.md`): `cyber-implementer` (`mainAgent: true`, `subagent: true`) — hands-on security implementer that translates Security ADRs, audit findings, and patch plans into minimal, tested, hardened code and configuration changes.
- **Rule** (`rules/secure-implementation-hygiene.md`): `model_decision` rule enforcing root-cause CWE fixes, fail-closed defaults, zero hardcoded secrets/weak crypto, SHA-pinned CI actions, mandatory regression tests, and strict role boundaries.
- **Skills**:
  - `secure-code-remediation` — Fixes CWE root causes across authz, injection, SSRF, cryptography, input validation, and session handling (`references/cwe-remediation-patterns.md`).
  - `secure-defaults-and-controls` — Implements OWASP Proactive Controls and NIST SSDF `PW.9` secure-by-default baselines (`references/secure-defaults-baseline.md`).
  - `build-and-runtime-hardening` — Hardens C/C++ build flags, GitHub Actions/CI pipelines, Dockerfiles, Compose, and Kubernetes manifests (`references/hardening-recipes.md`).
  - `security-regression-testing` — Authors automated positive/negative security regression tests and tracks evidence in a validated remediation ledger (`references/regression-test-patterns.md`).
- **Offline CLI** (`scripts/remediation_verify.py`): Stdlib-only Python 3 tool supporting `init`, `validate`, `render`, and `check-hardening` (`dockerfile`, `gha`, `k8s`, `cflags`).

## Strict Scope Boundaries

- **`cyber-architect`**: Owns pre-implementation system decomposition (DFD), STRIDE/LINDDUN threat modeling, Zero Trust reviews, MADR Security ADRs, and OWASP ASVS 5.0.0 requirements matrices. `cyber-implementer` consumes those ADRs and implements them.
- **`cyber-auditor` + global `security-audit`**: Own independent read-only post-hoc SAST reviews, secrets scanning, IaC/CI audits, and NIST SP 800-53A control assessments. `cyber-implementer` consumes their findings and fixes them—never self-certifying an independent compliance audit.
- **`cyber-cve-researcher`**: Owns CVE/GHSA/OSV lookups, CISA KEV/EPSS enrichment, CERT/CC SSVC triage, OpenVEX v0.2.0 statements, and dependency upgrade plans. `cyber-implementer` applies approved upgrades/mitigations and verifies regressions.
- **`codebase-memory-mcp` (global)**: Reused before editing security-critical paths to map callers, callees, and blast radius.
- **Local CLI verifiers & global skills (optional enrichment)**: Uses `opengrep` (with global `opengrep` & `variant-analysis`), `zizmor --offline`, `trivy config`, and `betterleaks --redact` when installed on `PATH` to double-check patches and hardening edits alongside `remediation_verify.py`.

## Offline CLI Usage (`scripts/remediation_verify.py`)

```bash
RV_CLI="$HOME/.gemini/config/plugins/cyber-implementer/scripts/remediation_verify.py"

# 1. Initialize a remediation verification ledger
python3 -B "$RV_CLI" init remediation-ledger.json --project "Billing API"

# 2. Validate CWE references, anti-bandaid checks, and regression-test evidence
python3 -B "$RV_CLI" validate remediation-ledger.json --check-paths .
python3 -B "$RV_CLI" validate remediation-ledger.json --json

# 3. Render a deterministic Markdown remediation & verification report
python3 -B "$RV_CLI" render remediation-ledger.json --format markdown

# 4. Verify hardened Dockerfile, GitHub Actions, Kubernetes YAML, or C/C++ build flags
python3 -B "$RV_CLI" check-hardening ./Dockerfile --kind dockerfile
python3 -B "$RV_CLI" check-hardening ./.github/workflows --kind gha
python3 -B "$RV_CLI" check-hardening ./k8s --kind k8s
python3 -B "$RV_CLI" check-hardening ./Makefile --kind cflags
```

## Example Invocations

Start the dedicated security implementation engineer directly:

```bash
agy --agent cyber-implementer
```

Example prompts:

- *"Fix the SQL injection (CWE-89) and missing object-level authorization (CWE-639) reported by cyber-auditor, preserving existing API behavior and adding negative regression tests."*
- *"Implement secure-by-default HTTP headers, fail-closed auth middleware, and structured security logging without leaking secrets or PII."*
- *"Harden our Dockerfile, Kubernetes Deployment, and GitHub Actions release workflow to NIST SP 800-190 and SLSA standards, then verify with `remediation_verify.py check-hardening`."*
- *"Write automated abuse-case regression tests for our recent SSRF and path-traversal fixes and produce a validated remediation ledger."*
