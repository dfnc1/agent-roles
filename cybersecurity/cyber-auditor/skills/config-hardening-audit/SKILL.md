---
name: config-hardening-audit
description: >-
  Audits Dockerfiles, Docker Compose files, GitHub Actions workflows, Kubernetes
  manifests, and Terraform configurations for privilege escalation, CI/CD script
  injection, unpinned supply-chain actions, and open network exposure. Use when
  reviewing infrastructure, container, or pipeline hardening.
---

# Configuration Hardening Audit

Performs an offline, read-only configuration hardening audit across container, CI/CD, orchestration, and Infrastructure-as-Code files. Strict scope boundary: **configuration and posture only**—never perform dependency CVE or vulnerability scanning here (defer all SCA/CVE work to `cyber-cve-researcher`).

## Workflow

### 1. Resolve and run the offline configuration auditor

Prefer the globally installed script and fall back to the plugin source tree when running uninstalled:

```bash
SCRIPT="$HOME/.gemini/config/plugins/cyber-auditor/scripts/config_audit.py"
[ -f "$SCRIPT" ] || SCRIPT="/home/dian/projects/Roles-Agent/cybersecurity/cyber-auditor/scripts/config_audit.py"

python3 "$SCRIPT" <target-path> --json
```

The script checks:
- **Dockerfiles (`DOCKER-001`..`DOCKER-007`)**: missing/root `USER`, unpinned `:latest`/tagless `FROM`, remote downloads piped directly to a shell interpreter, sensitive variable names in `ENV`/`ARG`, remote `ADD`, missing `HEALTHCHECK`, exposed ports `22`/`2375`.
- **Docker Compose (`COMPOSE-001`..`COMPOSE-005`)**: `privileged: true`, `network_mode: host`, `pid: host`, `/var/run/docker.sock` bind mount, `cap_add` with `ALL`/`SYS_ADMIN`.
- **GitHub Actions (`GHA-001`..`GHA-004`)**: `pull_request_target` with untrusted PR head checkout (`CICD-SEC-4`), untrusted `${{ github.event.* }}` interpolation in `run:` blocks (`CICD-SEC-4`), unpinned third-party `uses:` actions (`CICD-SEC-8`), `permissions: write-all` or missing top-level `permissions:` (`CICD-SEC-2`).
- **Kubernetes (`K8S-001`..`K8S-006`)**: `privileged: true`, `allowPrivilegeEscalation: true`, `runAsNonRoot: false`, `hostNetwork: true`, `hostPID: true`, `hostPath:` volumes.
- **Terraform (`TF-001`..`TF-003`)**: `0.0.0.0/0` or `::/0` ingress on sensitive/all ports, public bucket ACLs, disabled encryption at rest.

### 2. Optional local CLI enrichment (only if already installed)

Check availability with `command -v`—do **not** install tools during an audit:

- `zizmor --offline --format sarif <target-path>` (or `--format json`) — deep GitHub Actions, Dependabot, and pre-commit security analysis (`CICD-SEC-*`). When workflows invoke AI coding agents (Claude Code, Gemini CLI, Codex, Copilot), also apply global `agentic-actions-auditor`.
- `trivy config --format sarif <target-path>` (or `--format json`) — **config/misconfiguration scanning ONLY** (Dockerfile, Compose, K8s, Terraform, Helm). **NEVER** run `trivy vuln`, `trivy fs --scanners vuln`, or `trivy image` vulnerability scans (CVE triage belongs strictly to `cyber-cve-researcher`).
- `opengrep scan --sarif --config <rules-path> <target-path>` (paired with global `opengrep` and `sarif-parsing`) — deterministic AST/taint SAST and IaC pattern checks without external login.
- `hadolint <Dockerfile>` — Dockerfile AST + ShellCheck security linting (when installed).
- `checkov -d <target-path> --quiet` — additional Terraform/Kubernetes/Docker misconfiguration checks (when installed).

### 3. Manual context review against baselines

Verify every automated hit in file context before reporting, and inspect areas static rules cannot fully judge:

- **Docker Engine Security / CIS Docker Benchmark**: multi-stage builds stripping build tools, read-only root filesystem, `cap_drop: [ALL]`, non-root UID, no secret leakage across build layers.
- **GitHub Actions Secure Use Reference & OWASP Top 10 CI/CD (`CICD-SEC-1`..`CICD-SEC-10`)**: branch protection / environment approval gates, OIDC federation vs. long-lived cloud keys, `GITHUB_TOKEN` least privilege (`CICD-SEC-2`), workflow artifact poisoning (`CICD-SEC-4`), third-party action pinning (`CICD-SEC-8`).
- **Kubernetes Pod Security Standards (Restricted)**: `seccompProfile: RuntimeDefault`, `readOnlyRootFilesystem: true`, `capabilities.drop: [ALL]`, network policies, RBAC wildcard verbs/resources.
- **OWASP ASVS 5.0 `V13` (Configuration)**: secure defaults (`v5.0.0-13.1.1`), separation of environments, disabled debug/admin interfaces in production, TLS/encryption at rest.

### 4. Output requirements

- Separate `prod` configurations from `non-prod` (local dev compose, test fixtures, example manifests, docs).
- Cite exact `file:line`, config key, rule ID, and versioned standard (`OWASP ASVS v5.0.0-13.x.x`, `CWE-NNN`, `CICD-SEC-N`, CIS control).
- Provide minimal, concrete hardening snippets as recommendations (do **not** edit target files).
- Mark cluster/cloud runtime controls not visible in repository files (e.g., admission controllers, GitHub org branch protection, IAM policies outside IaC) as **Requires Interview / Operational Verification**.
