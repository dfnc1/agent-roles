#!/usr/bin/env python3
"""Deterministic Blender 3D preflight, headless WSL/Linux runner, visual QA contact-sheet builder,
and PNG-sequence video packager for the creative-3d-artist plugin.

Pure Python 3 standard library + local Blender, wslpath, ffmpeg, and ffprobe.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


VERSION_RE = re.compile(r"Blender\s+(\d+)\.(\d+)(?:\.(\d+))?")


def is_wsl() -> bool:
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower()
    except OSError:
        return False


def discover_blender_executable(explicit: str | None = None) -> tuple[str | None, bool]:
    """Return (executable_path, is_windows_exe)."""
    candidates: list[str] = []
    if explicit:
        candidates.append(explicit)
    env_exe = os.environ.get("BLENDER_EXE")
    if env_exe:
        candidates.append(env_exe)

    # Prefer newest Windows Blender LTS/stable install on WSL when available.
    win_globs = sorted(
        glob.glob("/mnt/c/Program Files/Blender Foundation/Blender */blender.exe"),
        reverse=True,
    )
    candidates.extend(win_globs)

    linux_blender = shutil.which("blender")
    if linux_blender:
        candidates.append(linux_blender)

    for cand in candidates:
        p = Path(cand)
        if p.is_file():
            return str(p), p.suffix.lower() == ".exe"
    return None, False


def query_blender_version(blender_exe: str) -> dict[str, Any]:
    proc = subprocess.run(
        [blender_exe, "--version"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    first_line = ""
    for line in proc.stdout.splitlines():
        if line.strip():
            first_line = line.strip()
            break
    match = VERSION_RE.search(proc.stdout)
    version_tuple: list[int] = []
    recommended_eevee = "BLENDER_EEVEE"
    compositor_api = "scene.compositing_node_group"
    if match:
        major = int(match.group(1))
        minor = int(match.group(2))
        patch = int(match.group(3) or 0)
        version_tuple = [major, minor, patch]
        if (4, 2, 0) <= (major, minor, patch) < (5, 0, 0):
            recommended_eevee = "BLENDER_EEVEE_NEXT"
            compositor_api = "scene.node_tree"
        elif (major, minor, patch) < (4, 2, 0):
            recommended_eevee = "BLENDER_EEVEE"
            compositor_api = "scene.node_tree"
    return {
        "returncode": proc.returncode,
        "banner": first_line,
        "version_tuple": version_tuple,
        "recommended_eevee_engine": recommended_eevee,
        "compositor_api": compositor_api,
    }


def check_tcp_port(host: str, port: int, timeout: float = 0.35) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def to_windows_path(path_str: str, ensure_parent: bool = False) -> str:
    """Convert a WSL/Linux path to a Windows path via wslpath -w without failing on non-existent leaves."""
    p = Path(path_str).expanduser().resolve()
    if ensure_parent:
        p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        proc = subprocess.run(
            ["wslpath", "-w", str(p)],
            capture_output=True,
            text=True,
            check=True,
        )
        return proc.stdout.strip()
    # Convert nearest existing ancestor and append remaining POSIX components with backslashes.
    tail: list[str] = []
    cur = p
    while not cur.exists() and cur != cur.parent:
        tail.append(cur.name)
        cur = cur.parent
    proc = subprocess.run(
        ["wslpath", "-w", str(cur)],
        capture_output=True,
        text=True,
        check=True,
    )
    base = proc.stdout.strip().rstrip("\\")
    if not tail:
        return base
    return base + "\\" + "\\".join(reversed(tail))


def cmd_preflight(args: argparse.Namespace) -> int:
    blender_exe, is_win_exe = discover_blender_executable(args.blender_exe)
    blender_info: dict[str, Any] = {"found": False, "path": None, "is_windows_exe": False}
    if blender_exe:
        ver = query_blender_version(blender_exe)
        blender_info = {
            "found": ver["returncode"] == 0,
            "path": blender_exe,
            "is_windows_exe": is_win_exe,
            **ver,
        }

    mcp_host = os.environ.get("BLENDER_HOST", "127.0.0.1")
    mcp_port = int(os.environ.get("BLENDER_PORT", str(args.mcp_port)))
    live_mcp_listening = check_tcp_port(mcp_host, mcp_port)

    workdir = Path(args.workdir).expanduser().resolve() if args.workdir else Path.cwd().resolve()
    on_wsl_mnt = str(workdir).startswith("/mnt/")
    warnings: list[str] = []
    if not blender_info["found"]:
        warnings.append("Blender executable not found. Pass --blender-exe or set BLENDER_EXE.")
    if is_win_exe and not shutil.which("wslpath"):
        warnings.append("Windows blender.exe detected but wslpath is unavailable.")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        warnings.append("ffmpeg or ffprobe is missing from PATH.")
    if on_wsl_mnt:
        warnings.append("Workdir is on /mnt/<drive>/ (slow WSL 9P I/O for Linux ffmpeg); Linux ext4 is recommended for staging.")

    result = {
        "ok": bool(blender_info["found"] and shutil.which("ffmpeg") and shutil.which("ffprobe")),
        "wsl": is_wsl(),
        "workdir": str(workdir),
        "recommended_mode": "live_mcp" if live_mcp_listening else "headless_cli",
        "live_mcp_socket": {
            "host": mcp_host,
            "port": mcp_port,
            "listening": live_mcp_listening,
        },
        "blender": blender_info,
        "tools": {
            "wslpath": shutil.which("wslpath"),
            "ffmpeg": shutil.which("ffmpeg"),
            "ffprobe": shutil.which("ffprobe"),
            "npx": shutil.which("npx"),
        },
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Blender: {blender_info.get('banner') or 'NOT FOUND'} ({blender_info.get('path')})")
        print(f"Recommended mode: {result['recommended_mode']} (MCP {mcp_host}:{mcp_port} listening={live_mcp_listening})")
        if warnings:
            for w in warnings:
                print(f"WARNING: {w}")
    return 0 if result["ok"] else 1


def cmd_win_path(args: argparse.Namespace) -> int:
    converted = to_windows_path(args.path, ensure_parent=args.ensure_parent)
    if args.json:
        print(json.dumps({"linux_path": str(Path(args.path).expanduser().resolve()), "windows_path": converted}, indent=2))
    else:
        print(converted)
    return 0


def cmd_run_headless(args: argparse.Namespace) -> int:
    blender_exe, is_win_exe = discover_blender_executable(args.blender_exe)
    if not blender_exe:
        print("ERROR: Blender executable not found.", file=sys.stderr)
        return 2

    script_path = Path(args.script).expanduser().resolve()
    if not script_path.is_file():
        print(f"ERROR: Script not found: {script_path}", file=sys.stderr)
        return 2

    cmd: list[str] = [blender_exe, "--background"]
    if args.factory_startup:
        cmd.append("--factory-startup")
    if args.blend:
        blend_path = Path(args.blend).expanduser().resolve()
        if not blend_path.is_file():
            print(f"ERROR: Blend file not found: {blend_path}", file=sys.stderr)
            return 2
        cmd.append(to_windows_path(str(blend_path)) if is_win_exe else str(blend_path))

    cmd.extend(["--python-exit-code", "1", "--python"])
    cmd.append(to_windows_path(str(script_path)) if is_win_exe else str(script_path))

    extra = list(args.script_args)
    if extra and extra[0] == "--":
        extra = extra[1:]
    if extra:
        cmd.append("--")
        cmd.extend(extra)

    t0 = time.monotonic()
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=args.timeout,
        check=False,
    )
    elapsed = round(time.monotonic() - t0, 3)

    payload = {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "elapsed_seconds": elapsed,
        "blender_exe": blender_exe,
        "script": str(script_path),
        "stdout_tail": proc.stdout[-4000:],
        "stderr_tail": proc.stderr[-2000:],
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        if proc.stdout:
            print(proc.stdout)
        if proc.stderr:
            print(proc.stderr, file=sys.stderr)
    return 0 if proc.returncode == 0 else proc.returncode


def cmd_contact_sheet(args: argparse.Namespace) -> int:
    inputs = [Path(p).expanduser().resolve() for p in args.inputs]
    if len(inputs) < 2 or len(inputs) > 6:
        print("ERROR: Provide between 2 and 6 image inputs for a contact sheet.", file=sys.stderr)
        return 2
    for p in inputs:
        if not p.is_file():
            print(f"ERROR: Input image not found: {p}", file=sys.stderr)
            return 2

    out_path = Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cols = args.cols
    rows = (len(inputs) + cols - 1) // cols
    cell_w = args.cell_width
    cell_h = args.cell_height
    bg = args.bg_color

    cmd: list[str] = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for p in inputs:
        cmd.extend(["-i", str(p)])

    # Composite transparent PNGs onto a subtle studio matte so alpha silhouettes and edge halos are visible.
    filters: list[str] = []
    layout_parts: list[str] = []
    for idx in range(len(inputs)):
        filters.append(
            f"color=c={bg}:s={cell_w}x{cell_h}:d=1[bg{idx}];"
            f"[{idx}:v]format=rgba,scale={cell_w}:{cell_h}:force_original_aspect_ratio=decrease[fg{idx}];"
            f"[bg{idx}][fg{idx}]overlay=(W-w)/2:(H-h)/2:shortest=1,setsar=1[c{idx}]"
        )
        r = idx // cols
        c = idx % cols
        layout_parts.append(f"{c * cell_w}_{r * cell_h}")

    # Pad missing grid slots if len(inputs) < rows * cols
    total_slots = rows * cols
    for idx in range(len(inputs), total_slots):
        filters.append(f"color=c={bg}:s={cell_w}x{cell_h}:d=1,setsar=1[c{idx}]")
        r = idx // cols
        c = idx % cols
        layout_parts.append(f"{c * cell_w}_{r * cell_h}")

    inputs_ref = "".join(f"[c{i}]" for i in range(total_slots))
    layout_str = "|".join(layout_parts)
    filters.append(f"{inputs_ref}xstack=inputs={total_slots}:layout={layout_str}:fill={bg}[out]")

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[out]",
        "-frames:v", "1",
        str(out_path),
    ])

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(f"ERROR: ffmpeg contact-sheet failed: {proc.stderr}", file=sys.stderr)
        return proc.returncode

    payload = {
        "ok": True,
        "output": str(out_path),
        "inputs": [str(p) for p in inputs],
        "grid": f"{cols}x{rows}",
        "resolution": f"{cols * cell_w}x{rows * cell_h}",
        "size_bytes": out_path.stat().st_size,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Wrote contact sheet: {out_path} ({payload['resolution']}, {payload['size_bytes']} bytes)")
    return 0


def probe_media(path: Path) -> dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_name,pix_fmt,width,height,r_frame_rate,color_primaries,color_transfer,color_space:stream_tags=alpha_mode:format=duration,size",
        "-of",
        "json",
        str(path),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {"error": proc.stderr.strip()}
    return json.loads(proc.stdout)


def cmd_png_seq_to_video(args: argparse.Namespace) -> int:
    out_path = Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    alpha_mode = args.alpha or out_path.suffix.lower() == ".webm"

    cmd: list[str] = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-framerate",
        str(args.fps),
        "-start_number",
        str(args.start_number),
        "-i",
        args.pattern,
    ]
    if alpha_mode:
        cmd.extend([
            "-c:v", "libvpx-vp9",
            "-pix_fmt", "yuva420p",
            "-auto-alt-ref", "0",
            "-b:v", "0",
            "-crf", str(args.crf),
            "-row-mt", "1",
            str(out_path),
        ])
    else:
        cmd.extend([
            "-c:v", "libx264",
            "-profile:v", "high",
            "-pix_fmt", "yuv420p",
            "-crf", str(args.crf),
            "-preset", "medium",
            "-bf", "2",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-colorspace", "bt709",
            "-movflags", "+faststart",
            "-use_editlist", "0",
            str(out_path),
        ])

    t0 = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    elapsed = round(time.monotonic() - t0, 3)
    if proc.returncode != 0:
        print(f"ERROR: ffmpeg encode failed: {proc.stderr}", file=sys.stderr)
        return proc.returncode

    probe = probe_media(out_path)
    payload = {
        "ok": True,
        "output": str(out_path),
        "alpha": alpha_mode,
        "fps": args.fps,
        "elapsed_seconds": elapsed,
        "size_bytes": out_path.stat().st_size,
        "probe": probe,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Encoded {out_path} ({payload['size_bytes']} bytes, alpha={alpha_mode}, {elapsed}s)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deterministic Blender 3D helper CLI for creative-3d-artist."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("preflight", help="Inspect Blender executable, version, and MCP socket status.")
    p_pre.add_argument("--blender-exe", default=None, help="Explicit path to blender or blender.exe.")
    p_pre.add_argument("--mcp-port", type=int, default=9876, help="Live blender MCP socket port (default: 9876).")
    p_pre.add_argument("--workdir", default=".", help="Project workspace directory.")
    p_pre.add_argument("--json", action="store_true", help="Output JSON.")
    p_pre.set_defaults(func=cmd_preflight)

    p_win = sub.add_parser("win-path", help="Convert a WSL/Linux path to a Windows path via wslpath -w.")
    p_win.add_argument("path", help="Linux/WSL file or directory path.")
    p_win.add_argument("--ensure-parent", action="store_true", help="Create parent directory before converting.")
    p_win.add_argument("--json", action="store_true", help="Output JSON.")
    p_win.set_defaults(func=cmd_win_path)

    p_run = sub.add_parser("run-headless", help="Run a Blender Python script via blender --background.")
    p_run.add_argument("--script", required=True, help="Path to bpy Python script.")
    p_run.add_argument("--blend", default=None, help="Optional input .blend scene.")
    p_run.add_argument("--blender-exe", default=None, help="Explicit path to blender or blender.exe.")
    p_run.add_argument("--factory-startup", action="store_true", help="Pass --factory-startup to Blender.")
    p_run.add_argument("--timeout", type=int, default=300, help="Execution timeout in seconds (default: 300).")
    p_run.add_argument("--json", action="store_true", help="Output JSON summary.")
    p_run.add_argument("script_args", nargs=argparse.REMAINDER, help="Extra arguments forwarded after '--'.")
    p_run.set_defaults(func=cmd_run_headless)

    p_cs = sub.add_parser("contact-sheet", help="Assemble 2-6 multi-angle renders into one visual QA PNG.")
    p_cs.add_argument("--inputs", nargs="+", required=True, help="Input PNG renders (2-6 files).")
    p_cs.add_argument("--out", required=True, help="Output contact-sheet PNG path.")
    p_cs.add_argument("--cols", type=int, default=2, help="Grid columns (default: 2).")
    p_cs.add_argument("--cell-width", type=int, default=960, help="Cell width in px (default: 960).")
    p_cs.add_argument("--cell-height", type=int, default=540, help="Cell height in px (default: 540).")
    p_cs.add_argument("--bg-color", default="0x181A20", help="Studio matte backdrop hex (default: 0x181A20).")
    p_cs.add_argument("--json", action="store_true", help="Output JSON.")
    p_cs.set_defaults(func=cmd_contact_sheet)

    p_vid = sub.add_parser("png-seq-to-video", help="Encode a Blender PNG sequence into VP9 alpha WebM or BT.709 MP4.")
    p_vid.add_argument("--pattern", required=True, help="printf-style PNG sequence pattern (e.g. frames/frame_%%04d.png).")
    p_vid.add_argument("--fps", type=float, default=30.0, help="Output frame rate (default: 30).")
    p_vid.add_argument("--start-number", type=int, default=1, help="First frame number (default: 1).")
    p_vid.add_argument("--out", required=True, help="Output .webm (VP9 alpha) or .mp4 (BT.709 H.264).")
    p_vid.add_argument("--alpha", action="store_true", help="Force VP9 yuva420p transparent WebM encode.")
    p_vid.add_argument("--crf", type=int, default=20, help="Quality CRF (default: 20).")
    p_vid.add_argument("--json", action="store_true", help="Output JSON.")
    p_vid.set_defaults(func=cmd_png_seq_to_video)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
