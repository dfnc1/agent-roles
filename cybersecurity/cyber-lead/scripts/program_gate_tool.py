#!/usr/bin/env python3
"""Offline Go-Live/ATO authorization gate and NIST SP 800-55 metrics CLI for cyber-lead.

Stdlib-only Python 3 CLI (zero network calls, zero third-party dependencies).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
VALID_DECISIONS = {"approved", "conditional_approval", "deferred", "rejected"}
VALID_SIGNOFF_STATUSES = {"approved", "approved_with_conditions", "blocked", "pending", "not_applicable"}
VALID_BLOCKER_SEVS = {"critical", "high", "medium", "low"}
VALID_BLOCKER_STATUSES = {"open", "resolved", "accepted"}
VALID_SPECIALIST_ROLES = {
    "cyber-cve-researcher",
    "cyber-auditor",
    "cyber-architect",
    "cyber-implementer",
    "cyber-incident-responder",
    "cyber-threat-intel",
    "cyber-forensics",
    "cyber-pentester",
    "cyber-risk-manager",
    "cyber-compliance",
    "cyber-educator",
}
VALID_CSF_FUNCTIONS = {"GV", "ID", "PR", "DE", "RS", "RC"}
VALID_MEASURE_TYPES = {"implementation", "effectiveness", "impact"}
VALID_DIRECTIONS = {"higher_is_better", "lower_is_better"}
VALID_CADENCES = {"daily", "weekly", "monthly", "quarterly", "annual"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _parse_date(val: Any) -> dt.date | None:
    if not isinstance(val, str) or not DATE_RE.match(val):
        return None
    try:
        return dt.date.fromisoformat(val)
    except ValueError:
        return None


def _is_num(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def build_starter_gate(system: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "system_name": system,
        "release_version": "1.0.0",
        "decision": "deferred",
        "authorizing_official": "CISO",
        "authorization_expiry": "",
        "specialist_signoffs": [
            {
                "role": "cyber-architect",
                "status": "approved",
                "artifact_ref": "docs/security/threat-model.json",
                "signed_date": "2026-11-28",
            },
            {
                "role": "cyber-implementer",
                "status": "approved",
                "artifact_ref": "docs/security/remediation-ledger.json",
                "signed_date": "2026-11-29",
            },
            {
                "role": "cyber-auditor",
                "status": "pending",
                "artifact_ref": "",
                "signed_date": "",
            },
        ],
        "open_blockers": [],
        "conditions": [],
    }


def build_starter_metrics(org: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "organization": org,
        "metrics": [
            {
                "id": "KPI-001",
                "name": "Critical Vulnerability Remediation Within 14-Day SLA",
                "csf_function": "PR",
                "measure_type": "effectiveness",
                "formula": "(Critical CVEs remediated <= 14d / Total critical CVEs due) * 100",
                "unit": "percent",
                "direction": "higher_is_better",
                "baseline": 72.0,
                "current": 96.0,
                "target": 95.0,
                "red_threshold": 80.0,
                "data_source": "cyber-cve-researcher + remediation ledgers",
                "owner": "AppSec Engineering",
                "cadence": "monthly",
            },
            {
                "id": "KRI-001",
                "name": "Open Enterprise Cyber Risks Above Appetite",
                "csf_function": "GV",
                "measure_type": "impact",
                "formula": "Count of open/in_treatment risks with residual score > appetite threshold",
                "unit": "count",
                "direction": "lower_is_better",
                "baseline": 6.0,
                "current": 1.0,
                "target": 2.0,
                "red_threshold": 5.0,
                "data_source": "cyber-risk-manager risk-register.json",
                "owner": "CISO",
                "cadence": "quarterly",
            },
        ],
    }


def validate_gate(data: Any, as_of: dt.date | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics = {
        "signoff_count": 0,
        "approved_signoffs": 0,
        "conditional_signoffs": 0,
        "blocked_signoffs": 0,
        "pending_signoffs": 0,
        "open_critical_high_blockers": 0,
    }

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    for req in ("system_name", "release_version"):
        if not isinstance(data.get(req), str) or not data[req].strip():
            errors.append(f"{req} must be a non-empty string.")

    decision = data.get("decision")
    if decision not in VALID_DECISIONS:
        errors.append(f"decision must be one of {sorted(VALID_DECISIONS)}, got {decision!r}.")

    ao = data.get("authorizing_official", "")
    exp_raw = data.get("authorization_expiry", "")
    exp_dt = _parse_date(exp_raw) if exp_raw not in (None, "") else None
    if exp_raw not in (None, "") and exp_dt is None:
        errors.append(f"authorization_expiry must be YYYY-MM-DD, got {exp_raw!r}.")
    if decision in {"approved", "conditional_approval"}:
        if not isinstance(ao, str) or not ao.strip():
            errors.append(f"authorizing_official is required when decision is {decision!r}.")
        if exp_dt is None:
            errors.append(f"authorization_expiry (YYYY-MM-DD) is required when decision is {decision!r}.")
        elif as_of is not None and exp_dt < as_of:
            errors.append(
                f"authorization_expiry ({exp_dt.isoformat()}) has expired relative to {as_of.isoformat()}; re-authorization required."
            )

    signoffs = data.get("specialist_signoffs")
    if not isinstance(signoffs, list) or not signoffs:
        errors.append("specialist_signoffs must be a non-empty list.")
        signoffs = []

    seen_roles: set[str] = set()
    for idx, s in enumerate(signoffs):
        if not isinstance(s, dict):
            errors.append(f"specialist_signoffs[{idx}] must be an object.")
            continue
        role = s.get("role")
        if not isinstance(role, str) or role.strip() not in VALID_SPECIALIST_ROLES:
            errors.append(f"specialist_signoffs[{idx}].role must be one of the 11 specialist plugins, got {role!r}.")
            role_clean = f"specialist_signoffs[{idx}]"
        else:
            role_clean = role.strip()
            if role_clean in seen_roles:
                errors.append(f"{role_clean}: duplicate specialist signoff entry.")
            seen_roles.add(role_clean)

        metrics["signoff_count"] += 1
        st = s.get("status")
        if st not in VALID_SIGNOFF_STATUSES:
            errors.append(f"{role_clean}.status must be one of {sorted(VALID_SIGNOFF_STATUSES)}, got {st!r}.")
            continue

        if st == "approved":
            metrics["approved_signoffs"] += 1
            if not isinstance(s.get("artifact_ref"), str) or not s["artifact_ref"].strip():
                errors.append(f"{role_clean}: approved signoff requires a non-empty artifact_ref.")
            if _parse_date(s.get("signed_date")) is None:
                errors.append(f"{role_clean}: approved signoff requires a valid signed_date (YYYY-MM-DD).")
        elif st == "approved_with_conditions":
            metrics["approved_signoffs"] += 1
            metrics["conditional_signoffs"] += 1
            if not isinstance(s.get("artifact_ref"), str) or not s["artifact_ref"].strip():
                errors.append(f"{role_clean}: approved_with_conditions signoff requires a non-empty artifact_ref.")
            if _parse_date(s.get("signed_date")) is None:
                errors.append(f"{role_clean}: approved_with_conditions signoff requires a valid signed_date (YYYY-MM-DD).")
        elif st == "blocked":
            metrics["blocked_signoffs"] += 1
        elif st == "pending":
            metrics["pending_signoffs"] += 1

    blockers = data.get("open_blockers", [])
    if not isinstance(blockers, list):
        errors.append("open_blockers must be a list.")
        blockers = []
    seen_bids: set[str] = set()
    for idx, b in enumerate(blockers):
        if not isinstance(b, dict):
            errors.append(f"open_blockers[{idx}] must be an object.")
            continue
        bid = b.get("id")
        if not isinstance(bid, str) or not bid.strip():
            errors.append(f"open_blockers[{idx}].id must be non-empty.")
            bid = f"open_blockers[{idx}]"
        else:
            bid = bid.strip()
            if bid in seen_bids:
                errors.append(f"{bid}: duplicate blocker id.")
            seen_bids.add(bid)

        sev = b.get("severity")
        if sev not in VALID_BLOCKER_SEVS:
            errors.append(f"{bid}.severity must be one of {sorted(VALID_BLOCKER_SEVS)}, got {sev!r}.")
        bst = b.get("status")
        if bst not in VALID_BLOCKER_STATUSES:
            errors.append(f"{bid}.status must be one of {sorted(VALID_BLOCKER_STATUSES)}, got {bst!r}.")
        if not isinstance(b.get("summary"), str) or not b["summary"].strip():
            errors.append(f"{bid}.summary must be non-empty.")
        if bst == "open" and sev in {"critical", "high"}:
            metrics["open_critical_high_blockers"] += 1
        if bst == "accepted":
            if not isinstance(b.get("approver"), str) or not b["approver"].strip():
                errors.append(f"{bid}: accepted blocker requires a named approver.")
            bexp = _parse_date(b.get("acceptance_expiry"))
            if bexp is None:
                errors.append(f"{bid}: accepted blocker requires a valid acceptance_expiry (YYYY-MM-DD).")
            elif as_of is not None and bexp < as_of:
                if sev in {"critical", "high"}:
                    errors.append(f"{bid}: {sev} blocker risk acceptance expired on {bexp.isoformat()} (as-of {as_of.isoformat()}).")
                else:
                    warnings.append(f"{bid}: blocker risk acceptance expired on {bexp.isoformat()}.")

    conditions = data.get("conditions", [])
    if not isinstance(conditions, list):
        errors.append("conditions must be a list.")
        conditions = []
    seen_cids: set[str] = set()
    for idx, c in enumerate(conditions):
        if not isinstance(c, dict):
            errors.append(f"conditions[{idx}] must be an object.")
            continue
        cid = c.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"conditions[{idx}].id must be non-empty.")
            cid = f"conditions[{idx}]"
        else:
            cid = cid.strip()
            if cid in seen_cids:
                errors.append(f"{cid}: duplicate condition id.")
            seen_cids.add(cid)
        for ck in ("description", "owner"):
            if not isinstance(c.get(ck), str) or not c[ck].strip():
                errors.append(f"{cid}.{ck} must be non-empty.")
        due = _parse_date(c.get("due_date"))
        if due is None:
            errors.append(f"{cid}.due_date must be YYYY-MM-DD.")
        elif as_of is not None and due < as_of and decision == "conditional_approval":
            warnings.append(f"{cid} due_date {due.isoformat()} is overdue.")

    # Hard Go-Live / ATO gate consistency rules
    if decision == "approved":
        if metrics["blocked_signoffs"] > 0 or metrics["pending_signoffs"] > 0:
            errors.append("decision 'approved' is prohibited while any specialist signoff is 'blocked' or 'pending'.")
        if metrics["conditional_signoffs"] > 0 or conditions:
            errors.append(
                "decision 'approved' is prohibited when any signoff is 'approved_with_conditions' or conditions exist; use 'conditional_approval'."
            )
        if metrics["open_critical_high_blockers"] > 0:
            errors.append("decision 'approved' is prohibited while critical/high blockers remain 'open'.")
        if metrics["approved_signoffs"] < 2:
            errors.append("decision 'approved' requires at least 2 approved specialist signoffs.")
    elif decision == "conditional_approval":
        if metrics["blocked_signoffs"] > 0:
            errors.append("decision 'conditional_approval' is prohibited while any specialist signoff is 'blocked'.")
        if metrics["approved_signoffs"] < 1:
            errors.append("decision 'conditional_approval' requires at least 1 approved specialist signoff.")
        if metrics["pending_signoffs"] > 0:
            warnings.append("decision 'conditional_approval' still has pending specialist signoffs.")
        if metrics["open_critical_high_blockers"] > 0:
            errors.append(
                "decision 'conditional_approval' is prohibited while critical/high blockers remain 'open' (resolve or formally accept with approver & expiry)."
            )
        if not conditions:
            errors.append("decision 'conditional_approval' requires at least one tracked entry in conditions.")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def validate_metrics(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    rag = {"green": 0, "amber": 0, "red": 0}
    evaluated: list[dict[str, Any]] = []

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "summary": rag, "evaluated": []}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    if not isinstance(data.get("organization"), str) or not data["organization"].strip():
        errors.append("organization must be a non-empty string.")

    items = data.get("metrics")
    if not isinstance(items, list) or not items:
        errors.append("metrics must be a non-empty list.")
        return {"valid": False, "errors": errors, "warnings": warnings, "summary": rag, "evaluated": []}

    seen_ids: set[str] = set()
    seen_types: set[str] = set()
    for idx, m in enumerate(items):
        if not isinstance(m, dict):
            errors.append(f"metrics[{idx}] must be an object.")
            continue
        mid = m.get("id")
        if not isinstance(mid, str) or not mid.strip():
            errors.append(f"metrics[{idx}].id must be non-empty.")
            mid = f"metrics[{idx}]"
        else:
            mid = mid.strip()
            if mid in seen_ids:
                errors.append(f"{mid}: duplicate metric id.")
            seen_ids.add(mid)

        for req in ("name", "formula", "unit", "data_source", "owner"):
            if not isinstance(m.get(req), str) or not m[req].strip():
                errors.append(f"{mid}.{req} must be a non-empty string.")

        if m.get("csf_function") not in VALID_CSF_FUNCTIONS:
            errors.append(f"{mid}.csf_function must be one of {sorted(VALID_CSF_FUNCTIONS)}, got {m.get('csf_function')!r}.")
        mt = m.get("measure_type")
        if mt not in VALID_MEASURE_TYPES:
            errors.append(f"{mid}.measure_type must be one of {sorted(VALID_MEASURE_TYPES)}, got {mt!r}.")
        else:
            seen_types.add(mt)
        if m.get("cadence") not in VALID_CADENCES:
            errors.append(f"{mid}.cadence must be one of {sorted(VALID_CADENCES)}, got {m.get('cadence')!r}.")

        direction = m.get("direction")
        if direction not in VALID_DIRECTIONS:
            errors.append(f"{mid}.direction must be one of {sorted(VALID_DIRECTIONS)}, got {direction!r}.")

        nums_ok = True
        for nk in ("baseline", "current", "target", "red_threshold"):
            if not _is_num(m.get(nk)):
                errors.append(f"{mid}.{nk} must be a number.")
                nums_ok = False

        if nums_ok and direction in VALID_DIRECTIONS:
            base = float(m["baseline"])
            cur = float(m["current"])
            tgt = float(m["target"])
            red = float(m["red_threshold"])
            if base == tgt:
                warnings.append(f"{mid}: baseline ({base}) equals target ({tgt}); verify improvement goal.")
            if direction == "higher_is_better":
                if red >= tgt:
                    errors.append(f"{mid}: for 'higher_is_better', red_threshold ({red}) must be < target ({tgt}).")
                    continue
                status = "green" if cur >= tgt else ("amber" if cur >= red else "red")
            else:
                if red <= tgt:
                    errors.append(f"{mid}: for 'lower_is_better', red_threshold ({red}) must be > target ({tgt}).")
                    continue
                status = "green" if cur <= tgt else ("amber" if cur <= red else "red")
            rag[status] += 1
            evaluated.append({"id": mid, "name": m.get("name"), "current": cur, "target": tgt, "red_threshold": red, "status": status})

    if seen_types == {"implementation"}:
        warnings.append("Metric catalog contains only 'implementation' measures; add 'effectiveness' and/or 'impact' measures (NIST SP 800-55).")
    elif seen_types and "impact" not in seen_types:
        warnings.append("Metric catalog omits 'impact' measures; include at least one business-risk impact measure (NIST SP 800-55).")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "summary": rag, "evaluated": evaluated}


def _md_esc(v: Any) -> str:
    return (
        str(v if v is not None else "")
        .replace("\r\n", " ")
        .replace("\n", " ")
        .replace("\r", " ")
        .replace("|", "\\|")
        .replace("`", "'")
        .strip()
    )


def render_gate_markdown(data: Any, val: dict[str, Any], as_of: dt.date | None = None) -> str:
    if not isinstance(data, dict):
        return "# Systems Authorization / Go-Live Security Gate — INVALID INPUT\n\n- Root JSON must be an object.\n"
    m = val["metrics"]
    lines = [
        f"# Systems Authorization / Go-Live Security Gate — {_md_esc(data.get('system_name'))} ({_md_esc(data.get('release_version'))})",
        "",
        f"- **Decision**: `{_md_esc(data.get('decision'))}` | **Authorizing Official**: {_md_esc(data.get('authorizing_official') or '—')} | **Expires**: `{_md_esc(data.get('authorization_expiry') or '—')}`",
        f"- **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))"
        + (f" | **As Of**: `{as_of.isoformat()}`" if as_of else ""),
        f"- **Sign-Off Summary**: approved={m['approved_signoffs']}/{m['signoff_count']} (conditional={m.get('conditional_signoffs', 0)}), blocked={m['blocked_signoffs']}, pending={m['pending_signoffs']}, open_crit_high_blockers={m['open_critical_high_blockers']}",
        "",
        "## Specialist Sign-Off Matrix",
        "",
        "| Specialist Plugin | Status | Signed Date | Evidence Artifact |",
        "|---|---|---|---|",
    ]
    signoffs = data.get("specialist_signoffs")
    if isinstance(signoffs, list):
        for s in signoffs:
            if isinstance(s, dict):
                lines.append(
                    f"| `{_md_esc(s.get('role'))}` | `{_md_esc(s.get('status'))}` | `{_md_esc(s.get('signed_date') or '—')}` | `{_md_esc(s.get('artifact_ref') or '—')}` |"
                )

    blockers = data.get("open_blockers")
    if isinstance(blockers, list) and blockers:
        lines.extend(["", "## Open / Accepted Blockers", "", "| ID | Severity | Status | Approver | Expiry | Summary |", "|---|---|---|---|---|---|"])
        for b in blockers:
            if isinstance(b, dict):
                lines.append(
                    f"| {_md_esc(b.get('id'))} | `{_md_esc(b.get('severity'))}` | `{_md_esc(b.get('status'))}` "
                    f"| {_md_esc(b.get('approver') or '—')} | `{_md_esc(b.get('acceptance_expiry') or '—')}` | {_md_esc(b.get('summary'))} |"
                )

    conds = data.get("conditions")
    if isinstance(conds, list) and conds:
        lines.extend(["", "## Authorization Conditions", "", "| ID | Owner | Due Date | Condition |", "|---|---|---|---|"])
        for c in conds:
            if isinstance(c, dict):
                lines.append(
                    f"| {_md_esc(c.get('id'))} | {_md_esc(c.get('owner'))} | `{_md_esc(c.get('due_date'))}` | {_md_esc(c.get('description'))} |"
                )
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="program_gate_tool.py", description="Offline CISO gate & NIST SP 800-55 metrics CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ig = sub.add_parser("init-gate")
    p_ig.add_argument("output", type=Path)
    p_ig.add_argument("--system", default="Example Platform")
    p_ig.add_argument("--force", action="store_true")

    p_vg = sub.add_parser("validate-gate")
    p_vg.add_argument("gate", type=Path)
    p_vg.add_argument("--as-of", default=None)
    p_vg.add_argument("--json", dest="as_json", action="store_true")
    p_vg.add_argument("--strict", action="store_true")

    p_rg = sub.add_parser("render-gate")
    p_rg.add_argument("gate", type=Path)
    p_rg.add_argument("--as-of", default=None)

    p_im = sub.add_parser("init-metrics")
    p_im.add_argument("output", type=Path)
    p_im.add_argument("--org", default="Example Organization")
    p_im.add_argument("--force", action="store_true")

    p_vm = sub.add_parser("validate-metrics")
    p_vm.add_argument("metrics_file", type=Path)
    p_vm.add_argument("--json", dest="as_json", action="store_true")
    p_vm.add_argument("--strict", action="store_true")

    args = parser.parse_args(argv)

    if args.cmd in {"init-gate", "init-metrics"}:
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        payload = build_starter_gate(args.system) if args.cmd == "init-gate" else build_starter_metrics(args.org)
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized {args.cmd}: {args.output}")
        return 0

    if args.cmd in {"validate-gate", "render-gate"}:
        as_of_dt = None
        if args.as_of:
            as_of_dt = _parse_date(args.as_of)
            if as_of_dt is None:
                print(f"ERROR: --as-of must be YYYY-MM-DD, got {args.as_of!r}", file=sys.stderr)
                return 1
        if not args.gate.is_file():
            print(f"ERROR: file not found: {args.gate}", file=sys.stderr)
            return 1
        try:
            data = json.loads(args.gate.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
            return 1
        res = validate_gate(data, as_of=as_of_dt)
        if args.cmd == "validate-gate":
            if args.as_json:
                print(json.dumps(res, indent=2))
            else:
                print(f"{'VALID' if res['valid'] else 'INVALID'}: {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
                for e in res["errors"]:
                    print(f"  [ERROR] {e}")
                for w in res["warnings"]:
                    print(f"  [WARN]  {w}")
            return 0 if (res["valid"] and not (args.strict and res["warnings"])) else 1
        sys.stdout.write(render_gate_markdown(data, res, as_of=as_of_dt))
        return 0 if res["valid"] else 1

    if args.cmd == "validate-metrics":
        if not args.metrics_file.is_file():
            print(f"ERROR: file not found: {args.metrics_file}", file=sys.stderr)
            return 1
        try:
            data = json.loads(args.metrics_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
            return 1
        res = validate_metrics(data)
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            s = res["summary"]
            print(f"{'VALID' if res['valid'] else 'INVALID'}: {len(res['errors'])} error(s), {len(res['warnings'])} warning(s) (green={s['green']}, amber={s['amber']}, red={s['red']})")
            for e in res["errors"]:
                print(f"  [ERROR] {e}")
            for w in res["warnings"]:
                print(f"  [WARN]  {w}")
        return 0 if (res["valid"] and not (args.strict and res["warnings"])) else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
