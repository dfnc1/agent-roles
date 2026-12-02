# Cyber Auditor (`cyber-auditor`)

An Antigravity role plugin providing an independent, read-only cybersecurity auditor aligned with **ENISA ECSF** (*Cybersecurity Auditor*), **NIST SP 800-53A Rev. 5**, **OWASP ASVS 5.0.0**, **OWASP Top 10:2025**, and **OWASP Top 10 CI/CD Security Risks**.

## Contents

- **Declarative Agent** (`agents/cyber-auditor.md`): Read-only `cyber-auditor` agent (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`) that coordinates code, secrets, and configuration audits without modifying target files.
- **Rule** (`rules/audit-evidence-hygiene.md`): Model-decision rule enforcing evidence-backed findings, prod vs. non-prod separation, strict secret masking, offline-by-default auditing, versioned citations, and scope discipline.
- **Skills**:
  - `secrets-hygiene-audit` — Runs offline secret detection with masked previews, checks `.gitignore` and secret-handling controls, and separates production from test/example exposures.
  - `config-hardening-audit` — Audits Dockerfiles, Docker Compose, GitHub Actions workflows, Kubernetes manifests, and Terraform configurations against hardening baselines and `CICD-SEC-*` risks.
  - `control-assessment-report` — Synthesizes findings from source-code, secrets, and configuration audits into a formal ENISA ECSF / NIST SP 800-53A Rev. 5 assessment report (`references/assessment-template.md`).
- **Offline Scripts**:
  - `scripts/secrets_scan.py` — Stdlib-only Python 3 offline scanner for vendor token prefixes, high-entropy credential assignments, sensitive files, `.gitignore` hygiene, and optional local Git history (`--git-history <N>`). Always outputs masked previews only.
  - `scripts/config_audit.py` — Stdlib-only Python 3 offline hardening auditor for Dockerfiles, Compose, GitHub Actions, Kubernetes, and Terraform.

## Synergy and Scope Boundaries

- **Global `security-audit` (Cloudflare, MIT, `~/.gemini/config/skills/security-audit/`)**: Reused for deep source-code vulnerability hunting, trust-boundary analysis, and validated `findings.json` / Guidance Mode reviews—not duplicated here.
- **Global Security Skills (`opengrep`, `differential-review`, `sarif-parsing`, `variant-analysis`, `fp-check`, `agentic-actions-auditor`)**: Reused for PR diff audits, AST/taint SAST (`opengrep`), SARIF normalization, bug-variant hunting, false-positive refutation, and AI-agent GitHub Actions workflow audits.
- **Local Deterministic CLI Scanners (key-free, offline)**: Automatically leveraged when installed on `PATH`—`opengrep` (SAST/SARIF), `betterleaks` (`--redact`, offline secrets), `zizmor` (`--offline`, GitHub Actions), and `trivy config` (misconfiguration only, never `trivy vuln`)—with bundled `scripts/secrets_scan.py` and `scripts/config_audit.py` as zero-dependency offline baselines.
- **Global `codebase-memory-mcp`**: Reused to trace call graphs, verify reachability across source boundaries, and validate index coverage during source reviews.
- **Sibling `cyber-cve-researcher` plugin**: Strictly separated. All dependency CVE lookups, OSV/NVD/GHSA queries, CISA KEV, FIRST EPSS, CERT/CC SSVC prioritization, OpenVEX v0.2.0 statements, SBOM SCA, and dependency patch planning belong exclusively to `cyber-cve-researcher`.

## Offline Helper Script Usage

```bash
# Installed plugin paths (source fallback: ./scripts/*.py)
SECRETS_CLI="$HOME/.gemini/config/plugins/cyber-auditor/scripts/secrets_scan.py"
CONFIG_CLI="$HOME/.gemini/config/plugins/cyber-auditor/scripts/config_audit.py"

# 1. Scan working tree for secrets (masked previews only; add --json or --git-history 20)
python3 "$SECRETS_CLI" /path/to/repo
python3 "$SECRETS_CLI" /path/to/repo --git-history 20 --json

# 2. Audit container, CI/CD, Kubernetes, and Terraform configurations
python3 "$CONFIG_CLI" /path/to/repo
python3 "$CONFIG_CLI" /path/to/repo --json
```

## Example Invocations

Start the dedicated auditor agent directly:

```bash
agy --agent cyber-auditor
```

Example prompts:

- *"Run a secrets hygiene audit across this repository, including the last 20 commits, and report only masked previews."*
- *"Audit our Dockerfiles, GitHub Actions workflows, and Terraform configs for privilege escalation, script injection, and open ingress."*
- *"Combine the Cloudflare security-audit `findings.json` with our secrets and config hardening results into a NIST SP 800-53A Rev. 5 control assessment report."*
