#!/usr/bin/env python3
"""Offline secrets hygiene scanner for the cyber-auditor Antigravity plugin.

Stdlib Python 3 only. Performs zero network calls and NEVER prints raw secret
values—all matches are emitted as masked previews with short SHA-256 hashes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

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

SENSITIVE_BASENAMES = {
    ".env",
    ".env.local",
    "id_rsa",
    "id_ed25519",
    "id_dsa",
    "id_ecdsa",
}

SENSITIVE_EXTENSIONS = {".pem", ".key", ".p12", ".pfx"}

SAFE_ENV_SUFFIXES = {
    "example",
    "sample",
    "template",
    "dist",
    "schema",
    "defaults",
}

PLACEHOLDER_SUBSTRINGS = (
    "changeme",
    "example",
    "your_key",
    "your-key",
    "your_token",
    "your-token",
    "your_secret",
    "your-secret",
    "your_password",
    "your-password",
    "placeholder",
    "replace_me",
    "replace-me",
    "redacted",
    "dummy",
    "sample",
    "fake",
    "xxxx",
    "000000",
    "123456",
    "abcdef",
    "localhost",
    "http://",
    "https://",
    "os.environ",
    "os.getenv",
    "process.env",
    "secrets.",
    "${",
    "$(",
    "{{",
)


@dataclass(frozen=True)
class PatternRule:
    rule_id: str
    name: str
    severity: str
    standard: str
    regex: re.Pattern[str]
    remediation: str
    group: int = 0


VENDOR_RULES: Tuple[PatternRule, ...] = (
    PatternRule(
        rule_id="SEC-AWS-KEY",
        name="AWS Access Key ID",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
        remediation="Revoke and rotate the IAM access key; migrate to short-lived OIDC/STS roles.",
    ),
    PatternRule(
        rule_id="SEC-GH-TOKEN",
        name="GitHub Access Token",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(
            r"\b(?:(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{22,255})\b"
        ),
        remediation="Revoke the GitHub token immediately and inject scoped credentials via CI secrets.",
    ),
    PatternRule(
        rule_id="SEC-GL-TOKEN",
        name="GitLab Personal Access Token",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b"),
        remediation="Revoke the GitLab token and load credentials from protected CI/CD variables.",
    ),
    PatternRule(
        rule_id="SEC-SLACK-TOKEN",
        name="Slack API Token",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
        remediation="Rotate the Slack token in Slack App settings and move it to a secret manager.",
    ),
    PatternRule(
        rule_id="SEC-STRIPE-LIVE",
        name="Stripe Live Secret/Restricted Key",
        severity="critical",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}\b"),
        remediation="Roll the Stripe live key immediately and audit recent API activity.",
    ),
    PatternRule(
        rule_id="SEC-ANTHROPIC-KEY",
        name="Anthropic API Key",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b"),
        remediation="Revoke the Anthropic key and supply it via runtime environment secrets.",
    ),
    PatternRule(
        rule_id="SEC-OPENAI-KEY",
        name="OpenAI Project API Key",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\bsk-proj-[A-Za-z0-9_-]{20,}\b"),
        remediation="Revoke the OpenAI key and supply it via runtime environment secrets.",
    ),
    PatternRule(
        rule_id="SEC-GOOGLE-API",
        name="Google API Key",
        severity="medium",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
        remediation="Restrict or rotate the Google API key and avoid committing it to source.",
    ),
    PatternRule(
        rule_id="SEC-PEM-KEY",
        name="PEM Private Key Header",
        severity="critical",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-321",
        regex=re.compile(r"-----BEGIN " r"(?:[A-Z0-9 ]+ )?" r"PRIVATE KEY-----"),
        remediation="Remove private keys from source control, rotate the keypair, and store in a KMS/vault.",
    ),
    PatternRule(
        rule_id="SEC-JWT",
        name="JSON Web Token",
        severity="medium",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(
            r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
        ),
        remediation="Remove hardcoded JWTs; issue short-lived tokens dynamically at runtime.",
    ),
    PatternRule(
        rule_id="SEC-DB-URI",
        name="Database/Broker URI With Embedded Password",
        severity="high",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
        regex=re.compile(
            r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqp|amqps)://[^/\s:@]+:([^/\s@\"'`]{4,})@[^\s\"'`]+"
        ),
        remediation="Rotate the database/broker password and inject connection credentials via secrets.",
        group=1,
    ),
)

ASSIGNMENT_RE = re.compile(
    r"""(?i)(?:^|[\s,{(\[])["']?([A-Za-z0-9_.-]*(?:secret|token|password|passwd|pwd|api[_-]?key|private[_-]?key|access[_-]?key|auth[_-]?key|client[_-]?secret|signing[_-]?key)[A-Za-z0-9_.-]*)["']?\s*(?:=|:)\s*(?:"([^"\r\n]{16,256})"|'([^'\r\n]{16,256})'|([^\s"'`,;)}\]]{16,256}))"""
)


@dataclass
class Finding:
    rule_id: str
    title: str
    severity: str
    scope: str
    source: str
    file: str
    line: int
    masked_preview: str
    standard: str
    remediation: str
    commit: Optional[str] = None
    key_name: Optional[str] = None


def mask_secret(value: str) -> str:
    """Return a masked preview plus an 8-char SHA-256 fingerprint. Never raw."""
    fp = hashlib.sha256(value.encode("utf-8", errors="replace")).hexdigest()[:8]
    if len(value) < 16:
        return f"**** [sha256:{fp}]"
    return f"{value[:4]}...{value[-2:]} [sha256:{fp}]"


def classify_scope(rel_path: str) -> str:
    norm = rel_path.replace("\\", "/")
    return "non-prod" if NON_PROD_RE.search(norm) else "prod"


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts: dict[str, int] = {}
    for ch in value:
        counts[ch] = counts.get(ch, 0) + 1
    length = len(value)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def char_class_count(value: str) -> int:
    classes = 0
    if any("a" <= c <= "z" for c in value):
        classes += 1
    if any("A" <= c <= "Z" for c in value):
        classes += 1
    if any("0" <= c <= "9" for c in value):
        classes += 1
    if any(not c.isalnum() for c in value):
        classes += 1
    return classes


def is_placeholder(value: str) -> bool:
    low = value.lower().strip()
    if low.startswith(("/", "./", "../", "~/")):
        return True
    if low.startswith("<") and low.endswith(">"):
        return True
    if any(sub in low for sub in PLACEHOLDER_SUBSTRINGS):
        return True
    # Reject repeated single characters or obvious low-variety strings
    if len(set(value)) <= 4:
        return True
    return False


def is_binary_file(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            chunk = fh.read(8192)
        return b"\x00" in chunk
    except OSError:
        return True


def is_sensitive_env_name(name: str) -> bool:
    low = name.lower()
    if low == ".env":
        return True
    if low.startswith(".env."):
        suffix = low.split(".env.", 1)[1]
        parts = set(re.split(r"[._-]", suffix))
        if parts & SAFE_ENV_SUFFIXES:
            return False
        return True
    return False


def scan_line(
    line: str,
    rel_path: str,
    line_no: int,
    source: str,
    commit: Optional[str] = None,
) -> List[Finding]:
    findings: List[Finding] = []
    scope = classify_scope(rel_path)
    matched_values: set[str] = set()

    for rule in VENDOR_RULES:
        for match in rule.regex.finditer(line):
            secret_val = match.group(rule.group)
            if not secret_val:
                continue
            if rule.rule_id == "SEC-DB-URI" and is_placeholder(secret_val):
                continue
            matched_values.add(secret_val)
            matched_values.add(match.group(0))
            findings.append(
                Finding(
                    rule_id=rule.rule_id,
                    title=rule.name,
                    severity=rule.severity,
                    scope=scope,
                    source=source,
                    file=rel_path,
                    line=line_no,
                    masked_preview=mask_secret(secret_val),
                    standard=rule.standard,
                    remediation=rule.remediation,
                    commit=commit,
                )
            )

    for match in ASSIGNMENT_RE.finditer(line):
        key_name = match.group(1)
        val = match.group(2) or match.group(3) or match.group(4) or ""
        if not val or val in matched_values:
            continue
        if any(val in mv or mv in val for mv in matched_values):
            continue
        if is_placeholder(val):
            continue
        entropy = shannon_entropy(val)
        classes = char_class_count(val)
        min_entropy = 3.5 if len(val) >= 20 else 3.8
        min_classes = 2 if len(val) >= 20 else 3
        if entropy >= min_entropy and classes >= min_classes:
            findings.append(
                Finding(
                    rule_id="SEC-HIGH-ENTROPY",
                    title="High-Entropy Credential Assignment",
                    severity="medium" if scope == "non-prod" else "high",
                    scope=scope,
                    source=source,
                    file=rel_path,
                    line=line_no,
                    masked_preview=mask_secret(val),
                    standard="OWASP ASVS v5.0.0-13.3.1 / CWE-798",
                    remediation="Verify whether this value is a real secret; if so, rotate it and load via a secret manager.",
                    commit=commit,
                    key_name=key_name,
                )
            )

    return findings


def iter_target_files(root: Path, max_file_bytes: int) -> Tuple[List[Path], int]:
    files: List[Path] = []
    skipped_large = 0
    if root.is_file():
        if not root.is_symlink():
            if root.stat().st_size <= max_file_bytes:
                files.append(root)
            else:
                skipped_large += 1
        return files, skipped_large

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.is_symlink():
                continue
            try:
                size = fpath.stat().st_size
            except OSError:
                continue
            if size > max_file_bytes:
                skipped_large += 1
                continue
            files.append(fpath)
    return files, skipped_large


def _env_ignored_by_pattern(rel_path: str, pattern: str) -> bool:
    import fnmatch

    norm = rel_path.replace("\\", "/").lstrip("/")
    name = norm.rsplit("/", 1)[-1]
    pat = pattern.strip()
    if pat.startswith("/"):
        return fnmatch.fnmatch(norm, pat.lstrip("/"))
    if "/" in pat:
        return fnmatch.fnmatch(norm, pat) or (
            pat.startswith("**/") and fnmatch.fnmatch(name, pat[3:])
        )
    return fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(norm, pat)


def check_gitignore_env(root: Path, env_files: Sequence[str]) -> Optional[Finding]:
    if not env_files or not root.is_dir():
        return None
    gitignore = root / ".gitignore"
    patterns: List[str] = []
    if gitignore.is_file() and not gitignore.is_symlink():
        try:
            lines = gitignore.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = []
        for raw in lines:
            entry = raw.strip()
            if not entry or entry.startswith("#") or entry.startswith("!"):
                continue
            patterns.append(entry)
    unignored = [
        ef for ef in env_files if not any(_env_ignored_by_pattern(ef, p) for p in patterns)
    ]
    if not unignored:
        return None
    scope = "prod" if any(classify_scope(ef) == "prod" for ef in unignored) else "non-prod"
    return Finding(
        rule_id="SEC-GITIGNORE-ENV",
        title=".env File Present Without .gitignore Exclusion",
        severity="medium",
        scope=scope,
        source="hygiene",
        file=".gitignore" if gitignore.exists() else unignored[0],
        line=1,
        masked_preview=f"unignored:{len(unignored)}-env-file(s)",
        standard="OWASP ASVS v5.0.0-13.3.1 / CWE-312",
        remediation="Add `.env` and `.env.*` (except `.env.example`) to `.gitignore` and ensure no `.env` is tracked in Git.",
    )


def scan_git_history(root: Path, depth: int) -> Tuple[List[Finding], List[str]]:
    findings: List[Finding] = []
    warnings: List[str] = []
    git_dir = root if root.is_dir() else root.parent
    try:
        proc = subprocess.run(
            [
                "git",
                "-C",
                str(git_dir),
                "log",
                f"-n{depth}",
                "-p",
                "--no-color",
                "--unified=0",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
            shell=False,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        warnings.append(f"git-history scan skipped: {exc}")
        return findings, warnings

    if proc.returncode != 0:
        err = (proc.stderr or "").strip().splitlines()
        reason = err[0] if err else f"git exited {proc.returncode}"
        warnings.append(f"git-history scan unavailable: {reason}")
        return findings, warnings

    current_commit: Optional[str] = None
    current_file: str = ""
    current_line: int = 0
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")

    for raw_line in proc.stdout.splitlines():
        if raw_line.startswith("commit "):
            parts = raw_line.split()
            if len(parts) >= 2 and re.fullmatch(r"[0-9a-f]{7,40}", parts[1]):
                current_commit = parts[1][:12]
                current_file = ""
                current_line = 0
            continue
        if raw_line.startswith("+++ b/"):
            current_file = raw_line[6:].strip()
            continue
        hunk = hunk_re.match(raw_line)
        if hunk:
            current_line = int(hunk.group(1))
            continue
        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            if current_file:
                added_text = raw_line[1:]
                findings.extend(
                    scan_line(
                        added_text,
                        current_file,
                        max(current_line, 1),
                        source="git-history",
                        commit=current_commit,
                    )
                )
            current_line += 1

    return findings, warnings


def format_markdown(
    target: Path,
    files_scanned: int,
    skipped_large: int,
    findings: Sequence[Finding],
    warnings: Sequence[str],
) -> str:
    sev_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    ordered = sorted(
        findings,
        key=lambda f: (0 if f.scope == "prod" else 1, sev_order.get(f.severity, 9), f.file, f.line),
    )
    prod_count = sum(1 for f in ordered if f.scope == "prod")
    non_prod_count = len(ordered) - prod_count

    lines = [
        f"# Secrets Hygiene Scan: `{target}`",
        "",
        f"- **Files scanned:** {files_scanned} (skipped > limit: {skipped_large})",
        f"- **Findings:** {len(ordered)} total ({prod_count} `prod`, {non_prod_count} `non-prod`)",
        "- **Redaction:** All matched secrets are masked (`first4...last2` + 8-char SHA-256 fingerprint).",
    ]
    if warnings:
        lines.append("- **Warnings:** " + "; ".join(warnings))
    lines.append("")

    if not ordered:
        lines.append("No potential secrets or sensitive file hygiene issues detected.")
        return "\n".join(lines)

    lines.extend(
        [
            "| Rule | Severity | Scope | Source | Location | Masked Preview | Standard |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for f in ordered:
        loc = f"`{f.file}:{f.line}`"
        if f.commit:
            loc = f"`{f.commit}` {loc}"
        if f.key_name:
            loc = f"{loc} (`{f.key_name}`)"
        lines.append(
            f"| `{f.rule_id}` | {f.severity} | {f.scope} | {f.source} | {loc} | `{f.masked_preview}` | {f.standard} |"
        )
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Offline secrets hygiene scanner (always emits masked previews only)."
    )
    parser.add_argument("path", nargs="?", default=".", help="Target file or directory to scan.")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON.")
    parser.add_argument(
        "--git-history",
        type=int,
        default=0,
        metavar="N",
        help="Also scan added lines from the last N local Git commits (default: 0).",
    )
    parser.add_argument(
        "--max-file-bytes",
        type=int,
        default=1_048_576,
        metavar="N",
        help="Skip files larger than N bytes (default: 1048576 / 1 MiB).",
    )
    args = parser.parse_args(argv)

    root = Path(args.path).resolve()
    if not root.exists():
        print(f"Error: target path does not exist: {root}", file=sys.stderr)
        return 2

    files, skipped_large = iter_target_files(root, max(1, args.max_file_bytes))
    findings: List[Finding] = []
    warnings: List[str] = []
    env_files: List[str] = []
    files_scanned = 0

    for fpath in files:
        rel = fpath.name if root.is_file() else fpath.relative_to(root).as_posix()
        scope = classify_scope(rel)
        name_lower = fpath.name.lower()

        if is_sensitive_env_name(fpath.name):
            env_files.append(rel)
            findings.append(
                Finding(
                    rule_id="SEC-SENSITIVE-FILE",
                    title="Environment File Present in Working Tree",
                    severity="medium" if scope == "non-prod" else "high",
                    scope=scope,
                    source="working-tree",
                    file=rel,
                    line=1,
                    masked_preview=f"file:{fpath.name}",
                    standard="OWASP ASVS v5.0.0-13.3.1 / CWE-312",
                    remediation="Ensure environment files are gitignored and never committed; use `.env.example` with placeholders.",
                )
            )
        elif name_lower in SENSITIVE_BASENAMES or fpath.suffix.lower() in SENSITIVE_EXTENSIONS:
            findings.append(
                Finding(
                    rule_id="SEC-SENSITIVE-FILE",
                    title="Sensitive Key/Credential File Present",
                    severity="medium" if scope == "non-prod" else "high",
                    scope=scope,
                    source="working-tree",
                    file=rel,
                    line=1,
                    masked_preview=f"file:{fpath.name}",
                    standard="OWASP ASVS v5.0.0-13.3.1 / CWE-321",
                    remediation="Remove key material from repository directories and store in a dedicated KMS or secret store.",
                )
            )

        if is_binary_file(fpath):
            continue

        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        files_scanned += 1
        for line_no, line in enumerate(text.splitlines(), start=1):
            findings.extend(scan_line(line, rel, line_no, source="working-tree"))

    gitignore_finding = check_gitignore_env(root, env_files)
    if gitignore_finding:
        findings.append(gitignore_finding)

    if args.git_history > 0:
        hist_findings, hist_warnings = scan_git_history(root, args.git_history)
        findings.extend(hist_findings)
        warnings.extend(hist_warnings)

    if args.json:
        payload = {
            "target": str(root),
            "files_scanned": files_scanned,
            "skipped_large_files": skipped_large,
            "warnings": warnings,
            "summary": {
                "total": len(findings),
                "prod": sum(1 for f in findings if f.scope == "prod"),
                "non_prod": sum(1 for f in findings if f.scope == "non-prod"),
            },
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_markdown(root, files_scanned, skipped_large, findings, warnings))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
