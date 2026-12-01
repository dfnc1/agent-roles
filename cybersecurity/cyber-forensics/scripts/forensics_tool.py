#!/usr/bin/env python3
"""Offline digital forensics SHA-256 manifest, timeline merger, and custody validator for cyber-forensics.

Stdlib-only Python 3 CLI (zero network calls, zero third-party dependencies, strictly read-only on evidence).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(65536):
            h.update(chunk)
    return h.hexdigest()


def _parse_iso(ts: str) -> dt.datetime | None:
    if not isinstance(ts, str) or not ISO_UTC_RE.match(ts.strip()):
        return None
    try:
        parsed = dt.datetime.fromisoformat(ts.strip().replace("Z", "+00:00"))
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def _fmt_utc(val: dt.datetime) -> str:
    u = val.astimezone(dt.timezone.utc)
    if u.microsecond:
        return u.strftime("%Y-%m-%dT%H:%M:%S.%f").rstrip("0") + "Z"
    return u.strftime("%Y-%m-%dT%H:%M:%SZ")


def _defang_urls(text: str) -> str:
    def _rep(m: re.Match[str]) -> str:
        u = m.group(0)
        u = re.sub(r"^https://", "hxxps://", u, flags=re.IGNORECASE)
        u = re.sub(r"^http://", "hxxp://", u, flags=re.IGNORECASE)
        return u.replace(".", "[.]")
    return re.sub(r"\bhttps?://[^\s\"'<>()\[\]{}]+", _rep, text, flags=re.IGNORECASE)


def build_hash_manifest(target: Path, case_id: str, collector: str, acquisition_method: str = "read-only copy") -> dict[str, Any]:
    now_utc = _fmt_utc(dt.datetime.now(dt.timezone.utc))
    items: list[dict[str, Any]] = []

    if target.is_file() and not target.is_symlink():
        st = target.stat()
        items.append(
            {
                "evidence_id": "EVD-001",
                "relative_path": target.name,
                "size_bytes": st.st_size,
                "mtime_utc": _fmt_utc(dt.datetime.fromtimestamp(st.st_mtime, tz=dt.timezone.utc)),
                "sha256": _sha256_file(target),
                "is_symlink": False,
                "acquisition_method": acquisition_method,
                "read_only_preserved": True,
                "custody_log": [
                    {
                        "timestamp": now_utc,
                        "actor": collector,
                        "action": "acquired_and_hashed",
                        "location": str(target.parent.resolve()),
                        "hash_verified": True,
                    }
                ],
            }
        )
    elif target.is_dir():
        root = target.resolve()
        counter = 0
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            dirnames.sort()
            # Capture directory symlinks explicitly as symlink evidence items without descending into them
            sym_dirs: list[str] = []
            real_dirs: list[str] = []
            for d in dirnames:
                dpath = Path(dirpath) / d
                if dpath.is_symlink():
                    sym_dirs.append(d)
                else:
                    real_dirs.append(d)
            dirnames[:] = real_dirs

            entries = sorted([(d, True) for d in sym_dirs] + [(f, False) for f in filenames], key=lambda x: x[0])
            for name, _is_sym_dir in entries:
                fpath = Path(dirpath) / name
                rel = fpath.relative_to(root).as_posix()
                counter += 1
                if fpath.is_symlink():
                    link_target = os.readlink(fpath)
                    items.append(
                        {
                            "evidence_id": f"EVD-{counter:03d}",
                            "relative_path": rel,
                            "size_bytes": 0,
                            "mtime_utc": now_utc,
                            "sha256": hashlib.sha256(link_target.encode("utf-8", errors="replace")).hexdigest(),
                            "is_symlink": True,
                            "symlink_target": link_target,
                            "acquisition_method": acquisition_method,
                            "read_only_preserved": True,
                            "custody_log": [
                                {
                                    "timestamp": now_utc,
                                    "actor": collector,
                                    "action": "recorded_symlink_target_hash",
                                    "location": str(root),
                                    "hash_verified": True,
                                }
                            ],
                        }
                    )
                else:
                    st = fpath.stat()
                    items.append(
                        {
                            "evidence_id": f"EVD-{counter:03d}",
                            "relative_path": rel,
                            "size_bytes": st.st_size,
                            "mtime_utc": _fmt_utc(dt.datetime.fromtimestamp(st.st_mtime, tz=dt.timezone.utc)),
                            "sha256": _sha256_file(fpath),
                            "is_symlink": False,
                            "acquisition_method": acquisition_method,
                            "read_only_preserved": True,
                            "custody_log": [
                                {
                                    "timestamp": now_utc,
                                    "actor": collector,
                                    "action": "acquired_and_hashed",
                                    "location": str(root),
                                    "hash_verified": True,
                                }
                            ],
                        }
                    )
    else:
        raise ValueError(f"Target path not found or unsupported: {target}")

    return {
        "schema_version": SCHEMA_VERSION,
        "case_id": case_id,
        "created_utc": now_utc,
        "collector": collector,
        "evidence_items": items,
        "timeline": [],
        "conclusions": [],
    }


def verify_manifest(manifest: dict[str, Any], root: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    verified = 0
    expected_rels: set[str] = set()

    items = manifest.get("evidence_items")
    if not isinstance(items, list):
        return {"verified": False, "errors": ["evidence_items must be a list."], "warnings": [], "checked_items": 0}

    if root.is_symlink():
        return {
            "verified": False,
            "errors": [f"--root path {root} is a symlink; pass the canonical evidence file or directory."],
            "warnings": [],
            "checked_items": len(items),
            "verified_items": 0,
        }

    resolved_root = root.resolve()
    single_file_mode = resolved_root.is_file()
    if single_file_mode and len(items) != 1:
        return {
            "verified": False,
            "errors": [f"Single-file --root {root} cannot verify a multi-item manifest ({len(items)} items)."],
            "warnings": [],
            "checked_items": len(items),
            "verified_items": 0,
        }

    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"evidence_items[{idx}] must be an object.")
            continue
        eid = item.get("evidence_id", f"evidence_items[{idx}]")
        rel = item.get("relative_path")
        expected_hash = item.get("sha256")
        if not isinstance(rel, str) or not rel.strip() or Path(rel).is_absolute() or ".." in Path(rel).parts:
            errors.append(f"{eid}: invalid relative_path {rel!r}.")
            continue
        if not isinstance(expected_hash, str) or not SHA256_RE.match(expected_hash):
            errors.append(f"{eid}: invalid SHA-256 hex digest {expected_hash!r}.")
            continue
        expected_rels.add(rel)

        if single_file_mode:
            if rel != root.name:
                errors.append(f"{eid}: manifest relative_path {rel!r} does not match single-file --root name {root.name!r}.")
                continue
            candidate = root
        else:
            candidate = resolved_root / rel
            if not candidate.parent.resolve().is_relative_to(resolved_root):
                errors.append(f"{eid}: path escapes evidence root: {rel!r}.")
                continue

        if item.get("is_symlink"):
            if not candidate.is_symlink():
                errors.append(f"{eid}: expected symlink at {rel!r}, not found or type changed.")
                continue
            actual_hash = hashlib.sha256(os.readlink(candidate).encode("utf-8", errors="replace")).hexdigest()
        else:
            if not candidate.is_file() or candidate.is_symlink():
                errors.append(f"{eid}: missing or altered file type at {rel!r}.")
                continue
            if not single_file_mode and not candidate.resolve().is_relative_to(resolved_root):
                errors.append(f"{eid}: resolved path escapes evidence root: {rel!r}.")
                continue
            actual_hash = _sha256_file(candidate)

        if actual_hash != expected_hash:
            errors.append(f"{eid} ({rel}): SHA-256 mismatch (expected {expected_hash}, got {actual_hash}).")
        else:
            verified += 1

    if not single_file_mode and resolved_root.is_dir():
        for dirpath, dirnames, filenames in os.walk(resolved_root, followlinks=False):
            dirnames.sort()
            real_dirs: list[str] = []
            for d in dirnames:
                dpath = Path(dirpath) / d
                if dpath.is_symlink():
                    rel_d = dpath.relative_to(resolved_root).as_posix()
                    if rel_d not in expected_rels:
                        warnings.append(f"Unlisted extra directory symlink found in evidence directory: {rel_d!r}.")
                else:
                    real_dirs.append(d)
            dirnames[:] = real_dirs
            for fname in sorted(filenames):
                rel = (Path(dirpath) / fname).relative_to(resolved_root).as_posix()
                if rel not in expected_rels:
                    warnings.append(f"Unlisted extra file found in evidence directory: {rel!r}.")

    return {
        "verified": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "checked_items": len(items),
        "verified_items": verified,
    }


def merge_timeline_files(paths: list[Path]) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    errors: list[str] = []
    seen: set[tuple[str, str, str, str]] = set()

    for path in paths:
        if not path.is_file():
            errors.append(f"Timeline input file not found: {path}")
            continue
        raw_text = path.read_text(encoding="utf-8", errors="replace").strip()
        if not raw_text:
            continue
        rows: list[Any] = []
        if raw_text.startswith("["):
            try:
                parsed = json.loads(raw_text)
                if isinstance(parsed, list):
                    rows = parsed
                else:
                    errors.append(f"{path}: JSON array expected.")
            except json.JSONDecodeError as exc:
                errors.append(f"{path}: JSON parse error: {exc}")
        else:
            for lno, line in enumerate(raw_text.splitlines(), start=1):
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    errors.append(f"{path}:{lno}: JSONL parse error: {exc}")

        for idx, row in enumerate(rows):
            if not isinstance(row, dict):
                errors.append(f"{path}[{idx}]: event must be an object.")
                continue
            raw_ts = row.get("timestamp")
            parsed_dt = _parse_iso(raw_ts) if isinstance(raw_ts, str) else None
            if parsed_dt is None:
                errors.append(f"{path}[{idx}]: invalid ISO-8601 timestamp {raw_ts!r}.")
                continue
            skew = row.get("clock_skew_seconds", 0)
            if not isinstance(skew, (int, float)) or isinstance(skew, bool):
                errors.append(f"{path}[{idx}]: clock_skew_seconds must be numeric.")
                continue
            adjusted_dt = parsed_dt - dt.timedelta(seconds=float(skew))
            adj_str = _fmt_utc(adjusted_dt)
            source = str(row.get("source", path.name)).strip() or path.name
            artifact = str(row.get("artifact", "")).strip()
            event_desc = str(row.get("event", "")).strip()
            if not event_desc:
                errors.append(f"{path}[{idx}]: event description must be non-empty.")
                continue
            dedup_key = (adj_str, source, artifact, event_desc)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            events.append(
                {
                    "timestamp_utc": adj_str,
                    "raw_timestamp": raw_ts,
                    "clock_skew_seconds": skew,
                    "source": source,
                    "artifact": artifact,
                    "evidence_id": str(row.get("evidence_id", "")).strip(),
                    "event": event_desc,
                }
            )

    events.sort(key=lambda e: (e["timestamp_utc"], e["source"], e["artifact"], e["event"]))
    return {"valid": len(errors) == 0, "errors": errors, "event_count": len(events), "events": events}


def validate_custody(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": []}

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}.")
    for k in ("case_id", "collector"):
        if not isinstance(data.get(k), str) or not data[k].strip():
            errors.append(f"{k} must be a non-empty string.")

    items = data.get("evidence_items")
    if not isinstance(items, list) or not items:
        errors.append("evidence_items must be a non-empty list.")
        return {"valid": False, "errors": errors, "warnings": warnings}

    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"evidence_items[{idx}] must be an object.")
            continue
        eid = item.get("evidence_id")
        if not isinstance(eid, str) or not eid.strip():
            errors.append(f"evidence_items[{idx}].evidence_id must be non-empty.")
            eid = f"evidence_items[{idx}]"
        elif eid in seen_ids:
            errors.append(f"{eid}: duplicate evidence_id.")
        else:
            seen_ids.add(eid)

        sha = item.get("sha256")
        if not isinstance(sha, str) or not SHA256_RE.match(sha):
            errors.append(f"{eid}: sha256 must be 64 lowercase hex characters.")
        if item.get("read_only_preserved") is not True:
            errors.append(f"{eid}: read_only_preserved must be true.")
        if not isinstance(item.get("acquisition_method"), str) or not item["acquisition_method"].strip():
            errors.append(f"{eid}: acquisition_method must be non-empty.")

        clog = item.get("custody_log")
        if not isinstance(clog, list) or not clog:
            errors.append(f"{eid}: custody_log must be a non-empty list.")
            continue
        prev_dt: dt.datetime | None = None
        for cidx, entry in enumerate(clog):
            if not isinstance(entry, dict):
                errors.append(f"{eid}.custody_log[{cidx}] must be an object.")
                continue
            cdt = _parse_iso(entry.get("timestamp", ""))
            if cdt is None:
                errors.append(f"{eid}.custody_log[{cidx}].timestamp must be valid ISO-8601.")
            else:
                if prev_dt is not None and cdt < prev_dt:
                    errors.append(f"{eid}.custody_log[{cidx}] timestamp precedes previous custody transfer.")
                prev_dt = cdt
            for ck in ("actor", "action", "location"):
                if not isinstance(entry.get(ck), str) or not entry[ck].strip():
                    errors.append(f"{eid}.custody_log[{cidx}].{ck} must be non-empty.")
            if entry.get("hash_verified") is not True:
                warnings.append(f"{eid}.custody_log[{cidx}] hash_verified is not true.")

    tl = data.get("timeline")
    if tl is not None:
        if not isinstance(tl, list):
            errors.append("timeline must be a list when present.")
        else:
            for tidx, ev in enumerate(tl):
                if not isinstance(ev, dict):
                    errors.append(f"timeline[{tidx}] must be an object.")
                    continue
                ts_val = ev.get("timestamp_utc") or ev.get("timestamp") or ""
                if _parse_iso(ts_val) is None:
                    errors.append(f"timeline[{tidx}]: invalid ISO-8601 timestamp {ts_val!r}.")
                if not isinstance(ev.get("event"), str) or not ev["event"].strip():
                    errors.append(f"timeline[{tidx}].event must be a non-empty string.")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "evidence_count": len(items)}


def _md_esc(v: Any) -> str:
    return str(v if v is not None else "").replace("\r\n", " ").replace("\n", " ").replace("|", "\\|").strip()


def render_report(data: dict[str, Any], val: dict[str, Any]) -> str:
    lines = [
        f"# Digital Forensics Examination Report — {_md_esc(data.get('case_id'))}",
        "",
        f"- **Collector / Examiner**: {_md_esc(data.get('collector'))}",
        f"- **Custody Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
        f"- **Evidence Items**: {len(data.get('evidence_items') or [])}",
        "",
        "## Evidence Inventory & Provenance (Observed Facts)",
        "",
        "| Evidence ID | Relative Path | Size (B) | SHA-256 | Read-Only | Custody Entries |",
        "|---|---|---|---|---|---|",
    ]
    for item in data.get("evidence_items") or []:
        if isinstance(item, dict):
            lines.append(
                f"| {_md_esc(item.get('evidence_id'))} | `{_md_esc(item.get('relative_path'))}` | {item.get('size_bytes', 0)} "
                f"| `{_md_esc(item.get('sha256'))}` | `{item.get('read_only_preserved')}` | {len(item.get('custody_log') or [])} |"
            )

    tl = data.get("timeline") or []
    if tl:
        lines.extend(["", "## UTC Timeline (Observed Artifact Events)", "", "| Timestamp (UTC) | Source | Evidence ID | Event |", "|---|---|---|---|"])
        for ev in tl:
            if isinstance(ev, dict):
                lines.append(
                    f"| `{_md_esc(ev.get('timestamp_utc') or ev.get('timestamp'))}` | {_md_esc(ev.get('source'))} | {_md_esc(ev.get('evidence_id') or '—')} | {_md_esc(_defang_urls(str(ev.get('event') or '')))} |"
                )

    concs = data.get("conclusions") or []
    if concs:
        lines.extend(["", "## Analytical Conclusions (Separated from Raw Observations)", ""])
        for c in concs:
            lines.append(f"- {_md_esc(_defang_urls(str(c)))}")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="forensics_tool.py", description="Offline digital forensics manifest & timeline CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_hm = sub.add_parser("hash-manifest")
    p_hm.add_argument("target", type=Path)
    p_hm.add_argument("--output", type=Path, required=True)
    p_hm.add_argument("--case", dest="case_id", default="CASE-2026-001")
    p_hm.add_argument("--collector", default="Forensics Examiner")
    p_hm.add_argument("--method", default="read-only copy")
    p_hm.add_argument("--force", action="store_true")

    p_vm = sub.add_parser("verify-manifest")
    p_vm.add_argument("manifest", type=Path)
    p_vm.add_argument("--root", type=Path, required=True)
    p_vm.add_argument("--json", dest="as_json", action="store_true")
    p_vm.add_argument("--strict", action="store_true")

    p_mt = sub.add_parser("merge-timeline")
    p_mt.add_argument("inputs", type=Path, nargs="+")
    p_mt.add_argument("--output", type=Path, required=True)
    p_mt.add_argument("--force", action="store_true")

    p_vc = sub.add_parser("validate-custody")
    p_vc.add_argument("record", type=Path)
    p_vc.add_argument("--json", dest="as_json", action="store_true")
    p_vc.add_argument("--strict", action="store_true")

    p_rr = sub.add_parser("render-report")
    p_rr.add_argument("record", type=Path)

    args = parser.parse_args(argv)

    if args.cmd == "hash-manifest":
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        try:
            manifest = build_hash_manifest(args.target, args.case_id, args.collector, args.method)
        except (OSError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Created SHA-256 manifest ({len(manifest['evidence_items'])} item(s)): {args.output}")
        return 0

    if args.cmd == "verify-manifest":
        if not args.manifest.is_file():
            print(f"ERROR: manifest not found: {args.manifest}", file=sys.stderr)
            return 1
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
            return 1
        res = verify_manifest(manifest, args.root)
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            print(f"{'VERIFIED' if res['verified'] else 'FAILED'}: {res.get('verified_items', 0)}/{res['checked_items']} matched, {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
            for e in res["errors"]:
                print(f"  [ERROR] {e}")
            for w in res["warnings"]:
                print(f"  [WARN]  {w}")
        return 0 if (res["verified"] and not (args.strict and res["warnings"])) else 1

    if args.cmd == "merge-timeline":
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        res = merge_timeline_files(args.inputs)
        if not res["valid"]:
            for e in res["errors"]:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        print(f"Merged timeline ({res['event_count']} unique UTC event(s)): {args.output}")
        return 0

    if args.cmd in {"validate-custody", "render-report"}:
        if not args.record.is_file():
            print(f"ERROR: record not found: {args.record}", file=sys.stderr)
            return 1
        try:
            data = json.loads(args.record.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
            return 1
        val = validate_custody(data)
        if args.cmd == "validate-custody":
            if args.as_json:
                print(json.dumps(val, indent=2))
            else:
                print(f"{'VALID' if val['valid'] else 'INVALID'}: {len(val['errors'])} error(s), {len(val['warnings'])} warning(s)")
                for e in val["errors"]:
                    print(f"  [ERROR] {e}")
                for w in val["warnings"]:
                    print(f"  [WARN]  {w}")
            return 0 if (val["valid"] and not (args.strict and val["warnings"])) else 1
        sys.stdout.write(render_report(data, val))
        return 0 if val["valid"] else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
