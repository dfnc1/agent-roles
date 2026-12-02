---
name: secrets-hygiene-audit
description: >-
  Audits repositories for hardcoded secrets, high-entropy credential assignments,
  sensitive files, .gitignore gaps, and unsafe secret-handling controls using offline
  scans and strictly masked previews. Use when checking a codebase for leaked
  credentials, API keys, private keys, or secret management hygiene.
---

# Secrets Hygiene Audit

Performs an independent, read-only, offline secrets hygiene audit of a target repository or directory. Never prints raw secret values and never performs live third-party credential verification without explicit user approval.

## Safety Invariants

- **Masked previews only**: Every finding must display only masked previews (`first4...last2` + 8-char SHA-256 fingerprint, or `****`)—never paste raw secret literals, private key blocks, or password-bearing URIs into chat, Markdown, JSON, or logs.
- **Offline by default**: Do not contact vendor APIs to check whether a key is active unless the user explicitly approves active verification.
- **Read-only inspection**: Never edit target files or rewrite Git history; report verified evidence and rotation guidance instead.

## Workflow

### 1. Resolve and run the offline scanner

Prefer the globally installed script and fall back to the plugin source tree when running uninstalled:

```bash
SCRIPT="$HOME/.gemini/config/plugins/cyber-auditor/scripts/secrets_scan.py"
[ -f "$SCRIPT" ] || SCRIPT="/home/dian/projects/Roles-Agent/cybersecurity/cyber-auditor/scripts/secrets_scan.py"

python3 "$SCRIPT" <target-path> --json
```

When Git history coverage is in scope, add `--git-history <N>` (for example, `--git-history 50`) to inspect added lines in recent commits offline. Use `--max-file-bytes <N>` to adjust the 1 MiB default file size limit.

### 2. Optional local CLI enrichment (only if already installed)

Check whether local secret scanners are already on `PATH`—do **not** install tools during an audit:

- If `command -v betterleaks >/dev/null`: run `betterleaks dir <target-path> --redact --no-banner` (or `betterleaks git <target-path> --redact --no-banner` for history). Always pass `--redact` and **never** run active secret validation/revocation against external vendor APIs without explicit user consent.
- If `command -v gitleaks >/dev/null`: run `gitleaks detect --source <target-path> --no-git --redact` (or `gitleaks git <target-path> --redact` for history). Always pass `--redact`.
- If `command -v trufflehog >/dev/null`: run `trufflehog filesystem <target-path> --no-verification` (or `git file://<abs-path> --no-verification`). **Never** omit `--no-verification` without explicit user consent, and redact any raw output before quoting.

### 3. Manual context & secret-handling control review

Verify every candidate hit against source context before reporting it:

1. **Separate `prod` vs. `non-prod`**: Confirm whether the file is production runtime code/config or a test fixture, mock, doc, or sample. Flag fake test fixtures separately rather than inflating production severity.
2. **Eliminate false positives**: Distinguish genuine credentials from placeholder strings, public identifiers, SHA digests, SRI hashes, or documentation examples.
3. **Inspect secret-handling controls** (OWASP ASVS 5.0 `v5.0.0-13.3.1`, `v5.0.0-13.3.2`, CWE-312, CWE-532, CWE-798):
   - `.gitignore` excludes `.env`, `.env.*` (except `.env.example`), `*.pem`, and `*.key`.
   - Application logs, exception handlers, and crash reports do not print `Authorization` headers, tokens, or `os.environ` dumps.
   - CI/CD workflows pass secrets via `env:` / secret stores rather than echoing them to logs or baking them into container `ENV`/`ARG` layers.

### 4. Report output

Present verified findings grouped by `prod` then `non-prod`, ordered by severity (`critical` → `low`), citing:
- Rule ID, exact `file:line` (and commit SHA if from Git history),
- Masked preview + 8-char SHA-256 fingerprint only,
- Versioned standard citation (`OWASP ASVS v5.0.0-13.3.1`, `CWE-798` / `CWE-321` / `CWE-312`), and
- Concrete remediation (revoke/rotate first if exposed in Git history, then move to a secret manager / OIDC, and add pre-commit/push-protection controls).

Note any unverified controls (e.g., whether a key is currently live, vault rotation policy, or CI secret store RBAC) as **Requires Interview / Operational Verification**.
