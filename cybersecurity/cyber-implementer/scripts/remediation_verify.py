#!/usr/bin/env python3
"""Offline remediation verification and hardening checker for cyber-implementer.

Stdlib-only Python 3 CLI (zero network calls, zero third-party dependencies).

Subcommands:
  init            Create a starter remediation verification ledger JSON file.
  validate        Validate ledger schema, CWE IDs, anti-bandaid checks, paths, and test evidence.
  render          Render a deterministic Markdown remediation & verification report.
  check-hardening Verify hardened Dockerfiles, GitHub Actions workflows, Kubernetes manifests,
                  or C/C++ compiler/linker hardening flags offline.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
VALID_SOURCE_TYPES = {"adr", "audit", "cve", "threat_model", "direct"}
VALID_SEVERITIES = {"critical", "high", "medium", "low"}
VALID_STATUSES = {"planned", "implemented", "verified", "blocked"}
VALID_TEST_RESULTS = {"pass", "fail", "not_run"}

CWE_RE = re.compile(r"^CWE-[1-9]\d*$")
SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")

SUPPRESSION_PATTERNS = [
    re.compile(r"\bnoqa\b", re.IGNORECASE),
    re.compile(r"@ts-ignore\b", re.IGNORECASE),
    re.compile(r"\beslint-disable\b", re.IGNORECASE),
    re.compile(r"\b(disable|skip|bypass|remove)\s+(the\s+)?(security\s+)?(check|test|validation|linter|auth|csrf|tls)\b", re.IGNORECASE),
    re.compile(r"\bsuppress(ed|ing)?\s+(the\s+)?(warning|error|alert|finding)\b", re.IGNORECASE),
]

BANDAID_PATTERNS = [
    re.compile(r"\bregex\s+(blacklist|blocklist|strip|filter)\b", re.IGNORECASE),
    re.compile(r"\b(blacklist|blocklist)\s+(bad|malicious)\s+(chars?|characters?|strings?|keywords?)\b", re.IGNORECASE),
    re.compile(r"^(use|add|enable)\s+(encryption|auth|rbac|validation|sanitization|rate\s+limiting|logging)\.?$", re.IGNORECASE),
    re.compile(r"^(fix|fixed|sanitize|sanitized|validate|validated)\s+(input|bug|issue|vulnerability)\.?$", re.IGNORECASE),
]

SECRET_VAR_RE = re.compile(
    r"(^|_)(PASSWORD|PASSWD|SECRET|API_KEY|PRIVATE_KEY|ACCESS_KEY|AUTH_TOKEN|BEARER_TOKEN|JWT_SECRET|DB_PASS|SIGNING_KEY|ENCRYPTION_KEY)(_|$)",
    re.IGNORECASE,
)

UNTRUSTED_GHA_CONTEXT_RE = re.compile(
    r"\$\{\{\s*("
    r"github\.event\.issue\.(title|body)"
    r"|github\.event\.pull_request\.(title|body|head\.(ref|label))"
    r"|github\.event\.comment\.body"
    r"|github\.event\.review\.body"
    r"|github\.event\.review_comment\.body"
    r"|github\.event\.discussion\.(title|body)"
    r"|github\.event\.head_commit\.message"
    r"|github\.event\.commits\[[^\]]*\]\.message"
    r"|github\.event\.workflow_run\.head_branch"
    r"|github\.head_ref"
    r")\s*\}\}",
    re.IGNORECASE,
)

K8S_WORKLOAD_KINDS = {
    "Pod",
    "Deployment",
    "StatefulSet",
    "DaemonSet",
    "Job",
    "CronJob",
    "ReplicaSet",
}

SKIP_DIR_NAMES = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}


def build_starter_ledger(project_name: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "project": project_name,
        "source_inputs": [
            "AUD-001 (cyber-auditor)",
            "ADR-001 (cyber-architect)",
        ],
        "items": [
            {
                "id": "REM-001",
                "source_ref": "AUD-001",
                "source_type": "audit",
                "cwe": "CWE-89",
                "severity": "high",
                "status": "planned",
                "root_cause": "Untrusted query parameter concatenated into raw SQL string in repository layer.",
                "fix_summary": "Replace string interpolation with parameterized prepared statement and allowlisted sort column map.",
                "changed_files": [],
                "regression_test": {
                    "file": "",
                    "command": "",
                    "negative_case": "SQL injection payload returns no unauthorized rows and leaves tables intact.",
                    "positive_case": "Valid input containing an apostrophe returns expected matching record.",
                    "result": "not_run",
                },
                "standards": [
                    "NIST SP 800-218 SSDF PW.5",
                    "OWASP Proactive Controls C3",
                ],
            }
        ],
    }


def _check_fix_quality(item_id: str, summary: str, errors: list[str], warnings: list[str]) -> None:
    stripped = summary.strip()
    for pat in SUPPRESSION_PATTERNS:
        if pat.search(stripped):
            errors.append(
                f"{item_id}: fix_summary indicates suppressing/disabling checks or tests instead of fixing root cause ({stripped!r})."
            )
            return
    for pat in BANDAID_PATTERNS:
        if pat.search(stripped):
            warnings.append(
                f"{item_id}: fix_summary appears vague or band-aid ({stripped!r}); name the concrete structural mechanism."
            )
            return
    if len(stripped) < 16:
        warnings.append(
            f"{item_id}: fix_summary is very short ({len(stripped)} chars); specify mechanism and scope."
        )


def _validate_rel_path(
    item_id: str,
    field: str,
    rel_path: str,
    repo_root: Path | None,
    errors: list[str],
) -> None:
    if not isinstance(rel_path, str) or not rel_path.strip():
        errors.append(f"{item_id}: {field} contains an empty or non-string path.")
        return
    if "\x00" in rel_path:
        errors.append(f"{item_id}: {field} contains NUL byte.")
        return
    p = Path(rel_path)
    if p.is_absolute():
        errors.append(f"{item_id}: {field} path must be repo-relative, not absolute: {rel_path!r}.")
        return
    if ".." in p.parts:
        errors.append(f"{item_id}: {field} path must not contain '..' traversal segments: {rel_path!r}.")
        return
    if repo_root is not None:
        resolved_root = repo_root.resolve()
        candidate = (resolved_root / p).resolve()
        if not candidate.is_relative_to(resolved_root):
            errors.append(f"{item_id}: {field} resolves outside --check-paths root: {rel_path!r}.")
        elif not candidate.is_file():
            errors.append(f"{item_id}: {field} does not exist or is not a file under {resolved_root}: {rel_path!r}.")


def validate_ledger(data: Any, check_paths_root: Path | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics: dict[str, Any] = {
        "total_items": 0,
        "by_status": {s: 0 for s in sorted(VALID_STATUSES)},
        "by_severity": {s: 0 for s in ("critical", "high", "medium", "low")},
        "verified_with_regression_test": 0,
        "unverified_critical_high": 0,
    }

    if not isinstance(data, dict):
        return {
            "valid": False,
            "errors": ["Root JSON value must be an object."],
            "warnings": [],
            "metrics": metrics,
        }

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}, got {data.get('schema_version')!r}.")

    project = data.get("project")
    if not isinstance(project, str) or not project.strip():
        errors.append("project must be a non-empty string.")

    source_inputs = data.get("source_inputs", [])
    if not isinstance(source_inputs, list) or not all(isinstance(x, str) and x.strip() for x in source_inputs):
        errors.append("source_inputs must be a list of non-empty strings.")

    items = data.get("items")
    if not isinstance(items, list):
        errors.append("items must be a list.")
        return {"valid": False, "errors": errors, "warnings": warnings, "metrics": metrics}

    if not items:
        warnings.append("items list is empty; nothing to verify.")

    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        prefix = f"items[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: item must be an object.")
            continue

        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            errors.append(f"{prefix}: id must be a non-empty string.")
            item_id = prefix
        elif item_id in seen_ids:
            errors.append(f"{item_id}: duplicate remediation id.")
        else:
            seen_ids.add(item_id)

        metrics["total_items"] += 1

        src_type = item.get("source_type")
        if src_type not in VALID_SOURCE_TYPES:
            errors.append(f"{item_id}: source_type must be one of {sorted(VALID_SOURCE_TYPES)}, got {src_type!r}.")

        src_ref = item.get("source_ref")
        if not isinstance(src_ref, str) or not src_ref.strip():
            errors.append(f"{item_id}: source_ref must be a non-empty string.")

        cwe = item.get("cwe")
        if not isinstance(cwe, str) or not CWE_RE.match(cwe.strip()):
            errors.append(f"{item_id}: cwe must match 'CWE-<positive int>', got {cwe!r}.")

        severity = item.get("severity")
        if severity not in VALID_SEVERITIES:
            errors.append(f"{item_id}: severity must be one of {sorted(VALID_SEVERITIES)}, got {severity!r}.")
        else:
            metrics["by_severity"][severity] += 1

        status = item.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"{item_id}: status must be one of {sorted(VALID_STATUSES)}, got {status!r}.")
        else:
            metrics["by_status"][status] += 1

        root_cause = item.get("root_cause")
        if not isinstance(root_cause, str) or len(root_cause.strip()) < 10:
            errors.append(f"{item_id}: root_cause must be a descriptive string (at least 10 characters).")

        fix_summary = item.get("fix_summary", "")
        if not isinstance(fix_summary, str):
            errors.append(f"{item_id}: fix_summary must be a string.")
        elif status in {"implemented", "verified"}:
            if not fix_summary.strip():
                errors.append(f"{item_id}: fix_summary is required when status is {status!r}.")
            else:
                _check_fix_quality(item_id, fix_summary, errors, warnings)
        elif fix_summary.strip():
            _check_fix_quality(item_id, fix_summary, errors, warnings)

        changed_files = item.get("changed_files", [])
        if not isinstance(changed_files, list):
            errors.append(f"{item_id}: changed_files must be a list of relative paths.")
            changed_files = []
        else:
            if status in {"implemented", "verified"} and not changed_files:
                errors.append(f"{item_id}: changed_files must be non-empty when status is {status!r}.")
            seen_files: set[str] = set()
            for cf in changed_files:
                _validate_rel_path(item_id, "changed_files", cf, check_paths_root, errors)
                if isinstance(cf, str):
                    if cf in seen_files:
                        warnings.append(f"{item_id}: duplicate path in changed_files: {cf!r}.")
                    seen_files.add(cf)

        rt = item.get("regression_test")
        rt_passed = False
        if rt is not None:
            if not isinstance(rt, dict):
                errors.append(f"{item_id}: regression_test must be an object when present.")
            else:
                rt_result = rt.get("result")
                if rt_result not in VALID_TEST_RESULTS:
                    errors.append(
                        f"{item_id}: regression_test.result must be one of {sorted(VALID_TEST_RESULTS)}, got {rt_result!r}."
                    )
                rt_file = rt.get("file", "")
                if isinstance(rt_file, str) and rt_file.strip():
                    _validate_rel_path(item_id, "regression_test.file", rt_file, check_paths_root, errors)
                elif rt_file is not None and not isinstance(rt_file, str):
                    errors.append(f"{item_id}: regression_test.file must be a string.")

                if status == "verified":
                    if rt_result != "pass":
                        errors.append(
                            f"{item_id}: inconsistent status 'verified' with regression_test.result={rt_result!r} (must be 'pass')."
                        )
                    for req_field in ("file", "command", "negative_case", "positive_case"):
                        val = rt.get(req_field)
                        if not isinstance(val, str) or not val.strip():
                            errors.append(
                                f"{item_id}: regression_test.{req_field} is required when status is 'verified'."
                            )
                    if rt_result == "pass" and all(
                        isinstance(rt.get(f), str) and rt.get(f).strip()
                        for f in ("file", "command", "negative_case", "positive_case")
                    ):
                        rt_passed = True
                elif status == "implemented" and rt_result != "pass":
                    warnings.append(
                        f"{item_id}: status is 'implemented' without a passing regression test (result={rt_result!r})."
                    )
                elif status == "planned" and rt_result == "pass":
                    warnings.append(
                        f"{item_id}: regression_test.result is 'pass' while status is still 'planned'."
                    )
        else:
            if status == "verified":
                errors.append(f"{item_id}: regression_test object is required when status is 'verified'.")
            elif status == "implemented":
                warnings.append(f"{item_id}: status is 'implemented' without a regression_test record.")

        if rt_passed:
            metrics["verified_with_regression_test"] += 1

        if severity in {"critical", "high"} and status != "verified":
            metrics["unverified_critical_high"] += 1
            warnings.append(f"{item_id}: {severity} item is not yet 'verified' (status={status!r}).")

        standards = item.get("standards", [])
        if not isinstance(standards, list) or not all(isinstance(s, str) and s.strip() for s in standards):
            errors.append(f"{item_id}: standards must be a list of non-empty strings.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }


def _md_escape(value: Any) -> str:
    text = str(value if value is not None else "")
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    text = text.replace("|", "\\|")
    return text.strip()


def render_markdown(data: dict[str, Any], validation: dict[str, Any]) -> str:
    m = validation["metrics"]
    lines: list[str] = [
        f"# Security Remediation & Verification Report — {_md_escape(data.get('project', 'Unknown'))}",
        "",
        f"- **Validation Status**: {'PASS' if validation['valid'] else 'FAIL'} "
        f"({len(validation['errors'])} error(s), {len(validation['warnings'])} warning(s))",
        f"- **Total Items**: {m['total_items']} "
        f"(verified with passing regression test: {m['verified_with_regression_test']}/{m['total_items']})",
        f"- **By Status**: verified={m['by_status']['verified']}, implemented={m['by_status']['implemented']}, "
        f"planned={m['by_status']['planned']}, blocked={m['by_status']['blocked']}",
        f"- **By Severity**: critical={m['by_severity']['critical']}, high={m['by_severity']['high']}, "
        f"medium={m['by_severity']['medium']}, low={m['by_severity']['low']}",
    ]

    source_inputs = data.get("source_inputs") or []
    if source_inputs:
        lines.append(f"- **Source Inputs**: {', '.join(_md_escape(s) for s in source_inputs)}")

    lines.extend(
        [
            "",
            "## Remediation Ledger",
            "",
            "| ID | Source | CWE | Severity | Status | Changed Files | Regression Test | Result |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )

    for item in data.get("items", []):
        if not isinstance(item, dict):
            continue
        rt = item.get("regression_test") if isinstance(item.get("regression_test"), dict) else {}
        files = ", ".join(f"`{_md_escape(f)}`" for f in (item.get("changed_files") or [])) or "—"
        test_file = f"`{_md_escape(rt.get('file'))}`" if rt.get("file") else "—"
        result = _md_escape(rt.get("result") or "not_run")
        lines.append(
            f"| {_md_escape(item.get('id'))} "
            f"| {_md_escape(item.get('source_ref'))} ({_md_escape(item.get('source_type'))}) "
            f"| {_md_escape(item.get('cwe'))} "
            f"| {_md_escape(item.get('severity'))} "
            f"| {_md_escape(item.get('status'))} "
            f"| {files} "
            f"| {test_file} "
            f"| {result} |"
        )

    lines.extend(["", "## Item Evidence Details", ""])
    for item in data.get("items", []):
        if not isinstance(item, dict):
            continue
        rt = item.get("regression_test") if isinstance(item.get("regression_test"), dict) else {}
        lines.append(f"### {_md_escape(item.get('id'))} — {_md_escape(item.get('cwe'))} ({_md_escape(item.get('status'))})")
        lines.append(f"- **Root cause**: {_md_escape(item.get('root_cause'))}")
        lines.append(f"- **Fix**: {_md_escape(item.get('fix_summary') or '—')}")
        if rt:
            lines.append(f"- **Negative test (exploit blocked)**: {_md_escape(rt.get('negative_case') or '—')}")
            lines.append(f"- **Positive test (no regression)**: {_md_escape(rt.get('positive_case') or '—')}")
            if rt.get("command"):
                lines.append(f"- **Test command**: `{_md_escape(rt.get('command'))}` -> `{_md_escape(rt.get('result'))}`")
        stds = item.get("standards") or []
        if stds:
            lines.append(f"- **Standards**: {', '.join(_md_escape(s) for s in stds)}")
        lines.append("")

    if validation["errors"]:
        lines.extend(["## Validation Errors", ""])
        for err in validation["errors"]:
            lines.append(f"- ERROR: {_md_escape(err)}")
        lines.append("")

    if validation["warnings"]:
        lines.extend(["## Validation Warnings", ""])
        for warn in validation["warnings"]:
            lines.append(f"- WARN: {_md_escape(warn)}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


# ---------------------------------------------------------------------------
# Offline post-implementation hardening checks
# ---------------------------------------------------------------------------


def _finding(
    path: str,
    kind: str,
    severity: str,
    rule_id: str,
    message: str,
    line: int | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "file": path,
        "kind": kind,
        "severity": severity,
        "rule": rule_id,
        "message": message,
    }
    if line is not None:
        out["line"] = line
    return out


def _logical_dockerfile_lines(text: str) -> list[tuple[int, str]]:
    """Join Dockerfile backslash continuations while preserving starting line numbers."""
    result: list[tuple[int, str]] = []
    raw_lines = text.splitlines()
    buf: list[str] = []
    start_line = 1
    for idx, raw in enumerate(raw_lines, start=1):
        stripped = raw.strip()
        if not buf:
            if not stripped or stripped.startswith("#"):
                continue
            start_line = idx
        if stripped.startswith("#") and buf:
            continue
        if raw.rstrip().endswith("\\"):
            buf.append(raw.rstrip()[:-1].strip())
        else:
            buf.append(stripped)
            result.append((start_line, " ".join(part for part in buf if part)))
            buf = []
    if buf:
        result.append((start_line, " ".join(part for part in buf if part)))
    return result


def check_dockerfile(path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    instructions = _logical_dockerfile_lines(text)
    pstr = str(path)

    stage_aliases: set[str] = set()
    final_stage_users: list[tuple[int, str]] = []
    has_from = False

    for lineno, instr in instructions:
        parts = instr.split(None, 1)
        if not parts:
            continue
        op = parts[0].upper()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if op == "FROM":
            has_from = True
            final_stage_users = []
            # Strip optional --platform=... flag(s)
            tokens = arg.split()
            idx = 0
            while idx < len(tokens) and tokens[idx].startswith("--"):
                idx += 1
            if idx >= len(tokens):
                continue
            image = tokens[idx]
            if idx + 2 < len(tokens) and tokens[idx + 1].upper() == "AS":
                stage_aliases.add(tokens[idx + 2].lower())

            img_lower = image.lower()
            if img_lower == "scratch" or img_lower in stage_aliases:
                continue
            if img_lower.endswith(":latest") or (":" not in image and "@sha256:" not in img_lower):
                findings.append(
                    _finding(
                        pstr,
                        "dockerfile",
                        "error",
                        "DOCKER-IMAGE-LATEST",
                        f"Base image {image!r} uses implicit or explicit ':latest'; pin an immutable '@sha256:' digest.",
                        lineno,
                    )
                )
            elif "@sha256:" not in img_lower:
                findings.append(
                    _finding(
                        pstr,
                        "dockerfile",
                        "warning",
                        "DOCKER-IMAGE-DIGEST",
                        f"Base image {image!r} is tagged without an immutable '@sha256:' digest.",
                        lineno,
                    )
                )

        elif op == "USER":
            final_stage_users.append((lineno, arg))

        elif op == "ADD":
            if re.search(r"\bhttps?://", arg, re.IGNORECASE):
                findings.append(
                    _finding(
                        pstr,
                        "dockerfile",
                        "error",
                        "DOCKER-ADD-REMOTE",
                        "ADD fetches remote URL without checksum verification; download explicitly and verify SHA-256.",
                        lineno,
                    )
                )

        elif op == "RUN":
            if re.search(
                r"\b(curl|wget)\b[^|]*\|\s*(?:(?:[s]udo|doas|(?:/usr/bin/)?env)\s+)?(?:/[\w./-]*/)?(ba|da|z|k)?sh\b",
                arg,
                re.IGNORECASE,
            ):
                findings.append(
                    _finding(
                        pstr,
                        "dockerfile",
                        "error",
                        "DOCKER-PIPE-SHELL",
                        "RUN pipes remote curl/wget output directly into a shell.",
                        lineno,
                    )
                )
            if re.search(r"\bchmod\b[^\n;&|]*\b(0?777|a\+rwx)\b", arg):
                findings.append(
                    _finding(
                        pstr,
                        "dockerfile",
                        "error",
                        "DOCKER-CHMOD-777",
                        "RUN sets world-writable permissions (777 / a+rwx).",
                        lineno,
                    )
                )

        elif op in {"ENV", "ARG"}:
            # Check KEY=VAL assignments or 'ENV KEY VAL' (never print the value!)
            assigns = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\s]+)", arg)
            if not assigns and op == "ENV":
                toks = arg.split(None, 1)
                if len(toks) == 2 and re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", toks[0]):
                    assigns = [(toks[0], toks[1])]
            for var_name, raw_val in assigns:
                cleaned_val = raw_val.strip("\"'")
                if SECRET_VAR_RE.search(var_name) and cleaned_val and not cleaned_val.startswith("$"):
                    findings.append(
                        _finding(
                            pstr,
                            "dockerfile",
                            "error",
                            "DOCKER-SECRET-IN-LAYER",
                            f"{op} sets sensitive variable {var_name!r} to a literal value; inject at runtime or use BuildKit secret mounts.",
                            lineno,
                        )
                    )

    if has_from:
        if not final_stage_users:
            findings.append(
                _finding(
                    pstr,
                    "dockerfile",
                    "error",
                    "DOCKER-ROOT-USER",
                    "Final runtime stage does not declare a non-root USER instruction (NIST SP 800-190).",
                )
            )
        else:
            last_line, last_user = final_stage_users[-1]
            user_part = last_user.split(":", 1)[0].strip().lower()
            if user_part in {"root", "0"}:
                findings.append(
                    _finding(
                        pstr,
                        "dockerfile",
                        "error",
                        "DOCKER-ROOT-USER",
                        f"Final runtime stage ends as privileged USER {last_user!r}; switch to a non-root numeric UID.",
                        last_line,
                    )
                )

    return findings


def check_gha_workflow(path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    raw_lines = text.splitlines()
    pstr = str(path)

    has_top_permissions = False
    has_pull_request_target = False
    has_prt_head_checkout = False
    in_on_block = False
    in_run_block = False
    run_block_indent = 0

    for lineno, line in enumerate(raw_lines, start=1):
        stripped = line.strip()
        indent = len(line) - len(line.lstrip(" "))

        if in_run_block:
            if stripped and indent <= run_block_indent:
                in_run_block = False
            else:
                m_inj = UNTRUSTED_GHA_CONTEXT_RE.search(line)
                if m_inj:
                    findings.append(
                        _finding(
                            pstr,
                            "gha",
                            "error",
                            "GHA-SCRIPT-INJECTION",
                            f"Untrusted expression '{m_inj.group(1)}' interpolated directly inside run: block (CWE-78); pass via env: instead.",
                            lineno,
                        )
                    )
                continue

        if not stripped or stripped.startswith("#"):
            continue

        code_part = line.split("#", 1)[0].strip()
        if not code_part:
            continue

        # Track top-level `on:` trigger block accurately
        if indent == 0:
            if re.match(r"^['\"]?on['\"]?\s*:", code_part):
                in_on_block = True
                if re.search(r"\bpull_request_target\b", code_part):
                    has_pull_request_target = True
            else:
                in_on_block = False
        elif in_on_block:
            if re.search(r"\bpull_request_target\b", code_part):
                has_pull_request_target = True

        # Top-level permissions check
        if indent == 0 and re.match(r"^permissions\s*:", code_part):
            has_top_permissions = True
            if re.search(r"\bwrite-all\b", code_part):
                findings.append(
                    _finding(
                        pstr,
                        "gha",
                        "error",
                        "GHA-PERMISSIONS-WRITE-ALL",
                        "Workflow grants 'permissions: write-all'; enforce least-privilege scopes.",
                        lineno,
                    )
                )
        elif re.match(r"^permissions\s*:\s*write-all\b", code_part):
            findings.append(
                _finding(
                    pstr,
                    "gha",
                    "error",
                    "GHA-PERMISSIONS-WRITE-ALL",
                    "Job grants 'permissions: write-all'; enforce least-privilege scopes.",
                    lineno,
                )
            )

        if re.search(
            r"\bref\s*:\s*['\"]?\$\{\{\s*github\.event\.pull_request\.head\.(sha|ref)\s*\}\}['\"]?",
            code_part,
        ):
            has_prt_head_checkout = True

        # uses: pinning check
        m_uses = re.match(r"^(?:-\s+)?uses\s*:\s*['\"]?([^'\"#\s]+)['\"]?", code_part)
        if m_uses:
            target = m_uses.group(1)
            if target.startswith("./"):
                pass
            elif target.startswith("docker://"):
                if "@sha256:" not in target.lower():
                    findings.append(
                        _finding(
                            pstr,
                            "gha",
                            "error",
                            "GHA-UNPINNED-ACTION",
                            f"Docker action {target!r} is not pinned to an '@sha256:' digest.",
                            lineno,
                        )
                    )
            elif "@" in target:
                action_name, ref = target.rsplit("@", 1)
                if not SHA40_RE.match(ref):
                    findings.append(
                        _finding(
                            pstr,
                            "gha",
                            "error",
                            "GHA-UNPINNED-ACTION",
                            f"Action {action_name!r} uses mutable ref @{ref!r}; pin to a full 40-character commit SHA.",
                            lineno,
                        )
                    )
            else:
                findings.append(
                    _finding(
                        pstr,
                        "gha",
                        "error",
                        "GHA-UNPINNED-ACTION",
                        f"Action {target!r} has no pinned commit SHA.",
                        lineno,
                    )
                )

        # Single-line or multi-line run: check
        m_run = re.match(r"^(-\s+)?run\s*:\s*(.*)$", stripped)
        if m_run:
            rest = m_run.group(2).strip()
            key_indent = indent + (len(m_run.group(1)) if m_run.group(1) else 0)
            if rest.startswith("|") or rest.startswith(">"):
                in_run_block = True
                run_block_indent = key_indent
            else:
                m_inj = UNTRUSTED_GHA_CONTEXT_RE.search(rest)
                if m_inj:
                    findings.append(
                        _finding(
                            pstr,
                            "gha",
                            "error",
                            "GHA-SCRIPT-INJECTION",
                            f"Untrusted expression '{m_inj.group(1)}' interpolated directly inside run: (CWE-78); pass via env: instead.",
                            lineno,
                        )
                    )

    if not has_top_permissions:
        findings.append(
            _finding(
                pstr,
                "gha",
                "warning",
                "GHA-MISSING-TOP-PERMISSIONS",
                "Workflow lacks an explicit top-level 'permissions:' block (recommended 'permissions: {}' or 'contents: read').",
            )
        )

    if has_pull_request_target and has_prt_head_checkout:
        findings.append(
            _finding(
                pstr,
                "gha",
                "error",
                "GHA-PRT-HEAD-CHECKOUT",
                "Workflow triggers on pull_request_target and checks out untrusted PR head ref/SHA (pwn-request risk).",
            )
        )

    return findings


def _has_valid_seccomp(text: str) -> bool:
    if re.search(
        r"seccompProfile\s*:\s*\{[^}]*\btype\s*:\s*['\"]?(RuntimeDefault|Localhost)['\"]?[^}]*\}",
        text,
    ):
        return True
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        m = re.match(r"^(\s*)seccompProfile\s*:\s*$", line)
        if not m:
            continue
        base_indent = len(m.group(1))
        for sub in lines[idx + 1 :]:
            if not sub.strip():
                continue
            sub_indent = len(sub) - len(sub.lstrip(" "))
            if sub_indent <= base_indent:
                break
            if re.match(r"^\s*type\s*:\s*['\"]?(RuntimeDefault|Localhost)['\"]?\s*$", sub):
                return True
    return False


def _split_k8s_containers(clean_doc: str) -> tuple[str, list[tuple[str, str]]]:
    """Split a comment-stripped K8s workload doc into (pod_scope_text, [(container_label, block_text)])."""
    lines = clean_doc.splitlines()
    pod_lines: list[str] = []
    containers: list[tuple[str, str]] = []

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        m_sec = re.match(r"^(\s*)(containers|initContainers|ephemeralContainers)\s*:\s*$", line)
        if not m_sec:
            pod_lines.append(line)
            i += 1
            continue

        sec_indent = len(m_sec.group(1))
        sec_name = m_sec.group(2)
        i += 1

        sec_lines: list[str] = []
        while i < n:
            cur = lines[i]
            if cur.strip():
                cur_indent = len(cur) - len(cur.lstrip(" "))
                if cur_indent <= sec_indent:
                    break
            sec_lines.append(cur)
            i += 1

        # Determine indentation of list items ("- ...") in this container section
        item_indent: int | None = None
        for sl in sec_lines:
            m_dash = re.match(r"^(\s*)-\s+", sl)
            if m_dash:
                item_indent = len(m_dash.group(1))
                break

        if item_indent is None:
            continue

        raw_blocks: list[list[str]] = []
        for sl in sec_lines:
            m_dash = re.match(r"^(\s*)-\s+(.*)$", sl)
            if m_dash and len(m_dash.group(1)) == item_indent:
                raw_blocks.append([sl])
            elif raw_blocks:
                raw_blocks[-1].append(sl)

        for idx, blk_lines in enumerate(raw_blocks):
            blk_text = "\n".join(blk_lines)
            m_name = re.search(r"(?m)^\s*(?:-\s+)?name\s*:\s*['\"]?([A-Za-z0-9._-]+)['\"]?\s*$", blk_text)
            cname = m_name.group(1) if m_name else f"{sec_name}[{idx}]"
            containers.append((f"{sec_name}:{cname}", blk_text))

    return "\n".join(pod_lines), containers


def check_k8s_manifest(path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    pstr = str(path)

    docs = re.split(r"(?m)^---\s*$", text)
    for doc_idx, doc in enumerate(docs, start=1):
        clean = "\n".join(line.split("#", 1)[0] for line in doc.splitlines())
        m_kind = re.search(r"(?m)^kind\s*:\s*([A-Za-z0-9_]+)\s*$", clean)
        if not m_kind:
            continue
        kind_name = m_kind.group(1)
        if kind_name not in K8S_WORKLOAD_KINDS:
            continue

        label = f"doc #{doc_idx} ({kind_name})"
        pod_text, containers = _split_k8s_containers(clean)

        # Pod-level host namespace & SA token checks
        for bad_key, rule_id in (
            ("hostNetwork", "K8S-HOST-NETWORK"),
            ("hostPID", "K8S-HOST-PID"),
            ("hostIPC", "K8S-HOST-IPC"),
        ):
            if re.search(rf"(?m)^\s*{bad_key}\s*:\s*true\b", pod_text):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "error",
                        rule_id,
                        f"{label} enables '{bad_key}: true'.",
                    )
                )

        if not re.search(r"(?m)^\s*automountServiceAccountToken\s*:\s*false\b", pod_text):
            findings.append(
                _finding(
                    pstr,
                    "k8s",
                    "warning",
                    "K8S-AUTOMOUNT-SA-TOKEN",
                    f"{label} does not disable 'automountServiceAccountToken: false'.",
                )
            )

        pod_non_root = bool(re.search(r"(?m)^\s*runAsNonRoot\s*:\s*true\b", pod_text))
        pod_seccomp = _has_valid_seccomp(pod_text)

        if not containers:
            if not pod_non_root:
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "error",
                        "K8S-RUN-AS-NON-ROOT",
                        f"{label} missing 'runAsNonRoot: true' in securityContext.",
                    )
                )
            if not pod_seccomp:
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "warning",
                        "K8S-SECCOMP",
                        f"{label} missing seccompProfile (RuntimeDefault or Localhost).",
                    )
                )
            continue

        for clabel, ctext in containers:
            ctx = f"{label} [{clabel}]"
            if re.search(r"(?m)^\s*(?:-\s+)?privileged\s*:\s*true\b", ctext):
                findings.append(
                    _finding(pstr, "k8s", "error", "K8S-PRIVILEGED", f"{ctx} enables 'privileged: true'.")
                )
            if re.search(r"(?m)^\s*(?:-\s+)?allowPrivilegeEscalation\s*:\s*true\b", ctext):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "error",
                        "K8S-ALLOW-PRIV-ESC",
                        f"{ctx} enables 'allowPrivilegeEscalation: true'.",
                    )
                )

            c_non_root_false = bool(re.search(r"(?m)^\s*(?:-\s+)?runAsNonRoot\s*:\s*false\b", ctext))
            c_non_root_true = bool(re.search(r"(?m)^\s*(?:-\s+)?runAsNonRoot\s*:\s*true\b", ctext))
            if c_non_root_false or not (c_non_root_true or pod_non_root):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "error",
                        "K8S-RUN-AS-NON-ROOT",
                        f"{ctx} does not enforce 'runAsNonRoot: true' (neither on container nor pod securityContext).",
                    )
                )

            if not re.search(r"(?m)^\s*(?:-\s+)?allowPrivilegeEscalation\s*:\s*false\b", ctext):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "error",
                        "K8S-NO-PRIV-ESC",
                        f"{ctx} missing 'allowPrivilegeEscalation: false' in container securityContext.",
                    )
                )

            if not re.search(
                r"(?ms)drop\s*:\s*(?:\[\s*['\"]?ALL['\"]?\s*\]|\n\s*-\s*['\"]?ALL['\"]?\b)",
                ctext,
            ):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "error",
                        "K8S-DROP-ALL-CAPS",
                        f"{ctx} missing 'capabilities: drop: [\"ALL\"]' in container securityContext.",
                    )
                )

            if not re.search(r"(?m)^\s*(?:-\s+)?readOnlyRootFilesystem\s*:\s*true\b", ctext):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "warning",
                        "K8S-READONLY-ROOTFS",
                        f"{ctx} missing 'readOnlyRootFilesystem: true'.",
                    )
                )

            if not (pod_seccomp or _has_valid_seccomp(ctext)):
                findings.append(
                    _finding(
                        pstr,
                        "k8s",
                        "warning",
                        "K8S-SECCOMP",
                        f"{ctx} missing seccompProfile (RuntimeDefault or Localhost).",
                    )
                )

            for m_img in re.finditer(r"(?m)^\s*(?:-\s+)?image\s*:\s*['\"]?([^\s'\"]+)['\"]?", ctext):
                img = m_img.group(1)
                if img.lower().endswith(":latest") or (":" not in img and "@sha256:" not in img.lower()):
                    findings.append(
                        _finding(
                            pstr,
                            "k8s",
                            "error",
                            "K8S-IMAGE-LATEST",
                            f"{ctx} container image {img!r} uses ':latest' or untagged reference; pin by '@sha256:' digest.",
                        )
                    )
                elif "@sha256:" not in img.lower():
                    findings.append(
                        _finding(
                            pstr,
                            "k8s",
                            "warning",
                            "K8S-IMAGE-DIGEST",
                            f"{ctx} container image {img!r} is tagged without an '@sha256:' digest.",
                        )
                    )

    return findings


def check_cflags_text(source_label: str, text: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    # Strip # comments and normalize whitespace
    clean_lines = [line.split("#", 1)[0] for line in text.splitlines()]
    joined = " ".join(clean_lines)

    if "-D_FORTIFY_SOURCE=3" in joined or "_FORTIFY_SOURCE=3" in joined:
        pass
    elif "-D_FORTIFY_SOURCE=2" in joined or "_FORTIFY_SOURCE=2" in joined:
        findings.append(
            _finding(
                source_label,
                "cflags",
                "warning",
                "CFLAGS-FORTIFY-LEVEL",
                "Found _FORTIFY_SOURCE=2; OpenSSF recommends upgrading to -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=3 where supported.",
            )
        )
    else:
        findings.append(
            _finding(
                source_label,
                "cflags",
                "error",
                "CFLAGS-FORTIFY-MISSING",
                "Missing -D_FORTIFY_SOURCE=3 (OpenSSF Compiler Hardening Guide).",
            )
        )

    if "-fstack-protector-strong" not in joined and "-fstack-protector-all" not in joined:
        findings.append(
            _finding(
                source_label,
                "cflags",
                "error",
                "CFLAGS-STACK-PROTECTOR",
                "Missing -fstack-protector-strong.",
            )
        )

    if not re.search(r'(^|[\s"\';(])-f(PIE|PIC|pie|pic)\b', joined):
        findings.append(
            _finding(
                source_label,
                "cflags",
                "error",
                "CFLAGS-PIE-PIC",
                "Missing -fPIE (executables) or -fPIC (shared libraries).",
            )
        )

    has_relro = bool(re.search(r"-Wl,[^\s]*-z,relro\b", joined) or re.search(r"-z\s+relro\b", joined))
    has_now = bool(re.search(r"-Wl,[^\s]*-z,now\b", joined) or re.search(r"-z\s+now\b", joined))
    if not (has_relro and has_now):
        findings.append(
            _finding(
                source_label,
                "cflags",
                "error",
                "LDFLAGS-FULL-RELRO",
                "Missing Full RELRO linker flags (-Wl,-z,relro -Wl,-z,now).",
            )
        )

    if not (re.search(r"-Wl,[^\s]*-z,noexecstack\b", joined) or re.search(r"-z\s+noexecstack\b", joined)):
        findings.append(
            _finding(
                source_label,
                "cflags",
                "warning",
                "LDFLAGS-NOEXECSTACK",
                "Missing -Wl,-z,noexecstack.",
            )
        )

    if "-fstack-clash-protection" not in joined:
        findings.append(
            _finding(
                source_label,
                "cflags",
                "warning",
                "CFLAGS-STACK-CLASH",
                "Missing -fstack-clash-protection.",
            )
        )

    if "-Werror=format-security" not in joined:
        findings.append(
            _finding(
                source_label,
                "cflags",
                "warning",
                "CFLAGS-FORMAT-SECURITY",
                "Missing -Werror=format-security.",
            )
        )

    if "-ftrivial-auto-var-init=zero" not in joined:
        findings.append(
            _finding(
                source_label,
                "cflags",
                "warning",
                "CFLAGS-ZERO-INIT",
                "Missing -ftrivial-auto-var-init=zero.",
            )
        )

    return findings


def _detect_file_kind(path: Path) -> str | None:
    name = path.name
    lower_name = name.lower()
    parts_lower = [p.lower() for p in path.parts]

    if re.match(r"^dockerfile(\..+)?$", lower_name) or lower_name.endswith(".dockerfile"):
        return "dockerfile"

    if lower_name.endswith((".yml", ".yaml")):
        # Check for .github/workflows/
        for i in range(len(parts_lower) - 2):
            if parts_lower[i] == ".github" and parts_lower[i + 1] == "workflows":
                return "gha"
        try:
            head = path.read_text(encoding="utf-8", errors="replace")[:4096]
        except OSError:
            return None
        if re.search(r"(?m)^apiVersion\s*:", head) and re.search(r"(?m)^kind\s*:", head):
            return "k8s"
        if re.search(r"(?m)^on\s*:", head) and re.search(r"(?m)^jobs\s*:", head):
            return "gha"
        return None

    if name in {"Makefile", "GNUmakefile", "CMakeLists.txt"} or lower_name.endswith(".mk"):
        return "cflags"

    return None


def collect_hardening_targets(target: Path, requested_kind: str) -> list[tuple[Path, str]]:
    pairs: list[tuple[Path, str]] = []
    if target.is_file():
        kind = requested_kind if requested_kind != "auto" else _detect_file_kind(target)
        if kind:
            pairs.append((target, kind))
        return pairs

    for dirpath, dirnames, filenames in os.walk(target):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIR_NAMES)
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if requested_kind != "auto":
                detected = _detect_file_kind(fpath)
                if detected == requested_kind:
                    pairs.append((fpath, requested_kind))
            else:
                detected = _detect_file_kind(fpath)
                if detected:
                    pairs.append((fpath, detected))
    return pairs


def run_check_hardening(
    target: Path | None,
    kind: str,
    raw_flags: str | None,
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    scanned: list[dict[str, str]] = []

    if raw_flags is not None:
        scanned.append({"file": "<cli-flags>", "kind": "cflags"})
        findings.extend(check_cflags_text("<cli-flags>", raw_flags))
    elif target is not None:
        if not target.exists():
            return {
                "passed": False,
                "scanned": [],
                "findings": [
                    _finding(str(target), kind, "error", "TARGET-NOT-FOUND", f"Target path does not exist: {target}")
                ],
                "summary": {"errors": 1, "warnings": 0},
            }
        targets = collect_hardening_targets(target, kind)
        if not targets:
            return {
                "passed": False,
                "scanned": [],
                "findings": [
                    _finding(
                        str(target),
                        kind,
                        "error",
                        "NO-TARGETS-MATCHED",
                        f"No files matched kind={kind!r} at {target}. Specify --kind explicitly for non-standard filenames.",
                    )
                ],
                "summary": {"errors": 1, "warnings": 0},
            }
        for fpath, fkind in targets:
            scanned.append({"file": str(fpath), "kind": fkind})
            if fkind == "dockerfile":
                findings.extend(check_dockerfile(fpath))
            elif fkind == "gha":
                findings.extend(check_gha_workflow(fpath))
            elif fkind == "k8s":
                findings.extend(check_k8s_manifest(fpath))
            elif fkind == "cflags":
                findings.extend(check_cflags_text(str(fpath), fpath.read_text(encoding="utf-8", errors="replace")))

    err_count = sum(1 for f in findings if f["severity"] == "error")
    warn_count = sum(1 for f in findings if f["severity"] == "warning")
    return {
        "passed": err_count == 0,
        "scanned": scanned,
        "findings": findings,
        "summary": {"errors": err_count, "warnings": warn_count},
    }


def _load_json_file(path: Path) -> tuple[Any, str | None]:
    if not path.exists():
        return None, f"File not found: {path}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"Failed to parse JSON in {path}: {exc}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="remediation_verify.py",
        description="Offline remediation ledger validator and hardening verifier for cyber-implementer.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Create a starter remediation verification ledger JSON file.")
    p_init.add_argument("output", type=Path, help="Output JSON path.")
    p_init.add_argument("--project", default="Example Service", help="Project or service name.")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing output file.")

    p_val = sub.add_parser("validate", help="Validate a remediation verification ledger.")
    p_val.add_argument("ledger", type=Path, help="Path to remediation ledger JSON.")
    p_val.add_argument("--check-paths", type=Path, default=None, help="Verify referenced files exist under this repo root.")
    p_val.add_argument("--json", dest="as_json", action="store_true", help="Emit machine-readable JSON output.")
    p_val.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors.")

    p_ren = sub.add_parser("render", help="Render a deterministic Markdown verification report.")
    p_ren.add_argument("ledger", type=Path, help="Path to remediation ledger JSON.")
    p_ren.add_argument("--format", choices=["markdown"], default="markdown", help="Output format.")
    p_ren.add_argument("--check-paths", type=Path, default=None, help="Also verify referenced files exist under this repo root.")

    p_chk = sub.add_parser("check-hardening", help="Verify hardened Dockerfile, GHA, K8s YAML, or C/C++ build flags.")
    p_chk.add_argument("target", type=Path, nargs="?", default=None, help="File or directory to verify.")
    p_chk.add_argument("--kind", choices=["auto", "dockerfile", "gha", "k8s", "cflags"], default="auto")
    p_chk.add_argument("--flags", default=None, help="Raw compiler/linker flags string (implies --kind cflags).")
    p_chk.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output.")
    p_chk.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors.")

    args = parser.parse_args(argv)

    if args.cmd == "init":
        if args.output.exists() and not args.force:
            print(
                f"ERROR: target already exists: {args.output} (pass --force to overwrite)",
                file=sys.stderr,
            )
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        ledger = build_starter_ledger(args.project)
        args.output.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized remediation ledger: {args.output}")
        return 0

    if args.cmd == "validate":
        data, load_err = _load_json_file(args.ledger)
        if load_err:
            if args.as_json:
                print(json.dumps({"valid": False, "errors": [load_err], "warnings": [], "metrics": {}}, indent=2))
            else:
                print(f"ERROR: {load_err}", file=sys.stderr)
            return 1
        res = validate_ledger(data, check_paths_root=args.check_paths)
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            status_label = "VALID" if res["valid"] else "INVALID"
            print(
                f"{status_label}: {len(res['errors'])} error(s), {len(res['warnings'])} warning(s) "
                f"(items={res['metrics']['total_items']}, verified_with_tests={res['metrics']['verified_with_regression_test']})"
            )
            for err in res["errors"]:
                print(f"  [ERROR] {err}")
            for warn in res["warnings"]:
                print(f"  [WARN]  {warn}")
        if not res["valid"] or (args.strict and res["warnings"]):
            return 1
        return 0

    if args.cmd == "render":
        data, load_err = _load_json_file(args.ledger)
        if load_err:
            print(f"ERROR: {load_err}", file=sys.stderr)
            return 1
        res = validate_ledger(data, check_paths_root=args.check_paths)
        sys.stdout.write(render_markdown(data, res))
        return 0 if res["valid"] else 1

    if args.cmd == "check-hardening":
        if args.flags is None and args.target is None:
            print("ERROR: provide a target path or --flags.", file=sys.stderr)
            return 1
        res = run_check_hardening(args.target, args.kind, args.flags)
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            s = res["summary"]
            verdict = "PASS" if res["passed"] else "FAIL"
            print(
                f"{verdict}: scanned {len(res['scanned'])} target(s) — "
                f"{s['errors']} error(s), {s['warnings']} warning(s)"
            )
            for f in res["findings"]:
                loc = f"{f['file']}:{f['line']}" if "line" in f else f["file"]
                print(f"  [{f['severity'].upper()}] [{f['rule']}] {loc}: {f['message']}")
        if not res["passed"] or (args.strict and res["summary"]["warnings"] > 0):
            return 1
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
