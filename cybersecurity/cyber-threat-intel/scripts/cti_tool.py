#!/usr/bin/env python3
"""Offline CTI IOC extractor, defanger, and OASIS STIX 2.1 / FIRST TLP 2.0 tool for cyber-threat-intel.

Stdlib-only Python 3 CLI (zero network calls, zero third-party dependencies).
"""

from __future__ import annotations

import argparse
import datetime as dt
import ipaddress
import json
import re
import sys
import uuid
from pathlib import Path
from typing import Any

# Official FIRST TLP 2.0 STIX 2.1 marking-definition objects
TLP_2_0_DEFS: dict[str, dict[str, Any]] = {
    "clear": {
        "type": "marking-definition",
        "spec_version": "2.1",
        "id": "marking-definition--94868c89-83c2-464b-929b-a1a8aa3c8487",
        "created": "2022-10-01T00:00:00.000Z",
        "definition_type": "tlp",
        "name": "TLP:CLEAR",
        "definition": {"tlp": "clear"},
    },
    "green": {
        "type": "marking-definition",
        "spec_version": "2.1",
        "id": "marking-definition--bab4a63c-aed9-4cf5-a766-dfca5abac2bb",
        "created": "2022-10-01T00:00:00.000Z",
        "definition_type": "tlp",
        "name": "TLP:GREEN",
        "definition": {"tlp": "green"},
    },
    "amber": {
        "type": "marking-definition",
        "spec_version": "2.1",
        "id": "marking-definition--55d920b0-5e8b-4f79-9ee9-91f868d9b421",
        "created": "2022-10-01T00:00:00.000Z",
        "definition_type": "tlp",
        "name": "TLP:AMBER",
        "definition": {"tlp": "amber"},
    },
    "amber+strict": {
        "type": "marking-definition",
        "spec_version": "2.1",
        "id": "marking-definition--939a9414-2ddd-4d32-a0cd-375ea402b003",
        "created": "2022-10-01T00:00:00.000Z",
        "definition_type": "tlp",
        "name": "TLP:AMBER+STRICT",
        "definition": {"tlp": "amber+strict"},
    },
    "red": {
        "type": "marking-definition",
        "spec_version": "2.1",
        "id": "marking-definition--e828b379-4e03-4974-9ac4-e53a884c97c1",
        "created": "2022-10-01T00:00:00.000Z",
        "definition_type": "tlp",
        "name": "TLP:RED",
        "definition": {"tlp": "red"},
    },
}

LEGACY_TLP_WHITE_ID = "marking-definition--613f2e26-407d-48c7-9eca-b8e91df99dc9"

