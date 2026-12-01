#!/usr/bin/env python3
"""Offline infrastructure & CI/CD configuration hardening scanner.

Stdlib Python 3 only. Performs zero network calls and zero subprocess calls.
Audits Dockerfiles, Docker Compose, GitHub Actions workflows, Kubernetes
manifests, and Terraform configurations with exact file:line evidence.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".next",
    "target",
}

NON_PROD_RE = re.compile(
    r"(?:^|[/_.-])(test|tests|spec|fixture|fixtures|mock|mocks|example|examples|sample|samples|doc|docs|demo)(?:[/_.-]|$)",
    re.IGNORECASE,
)

SENSITIVE_DOCKER_VAR_RE = re.compile(
    r"(?i)(?:password|passwd|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|auth[_-]?key|client[_-]?secret)"
)

DOWNLOAD_CMD_RE = re.compile(r"(?i)\b(?:curl|wget)\b")
SHELL_INTERPRETERS = {"sh", "bash", "ash", "dash", "zsh", "/bin/sh", "/bin/bash"}


def has_pipe_to_shell(command: str) -> bool:
    """Detect download commands (`curl`/`wget`) piped into a shell interpreter."""
    for segment in re.split(r"(?:&&|\|\||;|\n)", command):
        if "|" not in segment:
            continue
        stages = segment.split("|")
        for idx in range(len(stages) - 1):
            if not DOWNLOAD_CMD_RE.search(stages[idx]):
                continue
            rhs_tokens = stages[idx + 1].strip().split()
            for tok in rhs_tokens[:3]:
                cleaned = tok.strip("\"'").lower()
                if cleaned in SHELL_INTERPRETERS:
                    return True
    return False

SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")

SENSITIVE_TF_PORTS = {0, 22, 1433, 2375, 3306, 3389, 5432, 6379, 9200, 27017}

SAFE_GHA_EVENT_FIELDS = {
    "github.event.number",
    "github.event.pull_request.number",
    "github.event.issue.number",
    "github.event.pull_request.draft",
    "github.event.action",
}


@dataclass
class Finding:
    rule_id: str
    severity: str
    standard: str
    scope: str
    file: str
    line: int
    message: str
    remediation: str


def classify_scope(rel_path: str) -> str:
    norm = rel_path.replace("\\", "/")
    return "non-prod" if NON_PROD_RE.search(norm) else "prod"


def is_binary_file(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return b"\x00" in fh.read(8192)
    except OSError:
        return True


def is_dockerfile(path: Path) -> bool:
    name = path.name.lower()
    return name == "dockerfile" or name.startswith("dockerfile.") or name.endswith(".dockerfile")


def is_compose_file(rel_path: str) -> bool:
    name = Path(rel_path).name.lower()
    return "compose" in name and name.endswith((".yml", ".yaml"))


def is_gha_workflow(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lower()
    return (
        norm.startswith(".github/workflows/") or "/.github/workflows/" in norm
    ) and norm.endswith((".yml", ".yaml"))


def join_dockerfile_lines(raw_lines: Sequence[str]) -> List[Tuple[int, str]]:
    """Combine backslash-continued Dockerfile lines while preserving start line."""
    instructions: List[Tuple[int, str]] = []
    buf: List[str] = []
    start_line = 0
    for idx, raw in enumerate(raw_lines, start=1):
        stripped = raw.strip()
        if not buf:
            if not stripped or stripped.startswith("#"):
                continue
            start_line = idx
        elif stripped.startswith("#"):
            continue
        if stripped.endswith("\\"):
            buf.append(stripped[:-1].rstrip())
        else:
            buf.append(stripped)
            instructions.append((start_line, " ".join(part for part in buf if part)))
            buf = []
    if buf:
        instructions.append((start_line, " ".join(part for part in buf if part)))
    return instructions


def audit_dockerfile(rel_path: str, text: str) -> List[Finding]:
    findings: List[Finding] = []
    scope = classify_scope(rel_path)
    instructions = join_dockerfile_lines(text.splitlines())
    if not instructions:
        return findings

    stage_aliases: set[str] = set()
    final_from_line = 1
    final_stage_user: Optional[Tuple[int, str]] = None
    has_healthcheck = False

    for line_no, inst in instructions:
        parts = inst.split(None, 1)
        if not parts:
            continue
        keyword = parts[0].upper()
        rest = parts[1].strip() if len(parts) > 1 else ""

        if keyword == "FROM":
            final_from_line = line_no
            final_stage_user = None
            tokens = rest.split()
            idx = 0
            while idx < len(tokens) and tokens[idx].startswith("--"):
                idx += 1
            if idx < len(tokens):
                image = tokens[idx]
                if idx + 2 < len(tokens) and tokens[idx + 1].upper() == "AS":
                    stage_aliases.add(tokens[idx + 2].lower())
                img_low = image.lower()
                is_var_only = image.startswith("$") and ":" not in image and "@" not in image
                if img_low != "scratch" and img_low not in stage_aliases and not is_var_only:
                    has_digest = "@sha256:" in img_low
                    if not has_digest:
                        if img_low.endswith(":latest"):
                            findings.append(
                                Finding(
                                    rule_id="DOCKER-002",
                                    severity="medium",
                                    standard="DOCKER-002 / CIS Docker 4.1 / CICD-SEC-8",
                                    scope=scope,
                                    file=rel_path,
                                    line=line_no,
                                    message=f"Base image `{image}` uses mutable `:latest` tag.",
                                    remediation="Pin the base image to an explicit version tag and immutable `@sha256:` digest.",
                                )
                            )
                        elif ":" not in image.rsplit("/", 1)[-1]:
                            findings.append(
                                Finding(
                                    rule_id="DOCKER-002",
                                    severity="medium",
                                    standard="DOCKER-002 / CIS Docker 4.1 / CICD-SEC-8",
                                    scope=scope,
                                    file=rel_path,
                                    line=line_no,
                                    message=f"Base image `{image}` omits an explicit version tag or digest.",
                                    remediation="Pin the base image to a specific version tag and `@sha256:` digest.",
                                )
                            )

        elif keyword == "USER":
            final_stage_user = (line_no, rest.split()[0] if rest else "")

        elif keyword == "RUN":
            if has_pipe_to_shell(rest):
                findings.append(
                    Finding(
                        rule_id="DOCKER-003",
                        severity="high",
                        standard="DOCKER-003 / CWE-829 / CICD-SEC-8",
                        scope=scope,
                        file=rel_path,
                        line=line_no,
                        message="RUN instruction pipes remote download (`curl`/`wget`) directly into a shell.",
                        remediation="Download artifacts, verify checksum/signature, and execute without piping remote scripts to a shell.",
                    )
                )

        elif keyword in {"ENV", "ARG"}:
            # Extract variable names only; never echo values.
            var_names: List[str] = []
            if "=" in rest:
                for m in re.finditer(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_]*)=", rest):
                    var_names.append(m.group(1))
            elif rest:
                var_names.append(rest.split()[0])
            for var in var_names:
                if SENSITIVE_DOCKER_VAR_RE.search(var):
                    findings.append(
                        Finding(
                            rule_id="DOCKER-004",
                            severity="high",
                            standard="DOCKER-004 / OWASP ASVS v5.0.0-13.3.1 / CWE-798",
                            scope=scope,
                            file=rel_path,
                            line=line_no,
                            message=f"Sensitive variable name `{var}` declared in `{keyword}` instruction (persists in image metadata/history).",
                            remediation="Use BuildKit secret mounts (`RUN --mount=type=secret,...`) or runtime secret injection instead of ENV/ARG.",
                        )
                    )

        elif keyword == "ADD":
            if re.search(r"(?i)\bhttps?://", rest):
                findings.append(
                    Finding(
                        rule_id="DOCKER-005",
                        severity="medium",
                        standard="DOCKER-005 / CIS Docker 4.9 / CWE-829",
                        scope=scope,
                        file=rel_path,
                        line=line_no,
                        message="ADD fetches a remote HTTP(S) URL without integrity verification.",
                        remediation="Prefer COPY for local files, or fetch with curl/wget and verify a SHA-256 checksum.",
                    )
                )

        elif keyword == "HEALTHCHECK":
            if not rest.upper().startswith("NONE"):
                has_healthcheck = True

        elif keyword == "EXPOSE":
            for token in rest.split():
                port_part = token.split("/", 1)[0]
                if port_part in {"22", "2375"}:
                    findings.append(
                        Finding(
                            rule_id="DOCKER-007",
                            severity="high",
                            standard="DOCKER-007 / CWE-284",
                            scope=scope,
                            file=rel_path,
                            line=line_no,
                            message=f"Container exposes high-risk port `{port_part}`.",
                            remediation="Remove SSH (22) or unencrypted Docker daemon (2375) exposure from container images.",
                        )
                    )

    if final_stage_user is None:
        findings.append(
            Finding(
                rule_id="DOCKER-001",
                severity="high",
                standard="DOCKER-001 / OWASP ASVS v5.0.0-13.1.1 / CIS Docker 4.1",
                scope=scope,
                file=rel_path,
                line=final_from_line,
                message="Final build stage does not specify a non-root `USER` instruction.",
                remediation="Create and switch to a dedicated non-root user (e.g., `USER 10001:10001`) in the final stage.",
            )
        )
    else:
        u_line, u_val = final_stage_user
        primary_user = u_val.split(":", 1)[0].strip().lower()
        if primary_user in {"root", "0"}:
            findings.append(
                Finding(
                    rule_id="DOCKER-001",
                    severity="high",
                    standard="DOCKER-001 / OWASP ASVS v5.0.0-13.1.1 / CIS Docker 4.1",
                    scope=scope,
                    file=rel_path,
                    line=u_line,
                    message=f"Final build stage runs as root (`USER {u_val}`).",
                    remediation="Switch to a dedicated non-root UID/GID before `ENTRYPOINT`/`CMD`.",
                )
            )

    if not has_healthcheck:
        findings.append(
            Finding(
                rule_id="DOCKER-006",
                severity="low",
                standard="DOCKER-006 / CIS Docker 4.6",
                scope=scope,
                file=rel_path,
                line=final_from_line,
                message="Dockerfile does not define a `HEALTHCHECK` instruction.",
                remediation="Add a `HEALTHCHECK` instruction (or document orchestrator readiness/liveness probes).",
            )
        )

    return findings


def strip_yaml_comment(line: str) -> str:
    in_single = False
    in_double = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx]
    return line


def audit_compose(rel_path: str, text: str) -> List[Finding]:
    findings: List[Finding] = []
    scope = classify_scope(rel_path)
    lines = text.splitlines()
    in_cap_add = False
    cap_add_indent = -1

    for line_no, raw in enumerate(lines, start=1):
        code = strip_yaml_comment(raw).rstrip()
        if not code.strip():
            continue
        indent = len(code) - len(code.lstrip(" "))
        stripped = code.strip()

        if in_cap_add:
            if indent <= cap_add_indent and not stripped.startswith("-"):
                in_cap_add = False
            elif stripped.startswith("-"):
                cap = stripped[1:].strip().strip("\"'").upper()
                if cap in {"ALL", "SYS_ADMIN", "CAP_SYS_ADMIN"}:
                    findings.append(
                        Finding(
                            rule_id="COMPOSE-005",
                            severity="high",
                            standard="COMPOSE-005 / CIS Docker 5.3 / CWE-250",
                            scope=scope,
                            file=rel_path,
                            line=line_no,
                            message=f"Service adds dangerous Linux capability `{cap}`.",
                            remediation="Drop `ALL` capabilities (`cap_drop: [ALL]`) and avoid `ALL` or `SYS_ADMIN`.",
                        )
                    )

        if re.search(r"^\s*privileged\s*:\s*true\b", code, re.IGNORECASE):
            findings.append(
                Finding(
                    rule_id="COMPOSE-001",
                    severity="critical",
                    standard="COMPOSE-001 / CIS Docker 5.4 / CWE-250",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message="Compose service runs with `privileged: true`.",
                    remediation="Remove `privileged: true` and grant only minimal required capabilities/devices.",
                )
            )
        if re.search(r"^\s*network_mode\s*:\s*['\"]?host['\"]?\b", code, re.IGNORECASE):
            findings.append(
                Finding(
                    rule_id="COMPOSE-002",
                    severity="high",
                    standard="COMPOSE-002 / CIS Docker 5.9 / CWE-284",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message="Compose service shares host network namespace (`network_mode: host`).",
                    remediation="Use an isolated bridge network and publish only required ports.",
                )
            )
        if re.search(r"^\s*pid\s*:\s*['\"]?host['\"]?\b", code, re.IGNORECASE):
            findings.append(
                Finding(
                    rule_id="COMPOSE-003",
                    severity="high",
                    standard="COMPOSE-003 / CIS Docker 5.15 / CWE-284",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message="Compose service shares host PID namespace (`pid: host`).",
                    remediation="Remove `pid: host` so container processes remain isolated from host processes.",
                )
            )
        if "/var/run/docker.sock" in code:
            findings.append(
                Finding(
                    rule_id="COMPOSE-004",
                    severity="critical",
                    standard="COMPOSE-004 / CIS Docker 5.31 / CWE-250",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message="Compose service bind-mounts `/var/run/docker.sock` (host root-equivalent access).",
                    remediation="Remove the Docker socket mount or isolate behind a tightly scoped socket proxy.",
                )
            )
        m_cap = re.match(r"^(\s*)cap_add\s*:(.*)$", code, re.IGNORECASE)
        if m_cap:
            cap_add_indent = len(m_cap.group(1))
            rhs = m_cap.group(2).strip()
            if rhs:
                for cap in re.findall(r"\b(?:ALL|SYS_ADMIN|CAP_SYS_ADMIN)\b", rhs.upper()):
                    findings.append(
                        Finding(
                            rule_id="COMPOSE-005",
                            severity="high",
                            standard="COMPOSE-005 / CIS Docker 5.3 / CWE-250",
                            scope=scope,
                            file=rel_path,
                            line=line_no,
                            message=f"Service adds dangerous Linux capability `{cap}`.",
                            remediation="Drop `ALL` capabilities (`cap_drop: [ALL]`) and avoid `ALL` or `SYS_ADMIN`.",
                        )
                    )
            else:
                in_cap_add = True

    return findings


def audit_gha(rel_path: str, text: str) -> List[Finding]:
    findings: List[Finding] = []
    scope = classify_scope(rel_path)
    lines = text.splitlines()

    has_pr_target = any(
        re.search(r"\bpull_request_target\b", strip_yaml_comment(ln)) for ln in lines
    )
    has_top_level_permissions = False
    has_write_all = False

    in_run_block = False
    run_indent = -1
    in_checkout_step = False
    checkout_indent = -1

    for line_no, raw in enumerate(lines, start=1):
        code = strip_yaml_comment(raw).rstrip()
        if not code.strip():
            continue
        indent = len(code) - len(code.lstrip(" "))
        stripped = code.strip()

        # Track top-level permissions
        if indent == 0 and re.match(r"^permissions\s*:", stripped):
            has_top_level_permissions = True

        if re.search(r"\bpermissions\s*:\s*['\"]?write-all['\"]?\b", code, re.IGNORECASE):
            has_write_all = True
            findings.append(
                Finding(
                    rule_id="GHA-004",
                    severity="high",
                    standard="GHA-004 / CICD-SEC-2 / CWE-250",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message="Workflow grants `permissions: write-all` to `GITHUB_TOKEN`.",
                    remediation="Set top-level `permissions: read-all` or `{}` and grant minimal per-job permissions.",
                )
            )

        # Multiline run: block check
        if in_run_block:
            if indent <= run_indent:
                in_run_block = False
            else:
                _check_gha_run_injection(findings, scope, rel_path, line_no, code)

        # Single-line or start of multiline run:
        m_run = re.match(r"^(\s*(?:-\s+)?)run\s*:(.*)$", code)
        if m_run:
            run_indent = len(m_run.group(1))
            rhs = m_run.group(2).strip()
            if rhs in {"|", "|-", "|+", ">", ">-", ">+"}:
                in_run_block = True
            else:
                _check_gha_run_injection(findings, scope, rel_path, line_no, rhs)

        # Checkout step tracking for pull_request_target
        if in_checkout_step and (
            indent < checkout_indent or (indent == checkout_indent and stripped.startswith("- "))
        ):
            in_checkout_step = False
        if has_pr_target and in_checkout_step:
            if re.search(
                r"ref\s*:.*(?:github\.event\.pull_request\.head|github\.head_ref)",
                code,
            ):
                findings.append(
                    Finding(
                        rule_id="GHA-001",
                        severity="critical",
                        standard="GHA-001 / CICD-SEC-4 / CWE-94",
                        scope=scope,
                        file=rel_path,
                        line=line_no,
                        message="Workflow triggered by `pull_request_target` checks out untrusted PR head ref.",
                        remediation="Do not check out and execute untrusted PR code in `pull_request_target`; use `pull_request` or split privileged steps.",
                    )
                )

        # Action pinning check
        m_uses = re.match(r"^(\s*)(?:-\s+)?uses\s*:\s*['\"]?([^#\s'\"]+)['\"]?", code)
        if m_uses:
            action = m_uses.group(2)
            if "actions/checkout@" in action:
                in_checkout_step = True
                checkout_indent = len(m_uses.group(1))
            if not action.startswith(("./", "docker://")) and "@" in action:
                _, ref = action.rsplit("@", 1)
                if not SHA40_RE.match(ref):
                    findings.append(
                        Finding(
                            rule_id="GHA-003",
                            severity="medium",
                            standard="GHA-003 / CICD-SEC-8 / CWE-829",
                            scope=scope,
                            file=rel_path,
                            line=line_no,
                            message=f"Third-party action `{action}` is not pinned to a 40-character commit SHA.",
                            remediation="Pin `uses:` to the full 40-character commit SHA with an inline version comment.",
                        )
                    )

    if not has_top_level_permissions and not has_write_all:
        findings.append(
            Finding(
                rule_id="GHA-004",
                severity="medium",
                standard="GHA-004 / CICD-SEC-2 / CWE-250",
                scope=scope,
                file=rel_path,
                line=1,
                message="Workflow omits a top-level `permissions:` block (falls back to repository default token scope).",
                remediation="Add explicit top-level `permissions: {}` or `permissions: { contents: read }` and elevate only per job.",
            )
        )

    return findings


def _check_gha_run_injection(
    findings: List[Finding], scope: str, rel_path: str, line_no: int, text: str
) -> None:
    for expr in re.findall(r"\$\{\{\s*([^}]+?)\s*\}\}", text):
        cleaned = expr.strip()
        if cleaned in SAFE_GHA_EVENT_FIELDS:
            continue
        if "github.event." in cleaned or "github.head_ref" in cleaned:
            findings.append(
                Finding(
                    rule_id="GHA-002",
                    severity="high",
                    standard="GHA-002 / CICD-SEC-4 / CWE-78",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message=f"Untrusted expression `${{{{ {cleaned} }}}}` interpolated directly inside a `run:` shell block.",
                    remediation="Pass untrusted context through a step `env:` variable and quote `\"$VAR\"` in the shell script.",
                )
            )


def is_k8s_manifest(text: str) -> bool:
    return bool(
        re.search(r"(?m)^apiVersion\s*:\s*\S+", text)
        and re.search(r"(?m)^kind\s*:\s*\S+", text)
    )


def audit_k8s(rel_path: str, text: str) -> List[Finding]:
    findings: List[Finding] = []
    scope = classify_scope(rel_path)

    checks = (
        (
            "K8S-001",
            "critical",
            "K8S-001 / CIS K8s 5.2.1 / CWE-250",
            re.compile(r"^\s*privileged\s*:\s*true\b", re.IGNORECASE),
            "Container sets `privileged: true`.",
            "Remove `privileged: true` and enforce Kubernetes Restricted Pod Security Standards.",
        ),
        (
            "K8S-002",
            "high",
            "K8S-002 / CIS K8s 5.2.5 / CWE-250",
            re.compile(r"^\s*allowPrivilegeEscalation\s*:\s*true\b", re.IGNORECASE),
            "Container sets `allowPrivilegeEscalation: true`.",
            "Set `allowPrivilegeEscalation: false` in container `securityContext`.",
        ),
        (
            "K8S-003",
            "high",
            "K8S-003 / CIS K8s 5.2.6 / CWE-250",
            re.compile(r"^\s*runAsNonRoot\s*:\s*false\b", re.IGNORECASE),
            "Workload explicitly disables `runAsNonRoot` (`runAsNonRoot: false`).",
            "Set `runAsNonRoot: true` and specify a non-zero `runAsUser`.",
        ),
        (
            "K8S-004",
            "high",
            "K8S-004 / CIS K8s 5.2.4 / CWE-284",
            re.compile(r"^\s*hostNetwork\s*:\s*true\b", re.IGNORECASE),
            "Pod enables `hostNetwork: true`.",
            "Disable `hostNetwork` unless strictly required for CNI/node infrastructure.",
        ),
        (
            "K8S-005",
            "high",
            "K8S-005 / CIS K8s 5.2.2 / CWE-284",
            re.compile(r"^\s*hostPID\s*:\s*true\b", re.IGNORECASE),
            "Pod enables `hostPID: true`.",
            "Remove `hostPID: true` to isolate container processes from the host.",
        ),
        (
            "K8S-006",
            "high",
            "K8S-006 / CIS K8s 5.2.12 / CWE-552",
            re.compile(r"^\s*hostPath\s*:", re.IGNORECASE),
            "Pod mounts a node filesystem volume via `hostPath`.",
            "Replace `hostPath` with `emptyDir`, ConfigMap/Secret, or managed PersistentVolumes.",
        ),
    )

    for line_no, raw in enumerate(text.splitlines(), start=1):
        code = strip_yaml_comment(raw).rstrip()
        if not code.strip():
            continue
        for rule_id, sev, std, pat, msg, rem in checks:
            if pat.search(code):
                findings.append(
                    Finding(
                        rule_id=rule_id,
                        severity=sev,
                        standard=std,
                        scope=scope,
                        file=rel_path,
                        line=line_no,
                        message=msg,
                        remediation=rem,
                    )
                )

    return findings


def strip_tf_comment(line: str, in_block_comment: bool = False) -> Tuple[str, bool]:
    out: List[str] = []
    in_quote = False
    idx = 0
    n = len(line)
    while idx < n:
        ch = line[idx]
        if in_block_comment:
            if ch == "*" and idx + 1 < n and line[idx + 1] == "/":
                in_block_comment = False
                idx += 2
                continue
            idx += 1
            continue
        if ch == '"' and (idx == 0 or line[idx - 1] != "\\"):
            in_quote = not in_quote
            out.append(ch)
            idx += 1
            continue
        if not in_quote:
            if ch == "#":
                break
            if ch == "/" and idx + 1 < n and line[idx + 1] == "/":
                break
            if ch == "/" and idx + 1 < n and line[idx + 1] == "*":
                in_block_comment = True
                idx += 2
                continue
        out.append(ch)
        idx += 1
    return "".join(out), in_block_comment


def audit_terraform(rel_path: str, text: str) -> List[Finding]:
    findings: List[Finding] = []
    scope = classify_scope(rel_path)
    lines = text.splitlines()

    # Track ingress block scopes via brace nesting
    block_stack: List[dict] = []
    in_block_comment = False

    for line_no, raw in enumerate(lines, start=1):
        code, in_block_comment = strip_tf_comment(raw, in_block_comment)
        code = code.strip()
        if not code:
            continue

        # Direct attribute rules
        m_acl = re.search(
            r'\bacl\s*=\s*"(public-read|public-read-write|authenticated-read)"',
            code,
            re.IGNORECASE,
        )
        if m_acl:
            findings.append(
                Finding(
                    rule_id="TF-002",
                    severity="critical",
                    standard="TF-002 / OWASP ASVS v5.0.0-13.1.1 / CWE-732",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message=f"Storage bucket configures public ACL `{m_acl.group(1)}`.",
                    remediation="Set bucket ACL to `private` and enforce public access block settings.",
                )
            )

        m_enc = re.search(r"\b(storage_encrypted|encrypted)\s*=\s*false\b", code, re.IGNORECASE)
        if m_enc:
            findings.append(
                Finding(
                    rule_id="TF-003",
                    severity="high",
                    standard="TF-003 / OWASP ASVS v5.0.0-11.1.1 / CWE-311",
                    scope=scope,
                    file=rel_path,
                    line=line_no,
                    message=f"Resource disables encryption at rest (`{m_enc.group(1)} = false`).",
                    remediation="Enable encryption at rest (`encrypted = true` / `storage_encrypted = true`) with KMS keys.",
                )
            )

        # Detect start of ingress or security_group_rule blocks
        opens = code.count("{")
        closes = code.count("}")

        if opens > 0:
            kind = "other"
            if re.match(r'^ingress\b', code) or re.match(
                r'^resource\s+"aws_vpc_security_group_ingress_rule"(?:\s|$)', code
            ):
                kind = "ingress"
            elif re.match(r'^resource\s+"aws_security_group_rule"(?:\s|$)', code):
                kind = "sg_rule"
            for i in range(opens):
                block_stack.append(
                    {
                        "kind": kind if i == 0 else "other",
                        "is_ingress": kind == "ingress",
                        "ports": [],
                        "open_cidr_lines": [],
                        "all_proto": False,
                    }
                )

        # Record attributes into enclosing ingress / sg_rule block
        target_ctx = None
        for ctx in reversed(block_stack):
            if ctx["kind"] in {"ingress", "sg_rule"}:
                target_ctx = ctx
                break

        if target_ctx is not None:
            if re.search(r'\btype\s*=\s*"ingress"', code, re.IGNORECASE):
                target_ctx["is_ingress"] = True
            for m_port in re.finditer(r"\b(?:from_port|to_port)\s*=\s*(\d+)", code):
                target_ctx["ports"].append(int(m_port.group(1)))
            if re.search(r'\b(?:ip_)?protocol\s*=\s*"-1"', code):
                target_ctx["all_proto"] = True
            if '"0.0.0.0/0"' in code or '"::/0"' in code:
                target_ctx["open_cidr_lines"].append(line_no)

        for _ in range(closes):
            if not block_stack:
                break
            finished = block_stack.pop()
            if finished["is_ingress"] and finished["open_cidr_lines"]:
                ports = set(finished["ports"])
                risky_ports = sorted(ports & SENSITIVE_TF_PORTS)
                all_ports = finished["all_proto"] or (0 in ports) or (65535 in ports)
                if risky_ports or all_ports or not ports.issubset({80, 443}):
                    port_desc = (
                        "all ports"
                        if all_ports
                        else f"port(s) {', '.join(str(p) for p in sorted(ports)) or 'unspecified'}"
                    )
                    for cidr_line in finished["open_cidr_lines"]:
                        findings.append(
                            Finding(
                                rule_id="TF-001",
                                severity="high",
                                standard="TF-001 / OWASP ASVS v5.0.0-13.1.1 / CWE-284",
                                scope=scope,
                                file=rel_path,
                                line=cidr_line,
                                message=f"Security group ingress opens {port_desc} to the public internet (`0.0.0.0/0` or `::/0`).",
                                remediation="Restrict ingress CIDR blocks to trusted corporate/VPN ranges or bastion/SSM access.",
                            )
                        )

    return findings


def iter_target_files(root: Path) -> List[Path]:
    if root.is_file():
        return [] if root.is_symlink() else [root]
    result: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if not fpath.is_symlink():
                result.append(fpath)
    return result


def format_markdown(target: Path, files_audited: int, findings: Sequence[Finding]) -> str:
    sev_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    ordered = sorted(
        findings,
        key=lambda f: (0 if f.scope == "prod" else 1, sev_order.get(f.severity, 9), f.file, f.line),
    )
    prod_count = sum(1 for f in ordered if f.scope == "prod")
    non_prod_count = len(ordered) - prod_count

    lines = [
        f"# Configuration Hardening Audit: `{target}`",
        "",
        f"- **Config files audited:** {files_audited}",
        f"- **Findings:** {len(ordered)} total ({prod_count} `prod`, {non_prod_count} `non-prod`)",
        "",
    ]
    if not ordered:
        lines.append("No configuration hardening issues detected across supported config types.")
        return "\n".join(lines)

    lines.extend(
        [
            "| Rule | Severity | Scope | Location | Finding | Standard |",
            "|---|---|---|---|---|---|",
        ]
    )
    for f in ordered:
        lines.append(
            f"| `{f.rule_id}` | {f.severity} | {f.scope} | `{f.file}:{f.line}` | {f.message} | {f.standard} |"
        )
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Offline hardening auditor for Dockerfiles, Compose, GitHub Actions, Kubernetes, and Terraform."
    )
    parser.add_argument("path", nargs="?", default=".", help="Target file or directory to audit.")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON.")
    args = parser.parse_args(argv)

    root = Path(args.path).resolve()
    if not root.exists():
        print(f"Error: target path does not exist: {root}", file=sys.stderr)
        return 2

    findings: List[Finding] = []
    files_audited = 0

    for fpath in iter_target_files(root):
        rel = fpath.name if root.is_file() else fpath.relative_to(root).as_posix()
        suffix = fpath.suffix.lower()
        is_df = is_dockerfile(fpath)
        is_tf = suffix == ".tf"
        is_yaml = suffix in {".yml", ".yaml"}

        if not (is_df or is_tf or is_yaml):
            continue
        if is_binary_file(fpath):
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        if is_df:
            files_audited += 1
            findings.extend(audit_dockerfile(rel, text))
        elif is_tf:
            files_audited += 1
            findings.extend(audit_terraform(rel, text))
        elif is_gha_workflow(rel):
            files_audited += 1
            findings.extend(audit_gha(rel, text))
        elif is_compose_file(rel):
            files_audited += 1
            findings.extend(audit_compose(rel, text))
        elif is_k8s_manifest(text):
            files_audited += 1
            findings.extend(audit_k8s(rel, text))

    if args.json:
        payload = {
            "target": str(root),
            "files_audited": files_audited,
            "summary": {
                "total": len(findings),
                "prod": sum(1 for f in findings if f.scope == "prod"),
                "non_prod": sum(1 for f in findings if f.scope == "non-prod"),
            },
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_markdown(root, files_audited, findings))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
