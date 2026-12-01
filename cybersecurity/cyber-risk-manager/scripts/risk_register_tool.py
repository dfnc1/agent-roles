#!/usr/bin/env python3
"""Offline cybersecurity risk register validator and reporter for cyber-risk-manager.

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
VALID_TREATMENTS = {"mitigate", "transfer", "avoid", "accept"}
VALID_STATUSES = {"open", "in_treatment", "accepted", "closed"}
VALID_CSF2_CATEGORIES = {
    "GV.OC", "GV.RM", "GV.RR", "GV.PO", "GV.OV", "GV.SC",
    "ID.AM", "ID.RA", "ID.IM",
    "PR.AA", "PR.AT", "PR.DS", "PR.PS", "PR.IR",
    "DE.CM", "DE.AE",
    "RS.MA", "RS.AN", "RS.CO", "RS.MI",
    "RC.RP", "RC.CO",
}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _parse_date(val: Any) -> dt.date | None:
    if not isinstance(val, str) or not DATE_RE.match(val):
        return None
    try:
        return dt.date.fromisoformat(val)
    except ValueError:
        return None


def _band(score: int) -> str:
    if score >= 20:
        return "critical"
    if score >= 12:
        return "high"
    if score >= 6:
        return "medium"
    return "low"


def build_starter_register(org: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "organization": org,
        "risk_appetite_threshold": 9,
        "risks": [
            {
                "id": "RSK-001",
                "title": "Single-Region Payment Processor Concentration Risk",
                "csf_category": "GV.SC",
                "scenario": "If the primary payment processor experiences a prolonged regional outage, checkout and billing halt across all tenants.",
                "likelihood": 3,
                "impact": 5,
                "existing_controls": "Automated health alerts and documented manual fallback procedure.",
                "residual_likelihood": 3,
                "residual_impact": 4,
                "treatment": "mitigate",
                "status": "in_treatment",
                "owner": "VP Engineering",
                "review_due_date": "2027-03-01",
                "approver": "",
                "acceptance_expiry": "",
                "kri": "Secondary processor failover drill success rate (target 100% quarterly).",
            }
        ],
    }


def validate_register(data: Any, as_of: dt.date | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics = {
        "total_risks": 0,
        "by_residual_band": {"critical": 0, "high": 0, "medium": 0, "low": 0},
        "above_appetite": 0,
        "overdue_reviews": 0,
    }

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    if not isinstance(data.get("organization"), str) or not data["organization"].strip():
        errors.append("organization must be a non-empty string.")

    appetite = data.get("risk_appetite_threshold", 9)
    if not isinstance(appetite, int) or isinstance(appetite, bool) or not (1 <= appetite <= 25):
        errors.append("risk_appetite_threshold must be an integer between 1 and 25.")
        appetite = 9

    risks = data.get("risks")
    if not isinstance(risks, list):
        errors.append("risks must be a list.")
        return {"valid": False, "errors": errors, "warnings": warnings, "metrics": metrics}

    if not risks:
        warnings.append("risks list is empty.")

    seen_ids: set[str] = set()
    for idx, r in enumerate(risks):
        if not isinstance(r, dict):
            errors.append(f"risks[{idx}] must be an object.")
            continue
        rid = r.get("id")
        if not isinstance(rid, str) or not rid.strip():
            errors.append(f"risks[{idx}].id must be non-empty.")
            rid = f"risks[{idx}]"
        else:
            rid = rid.strip()
            if rid in seen_ids:
                errors.append(f"{rid}: duplicate risk id.")
            else:
                seen_ids.add(rid)

        metrics["total_risks"] += 1

        for fk in ("title", "scenario", "owner"):
            if not isinstance(r.get(fk), str) or not r[fk].strip():
                errors.append(f"{rid}.{fk} must be a non-empty string.")

        cat = r.get("csf_category")
        if not isinstance(cat, str) or cat.strip() not in VALID_CSF2_CATEGORIES:
            errors.append(
                f"{rid}: csf_category must be one of the 22 official NIST CSF 2.0 categories (e.g. 'GV.SC', 'PR.AA'), got {cat!r}."
            )

        nums: dict[str, int] = {}
        ok_nums = True
        for nk in ("likelihood", "impact", "residual_likelihood", "residual_impact"):
            nv = r.get(nk)
            if not isinstance(nv, int) or isinstance(nv, bool) or not (1 <= nv <= 5):
                errors.append(f"{rid}.{nk} must be an integer 1..5, got {nv!r}.")
                ok_nums = False
            else:
                nums[nk] = nv

        residual: int | None = None
        if ok_nums:
            inherent = nums["likelihood"] * nums["impact"]
            residual = nums["residual_likelihood"] * nums["residual_impact"]
            if residual > inherent:
                errors.append(
                    f"{rid}: residual score ({residual}) exceeds inherent score ({inherent}); verify scoring math."
                )
            elif nums["residual_likelihood"] > nums["likelihood"] or nums["residual_impact"] > nums["impact"]:
                warnings.append(
                    f"{rid}: residual dimension exceeds inherent dimension ({nums['likelihood']}x{nums['impact']} -> {nums['residual_likelihood']}x{nums['residual_impact']})."
                )
            if residual < inherent and (not isinstance(r.get("existing_controls"), str) or not r["existing_controls"].strip()):
                warnings.append(f"{rid}: residual score is below inherent score without documenting existing_controls.")
            metrics["by_residual_band"][_band(residual)] += 1
            if residual > appetite and r.get("status") != "closed":
                metrics["above_appetite"] += 1

        treat = r.get("treatment")
        if treat not in VALID_TREATMENTS:
            errors.append(f"{rid}: treatment must be one of {sorted(VALID_TREATMENTS)}, got {treat!r}.")

        st = r.get("status")
        if st not in VALID_STATUSES:
            errors.append(f"{rid}: status must be one of {sorted(VALID_STATUSES)}, got {st!r}.")

        # Consistency between treatment, residual risk, and status
        if st == "closed" and residual is not None and residual > appetite and treat != "avoid":
            warnings.append(
                f"{rid}: status is 'closed' while residual score ({residual}) still exceeds risk_appetite_threshold ({appetite})."
            )
        if st == "accepted" and treat != "accept":
            errors.append(f"{rid}: status is 'accepted' but treatment is {treat!r} (expected 'accept').")
        elif treat == "accept" and st in VALID_STATUSES and st != "accepted":
            warnings.append(f"{rid}: treatment is 'accept' while status is {st!r} (expected 'accepted').")
        if treat == "accept" or st == "accepted":
            approver = r.get("approver")
            if not isinstance(approver, str) or not approver.strip():
                errors.append(f"{rid}: accepted risk requires a named accountable 'approver'.")
            exp = _parse_date(r.get("acceptance_expiry"))
            if exp is None:
                errors.append(f"{rid}: accepted risk requires a valid 'acceptance_expiry' date (YYYY-MM-DD).")
            elif as_of is not None and exp < as_of:
                warnings.append(f"{rid}: risk acceptance expired on {exp.isoformat()} (as-of {as_of.isoformat()}).")

        rev_due = _parse_date(r.get("review_due_date"))
        if rev_due is None:
            errors.append(f"{rid}: review_due_date must be a valid YYYY-MM-DD date.")
        elif as_of is not None and rev_due < as_of and st != "closed":
            metrics["overdue_reviews"] += 1
            warnings.append(f"{rid}: review_due_date {rev_due.isoformat()} is overdue (as-of {as_of.isoformat()}).")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def _md_esc(v: Any) -> str:
    return str(v if v is not None else "").replace("\r\n", " ").replace("\n", " ").replace("|", "\\|").strip()


def render_markdown(data: dict[str, Any], val: dict[str, Any], as_of: dt.date | None = None) -> str:
    m = val["metrics"]
    b = m["by_residual_band"]
    lines = [
        f"# Cybersecurity Risk Register — {_md_esc(data.get('organization'))}",
        "",
        f"- **Risk Appetite Threshold**: `{data.get('risk_appetite_threshold', 9)}` (1–25 scale)"
        + (f" | **As Of**: `{as_of.isoformat()}`" if as_of else ""),
        f"- **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
        f"- **Risks ({m['total_risks']})**: critical={b['critical']}, high={b['high']}, medium={b['medium']}, low={b['low']} | above_appetite={m['above_appetite']}, overdue_reviews={m['overdue_reviews']}",
        "",
        "## Risk Register Table",
        "",
        "| ID | CSF 2.0 | Title | Inherent (L×I) | Residual (L×I) | Band | Treatment | Status | Owner | Review Due |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in data.get("risks") or []:
        if not isinstance(r, dict):
            continue
        inh = r.get("likelihood", 0) * r.get("impact", 0) if isinstance(r.get("likelihood"), int) and isinstance(r.get("impact"), int) else 0
        res = r.get("residual_likelihood", 0) * r.get("residual_impact", 0) if isinstance(r.get("residual_likelihood"), int) and isinstance(r.get("residual_impact"), int) else 0
        lines.append(
            f"| {_md_esc(r.get('id'))} | `{_md_esc(r.get('csf_category'))}` | {_md_esc(r.get('title'))} "
            f"| {inh} ({r.get('likelihood')}×{r.get('impact')}) | {res} ({r.get('residual_likelihood')}×{r.get('residual_impact')}) "
            f"| {_band(res)} | {_md_esc(r.get('treatment'))} | {_md_esc(r.get('status'))} | {_md_esc(r.get('owner'))} | `{_md_esc(r.get('review_due_date'))}` |"
        )
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="risk_register_tool.py", description="Offline cybersecurity risk register CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("output", type=Path)
    p_init.add_argument("--org", default="Example Organization")
    p_init.add_argument("--force", action="store_true")

    p_val = sub.add_parser("validate")
    p_val.add_argument("register", type=Path)
    p_val.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD for overdue/expiry checks.")
    p_val.add_argument("--json", dest="as_json", action="store_true")
    p_val.add_argument("--strict", action="store_true")

    p_ren = sub.add_parser("render")
    p_ren.add_argument("register", type=Path)
    p_ren.add_argument("--as-of", default=None)

    args = parser.parse_args(argv)

    if args.cmd == "init":
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(build_starter_register(args.org), indent=2) + "\n", encoding="utf-8")
        print(f"Initialized risk register: {args.output}")
        return 0

    as_of_date: dt.date | None = None
    if args.as_of:
        as_of_date = _parse_date(args.as_of)
        if as_of_date is None:
            print(f"ERROR: --as-of must be YYYY-MM-DD, got {args.as_of!r}", file=sys.stderr)
            return 1

    if not args.register.is_file():
        print(f"ERROR: file not found: {args.register}", file=sys.stderr)
        return 1
    try:
        data = json.loads(args.register.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 1

    val = validate_register(data, as_of=as_of_date)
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
