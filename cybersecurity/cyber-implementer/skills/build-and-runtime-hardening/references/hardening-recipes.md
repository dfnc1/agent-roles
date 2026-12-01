# Build, CI/CD & Runtime Hardening Recipes

Reference aligned with **NIST SP 800-218 SSDF v1.1 (`PW.6`, `PS`)**, **OpenSSF Compiler Options Hardening Guide for C and C++**, **SLSA Specification v1.1**, and **NIST SP 800-190 (*Application Container Security Guide*)**.

## 1. OpenSSF C/C++ Compiler & Linker Hardening Flags (`PW.6`)

Baseline GCC / Clang production flags:

```makefile
HARDEN_CFLAGS := \
  -O2 -Wall -Wformat -Wformat=2 -Wconversion -Wimplicit-fallthrough \
  -Werror=format-security \
  -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=3 \
  -fstrict-flex-arrays=3 \
  -fstack-clash-protection -fstack-protector-strong \
  -fno-delete-null-pointer-checks -fno-strict-overflow -fno-strict-aliasing \
  -ftrivial-auto-var-init=zero \
  -fPIE

HARDEN_CXXFLAGS := $(HARDEN_CFLAGS) \
  -D_GLIBCXX_ASSERTIONS \
  -D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST

HARDEN_LDFLAGS := \
  -pie \
  -Wl,-z,nodlopen -Wl,-z,noexecstack \
  -Wl,-z,relro -Wl,-z,now \
  -Wl,--as-needed -Wl,--no-copy-dt-needed-entries
```

Architecture & toolchain additions:
- **x86_64**: `-fcf-protection=full -fzero-call-used-regs=used-gpr`
- **aarch64**: `-mbranch-protection=standard -fzero-call-used-regs=used-gpr`
- **Shared libraries**: replace `-fPIE` / `-pie` with `-fPIC` / `-shared`
- **GCC extra**: `-Wtrampolines -fzero-init-padding-bits=all -Wbidi-chars=any` (for LTR source)
- **C obsolete construct guards**: `-Werror=implicit -Werror=incompatible-pointer-types -Werror=int-conversion`
- Keep blanket `-Werror` in CI/dev only—not in distributed source archives.

## 2. Hardened GitHub Actions Workflow (`SLSA v1.1`, `SSDF PS`)

```yaml
name: ci-hardened
on:
  pull_request:
  push:
    branches: [main]

# Default to zero permissions at workflow level; grant minimal per-job scopes
permissions: {}

jobs:
  test-and-build:
    runs-on: ubuntu-24.04
    permissions:
      contents: read
    steps:
      # Pin EVERY third-party action to its full 40-char commit SHA
      - name: Checkout
        uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          persist-credentials: false

      # Pass untrusted event metadata via env:, NEVER directly inside run:
      - name: Log PR title safely
        env:
          PR_TITLE: ${{ github.event.pull_request.title }}
        run: |
          printf 'Checking PR: %s\n' "$PR_TITLE"
```

SLSA Build L2/L3 release additions:
- Use `id-token: write` + `attestations: write` (or SLSA generic/container generator) **only** on the isolated release job.
- Enforce lockfiles (`npm ci`, `uv sync --frozen`, `pip install --require-hashes`) and disable credential persistence on `actions/checkout` (`persist-credentials: false`).
- Never checkout `${{ github.event.pull_request.head.sha }}` inside a `pull_request_target` workflow.

## 3. Hardened Multi-Stage Dockerfile (`NIST SP 800-190`)

```dockerfile
# Pin base images by immutable sha256 digest (replace with current verified digest)
FROM python:3.12-slim@sha256:0000000000000000000000000000000000000000000000000000000000000001 AS builder
WORKDIR /build
COPY pyproject.toml uv.lock ./
# Install dependencies deterministically into an isolated venv

FROM python:3.12-slim@sha256:0000000000000000000000000000000000000000000000000000000000000001 AS runtime
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid 10001 --shell /usr/sbin/nologin --no-create-home app
WORKDIR /app
COPY --from=builder --chown=10001:10001 /build /app
USER 10001:10001
ENTRYPOINT ["python3", "-B", "-m", "app"]
```

Key container invariants:
- No `:latest` tags; pin immutable `@sha256:` digests.
- Final stage switches to numeric non-root `USER`.
- No secrets in `ENV` or `ARG`; no `ADD http(s)://...`; no remote download-to-shell pipes (`curl`/`wget` into a shell); no `chmod 777`.

## 4. Hardened Kubernetes Pod & Container `securityContext` (`NIST SP 800-190`)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: billing-api
spec:
  template:
    spec:
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: ghcr.io/org/billing-api@sha256:0000000000000000000000000000000000000000000000000000000000000002
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "500m"
              memory: "256Mi"
          volumeMounts:
            - name: tmp
              mountPath: /tmp
      volumes:
        - name: tmp
          emptyDir:
            sizeLimit: "64Mi"
```