STIX_ID_RE = re.compile(
    r"^[a-z][a-z0-9-]*--[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)
SHA256_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")
SHA1_RE = re.compile(r"\b[0-9a-fA-F]{40}\b")
MD5_RE = re.compile(r"\b[0-9a-fA-F]{32}\b")
_DOT_SEP = r"(?:\[\.\]|\(\.\)|\[dot\]|\.)"
URL_RE = re.compile(r"\b(?:https?|hxxps?)://(?:[^\s\"'<>(){}\[\]]|\[\.\]|\(\.\)|\[dot\])+", re.IGNORECASE)
EMAIL_RE = re.compile(rf"\b[A-Za-z0-9._%+-]+@(?:[a-zA-Z0-9-]{{1,63}}{_DOT_SEP})+[a-zA-Z]{{2,24}}\b")
IPV4_CAND_RE = re.compile(rf"\b(?:\d{{1,3}}{_DOT_SEP}){{3}}\d{{1,3}}\b")
DOMAIN_CAND_RE = re.compile(rf"(?<![@\w.-])(?:[a-zA-Z0-9-]{{1,63}}{_DOT_SEP})+[a-zA-Z]{{2,24}}\b")

COMMON_FILE_EXTS = {
    "py", "js", "ts", "json", "yml", "yaml", "md", "txt", "csv", "log",
    "exe", "dll", "sh", "ps1", "bat", "zip", "gz", "tar", "pdf", "xml", "html", "css", "bin",
}


def refang(text: str) -> str:
    out = re.sub(r"\bhxxps://", "https://", text, flags=re.IGNORECASE)
    out = re.sub(r"\bhxxp://", "http://", out, flags=re.IGNORECASE)
    out = out.replace("[.]", ".").replace("(.)", ".").replace("[dot]", ".")
    return out


def defang_value(value: str) -> str:
    out = re.sub(r"\bhttps://", "hxxps://", value, flags=re.IGNORECASE)
    out = re.sub(r"\bhttp://", "hxxp://", out, flags=re.IGNORECASE)
    out = out.replace(".", "[.]")
    return out


def defang_text(text: str) -> str:
    placeholders: dict[str, str] = {}

    def _stash(replacement: str) -> str:
        tok = f"\x00DEFANG{len(placeholders)}\x00"
        placeholders[tok] = replacement
        return tok

    def _rep_url(m: re.Match[str]) -> str:
        raw = m.group(0)
        trimmed = raw.rstrip(".,;:")
        suffix = raw[len(trimmed) :]
        return _stash(defang_value(refang(trimmed))) + suffix

    def _rep_email(m: re.Match[str]) -> str:
        return _stash(m.group(0))

    def _rep_ip(m: re.Match[str]) -> str:
        cand = refang(m.group(0))
        try:
            ipaddress.IPv4Address(cand)
        except ValueError:
            return m.group(0)
        return _stash(cand.replace(".", "[.]"))

    def _rep_domain(m: re.Match[str]) -> str:
        cand = refang(m.group(0))
        tld = cand.rsplit(".", 1)[-1].lower()
        if tld in COMMON_FILE_EXTS:
            return m.group(0)
        return _stash(cand.replace(".", "[.]"))

    out = URL_RE.sub(_rep_url, text)
    out = EMAIL_RE.sub(_rep_email, out)
    out = IPV4_CAND_RE.sub(_rep_ip, out)
    out = DOMAIN_CAND_RE.sub(_rep_domain, out)
    for tok, val in placeholders.items():
        out = out.replace(tok, val)
    return out


def extract_iocs(text: str) -> dict[str, list[str]]:
    urls_set: set[str] = set()
    ips_set: set[str] = set()
    domains_set: set[str] = set()
    sha256_set: set[str] = set()
    sha1_set: set[str] = set()
    md5_set: set[str] = set()
    cves_set: set[str] = set()

    for m in URL_RE.finditer(text):
        u = refang(m.group(0)).rstrip(".,;:")
        urls_set.add(u)

    # Mask URLs and email addresses so path filenames and email domains are not misclassified as domain IOCs
    no_urls = URL_RE.sub(" ", text)
    no_urls_emails = EMAIL_RE.sub(" ", no_urls)

    for m in IPV4_CAND_RE.finditer(text):
        ip_raw = refang(m.group(0))
        try:
            ipaddress.IPv4Address(ip_raw)
            ips_set.add(ip_raw)
        except ValueError:
            pass

    for m in SHA256_RE.finditer(no_urls):
        sha256_set.add(m.group(0).lower())
    no_sha256 = SHA256_RE.sub(" ", no_urls)

    for m in SHA1_RE.finditer(no_sha256):
        sha1_set.add(m.group(0).lower())
    no_sha1 = SHA1_RE.sub(" ", no_sha256)

    for m in MD5_RE.finditer(no_sha1):
        md5_set.add(m.group(0).lower())

    for m in CVE_RE.finditer(text):
        cves_set.add(m.group(0).upper())

    for m in DOMAIN_CAND_RE.finditer(no_urls_emails):
        dom = refang(m.group(0)).lower().strip(".")
        if dom in ips_set:
            continue
        tld = dom.rsplit(".", 1)[-1]
        if tld in COMMON_FILE_EXTS:
            continue
        domains_set.add(dom)

    return {
        "ipv4": sorted(ips_set),
        "domains": sorted(domains_set),
        "urls": sorted(urls_set),
        "sha256": sorted(sha256_set),
        "sha1": sorted(sha1_set),
        "md5": sorted(md5_set),
        "cves": sorted(cves_set),
        "defanged": {
            "ipv4": [defang_value(x) for x in sorted(ips_set)],
            "domains": [defang_value(x) for x in sorted(domains_set)],
            "urls": [defang_value(x) for x in sorted(urls_set)],
        },
    }


def _stix_quote(val: str) -> str:
    return val.replace("\\", "\\\\").replace("'", "\\'")


def _deterministic_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"cyber-threat-intel:{seed}"))


