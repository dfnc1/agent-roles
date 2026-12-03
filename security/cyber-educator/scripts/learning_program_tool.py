#!/usr/bin/env python3
"""Offline NIST SP 800-50r1 curriculum and CISA CTEP tabletop exercise validator for cyber-educator.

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
VALID_AUDIENCE_ROLES = {"all_staff", "developers", "devops_sre", "executives", "security_ops", "privacy_legal"}
VALID_DELIVERY_FORMATS = {"workshop", "lab", "self_paced", "briefing", "tabletop"}
VALID_ASSESSMENT_TYPES = {"hands_on_lab", "scenario_quiz", "rubric_review", "facilitation_debrief", "none"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LIVE_URL_RE = re.compile(r"\bhttps?://", re.IGNORECASE)


def _parse_date(val: Any) -> dt.date | None:
    if not isinstance(val, str) or not DATE_RE.match(val):
        return None
    try:
        return dt.date.fromisoformat(val)
    except ValueError:
        return None


def build_starter_curriculum(program: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "curriculum",
        "program_name": program,
        "owner": "Security Education Lead",
        "modules": [
            {
                "module_id": "MOD-001",
                "title": "OWASP Proactive Controls C1 & C3: AuthZ and Parameterized Queries",
                "audience_role": "developers",
                "delivery_format": "workshop",
                "duration_minutes": 60,
                "learning_objectives": [
                    "Identify missing tenant-scoped authorization checks (CWE-639) during PR reviews.",
                    "Implement parameterized queries and paired negative/positive regression tests.",
                ],
                "framework_refs": [
                    "NIST SP 800-50r1",
                    "NIST CSF 2.0 PR.AT",
                    "OWASP Proactive Controls C1",
                    "OWASP Proactive Controls C3",
                ],
                "assessment_type": "hands_on_lab",
                "kirkpatrick_levels": [1, 2, 3],
                "review_due_date": "2027-06-01",
            }
        ],
    }


def build_starter_ttx(scenario: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "ttx",
        "exercise_id": "TTX-2026-001",
        "scenario_title": scenario,
        "facilitator": "Cybersecurity Educator",
        "objectives": [
            "Verify evidence-preserving containment escalation between Engineering, SecOps, and Legal within 60 minutes.",
            "Confirm credential revocation sequencing and external notification decision paths.",
        ],
        "participating_roles": [
            "Incident Commander",
            "Engineering Lead",
            "SecOps Responder",
            "Legal & Compliance",
        ],
        "ground_rules": [
            "Blameless exercise: test plans and coordination, never individuals.",
            "Respond using tools, telemetry, and contacts that exist today.",
        ],
        "injects": [
            {
                "id": "INJ-001",
                "elapsed_minutes": 0,
                "title": "Anomalous CI Deploy Token Alert",
                "prompt": "Cloud audit logs show a production CI deploy token authenticating from an unfamiliar ASN (198[.]51[.]100[.]25) and listing secrets.",
                "target_roles": ["SecOps Responder", "Engineering Lead"],
                "discussion_questions": [
                    "How do you verify whether this activity is authorized without destroying volatile audit telemetry?",
                    "Who declares the incident severity and opens the incident channel?",
                ],
                "expected_decisions": [
                    "Preserve audit logs and open a SEV2 incident channel before rotating or wiping runners.",
                    "Engage Incident Commander and begin blast-radius scoping.",
                ],
            },
            {
                "id": "INJ-002",
                "elapsed_minutes": 25,
                "title": "Secondary IAM Key Created & Potential PII Export",
                "prompt": "Investigation shows the compromised token created a new IAM access key and accessed a staging export bucket containing test-plus-partial customer records.",
                "target_roles": ["Incident Commander", "Legal & Compliance", "SecOps Responder"],
                "discussion_questions": [
                    "How do you sequence revoking the original token and secondary key simultaneously?",
                    "What triggers regulatory breach notification assessment?",
                ],
                "expected_decisions": [
                    "Coordinate simultaneous revocation of primary token, secondary IAM key, and downstream secrets.",
                    "Engage Legal & Compliance to assess statutory notification clocks and preserve forensic evidence.",
                ],
            },
        ],
        "aar_criteria": [
            "Document time-to-escalate gaps and missing runbook contacts.",
            "Assign concrete remediation and playbook updates with owners and target dates.",
        ],
    }


def validate_curriculum(data: Any, as_of: dt.date | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics = {"total_modules": 0, "audiences": [], "overdue_reviews": 0}

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    if data.get("kind") != "curriculum":
        errors.append(f"kind must be 'curriculum', got {data.get('kind')!r}.")
    for rk in ("program_name", "owner"):
        if not isinstance(data.get(rk), str) or not data[rk].strip():
            errors.append(f"{rk} must be a non-empty string.")

    mods = data.get("modules")
    if not isinstance(mods, list) or not mods:
        errors.append("modules must be a non-empty list.")
        return {"valid": False, "errors": errors, "warnings": warnings, "metrics": metrics}

    seen_ids: set[str] = set()
    audiences: set[str] = set()
    for idx, m in enumerate(mods):
        if not isinstance(m, dict):
            errors.append(f"modules[{idx}] must be an object.")
            continue
        mid = m.get("module_id")
        if not isinstance(mid, str) or not mid.strip():
            errors.append(f"modules[{idx}].module_id must be non-empty.")
            mid = f"modules[{idx}]"
        else:
            mid = mid.strip()
            if mid in seen_ids:
                errors.append(f"{mid}: duplicate module_id.")
            seen_ids.add(mid)

        metrics["total_modules"] += 1
        if not isinstance(m.get("title"), str) or not m["title"].strip():
            errors.append(f"{mid}.title must be non-empty.")
        aud = m.get("audience_role")
        if aud not in VALID_AUDIENCE_ROLES:
            errors.append(f"{mid}.audience_role must be one of {sorted(VALID_AUDIENCE_ROLES)}, got {aud!r}.")
        else:
            audiences.add(aud)
        if m.get("delivery_format") not in VALID_DELIVERY_FORMATS:
            errors.append(f"{mid}.delivery_format must be one of {sorted(VALID_DELIVERY_FORMATS)}, got {m.get('delivery_format')!r}.")
        dur = m.get("duration_minutes")
        if not isinstance(dur, int) or isinstance(dur, bool) or dur <= 0:
            errors.append(f"{mid}.duration_minutes must be a positive integer.")

        objs = m.get("learning_objectives")
        if not isinstance(objs, list) or not objs or not all(isinstance(x, str) and len(x.strip()) >= 10 for x in objs):
            errors.append(f"{mid}.learning_objectives must be a non-empty list of concrete objectives (>= 10 chars each).")

        refs = m.get("framework_refs")
        if not isinstance(refs, list) or not refs or not all(isinstance(x, str) and x.strip() for x in refs):
            errors.append(f"{mid}.framework_refs must be a non-empty list of framework citations.")

        atype = m.get("assessment_type")
        if atype not in VALID_ASSESSMENT_TYPES:
            errors.append(f"{mid}.assessment_type must be one of {sorted(VALID_ASSESSMENT_TYPES)}, got {atype!r}.")
        elif atype == "none":
            warnings.append(f"{mid}: assessment_type is 'none'; add practical or scenario verification (NIST SP 800-50r1).")

        klevels = m.get("kirkpatrick_levels")
        if not isinstance(klevels, list) or not klevels or not all(isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 4 for x in klevels):
            errors.append(f"{mid}.kirkpatrick_levels must be a non-empty list of integers 1..4.")
        else:
            if len(klevels) != len(set(klevels)):
                errors.append(f"{mid}.kirkpatrick_levels contains duplicate levels: {klevels!r}.")
            if set(klevels) == {1}:
                warnings.append(f"{mid}: kirkpatrick_levels only tracks Level 1 (reaction); include Level 2-4 learning/behavior evaluation.")

        rev = _parse_date(m.get("review_due_date"))
        if rev is None:
            errors.append(f"{mid}.review_due_date must be a valid YYYY-MM-DD date.")
        elif as_of is not None and rev < as_of:
            metrics["overdue_reviews"] += 1
            warnings.append(f"{mid}: review_due_date {rev.isoformat()} is overdue (as-of {as_of.isoformat()}).")

    metrics["audiences"] = sorted(audiences)
    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def validate_ttx(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics = {"inject_count": 0, "participating_role_count": 0, "total_duration_minutes": 0}

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    if data.get("kind") != "ttx":
        errors.append(f"kind must be 'ttx', got {data.get('kind')!r}.")
    for rk in ("exercise_id", "scenario_title", "facilitator"):
        if not isinstance(data.get(rk), str) or not data[rk].strip():
            errors.append(f"{rk} must be a non-empty string.")
    if isinstance(data.get("scenario_title"), str) and LIVE_URL_RE.search(data["scenario_title"]):
        warnings.append("scenario_title contains a live URL; defang simulated hostile URLs (hxxp(s)://, [.]).")

    for lk in ("objectives", "ground_rules", "aar_criteria"):
        lv = data.get(lk)
        if not isinstance(lv, list) or not lv or not all(isinstance(x, str) and x.strip() for x in lv):
            errors.append(f"{lk} must be a non-empty list of strings.")
        elif lk == "objectives" and any(LIVE_URL_RE.search(x) for x in lv):
            warnings.append("objectives contains a live URL; defang simulated hostile URLs.")

    roles_raw = data.get("participating_roles")
    roles_set: set[str] = set()
    if not isinstance(roles_raw, list) or not all(isinstance(x, str) and x.strip() for x in roles_raw):
        errors.append("participating_roles must be a list of non-empty role names.")
    else:
        for r in roles_raw:
            rc = r.strip()
            if rc in roles_set:
                warnings.append(f"Duplicate participating role: {rc!r}.")
            roles_set.add(rc)
        metrics["participating_role_count"] = len(roles_set)
        if len(roles_set) < 2:
            errors.append("participating_roles must list at least 2 distinct participating roles.")

    injects = data.get("injects")
    if not isinstance(injects, list) or len(injects) < 2:
        errors.append("injects must contain at least 2 chronological injects.")
        return {"valid": False, "errors": errors, "warnings": warnings, "metrics": metrics}

    seen_iids: set[str] = set()
    prev_min: int | None = None
    for idx, inj in enumerate(injects):
        if not isinstance(inj, dict):
            errors.append(f"injects[{idx}] must be an object.")
            continue
        iid = inj.get("id")
        if not isinstance(iid, str) or not iid.strip():
            errors.append(f"injects[{idx}].id must be non-empty.")
            iid = f"injects[{idx}]"
        else:
            iid = iid.strip()
            if iid in seen_iids:
                errors.append(f"{iid}: duplicate inject id.")
            seen_iids.add(iid)

        metrics["inject_count"] += 1
        emin = inj.get("elapsed_minutes")
        if not isinstance(emin, int) or isinstance(emin, bool) or emin < 0:
            errors.append(f"{iid}.elapsed_minutes must be a non-negative integer.")
        else:
            if prev_min is not None and emin < prev_min:
                errors.append(f"{iid}.elapsed_minutes ({emin}) precedes previous inject ({prev_min}).")
            prev_min = emin
            metrics["total_duration_minutes"] = max(metrics["total_duration_minutes"], emin)

        for fk in ("title", "prompt"):
            if not isinstance(inj.get(fk), str) or not inj[fk].strip():
                errors.append(f"{iid}.{fk} must be a non-empty string.")
            elif LIVE_URL_RE.search(inj[fk]):
                warnings.append(f"{iid}.{fk} contains a live URL; defang simulated hostile URLs (hxxp(s)://, [.]).")

        for subk in ("discussion_questions", "expected_decisions"):
            sv = inj.get(subk)
            if not isinstance(sv, list) or not sv or not all(isinstance(x, str) and x.strip() for x in sv):
                errors.append(f"{iid}.{subk} must be a non-empty list of strings.")
            elif any(LIVE_URL_RE.search(x) for x in sv):
                warnings.append(f"{iid}.{subk} contains a live URL; defang simulated hostile URLs (hxxp(s)://, [.]).")

        troles = inj.get("target_roles")
        if not isinstance(troles, list) or not troles or not all(isinstance(x, str) and x.strip() for x in troles):
            errors.append(f"{iid}.target_roles must be a non-empty list of strings.")
        elif roles_set:
            for tr in troles:
                if tr.strip() not in roles_set:
                    errors.append(f"{iid}: target_role {tr!r} is not listed in participating_roles.")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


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


def render_markdown(data: Any, kind: str, val: dict[str, Any]) -> str:
    if not isinstance(data, dict):
        return f"# {kind.upper()} — INVALID INPUT\n\n- Root JSON must be an object.\n"
    if kind == "curriculum":
        lines = [
            f"# Cybersecurity Learning Program — {_md_esc(data.get('program_name'))}",
            "",
            f"- **Owner**: {_md_esc(data.get('owner'))} | **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
            f"- **Modules**: {val['metrics']['total_modules']} | **Audiences**: {', '.join(val['metrics']['audiences']) or '—'}",
            "",
            "## Curriculum Matrix",
            "",
            "| Module ID | Title | Audience | Format | Duration | Assessment | Kirkpatrick | Frameworks | Review Due |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        mods = data.get("modules")
        if isinstance(mods, list):
            for m in mods:
                if isinstance(m, dict):
                    kl = ",".join(f"L{x}" for x in (m.get("kirkpatrick_levels") or []) if isinstance(x, int))
                    fws = ", ".join(_md_esc(f) for f in (m.get("framework_refs") or [])) or "—"
                    lines.append(
                        f"| `{_md_esc(m.get('module_id'))}` | {_md_esc(m.get('title'))} | `{_md_esc(m.get('audience_role'))}` "
                        f"| `{_md_esc(m.get('delivery_format'))}` | {m.get('duration_minutes')}m | `{_md_esc(m.get('assessment_type'))}` "
                        f"| {kl} | {fws} | `{_md_esc(m.get('review_due_date'))}` |"
                    )
            lines.extend(["", "## Module Learning Objectives", ""])
            for m in mods:
                if isinstance(m, dict):
                    lines.append(f"### `{_md_esc(m.get('module_id'))}` — {_md_esc(m.get('title'))}")
                    for obj in (m.get("learning_objectives") if isinstance(m.get("learning_objectives"), list) else []):
                        lines.append(f"- {_md_esc(obj)}")
                    lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    lines = [
        f"# Tabletop Exercise Package — {_md_esc(data.get('exercise_id'))}: {_md_esc(data.get('scenario_title'))}",
        "",
        f"- **Facilitator**: {_md_esc(data.get('facilitator'))} | **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
        f"- **Participating Roles**: {', '.join(_md_esc(r) for r in (data.get('participating_roles') if isinstance(data.get('participating_roles'), list) else []))}",
        "",
        "## Objectives",
        "",
    ]
    for obj in (data.get("objectives") if isinstance(data.get("objectives"), list) else []):
        lines.append(f"- {_md_esc(obj)}")
    lines.extend(["", "## Ground Rules", ""])
    for gr in (data.get("ground_rules") if isinstance(data.get("ground_rules"), list) else []):
        lines.append(f"- {_md_esc(gr)}")
    lines.extend(["", "## Timed Injects", ""])
    for inj in (data.get("injects") if isinstance(data.get("injects"), list) else []):
        if isinstance(inj, dict):
            lines.append(f"### T+{inj.get('elapsed_minutes', 0)}m — {_md_esc(inj.get('id'))}: {_md_esc(inj.get('title'))}")
            lines.append(f"- **Target Roles**: {', '.join(_md_esc(r) for r in (inj.get('target_roles') if isinstance(inj.get('target_roles'), list) else []))}")
            lines.append(f"- **Inject Prompt**: {_md_esc(inj.get('prompt'))}")
            for q in (inj.get("discussion_questions") if isinstance(inj.get("discussion_questions"), list) else []):
                lines.append(f"  - *Question*: {_md_esc(q)}")
            for d in (inj.get("expected_decisions") if isinstance(inj.get("expected_decisions"), list) else []):
                lines.append(f"  - *Expected Decision*: {_md_esc(d)}")
            lines.append("")
    lines.extend(["## After-Action Report (AAR) Criteria", ""])
    for aar in (data.get("aar_criteria") if isinstance(data.get("aar_criteria"), list) else []):
        lines.append(f"- {_md_esc(aar)}")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="learning_program_tool.py", description="Offline curriculum & TTX CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ic = sub.add_parser("init-curriculum")
    p_ic.add_argument("output", type=Path)
    p_ic.add_argument("--program", default="Engineering Security Learning Program")
    p_ic.add_argument("--force", action="store_true")

    p_vc = sub.add_parser("validate-curriculum")
    p_vc.add_argument("file", type=Path)
    p_vc.add_argument("--as-of", default=None)
    p_vc.add_argument("--json", dest="as_json", action="store_true")
    p_vc.add_argument("--strict", action="store_true")

    p_it = sub.add_parser("init-ttx")
    p_it.add_argument("output", type=Path)
    p_it.add_argument("--scenario", default="Compromised CI Token Tabletop")
    p_it.add_argument("--force", action="store_true")

    p_vt = sub.add_parser("validate-ttx")
    p_vt.add_argument("file", type=Path)
    p_vt.add_argument("--json", dest="as_json", action="store_true")
    p_vt.add_argument("--strict", action="store_true")

    p_ren = sub.add_parser("render")
    p_ren.add_argument("file", type=Path)
    p_ren.add_argument("--kind", choices=["auto", "curriculum", "ttx"], default="auto")
    p_ren.add_argument("--as-of", default=None)

    args = parser.parse_args(argv)

    if args.cmd in {"init-curriculum", "init-ttx"}:
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        payload = build_starter_curriculum(args.program) if args.cmd == "init-curriculum" else build_starter_ttx(args.scenario)
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized {args.cmd}: {args.output}")
        return 0

    if not args.file.is_file():
        print(f"ERROR: file not found: {args.file}", file=sys.stderr)
        return 1
    try:
        data = json.loads(args.file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 1

    as_of_dt = None
    if getattr(args, "as_of", None):
        as_of_dt = _parse_date(args.as_of)
        if as_of_dt is None:
            print(f"ERROR: --as-of must be YYYY-MM-DD, got {args.as_of!r}", file=sys.stderr)
            return 1

    if args.cmd == "validate-curriculum":
        res = validate_curriculum(data, as_of=as_of_dt)
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            print(f"{'VALID' if res['valid'] else 'INVALID'}: {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
            for e in res["errors"]:
                print(f"  [ERROR] {e}")
            for w in res["warnings"]:
                print(f"  [WARN]  {w}")
        return 0 if (res["valid"] and not (args.strict and res["warnings"])) else 1

    if args.cmd == "validate-ttx":
        res = validate_ttx(data)
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            print(f"{'VALID' if res['valid'] else 'INVALID'}: {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
            for e in res["errors"]:
                print(f"  [ERROR] {e}")
            for w in res["warnings"]:
                print(f"  [WARN]  {w}")
        return 0 if (res["valid"] and not (args.strict and res["warnings"])) else 1

    if args.cmd == "render":
        kind = args.kind if args.kind != "auto" else (data.get("kind") if isinstance(data, dict) else "curriculum")
        if kind not in {"curriculum", "ttx"}:
            print(f"ERROR: could not detect kind (pass --kind curriculum|ttx)", file=sys.stderr)
            return 1
        res = validate_curriculum(data, as_of=as_of_dt) if kind == "curriculum" else validate_ttx(data)
        sys.stdout.write(render_markdown(data, kind, res))
        return 0 if res["valid"] else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
