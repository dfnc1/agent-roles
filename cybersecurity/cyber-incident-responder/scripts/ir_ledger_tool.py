#!/usr/bin/env python3
"""Offline incident ledger validator, PIR renderer, and Sigma rule linter for cyber-incident-responder.

Stdlib-only Python 3 CLI (zero network calls, zero third-party dependencies).
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
VALID_SEVERITIES = {"sev1", "sev2", "sev3", "sev4"}
VALID_STATUSES = {"triaged", "contained", "eradicated", "recovered", "closed"}
VALID_EVENT_KINDS = {"fact", "hypothesis"}
VALID_SIGMA_STATUSES = {"stable", "test", "experimental", "deprecated", "unsupported"}
VALID_SIGMA_LEVELS = {"informational", "low", "medium", "high", "critical"}
VALID_ATTACK_TACTICS = {
    "reconnaissance",
    "resource-development",
    "initial-access",
    "execution",
    "persistence",
    "privilege-escalation",
    "defense-evasion",
    "credential-access",
    "discovery",
    "lateral-movement",
    "collection",
    "command-and-control",
    "exfiltration",
    "impact",
}

ATTACK_TECH_RE = re.compile(r"^T\d{4}(?:\.\d{3})?$")
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
SIGMA_TECH_TAG_RE = re.compile(r"^attack\.t\d{4}(?:\.\d{3})?$")
LIVE_URL_RE = re.compile(r"\bhttps?://", re.IGNORECASE)
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
SIGMA_COND_KEYWORDS = {"and", "or", "not", "all", "of", "them", "1", "any"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}


def _parse_utc(value: str) -> dt.datetime | None:
    if not isinstance(value, str) or not ISO_UTC_RE.match(value):
        return None
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def build_starter_ledger(title: str) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "incident_id": "INC-2026-001",
        "title": title,
        "severity": "sev2",
        "status": "triaged",
        "evidence_preserved": True,
        "eradication_verified": False,
        "recovery_verified": False,
        "timestamps": {
            "occurred_at": "2026-12-01T10:00:00Z",
            "detected_at": "2026-12-01T10:15:00Z",
            "triaged_at": "2026-12-01T10:25:00Z",
            "contained_at": "",
            "eradicated_at": "",
            "recovered_at": "",
            "closed_at": "",
        },
        "affected_scope": {
            "identities": ["ci-deploy-bot"],
            "assets": ["prod-api-cluster"],
            "data_impact": "None confirmed during triage; audit log export in progress.",
        },
        "attack_techniques": ["T1078"],
        "defanged_iocs": ["198[.]51[.]100[.]25", "hxxps://malicious[.]example/payload"],
        "timeline": [
            {
                "timestamp": "2026-12-01T10:00:00Z",
                "source": "cloud-audit-log",
                "event": "Unusual token use observed from external ASN.",
                "classification": "fact",
            }
        ],
        "containment_actions": [],
        "pir_action_items": [],
    }


def validate_ledger(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics: dict[str, Any] = {
        "mttd_minutes": None,
        "mttc_minutes": None,
        "mttr_minutes": None,
        "timeline_events": 0,
        "pir_action_items": 0,
    }

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    for req in ("incident_id", "title"):
        if not isinstance(data.get(req), str) or not data[req].strip():
            errors.append(f"{req} must be a non-empty string.")

    severity = data.get("severity")
    if severity not in VALID_SEVERITIES:
        errors.append(f"severity must be one of {sorted(VALID_SEVERITIES)}, got {severity!r}.")

    status = data.get("status")
    if status not in VALID_STATUSES:
        errors.append(f"status must be one of {sorted(VALID_STATUSES)}, got {status!r}.")

    for bfield in ("evidence_preserved", "eradication_verified", "recovery_verified"):
        if not isinstance(data.get(bfield), bool):
            errors.append(f"{bfield} must be a boolean.")

    if data.get("evidence_preserved") is False:
        warnings.append("evidence_preserved is false; confirm volatile evidence capture before destructive actions.")

    ts = data.get("timestamps")
    parsed_ts: dict[str, dt.datetime | None] = {}
    ordered_keys = [
        "occurred_at",
        "detected_at",
        "triaged_at",
        "contained_at",
        "eradicated_at",
        "recovered_at",
        "closed_at",
    ]
    if not isinstance(ts, dict):
        errors.append("timestamps must be an object.")
    else:
        for k in ordered_keys:
            raw = ts.get(k, "")
            if raw == "" or raw is None:
                parsed_ts[k] = None
            else:
                dt_val = _parse_utc(raw)
                if dt_val is None:
                    errors.append(f"timestamps.{k} must be UTC ISO-8601 ending in 'Z', got {raw!r}.")
                parsed_ts[k] = dt_val

        # Monotonic chronological check across populated lifecycle timestamps
        prev_key: str | None = None
        prev_dt: dt.datetime | None = None
        for k in ordered_keys:
            cur_dt = parsed_ts.get(k)
            if cur_dt is not None:
                if prev_dt is not None and cur_dt < prev_dt:
                    errors.append(f"timestamps.{k} ({ts[k]}) precedes timestamps.{prev_key} ({ts[prev_key]}).")
                prev_key = k
                prev_dt = cur_dt

        if parsed_ts.get("occurred_at") and parsed_ts.get("detected_at"):
            metrics["mttd_minutes"] = round((parsed_ts["detected_at"] - parsed_ts["occurred_at"]).total_seconds() / 60, 2)
        if parsed_ts.get("detected_at") and parsed_ts.get("contained_at"):
            metrics["mttc_minutes"] = round((parsed_ts["contained_at"] - parsed_ts["detected_at"]).total_seconds() / 60, 2)
        if parsed_ts.get("detected_at") and parsed_ts.get("recovered_at"):
            metrics["mttr_minutes"] = round((parsed_ts["recovered_at"] - parsed_ts["detected_at"]).total_seconds() / 60, 2)

    # Lifecycle status vs verification gates consistency
    if status in {"contained", "eradicated", "recovered", "closed"} and not parsed_ts.get("contained_at"):
        errors.append(f"status is {status!r} but timestamps.contained_at is missing.")
    if status in {"eradicated", "recovered", "closed"}:
        if not data.get("eradication_verified"):
            errors.append(f"status is {status!r} but eradication_verified is not true.")
        if not parsed_ts.get("eradicated_at"):
            errors.append(f"status is {status!r} but timestamps.eradicated_at is missing.")
    if status in {"recovered", "closed"}:
        if not data.get("recovery_verified"):
            errors.append(f"status is {status!r} but recovery_verified is not true.")
        if not parsed_ts.get("recovered_at"):
            errors.append(f"status is {status!r} but timestamps.recovered_at is missing.")
    if status == "closed" and not parsed_ts.get("closed_at"):
        errors.append("status is 'closed' but timestamps.closed_at is missing.")

    techs = data.get("attack_techniques", [])
    if not isinstance(techs, list):
        errors.append("attack_techniques must be a list.")
    else:
        for t in techs:
            if not isinstance(t, str) or not ATTACK_TECH_RE.match(t):
                errors.append(f"Invalid MITRE ATT&CK technique ID: {t!r} (expected Txxxx or Txxxx.xxx).")

    iocs = data.get("defanged_iocs", [])
    if not isinstance(iocs, list):
        errors.append("defanged_iocs must be a list of strings.")
    else:
        for ioc in iocs:
            if not isinstance(ioc, str) or not ioc.strip():
                errors.append("defanged_iocs must contain non-empty strings.")
            elif LIVE_URL_RE.search(ioc):
                errors.append(f"Live clickable URL in defanged_iocs ({ioc!r}); defang using hxxp(s):// and [.].")

    timeline = data.get("timeline", [])
    if not isinstance(timeline, list):
        errors.append("timeline must be a list.")
    else:
        metrics["timeline_events"] = len(timeline)
        prev_ev_dt: dt.datetime | None = None
        for idx, ev in enumerate(timeline):
            if not isinstance(ev, dict):
                errors.append(f"timeline[{idx}] must be an object.")
                continue
            ev_dt = _parse_utc(ev.get("timestamp", ""))
            if ev_dt is None:
                errors.append(f"timeline[{idx}].timestamp must be UTC ISO-8601 ending in 'Z'.")
            else:
                if prev_ev_dt is not None and ev_dt < prev_ev_dt:
                    warnings.append(f"timeline[{idx}] timestamp is out of chronological order.")
                prev_ev_dt = ev_dt
            if not isinstance(ev.get("source"), str) or not ev["source"].strip():
                errors.append(f"timeline[{idx}].source must be a non-empty string.")
            if not isinstance(ev.get("event"), str) or not ev["event"].strip():
                errors.append(f"timeline[{idx}].event must be a non-empty string.")
            elif LIVE_URL_RE.search(ev["event"]):
                warnings.append(f"timeline[{idx}].event contains a live URL; defang hostile URLs with hxxp(s):// and [.].")
            if ev.get("classification") not in VALID_EVENT_KINDS:
                errors.append(f"timeline[{idx}].classification must be one of {sorted(VALID_EVENT_KINDS)}.")

    containment = data.get("containment_actions", [])
    if isinstance(containment, list):
        for idx, ca in enumerate(containment):
            ca_text = ca if isinstance(ca, str) else json.dumps(ca)
            if LIVE_URL_RE.search(ca_text):
                warnings.append(f"containment_actions[{idx}] contains a live URL; defang hostile URLs with hxxp(s):// and [.].")

    pir_items = data.get("pir_action_items", [])
    if not isinstance(pir_items, list):
        errors.append("pir_action_items must be a list.")
    else:
        metrics["pir_action_items"] = len(pir_items)
        if status == "closed" and not pir_items:
            warnings.append("Incident is 'closed' with zero pir_action_items recorded.")
        for idx, act in enumerate(pir_items):
            if not isinstance(act, dict):
                errors.append(f"pir_action_items[{idx}] must be an object.")
                continue
            for req_k in ("id", "description", "owner", "handoff_role"):
                if not isinstance(act.get(req_k), str) or not act[req_k].strip():
                    errors.append(f"pir_action_items[{idx}].{req_k} must be a non-empty string.")
            if isinstance(act.get("description"), str) and LIVE_URL_RE.search(act["description"]):
                warnings.append(f"pir_action_items[{idx}].description contains a live URL; defang hostile URLs.")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def _md_esc(val: Any) -> str:
    return str(val if val is not None else "").replace("\r\n", " ").replace("\n", " ").replace("\r", " ").replace("|", "\\|").strip()


def render_markdown(data: dict[str, Any], val: dict[str, Any]) -> str:
    m = val["metrics"]
    lines = [
        f"# Incident Report — {_md_esc(data.get('incident_id'))}: {_md_esc(data.get('title'))}",
        "",
        f"- **Severity**: `{_md_esc(data.get('severity'))}` | **Status**: `{_md_esc(data.get('status'))}`",
        f"- **Gates**: evidence_preserved=`{data.get('evidence_preserved')}`, eradication_verified=`{data.get('eradication_verified')}`, recovery_verified=`{data.get('recovery_verified')}`",
        f"- **Metrics (min)**: MTTD={m['mttd_minutes']}, MTTC={m['mttc_minutes']}, MTTR={m['mttr_minutes']}",
        f"- **ATT&CK Techniques**: {', '.join(_md_esc(t) for t in (data.get('attack_techniques') or [])) or '—'}",
        f"- **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
        "",
        "## UTC Timeline",
        "",
        "| Timestamp (UTC) | Source | Classification | Event |",
        "|---|---|---|---|",
    ]
    for ev in data.get("timeline") or []:
        if isinstance(ev, dict):
            lines.append(
                f"| {_md_esc(ev.get('timestamp'))} | {_md_esc(ev.get('source'))} | {_md_esc(ev.get('classification'))} | {_md_esc(ev.get('event'))} |"
            )

    pir = data.get("pir_action_items") or []
    if pir:
        lines.extend(
            [
                "",
                "## Post-Incident Action Items",
                "",
                "| ID | Handoff Role | Owner | Description |",
                "|---|---|---|---|",
            ]
        )
        for act in pir:
            if isinstance(act, dict):
                lines.append(
                    f"| {_md_esc(act.get('id'))} | {_md_esc(act.get('handoff_role'))} | {_md_esc(act.get('owner'))} | {_md_esc(act.get('description'))} |"
                )
    return "\n".join(lines).rstrip() + "\n"


def _strip_yaml_comment(line: str) -> str:
    in_sq = False
    in_dq = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_dq:
            in_sq = not in_sq
        elif ch == '"' and not in_sq:
            in_dq = not in_dq
        elif ch == "#" and not in_sq and not in_dq:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx]
    return line


def check_sigma_file(path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    pstr = str(path)
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = [_strip_yaml_comment(l).rstrip() for l in text.splitlines()]

    top_scalars: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    cur_sec: str | None = None

    for line in lines:
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
            if m:
                k, raw_v = m.group(1), m.group(2).strip()
                if not raw_v or raw_v in {"|", ">", "|-", ">-"}:
                    cur_sec = k
                    sections.setdefault(k, [])
                else:
                    top_scalars[k] = raw_v.strip("\"'").strip()
                    cur_sec = None
            else:
                cur_sec = None
        elif cur_sec is not None:
            sections[cur_sec].append(line)

    def add(sev: str, rule: str, msg: str) -> None:
        findings.append({"file": pstr, "severity": sev, "rule": rule, "message": msg})

    def _has_nonempty_field(field: str) -> bool:
        if top_scalars.get(field):
            return True
        sec = sections.get(field)
        return bool(sec and any(l.strip() for l in sec))

    for req in ("title", "id", "status", "description", "level"):
        if not _has_nonempty_field(req):
            add("error", f"SIGMA-MISSING-{req.upper()}", f"Missing or empty required Sigma field '{req}'.")

    rule_id = top_scalars.get("id", "")
    if rule_id and not UUID_RE.match(rule_id):
        add("error", "SIGMA-INVALID-UUID", f"Sigma 'id' must be a valid UUID, got {rule_id!r}.")

    st = top_scalars.get("status", "").lower()
    if st and st not in VALID_SIGMA_STATUSES:
        add("error", "SIGMA-INVALID-STATUS", f"Invalid Sigma status {st!r}; expected one of {sorted(VALID_SIGMA_STATUSES)}.")

    lvl = top_scalars.get("level", "").lower()
    if lvl and lvl not in VALID_SIGMA_LEVELS:
        add("error", "SIGMA-INVALID-LEVEL", f"Invalid Sigma level {lvl!r}; expected one of {sorted(VALID_SIGMA_LEVELS)}.")

    # logsource check (supports both inline scalar and indented YAML list values)
    ls_lines = sections.get("logsource", [])
    if not ls_lines:
        add("error", "SIGMA-MISSING-LOGSOURCE", "Missing 'logsource' block.")
    else:
        ls_keys: set[str] = set()
        for lidx, l in enumerate(ls_lines):
            m = re.match(r"^(\s+)([A-Za-z0-9_-]+)\s*:\s*(.*)$", l)
            if not m:
                continue
            key_ind, lkey, lval = len(m.group(1)), m.group(2), m.group(3).strip().strip("\"'")
            if lval:
                ls_keys.add(lkey)
            else:
                for nxt in ls_lines[lidx + 1 :]:
                    if not nxt.strip():
                        continue
                    nxt_ind = len(nxt) - len(nxt.lstrip(" "))
                    if nxt_ind <= key_ind:
                        break
                    if re.match(r"^\s*-\s+\S+", nxt):
                        ls_keys.add(lkey)
                        break
        if not (ls_keys & {"category", "product", "service"}):
            add("error", "SIGMA-EMPTY-LOGSOURCE", "logsource must specify at least one of category, product, or service.")

    # detection + condition check
    det_lines = sections.get("detection", [])
    if not det_lines:
        add("error", "SIGMA-MISSING-DETECTION", "Missing 'detection' block.")
    else:
        indents = [len(l) - len(l.lstrip(" ")) for l in det_lines if re.match(r"^\s+[A-Za-z0-9_-]+\s*:", l)]
        base_ind = min(indents) if indents else 2
        det_keys: set[str] = set()
        condition_val = ""
        for idx, l in enumerate(det_lines):
            l_ind = len(l) - len(l.lstrip(" "))
            if l_ind == base_ind:
                m = re.match(r"^\s+([A-Za-z0-9_-]+)\s*:\s*(.*)$", l)
                if m:
                    dk, dv = m.group(1), m.group(2).strip()
                    if dk == "condition":
                        if dv and dv not in {"|", ">", "|-", ">-"}:
                            condition_val = dv
                        else:
                            parts = []
                            for nxt in det_lines[idx + 1 :]:
                                if len(nxt) - len(nxt.lstrip(" ")) <= base_ind:
                                    break
                                parts.append(nxt.strip())
                            condition_val = " ".join(parts)
                    else:
                        det_keys.add(dk)

        if not det_keys:
            add("error", "SIGMA-NO-SELECTIONS", "detection block defines no selection/filter identifiers.")
        if not condition_val:
            add("error", "SIGMA-MISSING-CONDITION", "detection block is missing a 'condition' expression.")
        else:
            # Remove pipe aggregations ("| count() ...") before checking identifiers
            expr = condition_val.split("|", 1)[0]
            tokens = re.findall(r"[A-Za-z0-9_*-]+", expr)
            for tok in tokens:
                low = tok.lower()
                if low in SIGMA_COND_KEYWORDS or tok.isdigit():
                    continue
                if "*" in tok:
                    if not any(fnmatch.fnmatch(k, tok) for k in det_keys):
                        add("error", "SIGMA-UNDEFINED-WILDCARD", f"Condition pattern {tok!r} matches no detection key in {sorted(det_keys)}.")
                elif tok not in det_keys:
                    add("error", "SIGMA-UNDEFINED-KEY", f"Condition references undefined detection key {tok!r}.")

    # tags (supports block list and inline YAML flow list) & falsepositives warnings
    tag_lines = sections.get("tags", [])
    tags = [m.group(1).strip().strip("\"'") for l in tag_lines if (m := re.match(r"^\s*-\s+(.+)$", l))]
    raw_inline_tags = top_scalars.get("tags", "")
    if not tags and raw_inline_tags.startswith("[") and raw_inline_tags.endswith("]"):
        tags = [t.strip().strip("\"'") for t in raw_inline_tags[1:-1].split(",") if t.strip().strip("\"'")]
    if not tags:
        add("warning", "SIGMA-MISSING-TAGS", "No MITRE ATT&CK 'tags' declared.")
    else:
        for tg in tags:
            if tg.startswith("attack."):
                suffix = tg[len("attack.") :]
                if not SIGMA_TECH_TAG_RE.match(tg) and suffix not in VALID_ATTACK_TACTICS and not re.match(r"^(g|s|m)\d{4}$", suffix):
                    add("warning", "SIGMA-UNKNOWN-ATTACK-TAG", f"Unrecognized ATT&CK tag {tg!r} (expected lowercase tactic or attack.tXXXX[.XXX]).")

    if not _has_nonempty_field("falsepositives"):
        add("warning", "SIGMA-MISSING-FALSEPOSITIVES", "Missing 'falsepositives' guidance.")

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ir_ledger_tool.py", description="Offline IR ledger & Sigma rule validator.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("output", type=Path)
    p_init.add_argument("--incident", default="Security Incident")
    p_init.add_argument("--force", action="store_true")

    p_val = sub.add_parser("validate")
    p_val.add_argument("ledger", type=Path)
    p_val.add_argument("--json", dest="as_json", action="store_true")
    p_val.add_argument("--strict", action="store_true")

    p_ren = sub.add_parser("render")
    p_ren.add_argument("ledger", type=Path)
    p_ren.add_argument("--format", choices=["markdown"], default="markdown")

    p_sig = sub.add_parser("check-sigma")
    p_sig.add_argument("target", type=Path)
    p_sig.add_argument("--json", dest="as_json", action="store_true")
    p_sig.add_argument("--strict", action="store_true")

    args = parser.parse_args(argv)

    if args.cmd == "init":
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(build_starter_ledger(args.incident), indent=2) + "\n", encoding="utf-8")
        print(f"Initialized IR ledger: {args.output}")
        return 0

    if args.cmd in {"validate", "render"}:
        if not args.ledger.exists():
            print(f"ERROR: file not found: {args.ledger}", file=sys.stderr)
            return 1
        try:
            data = json.loads(args.ledger.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
            return 1
        res = validate_ledger(data)
        if args.cmd == "validate":
            if args.as_json:
                print(json.dumps(res, indent=2))
            else:
                print(f"{'VALID' if res['valid'] else 'INVALID'}: {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
                for e in res["errors"]:
                    print(f"  [ERROR] {e}")
                for w in res["warnings"]:
                    print(f"  [WARN]  {w}")
            return 0 if (res["valid"] and not (args.strict and res["warnings"])) else 1
        sys.stdout.write(render_markdown(data, res))
        return 0 if res["valid"] else 1

    if args.cmd == "check-sigma":
        if not args.target.exists():
            print(f"ERROR: target not found: {args.target}", file=sys.stderr)
            return 1
        files: list[Path] = []
        if args.target.is_file():
            files = [args.target]
        else:
            for dp, dns, fns in os.walk(args.target):
                dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
                for fn in sorted(fns):
                    if fn.lower().endswith((".yml", ".yaml")):
                        files.append(Path(dp) / fn)
        if not files:
            print(f"ERROR: no YAML files found at {args.target}", file=sys.stderr)
            return 1
        all_findings: list[dict[str, Any]] = []
        for f in files:
            all_findings.extend(check_sigma_file(f))
        errs = sum(1 for x in all_findings if x["severity"] == "error")
        warns = sum(1 for x in all_findings if x["severity"] == "warning")
        payload = {"passed": errs == 0, "scanned": [str(f) for f in files], "findings": all_findings, "summary": {"errors": errs, "warnings": warns}}
        if args.as_json:
            print(json.dumps(payload, indent=2))
        else:
            print(f"{'PASS' if errs == 0 else 'FAIL'}: scanned {len(files)} file(s) — {errs} error(s), {warns} warning(s)")
            for x in all_findings:
                print(f"  [{x['severity'].upper()}] [{x['rule']}] {x['file']}: {x['message']}")
        return 0 if (errs == 0 and not (args.strict and warns > 0)) else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