def build_stix_bundle(
    iocs: dict[str, Any],
    tlp: str = "amber+strict",
    bundle_name: str = "CTI Indicator Bundle",
    created_utc: str | None = None,
) -> dict[str, Any]:
    tlp_key = tlp.lower().strip()
    if tlp_key not in TLP_2_0_DEFS:
        raise ValueError(f"Unsupported TLP 2.0 level: {tlp!r} (choose from {sorted(TLP_2_0_DEFS)})")

    now = created_utc or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    marking = dict(TLP_2_0_DEFS[tlp_key])
    marking_id = marking["id"]

    objects: list[dict[str, Any]] = [marking]
    seen_ids: set[str] = {marking_id}

    def add_indicator(kind: str, raw_val: str, pattern: str) -> None:
        canon = refang(raw_val).strip()
        if not canon:
            return
        ind_id = f"indicator--{_deterministic_uuid(f'{kind}:{canon}')}"
        if ind_id in seen_ids:
            return
        seen_ids.add(ind_id)
        objects.append(
            {
                "type": "indicator",
                "spec_version": "2.1",
                "id": ind_id,
                "created": now,
                "modified": now,
                "name": f"{bundle_name} — {kind}: {defang_value(canon) if kind in {'ipv4', 'domain', 'url'} else canon}",
                "indicator_types": ["malicious-activity"],
                "pattern": pattern,
                "pattern_type": "stix",
                "valid_from": now,
                "object_marking_refs": [marking_id],
            }
        )

    for ip in iocs.get("ipv4", []):
        c = refang(str(ip)).strip()
        ipaddress.IPv4Address(c)
        add_indicator("ipv4", c, f"[ipv4-addr:value = '{_stix_quote(c)}']")

    for dom in iocs.get("domains", []):
        c = refang(str(dom)).strip().lower()
        add_indicator("domain", c, f"[domain-name:value = '{_stix_quote(c)}']")

    for url in iocs.get("urls", []):
        c = refang(str(url)).strip()
        add_indicator("url", c, f"[url:value = '{_stix_quote(c)}']")

    for h in iocs.get("sha256", []):
        c = str(h).strip().lower()
        add_indicator("sha256", c, f"[file:hashes.'SHA-256' = '{_stix_quote(c)}']")

    for h in iocs.get("sha1", []):
        c = str(h).strip().lower()
        add_indicator("sha1", c, f"[file:hashes.'SHA-1' = '{_stix_quote(c)}']")

    for h in iocs.get("md5", []):
        c = str(h).strip().lower()
        add_indicator("md5", c, f"[file:hashes.MD5 = '{_stix_quote(c)}']")

    bundle_seed = f"{bundle_name}:{tlp_key}:{len(objects)}"
    return {
        "type": "bundle",
        "id": f"bundle--{_deterministic_uuid(bundle_seed)}",
        "objects": objects,
    }


