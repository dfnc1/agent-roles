#!/usr/bin/env python3
"""Deterministic Creative Director preflight, plan validation, and delivery QA CLI.

Pure Python 3 stdlib + local ffmpeg/ffprobe. Zero pip dependencies, zero network calls,
strictly read-only on master media (only writes explicit output paths such as plans or
contact-sheet PNGs).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parent
DEFAULT_PROFILES_PATH = (
    PLUGIN_ROOT
    / "skills"
    / "delivery-qa-release-gate"
    / "references"
    / "delivery-profiles.json"
)

SPECIALIST_ROLES = {
    "creative-video-editor",
    "creative-motion-animator",
    "creative-audio-caption",
    "creative-visual-designer",
    "creative-3d-artist",
}
VALID_WORKFLOW_MODES = {"audio_first", "visual_first"}
VALID_POLISH_TIERS = {"raw_lofi", "clean_simple", "studio_polished"}
VALID_SHOT_STATUSES = {"planned", "in_progress", "rendered", "approved", "blocked"}
VALID_ASSET_KINDS = {
    "footage",
    "audio",
    "music",
    "sfx",
    "voiceover",
    "font",
    "image",
    "vector",
    "3d",
    "caption",
    "other",
}
COMMERCIAL_SAFE_LICENSES = {
    "CC0",
    "CC-BY-4.0",
    "CC-BY-3.0",
    "SIL-OFL-1.1",
    "MIT",
    "APACHE-2.0",
    "MPL-2.0",
    "PUBLIC-DOMAIN",
    "OWNED",
    "COMMERCIAL-LICENSED",
}
COMMERCIAL_BLOCKED_LICENSES = {
    "UNKNOWN",
    "CC-BY-NC",
    "CC-BY-NC-4.0",
    "CC-BY-NC-3.0",
    "CC-BY-NC-SA",
    "CC-BY-NC-SA-4.0",
    "CC-BY-NC-ND",
    "CC-BY-NC-ND-4.0",
    "CC-BY-ND",
    "CC-BY-ND-4.0",
    "CC-BY-SA",
    "CC-BY-SA-4.0",
}
REQUIRED_FILTERS = (
    "ebur128",
    "loudnorm",
    "blackdetect",
    "freezedetect",
    "silencedetect",
    "drawbox",
    "drawtext",
    "tile",
)


def is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def load_json_strict(path: Path) -> Any:
    def _bad_const(tok: str) -> None:
        raise ValueError(f"Non-standard JSON number constant not allowed: {tok}")

    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh, parse_constant=_bad_const)


def load_profiles(profiles_path: Path = DEFAULT_PROFILES_PATH) -> dict[str, Any]:
    data = load_json_strict(profiles_path)
    return data["profiles"]


def run_cmd(cmd: list[str], timeout: int = 180) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def parse_fraction(raw: str | None) -> float | None:
    if not raw or raw in {"0/0", "N/A"}:
        return None
    if "/" in raw:
        num_s, den_s = raw.split("/", 1)
        try:
            num, den = float(num_s), float(den_s)
            if den == 0:
                return None
            return num / den
        except ValueError:
            return None
    try:
        return float(raw)
    except ValueError:
        return None


def inspect_mp4_atoms(path: Path) -> dict[str, Any]:
    """Pure-Python ISO BMFF box inspector for faststart (moov < mdat) and edts/elst atoms."""
    result: dict[str, Any] = {
        "is_iso_bmff": False,
        "moov_offset": None,
        "mdat_offset": None,
        "faststart_ok": None,
        "has_edit_list": False,
        "elst_count": 0,
    }
    size = path.stat().st_size
    if size < 16:
        return result

    def iter_boxes(fh: Any, start: int, end: int) -> list[tuple[str, int, int, int]]:
        boxes: list[tuple[str, int, int, int]] = []
        pos = start
        while pos + 8 <= end:
            fh.seek(pos)
            header = fh.read(8)
            if len(header) < 8:
                break
            box_size, box_type_b = struct.unpack(">I4s", header)
            header_len = 8
            if box_size == 1:
                ext = fh.read(8)
                if len(ext) < 8:
                    break
                box_size = struct.unpack(">Q", ext)[0]
                header_len = 16
            elif box_size == 0:
                box_size = end - pos
            if box_size < header_len or pos + box_size > end:
                break
            box_type = box_type_b.decode("latin1")
            boxes.append((box_type, pos, pos + header_len, pos + box_size))
            pos += box_size
        return boxes

    with path.open("rb") as fh:
        top = iter_boxes(fh, 0, size)
        top_types = {b[0] for b in top}
        if "ftyp" not in top_types:
            return result
        result["is_iso_bmff"] = True
        for btype, pos, data_start, box_end in top:
            if btype == "moov" and result["moov_offset"] is None:
                result["moov_offset"] = pos
                for ctype, _cpos, cstart, cend in iter_boxes(fh, data_start, box_end):
                    if ctype == "trak":
                        for ttype, _tpos, tstart, tend in iter_boxes(fh, cstart, cend):
                            if ttype == "edts":
                                for etype, _epos, _estart, _eend in iter_boxes(fh, tstart, tend):
                                    if etype == "elst":
                                        result["has_edit_list"] = True
                                        result["elst_count"] += 1
            elif btype == "mdat" and result["mdat_offset"] is None:
                result["mdat_offset"] = pos

    if result["moov_offset"] is not None and result["mdat_offset"] is not None:
        result["faststart_ok"] = result["moov_offset"] < result["mdat_offset"]
    return result


def cmd_preflight(args: argparse.Namespace) -> int:
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    fc_list_path = shutil.which("fc-list")

    errors: list[str] = []
    warnings: list[str] = []
    filters_found: dict[str, bool] = {}

    ffmpeg_version = None
    if not ffmpeg_path:
        errors.append("ffmpeg not found on PATH.")
    else:
        ver = run_cmd([ffmpeg_path, "-version"])
        ffmpeg_version = ver.stdout.splitlines()[0] if ver.stdout else "unknown"
        flt = run_cmd([ffmpeg_path, "-hide_banner", "-filters"])
        available_text = flt.stdout
        for name in REQUIRED_FILTERS:
            ok = bool(re.search(rf"\b{re.escape(name)}\b", available_text))
            filters_found[name] = ok
            if not ok:
                errors.append(f"Required ffmpeg filter missing: {name}")

    if not ffprobe_path:
        errors.append("ffprobe not found on PATH.")

    font_count = 0
    if fc_list_path:
        fl = run_cmd([fc_list_path, ":", "family"])
        font_count = len({line.strip() for line in fl.stdout.splitlines() if line.strip()})
        if font_count == 0:
            warnings.append("No system fonts reported by fc-list; text renders may show tofu boxes.")
    else:
        warnings.append("fc-list not found; unable to verify installed system fonts.")

    workdir = Path(args.workdir).resolve()
    on_wsl_drvfs = bool(re.match(r"^/mnt/[a-z](/|$)", str(workdir)))
    if on_wsl_drvfs:
        warnings.append(
            f"Workdir {workdir} is on WSL Windows mount (/mnt/<drive>/); active media renders "
            "can suffer 5-10x I/O slowdown. Prefer native Linux ext4 (/home/...)."
        )

    payload = {
        "status": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "ffmpeg": ffmpeg_path,
        "ffmpeg_version": ffmpeg_version,
        "ffprobe": ffprobe_path,
        "filters": filters_found,
        "font_families_count": font_count,
        "workdir": str(workdir),
        "on_wsl_drvfs": on_wsl_drvfs,
        "errors": errors,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Preflight: {payload['status']} | {ffmpeg_version or 'missing ffmpeg'} | fonts={font_count}")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
    return 1 if errors else 0


def cmd_init_plan(args: argparse.Namespace) -> int:
    profiles = load_profiles()
    if args.profile not in profiles:
        print(f"Unknown delivery profile '{args.profile}'. Valid: {sorted(profiles)}", file=sys.stderr)
        return 2
    out = Path(args.output)
    if out.exists() and not args.force:
        print(f"Refusing to overwrite existing {out} (pass --force to overwrite).", file=sys.stderr)
        return 1

    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    plan = {
        "schema_version": "1.0.0",
        "project_id": re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-") or "creative-project",
        "title": args.title,
        "commercial": not args.non_commercial,
        "workflow_mode": args.workflow_mode,
        "polish_tier": args.polish_tier,
        "excluded_elements": [],
        "delivery_profile": args.profile,
        "target_duration_s": float(args.duration),
        "fps": int(args.fps),
        "copy_spine": {
            "viewer": "Specify exact target viewer and problem",
            "promise": "Specify concrete outcome delivered",
            "mechanism": "Specify proof or demonstration mechanism",
            "next_step": "Specify single clear call to action",
        },
        "shots": [
            {
                "shot_id": "SH-01",
                "scene": "Hook",
                "tc_in": 0.0,
                "tc_out": min(3.0, float(args.duration)),
                "duration_s": min(3.0, float(args.duration)),
                "owner_role": "creative-motion-animator",
                "shot_size": "UI",
                "camera_motion": "static",
                "visual_action": "Opening hook visual within safe zone",
                "on_screen_text": "Hook Headline",
                "vo_text": "Opening hook narration line.",
                "sfx_music_cue": "subtle opener cue",
                "asset_refs": ["AST-001"],
                "status": "planned",
            }
        ],
        "assets": [
            {
                "asset_id": "AST-001",
                "kind": "font",
                "path": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "source_url": "https://github.com/liberationfonts/liberation-fonts",
                "license": "SIL-OFL-1.1",
                "attribution": "Liberation Fonts (SIL OFL 1.1)",
                "sha256": "",
            }
        ],
        "decision_log": [
            {
                "timestamp_utc": now_utc,
                "category": "format",
                "subject": "delivery_profile",
                "decision": f"Locked delivery profile to {args.profile} ({args.workflow_mode}, polish_tier={args.polish_tier})",
                "rationale": "Initialized production blueprint.",
            }
        ],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote starter production plan to {out}")
    return 0


def validate_plan_data(plan: Any, profiles: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(plan, dict):
        return (["Production plan root must be a JSON object."], warnings)

    for key in (
        "schema_version",
        "project_id",
        "title",
        "commercial",
        "workflow_mode",
        "delivery_profile",
        "target_duration_s",
        "fps",
        "copy_spine",
        "shots",
        "assets",
        "decision_log",
    ):
        if key not in plan:
            errors.append(f"Missing required top-level key: {key}")

    if not isinstance(plan.get("commercial"), bool):
        errors.append("'commercial' must be a boolean.")
    commercial = bool(plan.get("commercial", True))

    wf = plan.get("workflow_mode")
    if wf not in VALID_WORKFLOW_MODES:
        errors.append(f"Invalid workflow_mode '{wf}'; must be one of {sorted(VALID_WORKFLOW_MODES)}.")

    polish_tier = plan.get("polish_tier", "clean_simple")
    if polish_tier not in VALID_POLISH_TIERS:
        errors.append(f"Invalid polish_tier '{polish_tier}'; must be one of {sorted(VALID_POLISH_TIERS)}.")

    excluded = plan.get("excluded_elements", [])
    if not isinstance(excluded, list) or any(not isinstance(item, str) or not item.strip() for item in excluded):
        errors.append("'excluded_elements' must be a list of non-empty strings when provided.")

    prof_id = plan.get("delivery_profile")
    if prof_id not in profiles:
        errors.append(f"Unknown delivery_profile '{prof_id}'; valid: {sorted(profiles)}.")
    else:
        prof = profiles[prof_id]
        if prof.get("max_duration_s") and is_finite_number(plan.get("target_duration_s")):
            if float(plan["target_duration_s"]) > float(prof["max_duration_s"]):
                errors.append(
                    f"target_duration_s ({plan['target_duration_s']}s) exceeds {prof_id} max ({prof['max_duration_s']}s)."
                )
        if prof.get("allowed_fps") and is_finite_number(plan.get("fps")):
            if int(plan["fps"]) not in prof["allowed_fps"]:
                warnings.append(f"fps {plan['fps']} is outside standard {prof_id} list {prof['allowed_fps']}.")

    if not is_finite_number(plan.get("target_duration_s")) or float(plan["target_duration_s"]) <= 0:
        errors.append("'target_duration_s' must be a finite positive number.")

    spine = plan.get("copy_spine")
    if not isinstance(spine, dict):
        errors.append("'copy_spine' must be an object.")
    else:
        for f in ("viewer", "promise", "mechanism", "next_step"):
            val = spine.get(f)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"copy_spine.{f} must be a non-empty string.")

    # Assets & licensing
    assets = plan.get("assets")
    asset_ids: set[str] = set()
    if not isinstance(assets, list):
        errors.append("'assets' must be a list.")
    else:
        for idx, asset in enumerate(assets):
            if not isinstance(asset, dict):
                errors.append(f"assets[{idx}] must be an object.")
                continue
            aid = asset.get("asset_id")
            if not isinstance(aid, str) or not aid.strip():
                errors.append(f"assets[{idx}] missing non-empty asset_id.")
            elif aid in asset_ids:
                errors.append(f"Duplicate asset_id: {aid}")
            else:
                asset_ids.add(aid)

            kind = asset.get("kind")
            if kind not in VALID_ASSET_KINDS:
                errors.append(f"assets[{idx}] ({aid}) invalid kind '{kind}'.")

            lic_raw = asset.get("license")
            lic = lic_raw.strip().upper() if isinstance(lic_raw, str) else "UNKNOWN"
            if commercial:
                if lic in COMMERCIAL_BLOCKED_LICENSES:
                    errors.append(
                        f"Asset {aid} has commercial-incompatible license '{lic_raw}' (commercial=true)."
                    )
                elif lic not in COMMERCIAL_SAFE_LICENSES:
                    warnings.append(
                        f"Asset {aid} has unrecognized license '{lic_raw}'; verify commercial clearance manually."
                    )
            if lic.startswith("CC-BY") and not (isinstance(asset.get("attribution"), str) and asset["attribution"].strip()):
                errors.append(f"Asset {aid} ({lic_raw}) requires a non-empty 'attribution' field.")

    # Shots
    shots = plan.get("shots")
    if not isinstance(shots, list) or len(shots) == 0:
        errors.append("'shots' must be a non-empty list.")
    else:
        seen_shots: set[str] = set()
        prev_out = 0.0
        for idx, shot in enumerate(shots):
            if not isinstance(shot, dict):
                errors.append(f"shots[{idx}] must be an object.")
                continue
            sid = shot.get("shot_id")
            if not isinstance(sid, str) or not sid.strip():
                errors.append(f"shots[{idx}] missing non-empty shot_id.")
            elif sid in seen_shots:
                errors.append(f"Duplicate shot_id: {sid}")
            else:
                seen_shots.add(sid)

            owner = shot.get("owner_role")
            if owner not in SPECIALIST_ROLES:
                errors.append(f"Shot {sid}: invalid owner_role '{owner}'; must be one of {sorted(SPECIALIST_ROLES)}.")
            elif polish_tier == "raw_lofi" and owner in {"creative-3d-artist", "creative-motion-animator"}:
                warnings.append(
                    f"Shot {sid} assigns '{owner}' under polish_tier='raw_lofi'; confirm whether 3D/kinetic motion is truly intended or can be cut/simplified."
                )

            status = shot.get("status")
            if status not in VALID_SHOT_STATUSES:
                errors.append(f"Shot {sid}: invalid status '{status}'.")

            tc_in = shot.get("tc_in")
            tc_out = shot.get("tc_out")
            dur = shot.get("duration_s")
            if not (is_finite_number(tc_in) and is_finite_number(tc_out) and is_finite_number(dur)):
                errors.append(f"Shot {sid}: tc_in, tc_out, and duration_s must be finite numbers.")
            else:
                tc_in_f, tc_out_f, dur_f = float(tc_in), float(tc_out), float(dur)
                if tc_in_f < 0 or tc_out_f <= tc_in_f:
                    errors.append(f"Shot {sid}: invalid timecodes tc_in={tc_in_f}, tc_out={tc_out_f}.")
                if idx > 0 and tc_in_f < prev_out - 0.001:
                    errors.append(f"Shot {sid}: overlaps previous shot (tc_in={tc_in_f} < prev tc_out={prev_out}).")
                if abs((tc_out_f - tc_in_f) - dur_f) > 0.05:
                    errors.append(
                        f"Shot {sid}: duration_s ({dur_f}) does not match tc_out - tc_in ({tc_out_f - tc_in_f:.3f})."
                    )
                prev_out = max(prev_out, tc_out_f)

            refs = shot.get("asset_refs", [])
            if not isinstance(refs, list):
                errors.append(f"Shot {sid}: asset_refs must be a list.")
            else:
                for ref in refs:
                    if ref not in asset_ids:
                        errors.append(f"Shot {sid}: unknown asset_ref '{ref}'.")

        if is_finite_number(plan.get("target_duration_s")):
            delta = abs(prev_out - float(plan["target_duration_s"]))
            if delta > 1.0:
                errors.append(
                    f"Timeline end ({prev_out:.2f}s) deviates from target_duration_s ({plan['target_duration_s']}s) by {delta:.2f}s (>1.0s)."
                )
            elif delta > 0.5:
                warnings.append(
                    f"Timeline end ({prev_out:.2f}s) deviates from target_duration_s ({plan['target_duration_s']}s) by {delta:.2f}s."
                )

    # Decision log
    dlog = plan.get("decision_log")
    if not isinstance(dlog, list) or len(dlog) == 0:
        warnings.append("decision_log is empty; record key scope/format decisions for auditability.")
    else:
        for idx, entry in enumerate(dlog):
            if not isinstance(entry, dict):
                errors.append(f"decision_log[{idx}] must be an object.")
                continue
            for f in ("timestamp_utc", "category", "subject", "decision", "rationale"):
                if not isinstance(entry.get(f), str) or not entry[f].strip():
                    errors.append(f"decision_log[{idx}] missing non-empty '{f}'.")

    return errors, warnings


def cmd_validate_plan(args: argparse.Namespace) -> int:
    profiles = load_profiles()
    try:
        plan = load_json_strict(Path(args.plan))
    except (OSError, ValueError) as exc:
        print(f"Failed to read plan JSON: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate_plan_data(plan, profiles)
    payload = {
        "status": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "plan": str(Path(args.plan).resolve()),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Plan Validation: {payload['status']} (errors={len(errors)}, warnings={len(warnings)})")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
    return 1 if errors else 0


def cmd_audit_delivery(args: argparse.Namespace) -> int:
    profiles = load_profiles()
    if args.profile not in profiles:
        print(f"Unknown delivery profile '{args.profile}'. Valid: {sorted(profiles)}", file=sys.stderr)
        return 2
    prof = profiles[args.profile]
    media_path = Path(args.media)
    if not media_path.is_file():
        print(f"Media file not found: {media_path}", file=sys.stderr)
        return 2

    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        print("ffmpeg and ffprobe are required on PATH.", file=sys.stderr)
        return 2

    checks: list[dict[str, Any]] = []

    def record(check_id: str, status: str, owner: str, detail: str, measured: Any = None) -> None:
        checks.append(
            {
                "id": check_id,
                "status": status,
                "owner_role": owner,
                "detail": detail,
                "measured": measured,
            }
        )

    # 1. Optional plan & license check
    if args.plan:
        try:
            plan_data = load_json_strict(Path(args.plan))
            p_err, p_warn = validate_plan_data(plan_data, profiles)
            if p_err:
                record("PLAN-LICENSING", "FAIL", "creative-director", "; ".join(p_err), {"errors": p_err})
            elif p_warn:
                record("PLAN-LICENSING", "WARN", "creative-director", "; ".join(p_warn), {"warnings": p_warn})
            else:
                record("PLAN-LICENSING", "PASS", "creative-director", "Production plan and asset licenses valid.")
        except (OSError, ValueError) as exc:
            record("PLAN-LICENSING", "FAIL", "creative-director", f"Failed to read plan: {exc}")

    # 2. ISO BMFF atom inspection (MP4/MOV)
    atoms = inspect_mp4_atoms(media_path)
    if prof.get("require_faststart") and atoms["is_iso_bmff"]:
        if atoms["faststart_ok"] is True:
            record("MP4-FASTSTART", "PASS", "creative-video-editor", "moov atom precedes mdat (faststart).", atoms)
        else:
            record(
                "MP4-FASTSTART",
                "FAIL",
                "creative-video-editor",
                "moov atom does not precede mdat; re-mux with -movflags +faststart.",
                atoms,
            )
    if prof.get("forbid_edit_list") and atoms["is_iso_bmff"]:
        if atoms["has_edit_list"]:
            record(
                "MP4-NO-EDIT-LIST",
                "WARN",
                "creative-video-editor",
                f"Found {atoms['elst_count']} MP4 edit list (elst) atom(s); YouTube recommends avoiding Edit Lists (-use_editlist 0).",
                atoms,
            )
        else:
            record("MP4-NO-EDIT-LIST", "PASS", "creative-video-editor", "Zero MP4 elst edit-list atoms.")

    # 3. ffprobe stream inspection
    probe = run_cmd(
        [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(media_path),
        ]
    )
    if probe.returncode != 0:
        record("FFPROBE-READ", "FAIL", "creative-video-editor", f"ffprobe failed: {probe.stderr.strip()}")
        verdict = "FAIL"
        print(json.dumps({"verdict": verdict, "checks": checks}, indent=2))
        return 1

    pdata = json.loads(probe.stdout)
    streams = pdata.get("streams", [])
    fmt = pdata.get("format", {})
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    fmt_dur = parse_fraction(fmt.get("duration"))

    if prof["media_type"] == "video":
        if not v_streams:
            record("VIDEO-STREAM", "FAIL", "creative-video-editor", "No video stream found.")
        else:
            vs = v_streams[0]
            w, h = vs.get("width"), vs.get("height")
            if prof["width"] and prof["height"]:
                if (w, h) == (prof["width"], prof["height"]):
                    record("VIDEO-RESOLUTION", "PASS", "creative-video-editor", f"{w}x{h} matches {args.profile}.", {"width": w, "height": h})
                else:
                    record(
                        "VIDEO-RESOLUTION",
                        "FAIL",
                        "creative-video-editor",
                        f"Resolution {w}x{h} does not match profile {args.profile} ({prof['width']}x{prof['height']}).",
                        {"width": w, "height": h},
                    )

            vcodec = vs.get("codec_name")
            if prof["video_codec"] and vcodec != prof["video_codec"]:
                record("VIDEO-CODEC", "FAIL", "creative-video-editor", f"Video codec '{vcodec}' != required '{prof['video_codec']}'.", vcodec)
            else:
                record("VIDEO-CODEC", "PASS", "creative-video-editor", f"Video codec {vcodec} ({vs.get('profile', 'n/a')}).", vcodec)

            pix = vs.get("pix_fmt")
            if prof["pix_fmt"] and pix != prof["pix_fmt"]:
                record("VIDEO-PIXFMT", "FAIL", "creative-video-editor", f"pix_fmt '{pix}' != required '{prof['pix_fmt']}'.", pix)
            else:
                record("VIDEO-PIXFMT", "PASS", "creative-video-editor", f"pix_fmt {pix}.", pix)

            field_order = vs.get("field_order", "progressive")
            if field_order not in {"progressive", "unknown", None, ""}:
                record("VIDEO-PROGRESSIVE", "FAIL", "creative-video-editor", f"Interlaced field_order '{field_order}'; deinterlace to progressive.", field_order)
            else:
                record("VIDEO-PROGRESSIVE", "PASS", "creative-video-editor", f"Progressive scan ({field_order or 'progressive'}).")

            # BT.709 color tags
            if prof.get("require_bt709"):
                ctags = {
                    "color_primaries": vs.get("color_primaries"),
                    "color_trc": vs.get("color_transfer"),
                    "colorspace": vs.get("color_space"),
                }
                if all(v == "bt709" for v in ctags.values()):
                    record("VIDEO-BT709", "PASS", "creative-video-editor", "Explicit BT.709 primaries, transfer, and matrix tags.", ctags)
                else:
                    record(
                        "VIDEO-BT709",
                        "WARN",
                        "creative-video-editor",
                        f"Incomplete/non-BT.709 color tags ({ctags}); set -color_primaries bt709 -color_trc bt709 -colorspace bt709.",
                        ctags,
                    )

            # CFR check
            r_fps = parse_fraction(vs.get("r_frame_rate"))
            avg_fps = parse_fraction(vs.get("avg_frame_rate"))
            if r_fps and avg_fps and r_fps > 0:
                drift = abs(r_fps - avg_fps) / r_fps
                if drift > 0.005:
                    record(
                        "VIDEO-CFR",
                        "FAIL",
                        "creative-video-editor",
                        f"Variable frame rate drift {drift*100:.2f}% (r_fps={r_fps:.3f}, avg_fps={avg_fps:.3f}); conform to CFR.",
                        {"r_fps": round(r_fps, 3), "avg_fps": round(avg_fps, 3), "drift_pct": round(drift * 100, 3)},
                    )
                else:
                    record("VIDEO-CFR", "PASS", "creative-video-editor", f"Constant frame rate {avg_fps:.3f} fps.", round(avg_fps, 3))

            if prof.get("max_duration_s") and fmt_dur is not None:
                if fmt_dur > float(prof["max_duration_s"]):
                    record(
                        "DURATION-LIMIT",
                        "FAIL",
                        "creative-director",
                        f"Duration {fmt_dur:.2f}s exceeds {args.profile} limit ({prof['max_duration_s']}s).",
                        round(fmt_dur, 3),
                    )
                else:
                    record("DURATION-LIMIT", "PASS", "creative-director", f"Duration {fmt_dur:.2f}s within limit.", round(fmt_dur, 3))

            # Keyframe / GOP interval check
            kf = run_cmd(
                [
                    ffprobe,
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-skip_frame",
                    "nokey",
                    "-show_entries",
                    "frame=pts_time",
                    "-of",
                    "json",
                    str(media_path),
                ]
            )
            if kf.returncode == 0 and kf.stdout.strip():
                kframes = json.loads(kf.stdout).get("frames", [])
                pts = [float(f["pts_time"]) for f in kframes if "pts_time" in f and parse_fraction(str(f["pts_time"])) is not None]
                if len(pts) >= 2:
                    max_gop_s = max(pts[i + 1] - pts[i] for i in range(len(pts) - 1))
                    if max_gop_s > 10.5:
                        record("VIDEO-GOP", "WARN", "creative-video-editor", f"Max keyframe interval is {max_gop_s:.2f}s (>10s); shorter GOP improves seeking/upload.", round(max_gop_s, 3))
                    else:
                        record("VIDEO-GOP", "PASS", "creative-video-editor", f"Max keyframe interval {max_gop_s:.2f}s.", round(max_gop_s, 3))

    # Audio stream + A/V sync checks
    audio_channels = 0
    if not a_streams:
        if args.allow_silent:
            record("AUDIO-STREAM", "WARN", "creative-audio-caption", "No audio stream present (--allow-silent set).")
        else:
            record("AUDIO-STREAM", "FAIL", "creative-audio-caption", "No audio stream found; pass --allow-silent only for intentional silent loops.")
    else:
        aus = a_streams[0]
        audio_channels = int(aus.get("channels") or 0)
        acodec = aus.get("codec_name")
        sr = int(aus.get("sample_rate") or 0)
        if prof.get("forbid_mono_lossless") and audio_channels == 1 and acodec in {"pcm_s16le", "pcm_s24le", "pcm_f32le", "flac"}:
            record(
                "AUDIO-MONO-LOSSLESS",
                "FAIL",
                "creative-audio-caption",
                "Single-channel mono lossless WAV/FLAC rejected by Apple Podcasts; export 2-channel stereo/dual-mono.",
                {"codec": acodec, "channels": audio_channels},
            )
        if prof["audio_sample_rate"] and sr != prof["audio_sample_rate"]:
            record("AUDIO-SAMPLE-RATE", "WARN", "creative-audio-caption", f"Sample rate {sr} Hz != recommended {prof['audio_sample_rate']} Hz.", sr)
        else:
            record("AUDIO-SAMPLE-RATE", "PASS", "creative-audio-caption", f"Audio {acodec} {sr} Hz, {audio_channels} ch.", {"codec": acodec, "sample_rate": sr, "channels": audio_channels})

        if v_streams:
            vdur = parse_fraction(v_streams[0].get("duration"))
            adur = parse_fraction(aus.get("duration"))
            if vdur is not None and adur is not None:
                av_delta = abs(vdur - adur)
                if av_delta > 0.10:
                    record(
                        "AV-DURATION-SYNC",
                        "FAIL",
                        "creative-video-editor",
                        f"Video ({vdur:.3f}s) vs audio ({adur:.3f}s) duration delta {av_delta:.3f}s exceeds 0.10s.",
                        round(av_delta, 4),
                    )
                else:
                    record("AV-DURATION-SYNC", "PASS", "creative-video-editor", f"A/V duration delta {av_delta:.3f}s (<=0.10s).", round(av_delta, 4))
            vstart = parse_fraction(v_streams[0].get("start_time")) or 0.0
            astart = parse_fraction(aus.get("start_time")) or 0.0
            start_delta = abs(vstart - astart)
            has_b = int(v_streams[0].get("has_b_frames") or 0)
            v_fps = parse_fraction(v_streams[0].get("avg_frame_rate")) or 30.0
            bframe_allowance = (has_b + 0.5) / v_fps if (has_b > 0 and not atoms["has_edit_list"]) else 0.0
            allowed_offset = max(0.045, bframe_allowance)
            if start_delta > allowed_offset:
                record(
                    "AV-START-OFFSET",
                    "FAIL",
                    "creative-video-editor",
                    f"A/V start_time offset {start_delta:.3f}s exceeds {allowed_offset:.3f}s window.",
                    round(start_delta, 4),
                )
            else:
                record(
                    "AV-START-OFFSET",
                    "PASS",
                    "creative-video-editor",
                    f"A/V start_time offset {start_delta:.3f}s (<= {allowed_offset:.3f}s; has_b_frames={has_b}).",
                    round(start_delta, 4),
                )

    # 4. Single-pass combined FFmpeg defect & ITU-R BS.1770-5 loudness scan (-threads 4)
    ff_cmd = [ffmpeg, "-hide_banner", "-nostats", "-threads", "4", "-i", str(media_path)]
    if v_streams:
        freeze_dur = 2.0 if args.genre == "fast_social" else 5.0
        ff_cmd += [
            "-vf",
            f"blackdetect=d=0.4:pix_th=0.10,freezedetect=n=-60dB:d={freeze_dur}",
        ]
    if a_streams:
        dualmono = ":dualmono=true" if audio_channels == 1 else ""
        ff_cmd += [
            "-af",
            f"silencedetect=noise=-50dB:d=2.0,ebur128=peak=true{dualmono}:framelog=quiet",
        ]
    ff_cmd += ["-f", "null", "-"]

    scan = run_cmd(ff_cmd, timeout=300)
    stderr_text = scan.stderr
    if scan.returncode != 0:
        record("FFMPEG-DECODE", "FAIL", "creative-video-editor", f"FFmpeg decode exited {scan.returncode}.")
    else:
        record("FFMPEG-DECODE", "PASS", "creative-video-editor", "Zero FFmpeg decode failures in single-pass scan.")

    # Parse blackdetect
    if v_streams:
        blacks = [
            {"start": float(m.group(1)), "end": float(m.group(2)), "duration": float(m.group(3))}
            for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", stderr_text)
        ]
        if blacks:
            head_tail = any(
                b["start"] <= 0.1 or (fmt_dur is not None and b["end"] >= fmt_dur - 0.1) for b in blacks
            )
            st = "FAIL" if head_tail else "WARN"
            record("VIDEO-BLACKDETECT", st, "creative-video-editor", f"Detected {len(blacks)} black interval(s).", blacks)
        else:
            record("VIDEO-BLACKDETECT", "PASS", "creative-video-editor", "No black-frame gaps detected.")

        freezes = [
            float(m.group(1))
            for m in re.finditer(r"lavfi\.freezedetect\.freeze_duration:\s*([\d.]+)", stderr_text)
        ]
        if freezes:
            st = "FAIL" if args.genre == "fast_social" else "WARN"
            record(
                "VIDEO-FREEZEDETECT",
                st,
                "creative-motion-animator" if args.genre == "explainer" else "creative-video-editor",
                f"Detected {len(freezes)} frozen interval(s) (max {max(freezes):.2f}s; genre={args.genre}).",
                freezes,
            )
        else:
            record("VIDEO-FREEZEDETECT", "PASS", "creative-video-editor", f"No unexpected freeze intervals (genre={args.genre}).")

    # Parse silencedetect & ebur128
    if a_streams:
        silences = [
            float(m.group(1))
            for m in re.finditer(r"silence_duration:\s*([\d.]+)", stderr_text)
        ]
        if silences:
            max_sil = max(silences)
            st = "FAIL" if max_sil > 3.0 else "WARN"
            record(
                "AUDIO-SILENCEDETECT",
                st,
                "creative-audio-caption",
                f"Detected {len(silences)} silence gap(s) >=2.0s (max {max_sil:.2f}s).",
                silences,
            )
        else:
            record("AUDIO-SILENCEDETECT", "PASS", "creative-audio-caption", "No dead-air silence gaps >=2.0s.")

        # Parse final ebur128 Summary block
        sum_idx = stderr_text.rfind("Summary:")
        ebur_block = stderr_text[sum_idx:] if sum_idx != -1 else stderr_text
        m_i = re.search(r"Integrated loudness:\s*\n\s*I:\s*([-\d.]+)\s*LUFS", ebur_block)
        m_lra = re.search(r"Loudness range:\s*\n\s*LRA:\s*([-\d.]+)\s*LU", ebur_block)
        m_tp = re.search(r"True peak:\s*\n\s*Peak:\s*([-\d.]+)\s*dBFS", ebur_block)

        if m_i and m_tp:
            lufs = float(m_i.group(1))
            tp = float(m_tp.group(1))
            lra = float(m_lra.group(1)) if m_lra else None
            target = float(prof["target_lufs"])
            tol = float(prof["lufs_tolerance"])
            max_tp = float(prof["max_true_peak_dbtp"])
            loud_info = {
                "integrated_lufs": lufs,
                "true_peak_dbtp": tp,
                "lra_lu": lra,
                "dualmono_applied": audio_channels == 1,
                "target_lufs": target,
                "max_true_peak_dbtp": max_tp,
            }
            if abs(lufs - target) > tol:
                record(
                    "AUDIO-LOUDNESS",
                    "FAIL",
                    "creative-audio-caption",
                    f"Integrated loudness {lufs:.1f} LUFS outside {target:.1f} ± {tol:.1f} LUFS.",
                    loud_info,
                )
            else:
                record(
                    "AUDIO-LOUDNESS",
                    "PASS",
                    "creative-audio-caption",
                    f"Integrated loudness {lufs:.1f} LUFS (target {target:.1f} ± {tol:.1f} LUFS, dualmono={audio_channels == 1}).",
                    loud_info,
                )

            if tp > max_tp:
                record(
                    "AUDIO-TRUE-PEAK",
                    "FAIL",
                    "creative-audio-caption",
                    f"True peak {tp:.2f} dBTP exceeds ceiling {max_tp:.1f} dBTP (clipping risk on AAC/Opus transcode).",
                    loud_info,
                )
            else:
                record("AUDIO-TRUE-PEAK", "PASS", "creative-audio-caption", f"True peak {tp:.2f} dBTP <= {max_tp:.1f} dBTP.", loud_info)
        else:
            record("AUDIO-LOUDNESS", "WARN", "creative-audio-caption", "Unable to parse ebur128 summary (clip may be completely silent or too short).")

    has_fail = any(c["status"] == "FAIL" for c in checks)
    has_warn = any(c["status"] == "WARN" for c in checks)
    verdict = "FAIL" if has_fail else ("PASS_WITH_WARNINGS" if has_warn else "PASS")
    remediation = [c for c in checks if c["status"] == "FAIL"]

    payload = {
        "verdict": verdict,
        "visual_qa_required": prof["media_type"] == "video",
        "media": str(media_path.resolve()),
        "profile": args.profile,
        "genre": args.genre,
        "duration_s": round(fmt_dur, 3) if fmt_dur is not None else None,
        "checks": checks,
        "remediation_tickets": remediation,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Delivery QA Verdict: {verdict} ({media_path.name}, profile={args.profile})")
        for c in checks:
            print(f"  [{c['status']}] {c['id']} ({c['owner_role']}): {c['detail']}")
        if prof["media_type"] == "video":
            print("  NOTE: Visual contact-sheet inspection is mandatory before final PASS sign-off.")
    return 1 if has_fail else 0


def cmd_contact_sheet(args: argparse.Namespace) -> int:
    profiles = load_profiles()
    if args.profile not in profiles:
        print(f"Unknown delivery profile '{args.profile}'.", file=sys.stderr)
        return 2
    prof = profiles[args.profile]
    if prof["media_type"] != "video":
        print(f"Profile '{args.profile}' is audio-only; no contact sheet applicable.", file=sys.stderr)
        return 2

    media_path = Path(args.media)
    out_path = Path(args.out)
    if not media_path.is_file():
        print(f"Media file not found: {media_path}", file=sys.stderr)
        return 2
    out_path.parent.mkdir(parents=True, exist_ok=True)

    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        print("ffmpeg and ffprobe are required on PATH.", file=sys.stderr)
        return 2

    probe = run_cmd(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(media_path)]
    )
    dur = parse_fraction(probe.stdout.strip()) or 5.0
    cols = max(1, int(args.cols))
    rows = max(1, int(args.rows))
    total_frames = cols * rows
    fps_sample = max(total_frames / max(dur, 0.5), 0.1)

    m = prof.get("safe_zone_margins_pct") or {"top": 0.05, "bottom": 0.10, "left": 0.05, "right": 0.05}
    top_f, bot_f, left_f, right_f = m["top"], m["bottom"], m["left"], m["right"]
    tile_w = int(args.tile_width)

    # Scale cleanly, burn red semi-transparent UI danger bands + green safe-core border + timestamp, then tile
    vf_parts = [
        f"fps={fps_sample:.6f}",
        f"scale={tile_w}:-2",
        f"drawbox=x=0:y=0:w=iw:h=ih*{top_f:.4f}:color=red@0.28:t=fill",
        f"drawbox=x=0:y=ih*(1-{bot_f:.4f}):w=iw:h=ih*{bot_f:.4f}:color=red@0.28:t=fill",
        f"drawbox=x=0:y=ih*{top_f:.4f}:w=iw*{left_f:.4f}:h=ih*(1-{top_f+bot_f:.4f}):color=red@0.22:t=fill",
        f"drawbox=x=iw*(1-{right_f:.4f}):y=ih*{top_f:.4f}:w=iw*{right_f:.4f}:h=ih*(1-{top_f+bot_f:.4f}):color=red@0.22:t=fill",
        f"drawbox=x=iw*{left_f:.4f}:y=ih*{top_f:.4f}:w=iw*(1-{left_f+right_f:.4f}):h=ih*(1-{top_f+bot_f:.4f}):color=lime@0.85:t=2",
        "drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=4",
        f"tile={cols}x{rows}:padding=6:margin=6:color=0x18181b",
    ]
    res = run_cmd(
        [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-threads",
            "4",
            "-i",
            str(media_path),
            "-vf",
            ",".join(vf_parts),
            "-frames:v",
            "1",
            str(out_path),
        ],
        timeout=120,
    )
    if res.returncode != 0 or not out_path.is_file():
        print(f"Failed to generate contact sheet: {res.stderr.strip()}", file=sys.stderr)
        return 1
    print(f"Contact sheet written to {out_path} ({cols}x{rows}, profile={args.profile})")
    return 0


def _ts_to_sec(raw: str) -> float:
    raw = raw.strip().replace(",", ".")
    parts = raw.split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return float(raw)


def parse_caption_cues(path: Path) -> list[tuple[float, float, str]]:
    text = path.read_text(encoding="utf-8")
    ext = path.suffix.lower()
    cues: list[tuple[float, float, str]] = []
    if ext in {".srt", ".vtt"}:
        blocks = re.split(r"\r?\n\r?\n+", text.strip())
        for blk in blocks:
            lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
            if not lines or lines[0].upper().startswith("WEBVTT") or lines[0].upper().startswith("NOTE"):
                continue
            ts_idx = 0
            if "-->" not in lines[0] and len(lines) > 1 and "-->" in lines[1]:
                ts_idx = 1
            if "-->" not in lines[ts_idx]:
                continue
            left, right = lines[ts_idx].split("-->", 1)
            right = right.strip().split()[0]
            body = "\n".join(lines[ts_idx + 1 :])
            body = re.sub(r"<[^>]+>", "", body)
            cues.append((_ts_to_sec(left), _ts_to_sec(right), body))
    elif ext == ".ass":
        for line in text.splitlines():
            if not line.startswith("Dialogue:"):
                continue
            fields = line.split(":", 1)[1].split(",", 9)
            if len(fields) < 10:
                continue
            start_s = _ts_to_sec(fields[1])
            end_s = _ts_to_sec(fields[2])
            raw_body = fields[9]
            clean = re.sub(r"\{[^}]*\}", "", raw_body).replace(r"\N", "\n").replace(r"\n", "\n")
            cues.append((start_s, end_s, clean))
    else:
        raise ValueError(f"Unsupported caption format '{ext}'; expected .srt, .vtt, or .ass.")
    return cues


def cmd_check_captions(args: argparse.Namespace) -> int:
    profiles = load_profiles()
    if args.profile not in profiles:
        print(f"Unknown delivery profile '{args.profile}'.", file=sys.stderr)
        return 2
    prof = profiles[args.profile]
    max_chars = int(prof.get("caption_max_chars_per_line", 42))
    max_lines = int(prof.get("caption_max_lines", 2))
    max_cps = float(prof.get("caption_max_cps", 20.0))

    path = Path(args.captions)
    try:
        cues = parse_caption_cues(path)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"Caption parse error: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    if not cues:
        errors.append("No caption cues found.")

    prev_end = -1.0
    for idx, (start_s, end_s, body) in enumerate(cues, start=1):
        if end_s <= start_s:
            errors.append(f"Cue #{idx}: end ({end_s:.2f}s) <= start ({start_s:.2f}s).")
        if idx > 1 and start_s < prev_end - 0.005:
            errors.append(f"Cue #{idx}: overlaps previous cue ({start_s:.2f}s < {prev_end:.2f}s).")
        prev_end = max(prev_end, end_s)

        lines = [ln for ln in body.splitlines() if ln.strip()]
        if len(lines) > max_lines:
            warnings.append(f"Cue #{idx}: {len(lines)} lines exceeds max {max_lines}.")
        for ln in lines:
            if len(ln) > max_chars:
                warnings.append(f"Cue #{idx}: line length {len(ln)} exceeds {max_chars} chars ('{ln[:30]}...').")

        dur = max(end_s - start_s, 0.01)
        char_count = len("".join(lines))
        cps = char_count / dur
        if cps > max_cps:
            warnings.append(f"Cue #{idx}: reading speed {cps:.1f} CPS exceeds {max_cps:.1f} CPS.")

    payload = {
        "status": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "captions": str(path.resolve()),
        "profile": args.profile,
        "cue_count": len(cues),
        "limits": {"max_chars_per_line": max_chars, "max_lines": max_lines, "max_cps": max_cps},
        "errors": errors,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Caption QC: {payload['status']} (cues={len(cues)}, errors={len(errors)}, warnings={len(warnings)})")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
    return 1 if errors else 0


def cmd_render_credits(args: argparse.Namespace) -> int:
    try:
        plan = load_json_strict(Path(args.plan))
    except (OSError, ValueError) as exc:
        print(f"Failed to read plan JSON: {exc}", file=sys.stderr)
        return 2

    title = plan.get("title", "Untitled Production")
    assets = plan.get("assets", [])
    lines = [
        f"CREDITS & ASSET CUE SHEET — {title}",
        "=" * 60,
        "",
    ]
    attributions = []
    other_assets = []
    for a in assets:
        lic = str(a.get("license", "UNKNOWN"))
        attr = str(a.get("attribution", "")).strip()
        src = str(a.get("source_url", "")).strip()
        entry = f"- [{a.get('asset_id')}] ({a.get('kind')}) License: {lic}"
        if attr:
            entry += f" | Credit: {attr}"
        if src:
            entry += f" | Source: {src}"
        if lic.upper().startswith("CC-BY"):
            attributions.append(entry)
        else:
            other_assets.append(entry)

    lines.append("Required Public Attributions (CC BY):")
    if attributions:
        lines.extend(attributions)
    else:
        lines.append("- None required.")
    lines.append("")
    lines.append("Other Registered Production Assets:")
    if other_assets:
        lines.extend(other_assets)
    else:
        lines.append("- None registered.")
    print("\n".join(lines))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Creative Director deterministic preflight, plan validation, and delivery QA CLI.")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("preflight", help="Check local ffmpeg/ffprobe filters, fonts, and WSL I/O path.")
    sp.add_argument("--workdir", default=".", help="Project workspace directory to inspect.")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_preflight)

    sp = sub.add_parser("init-plan", help="Initialize a starter production_plan.json.")
    sp.add_argument("output", help="Destination JSON path.")
    sp.add_argument("--title", required=True)
    sp.add_argument("--profile", default="universal_9x16")
    sp.add_argument("--workflow-mode", default="audio_first", choices=sorted(VALID_WORKFLOW_MODES))
    sp.add_argument("--polish-tier", default="clean_simple", choices=sorted(VALID_POLISH_TIERS))
    sp.add_argument("--duration", type=float, default=15.0)
    sp.add_argument("--fps", type=int, default=30)
    sp.add_argument("--non-commercial", action="store_true")
    sp.add_argument("--force", action="store_true")
    sp.set_defaults(func=cmd_init_plan)

    sp = sub.add_parser("validate-plan", help="Validate production_plan.json schema, timing, roles, and commercial licenses.")
    sp.add_argument("plan")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_validate_plan)

    sp = sub.add_parser("audit-delivery", help="Run single-pass FFmpeg/FFprobe/MP4-atom delivery QA audit.")
    sp.add_argument("media")
    sp.add_argument("--profile", required=True)
    sp.add_argument("--genre", default="explainer", choices=["fast_social", "explainer", "podcast"])
    sp.add_argument("--plan", default=None)
    sp.add_argument("--allow-silent", action="store_true")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_audit_delivery)

    sp = sub.add_parser("contact-sheet", help="Render safe-zone-annotated visual QA contact sheet PNG.")
    sp.add_argument("media")
    sp.add_argument("--profile", required=True)
    sp.add_argument("--out", required=True)
    sp.add_argument("--cols", type=int, default=3)
    sp.add_argument("--rows", type=int, default=2)
    sp.add_argument("--tile-width", type=int, default=360)
    sp.set_defaults(func=cmd_contact_sheet)

    sp = sub.add_parser("check-captions", help="Validate SRT/VTT/ASS timing, overlaps, line lengths, and CPS.")
    sp.add_argument("captions")
    sp.add_argument("--profile", default="universal_9x16")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_check_captions)

    sp = sub.add_parser("render-credits", help="Render CREDITS.txt / music cue sheet from production_plan.json.")
    sp.add_argument("plan")
    sp.set_defaults(func=cmd_render_credits)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
