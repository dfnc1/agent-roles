#!/usr/bin/env python3
"""Offline compliance Statement of Applicability (SoA) & RTM evidence validator for cyber-compliance.

Stdlib-only Python 3 CLI (zero network calls, zero third-party dependencies).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
VALID_STATUSES = {"implemented", "partial", "planned", "gap", "not_applicable"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HTTP_URL_RE = re.compile(r"^https?://", re.IGNORECASE)
TICKET_REF_RE = re.compile(r"^ticket:[A-Za-z0-9._-]+$")
ISO27001_2022_ID_RE = re.compile(
    r"^(?:A\.(?:5\.(?:[1-9]|[12]\d|3[0-7])|6\.[1-8]|7\.(?:[1-9]|1[0-4])|8\.(?:[1-9]|[12]\d|3[0-4]))|(?:[4-9]|10)\.\d+(?:\.\d+)?)$"
)


def _parse_date(val: Any) -> dt.date | None:
    if not isinstance(val, str) or not DATE_RE.match(val):
        return None
    try:
        return dt.date.fromisoformat(val)
    except ValueError:
        return None


def build_starter_matrix(org: str, framework: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "organization": org,
        "primary_framework": framework,
        "controls": [
            {
                "control_id": "A.5.15",
                "framework": framework,
                "title": "Access Control",
                "applicable": True,
                "exclusion_justification": "",
                "status": "planned",
                "owner": "Security Engineering",
                "evidence_refs": [],
                "evidence_collected_date": "",
                "evidence_max_age_days": 365,
                "mapped_frameworks": ["SOC 2 CC6.1", "NIST SP 800-53r5 AC-2", "EU NIS2 Art. 21(2)(i)"],
            },
            {
                "control_id": "A.7.1",
                "framework": framework,
                "title": "Physical Security Perimeters",
                "applicable": False,
                "exclusion_justification": "Fully cloud-hosted workload with no organization-operated datacenter; physical controls inherited via cloud provider ISO 27001/SOC 2 attestation.",
                "status": "not_applicable",
                "owner": "Compliance Officer",
                "evidence_refs": [],
                "evidence_collected_date": "",
                "evidence_max_age_days": 365,
                "mapped_frameworks": ["SOC 2 CC6.4"],
            },
        ],
    }


def _check_evidence_ref(cid: str, ref: str, repo_root: Path | None, errors: list[str]) -> None:
    if not isinstance(ref, str) or not ref.strip():
        errors.append(f"{cid}: evidence_refs contains an empty or non-string reference.")
        return
    if repo_root is None:
        return
    # Skip external HTTP(S) links and explicit ticket:<ID> refs; validate all local relative file paths strictly
    if HTTP_URL_RE.match(ref) or TICKET_REF_RE.match(ref):
        return
    if "\x00" in ref or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", ref):
        errors.append(f"{cid}: unsupported URI scheme or invalid local path in evidence_refs: {ref!r}.")
        return
    p = Path(ref)
    if p.is_absolute() or ".." in p.parts:
        errors.append(f"{cid}: local evidence_refs path must be repo-relative without '..': {ref!r}.")
        return
    resolved_root = repo_root.resolve()
    cand = (resolved_root / p).resolve()
    if not cand.is_relative_to(resolved_root) or not cand.is_file():
        errors.append(f"{cid}: evidence file does not exist under {resolved_root}: {ref!r}.")


def validate_matrix(
    data: Any,
    as_of: dt.date | None = None,
    check_paths_root: Path | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics = {
        "total_controls": 0,
        "applicable_controls": 0,
        "not_applicable_controls": 0,
        "implemented_controls": 0,
        "stale_evidence_controls": 0,
        "readiness_percent": 0.0,
    }

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    for rk in ("organization", "primary_framework"):
        if not isinstance(data.get(rk), str) or not data[rk].strip():
            errors.append(f"{rk} must be a non-empty string.")

    controls = data.get("controls")
    if not isinstance(controls, list):
        errors.append("controls must be a list.")
        return {"valid": False, "errors": errors, "warnings": warnings, "metrics": metrics}

    if not controls:
        warnings.append("controls list is empty.")

    seen_ids: set[str] = set()
    for idx, c in enumerate(controls):
        if not isinstance(c, dict):
            errors.append(f"controls[{idx}] must be an object.")
            continue
        cid = c.get("control_id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"controls[{idx}].control_id must be non-empty.")
            cid = f"controls[{idx}]"
        else:
            cid = cid.strip()
            if cid in seen_ids:
                errors.append(f"{cid}: duplicate control_id.")
            else:
                seen_ids.add(cid)

        metrics["total_controls"] += 1

        for fk in ("framework", "title", "owner"):
            if not isinstance(c.get(fk), str) or not c[fk].strip():
                errors.append(f"{cid}.{fk} must be a non-empty string.")

        fw_str = str(c.get("framework", ""))
        if "27001:2022" in fw_str and not ISO27001_2022_ID_RE.match(cid):
            errors.append(
                f"{cid}: invalid ISO/IEC 27001:2022 control_id (expected Annex A.5.1-A.8.34 or Clause 4-10; do not use legacy 2013 IDs under a 2022 label)."
            )

        applicable = c.get("applicable")
        if not isinstance(applicable, bool):
            errors.append(f"{cid}.applicable must be a boolean.")
            continue

        status = c.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"{cid}.status must be one of {sorted(VALID_STATUSES)}, got {status!r}.")

        if not applicable:
            metrics["not_applicable_controls"] += 1
            if status != "not_applicable":
                errors.append(f"{cid}: applicable is false but status is {status!r} (must be 'not_applicable').")
            excl = c.get("exclusion_justification")
            if not isinstance(excl, str) or len(excl.strip()) < 15:
                errors.append(
                    f"{cid}: excluded control (applicable=false) requires a substantive exclusion_justification (>= 15 chars)."
                )
        else:
            metrics["applicable_controls"] += 1
            if status == "not_applicable":
                errors.append(f"{cid}: applicable is true but status is 'not_applicable'.")

        ev_refs = c.get("evidence_refs", [])
        if not isinstance(ev_refs, list):
            errors.append(f"{cid}.evidence_refs must be a list.")
            ev_refs = []
        else:
            for ref in ev_refs:
                _check_evidence_ref(cid, ref, check_paths_root, errors)

        max_age = c.get("evidence_max_age_days")
        if not isinstance(max_age, int) or isinstance(max_age, bool) or max_age <= 0:
            errors.append(f"{cid}.evidence_max_age_days must be a positive integer.")
            max_age = None

        coll_raw = c.get("evidence_collected_date", "")
        coll_date = _parse_date(coll_raw) if coll_raw else None
        if coll_raw and coll_date is None:
            errors.append(f"{cid}.evidence_collected_date must be YYYY-MM-DD, got {coll_raw!r}.")

        if status == "implemented":
            metrics["implemented_controls"] += 1
            if not ev_refs:
                errors.append(f"{cid}: status is 'implemented' without any evidence_refs.")
            if coll_date is None:
                errors.append(f"{cid}: status is 'implemented' without a valid evidence_collected_date.")
            elif as_of is not None and max_age is not None:
                age_days = (as_of - coll_date).days
                if age_days < 0:
                    warnings.append(f"{cid}: evidence_collected_date {coll_date.isoformat()} is in the future relative to {as_of.isoformat()}.")
                elif age_days > max_age:
                    metrics["stale_evidence_controls"] += 1
                    warnings.append(
                        f"{cid}: evidence is stale ({age_days} days old > max {max_age} days as of {as_of.isoformat()})."
                    )
        elif status == "gap":
            warnings.append(f"{cid}: open compliance gap requires remediation handoff.")

        mapped = c.get("mapped_frameworks", [])
        if not isinstance(mapped, list) or not all(isinstance(x, str) and x.strip() for x in mapped):
            errors.append(f"{cid}.mapped_frameworks must be a list of non-empty strings.")

    if metrics["applicable_controls"] > 0:
        metrics["readiness_percent"] = round(
            100.0 * metrics["implemented_controls"] / metrics["applicable_controls"], 1
        )

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def _md_esc(v: Any) -> str:
    return str(v if v is not None else "").replace("\r\n", " ").replace("\n", " ").replace("|", "\\|").strip()


def render_markdown(data: dict[str, Any], val: dict[str, Any], as_of: dt.date | None = None) -> str:
    m = val["metrics"]
    lines = [
        f"# Compliance SoA & Evidence Readiness Matrix — {_md_esc(data.get('organization'))}",
        "",
        "> *Compliance Workpaper Notice: Prepared for internal governance and audit readiness; not formal legal advice or external certification.*",
        "",
        f"- **Primary Framework**: `{_md_esc(data.get('primary_framework'))}`"
        + (f" | **As Of**: `{as_of.isoformat()}`" if as_of else ""),
        f"- **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
        f"- **Readiness**: `{m['implemented_controls']}/{m['applicable_controls']}` applicable controls implemented (`{m['readiness_percent']}%`) | excluded=`{m['not_applicable_controls']}` | stale_evidence=`{m['stale_evidence_controls']}`",
        "",
        "## Control Traceability Table",
        "",
        "| Control ID | Title | Applicable | Status | Owner | Evidence Date | Cross-Mapped Frameworks |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in data.get("controls") or []:
        if not isinstance(c, dict):
            continue
        mapped = ", ".join(_md_esc(x) for x in (c.get("mapped_frameworks") or [])) or "—"
        lines.append(
            f"| `{_md_esc(c.get('control_id'))}` | {_md_esc(c.get('title'))} | `{c.get('applicable')}` "
            f"| `{_md_esc(c.get('status'))}` | {_md_esc(c.get('owner'))} | `{_md_esc(c.get('evidence_collected_date') or '—')}` | {mapped} |"
        )
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="compliance_matrix_tool.py", description="Offline compliance SoA/RTM CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("output", type=Path)
    p_init.add_argument("--org", default="Example Organization")
    p_init.add_argument("--framework", default="ISO/IEC 27001:2022")
    p_init.add_argument("--force", action="store_true")

    p_val = sub.add_parser("validate")
    p_val.add_argument("matrix", type=Path)
    p_val.add_argument("--as-of", default=None)
    p_val.add_argument("--check-paths", type=Path, default=None)
    p_val.add_argument("--json", dest="as_json", action="store_true")
    p_val.add_argument("--strict", action="store_true")

    p_ren = sub.add_parser("render")
    p_ren.add_argument("matrix", type=Path)
    p_ren.add_argument("--as-of", default=None)
    p_ren.add_argument("--check-paths", type=Path, default=None)

    args = parser.parse_args(argv)

    if args.cmd == "init":
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(build_starter_matrix(args.org, args.framework), indent=2) + "\n", encoding="utf-8")
        print(f"Initialized compliance matrix: {args.output}")
        return 0

    as_of_date: dt.date | None = None
    if args.as_of:
        as_of_date = _parse_date(args.as_of)
        if as_of_date is None:
            print(f"ERROR: --as-of must be YYYY-MM-DD, got {args.as_of!r}", file=sys.stderr)
            return 1

    if not args.matrix.is_file():
        print(f"ERROR: file not found: {args.matrix}", file=sys.stderr)
        return 1
    try:
        data = json.loads(args.matrix.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 1

    val = validate_matrix(data, as_of=as_of_date, check_paths_root=args.check_paths)
    if args.cmd == "validate":
        if args.as_json:
            print(json.dumps(val, indent=2))
        else:
            print(f"{'VALID' if val['valid'] else 'INVALID'}: {len(val['errors'])} error(s), {len(val['warnings'])} warning(s)")
            for e in val["errors"]:
                print(f"  [ERROR] {e}")
            for w in val["warnings"]:
                print(f"  [WARN]  {w}")
        return 0 if (val["valid"] and not (args.strict and val["warnings"])) else 1

    sys.stdout.write(render_markdown(data, val, as_of=as_of_date))
    return 0 if val["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