def validate_stix_bundle(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    metrics = {"total_objects": 0, "indicators": 0, "markings": 0, "relationships": 0}

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": [], "metrics": metrics}

    if data.get("type") != "bundle":
        errors.append(f"Root type must be 'bundle', got {data.get('type')!r}.")
    bid = data.get("id")
    if not isinstance(bid, str) or not bid.startswith("bundle--") or not STIX_ID_RE.match(bid):
        errors.append(f"Invalid bundle id: {bid!r}.")

    objs = data.get("objects")
    if not isinstance(objs, list) or not objs:
        errors.append("objects must be a non-empty list.")
        return {"valid": False, "errors": errors, "warnings": warnings, "metrics": metrics}

    ids: set[str] = set()
    marking_ids: set[str] = set()
    metrics["total_objects"] = len(objs)

    for idx, obj in enumerate(objs):
        if not isinstance(obj, dict):
            errors.append(f"objects[{idx}] must be an object.")
            continue
        otype = obj.get("type")
        oid = obj.get("id")
        if not isinstance(otype, str) or not isinstance(oid, str) or not STIX_ID_RE.match(oid) or not oid.startswith(f"{otype}--"):
            errors.append(f"objects[{idx}]: invalid type/id pairing ({otype!r} / {oid!r}).")
            continue
        if oid in ids:
            errors.append(f"{oid}: duplicate STIX object id.")
        ids.add(oid)
        if obj.get("spec_version") != "2.1":
            errors.append(f"{oid}: spec_version must be '2.1', got {obj.get('spec_version')!r}.")
        if oid == LEGACY_TLP_WHITE_ID:
            warnings.append(f"{oid}: uses legacy TLP 1.0 WHITE marking; migrate to FIRST TLP 2.0 TLP:CLEAR.")
        if otype == "marking-definition":
            marking_ids.add(oid)
            metrics["markings"] += 1

    # Second pass: validate references and indicator fields
    for obj in objs:
        if not isinstance(obj, dict):
            continue
        otype = obj.get("type")
        oid = obj.get("id", "<unknown>")

        mrefs = obj.get("object_marking_refs", [])
        if mrefs is not None:
            if not isinstance(mrefs, list):
                errors.append(f"{oid}: object_marking_refs must be a list.")
            else:
                for mr in mrefs:
                    if mr not in marking_ids:
                        errors.append(f"{oid}: object_marking_refs references unknown marking-definition {mr!r}.")

        if otype == "indicator":
            metrics["indicators"] += 1
            if obj.get("pattern_type") != "stix":
                errors.append(f"{oid}: pattern_type must be 'stix', got {obj.get('pattern_type')!r}.")
            pat = obj.get("pattern")
            if not isinstance(pat, str) or not (pat.startswith("[") and pat.endswith("]")):
                errors.append(f"{oid}: STIX pattern must be enclosed in '[' and ']'.")
            vf = obj.get("valid_from")
            if not isinstance(vf, str) or not ISO_UTC_RE.match(vf):
                errors.append(f"{oid}: valid_from must be UTC ISO-8601 ending in 'Z', got {vf!r}.")
            if not mrefs:
                warnings.append(f"{oid}: indicator lacks FIRST TLP 2.0 object_marking_refs.")

        if otype == "relationship":
            metrics["relationships"] += 1
            for rk in ("source_ref", "target_ref"):
                rv = obj.get(rk)
                if rv not in ids:
                    errors.append(f"{oid}: {rk} references unknown object {rv!r}.")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings, "metrics": metrics}


def _md_esc(v: Any) -> str:
    return str(v if v is not None else "").replace("\r\n", " ").replace("\n", " ").replace("|", "\\|").strip()


