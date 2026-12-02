---
name: build-and-runtime-hardening
description: >-
  Implements concrete hardening changes in C/C++ compiler and linker configurations
  (OpenSSF Compiler Hardening Guide), CI/CD pipelines (SLSA v1.1, SHA pinning, minimal
  permissions, anti-script-injection), and container or Kubernetes manifests (NIST SP
  800-190), then verifies edits offline with remediation_verify.py check-hardening.
---

# Build, CI/CD & Runtime Hardening (SSDF PW.6, SLSA v1.1, OpenSSF & NIST SP 800-190)

Translates build-integrity and infrastructure hardening requirements into concrete, tested edits across toolchains, CI workflows, Dockerfiles, Compose files, and Kubernetes manifests.

Read [references/hardening-recipes.md](references/hardening-recipes.md) for exact OpenSSF compiler flags, SLSA v1.1 GitHub Actions patterns, and NIST SP 800-190 container/K8s hardening manifests.

## Procedure

### 1. Native Compiler & Linker Hardening (`SSDF PW.6`, OpenSSF Guide)

For C/C++ Makefiles, CMake, Meson, or Bazel builds:

1. Apply baseline compile-time and runtime hardening flags:
   - Warnings & format security: `-O2 -Wall -Wformat -Wformat=2 -Wconversion -Wimplicit-fallthrough -Werror=format-security`
   - Buffer/STL bounds & flex arrays: `-U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=3 -D_GLIBCXX_ASSERTIONS -fstrict-flex-arrays=3`
   - Stack & control-flow protection: `-fstack-clash-protection -fstack-protector-strong`, plus `-fcf-protection=full -fzero-call-used-regs=used-gpr` (`x86_64`) or `-mbranch-protection=standard -fzero-call-used-regs=used-gpr` (`aarch64`).
   - Position independence & linker hardening: `-fPIE -pie` (executables) or `-fPIC -shared` (shared libs), `-Wl,-z,nodlopen -Wl,-z,noexecstack -Wl,-z,relro -Wl,-z,now -Wl,--as-needed -Wl,--no-copy-dt-needed-entries`.
   - Production safety flags: `-fno-delete-null-pointer-checks -fno-strict-overflow -fno-strict-aliasing -ftrivial-auto-var-init=zero`.
2. Avoid blanket `-Werror` in distributed source tarballs (use targeted `-Werror=<flag>` instead so downstream compiler upgrades do not break builds); keep blanket `-Werror` in CI/dev builds only.

### 2. CI/CD Supply-Chain Hardening (`SLSA v1.1`, `SSDF PS`)

For GitHub Actions / CI workflows:

1. **Pin every third-party action to its full 40-character commit SHA** with a human-readable version tag comment (`uses: actions/checkout@<40-hex-sha> # v4.x.y`).
2. **Declare least-privilege `permissions:`** at workflow top level (`permissions: {}` or `contents: read`) and grant write scopes only on the single job that requires them.
3. **Eliminate CI script injection (`CWE-78`)**: Never interpolate untrusted event expressions (`${{ github.event.issue.title }}`, `${{ github.event.pull_request.body }}`, `${{ github.head_ref }}`, etc.) directly inside `run:` shell scripts—bind them to `env:` variables and quote `"$VAR"` in POSIX shell.
4. **Harden `pull_request_target`**: Never check out and execute untrusted PR head code in a privileged `pull_request_target` job.
5. **Artifact integrity**: Enable signed SLSA Build L2/L3 provenance attestations, OIDC short-lived cloud/registry tokens (instead of static long-lived secrets), and lockfile-enforced reproducible installs (`npm ci`, `uv sync --frozen`, `pip install --require-hashes`).

### 3. Container & Kubernetes Runtime Hardening (`NIST SP 800-190`)

1. **Dockerfile**:
   - Use multi-stage builds and minimal/distroless runtime bases pinned to immutable `@sha256:` digests (never `:latest`).
   - Create and switch to a dedicated non-root `USER` (numeric UID/GID) in the final runtime stage.
   - Replace `ADD https://...` and remote download-to-shell pipes (`curl`/`wget` piped into a shell) with verified checksummed downloads or OS packages; never bake credentials into `ENV`, `ARG`, or image layers (use BuildKit `--mount=type=secret` during build).
   - Add `.dockerignore` excluding `.git`, `.env*`, keys, and local build artifacts.
2. **Kubernetes / Compose**:
   - Set `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities: { drop: ["ALL"] }`, and `seccompProfile: { type: RuntimeDefault }`.
   - Disable `privileged`, `hostNetwork`, `hostPID`, `hostIPC`, and `automountServiceAccountToken` (unless the workload calls the K8s API).
   - Define explicit CPU/memory `requests` and `limits`, plus egress/ingress `NetworkPolicy`.

### 4. Verify Hardening Edits Offline

Run the bundled deterministic verifier against every modified file/directory:

```bash
RV_CLI="$HOME/.gemini/config/plugins/cyber-implementer/scripts/remediation_verify.py"
[ -f "$RV_CLI" ] || RV_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-implementer/scripts/remediation_verify.py"

python3 -B "$RV_CLI" check-hardening <path> --kind auto --json
```

Resolve every reported error (and inspect warnings), then verify the project still builds and passes tests cleanly.

### 5. Optional Local CLI Double-Check (When Installed on `PATH`)

When deterministic local verifiers are available, run a targeted check on the files you modified (do not install new tools silently):
- **GitHub Actions**: `zizmor --offline --format json .github/workflows` to catch template injection, unpinned actions, artifact poisoning, and credential persistence beyond regex checks.
- **Containers / K8s / Terraform**: `trivy config --format json <modified-path>` to verify zero residual high/critical IaC misconfigurations (never run `trivy vuln` for CVE triage here—defer SCA to `cyber-cve-researcher`).
- **Pre-commit secret hygiene**: `betterleaks dir <modified-path> --redact --no-banner` to confirm no credentials were introduced in new configs or fixtures.

## Scope Boundary

- Use `check-hardening` to verify hardening changes you implement; defer independent organization-wide compliance and IaC/CI audits to `cyber-auditor`.