def render_brief(bundle: dict[str, Any], val: dict[str, Any]) -> str:
    objs = bundle.get("objects") or []
    tlp_names = [o.get("name") for o in objs if isinstance(o, dict) and o.get("type") == "marking-definition" and o.get("name")]
    tlp_banner = ", ".join(str(x) for x in tlp_names) or "UNMARKED"

    lines = [
        f"# CTI Indicator Summary ({_md_esc(tlp_banner)})",
        "",
        f"- **Bundle ID**: `{_md_esc(bundle.get('id'))}`",
        f"- **TLP 2.0 Marking**: `{_md_esc(tlp_banner)}`",
        f"- **Validation**: {'PASS' if val['valid'] else 'FAIL'} ({len(val['errors'])} error(s), {len(val['warnings'])} warning(s))",
        f"- **Indicators**: {val['metrics']['indicators']} | **Relationships**: {val['metrics']['relationships']}",
        "",
        "## Defanged Indicators",
        "",
        "| STIX ID | Valid From (UTC) | Defanged Pattern |",
        "|---|---|---|",
    ]
    for o in objs:
        if isinstance(o, dict) and o.get("type") == "indicator":
            # Defang any URL/IP/domain inside the pattern for safe Markdown display
            pat = str(o.get("pattern", ""))
            safe_pat = re.sub(r"'([^']+)'", lambda m: "'" + (defang_value(m.group(1)) if ("." in m.group(1) or "://" in m.group(1)) else m.group(1)) + "'", pat)
            lines.append(
                f"| `{_md_esc(o.get('id'))}` | `{_md_esc(o.get('valid_from'))}` | `{_md_esc(safe_pat)}` |"
            )
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cti_tool.py", description="Offline CTI defang, IOC extraction, and STIX 2.1 tool.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_def = sub.add_parser("defang")
    p_def.add_argument("input", help="File path or raw text to defang.")

    p_ext = sub.add_parser("extract-iocs")
    p_ext.add_argument("file", type=Path)
    p_ext.add_argument("--json", dest="as_json", action="store_true")

    p_bld = sub.add_parser("build-stix")
    p_bld.add_argument("iocs_json", type=Path)
    p_bld.add_argument("--output", type=Path, required=True)
    p_bld.add_argument("--tlp", choices=sorted(TLP_2_0_DEFS.keys()), default="amber+strict")
    p_bld.add_argument("--name", default="CTI Indicator Bundle")
    p_bld.add_argument("--force", action="store_true")

    p_val = sub.add_parser("validate-stix")
    p_val.add_argument("bundle", type=Path)
    p_val.add_argument("--json", dest="as_json", action="store_true")
    p_val.add_argument("--strict", action="store_true")

    p_ren = sub.add_parser("render-brief")
    p_ren.add_argument("bundle", type=Path)

    args = parser.parse_args(argv)

    if args.cmd == "defang":
        p = Path(args.input)
        text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else args.input
        print(defang_text(text))
        return 0

    if args.cmd == "extract-iocs":
        if not args.file.is_file():
            print(f"ERROR: file not found: {args.file}", file=sys.stderr)
            return 1
        res = extract_iocs(args.file.read_text(encoding="utf-8", errors="replace"))
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            for k in ("ipv4", "domains", "urls", "sha256", "sha1", "md5", "cves"):
                vals = res["defanged"][k] if k in res["defanged"] else res[k]
                print(f"{k} ({len(vals)}): {', '.join(vals) if vals else 'none'}")
        return 0

    if args.cmd == "build-stix":
        if args.output.exists() and not args.force:
            print(f"ERROR: target already exists: {args.output} (pass --force to overwrite)", file=sys.stderr)
            return 1
        if not args.iocs_json.is_file():
            print(f"ERROR: IOC JSON not found: {args.iocs_json}", file=sys.stderr)
            return 1
        try:
            iocs = json.loads(args.iocs_json.read_text(encoding="utf-8"))
            bundle = build_stix_bundle(iocs, tlp=args.tlp, bundle_name=args.name)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")
        print(f"Built STIX 2.1 bundle ({len(bundle['objects'])} objects): {args.output}")
        return 0

    if args.cmd in {"validate-stix", "render-brief"}:
        if not args.bundle.is_file():
            print(f"ERROR: bundle not found: {args.bundle}", file=sys.stderr)
            return 1
        try:
            bundle = json.loads(args.bundle.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
            return 1
        val = validate_stix_bundle(bundle)
        if args.cmd == "validate-stix":
            if args.as_json:
                print(json.dumps(val, indent=2))
            else:
                print(f"{'VALID' if val['valid'] else 'INVALID'}: {len(val['errors'])} error(s), {len(val['warnings'])} warning(s)")
                for e in val["errors"]:
                    print(f"  [ERROR] {e}")
                for w in val["warnings"]:
                    print(f"  [WARN]  {w}")
            return 0 if (val["valid"] and not (args.strict and val["warnings"])) else 1
        sys.stdout.write(render_brief(bundle, val))
        return 0 if val["valid"] else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
