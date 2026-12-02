#!/usr/bin/env python3
"""Deterministic Visual Designer token, WCAG contrast, and mobile-legibility proof CLI.

Pure Python 3 stdlib + local ffmpeg/ffprobe. Zero pip dependencies, zero network calls,
non-destructive on source artwork.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


BANNED_SLOP_ACCENTS = {"#6366F1", "#7C3AED", "#8B5CF6", "#A855F7"}
HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")


def normalize_hex(raw: str) -> str:
    m = HEX_RE.match(raw.strip())
    if not m:
        raise ValueError(f"Invalid 6-digit hex color: '{raw}'")
    return "#" + m.group(1).upper()


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = normalize_hex(hex_color)[1:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hex_to_ass_bgr(hex_color: str, alpha_hex: str = "00") -> str:
    r, g, b = hex_to_rgb(hex_color)
    return f"&H{alpha_hex.upper()}{b:02X}{g:02X}{r:02X}"


def relative_luminance(hex_color: str) -> float:
    def _lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def wcag_contrast_ratio(fg: str, bg: str) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def run_cmd(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def cmd_contrast_check(args: argparse.Namespace) -> int:
    try:
        fg = normalize_hex(args.fg)
        bg = normalize_hex(args.bg)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    ratio = wcag_contrast_ratio(fg, bg)
    threshold = 3.0 if args.large else 4.5
    passed = ratio >= threshold
    payload = {
        "status": "PASS" if passed else "FAIL",
        "fg": fg,
        "bg": bg,
        "ratio": round(ratio, 2),
        "threshold": threshold,
        "mode": "large_or_ui" if args.large else "normal_text",
        "wcag_aa_normal": ratio >= 4.5,
        "wcag_aa_large": ratio >= 3.0,
        "wcag_aaa_normal": ratio >= 7.0,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"WCAG Contrast ({payload['status']}): {fg} on {bg} = {ratio:.2f}:1 (need >= {threshold:.1f}:1)")
    return 0 if passed else 1


def cmd_init_tokens(args: argparse.Namespace) -> int:
    out = Path(args.output)
    if out.exists() and not args.force:
        print(f"Refusing to overwrite existing {out} (pass --force).", file=sys.stderr)
        return 1
    tokens = {
        "$description": f"{args.brand} brand kit (W3C DTCG 2025.10)",
        "brand": {
            "name": {"$type": "string", "$value": args.brand},
            "personality": {
                "$type": "string",
                "$value": "Crisp technical editorial — deep slate base, high-contrast neutral ink, single deliberate accent",
            },
        },
        "color": {
            "background": {"$type": "color", "$value": "#0F172A"},
            "surface": {"$type": "color", "$value": "#1E293B"},
            "text": {"$type": "color", "$value": "#F8FAFC"},
            "muted": {"$type": "color", "$value": "#CBD5E1"},
            "accent": {"$type": "color", "$value": "#38BDF8"},
            "on_accent": {"$type": "color", "$value": "#0F172A"},
        },
        "typography": {
            "display": {"$type": "fontFamily", "$value": "Liberation Sans"},
            "body": {"$type": "fontFamily", "$value": "Liberation Sans"},
            "mono": {"$type": "fontFamily", "$value": "Liberation Mono"},
        },
        "radius": {
            "card": {"$type": "dimension", "$value": "24px"},
            "badge": {"$type": "dimension", "$value": "999px"},
        },
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tokens, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote W3C DTCG 2025.10 brand kit to {out}")
    return 0


def _extract_color_map(data: dict[str, Any]) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    colors: dict[str, str] = {}
    cblk = data.get("color")
    if not isinstance(cblk, dict):
        return colors, ["Missing 'color' object in tokens JSON."]
    for key, tok in cblk.items():
        if key.startswith("$"):
            continue
        if not isinstance(tok, dict) or tok.get("$type") != "color" or not isinstance(tok.get("$value"), str):
            errors.append(f"color.{key} must be a DTCG token with $type='color' and hex $value.")
            continue
        try:
            colors[key] = normalize_hex(tok["$value"])
        except ValueError as exc:
            errors.append(f"color.{key}: {exc}")
    return colors, errors


def cmd_validate_tokens(args: argparse.Namespace) -> int:
    try:
        data = json.loads(Path(args.tokens).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Failed to read tokens JSON: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    colors, c_errs = _extract_color_map(data)
    errors.extend(c_errs)

    required_colors = ("background", "surface", "text", "muted", "accent", "on_accent")
    for k in required_colors:
        if k not in colors:
            errors.append(f"Missing required semantic color token: color.{k}")

    if len(colors) > 8:
        warnings.append(f"Color palette has {len(colors)} tokens (>8); keep active visual identity focused (2-3 core + 1 accent).")

    accent = colors.get("accent")
    if accent in BANNED_SLOP_ACCENTS:
        warnings.append(f"Accent color {accent} matches generic default AI indigo/purple slop; justify explicitly in DESIGN.md or choose a purposeful brand hue.")

    contrast_results: dict[str, Any] = {}
    pairs = [
        ("text_on_background", "text", "background", 4.5),
        ("text_on_surface", "text", "surface", 4.5),
        ("muted_on_background", "muted", "background", 4.5),
        ("muted_on_surface", "muted", "surface", 4.5),
        ("accent_on_background", "accent", "background", 3.0),
        ("accent_on_surface", "accent", "surface", 3.0),
        ("on_accent_on_accent", "on_accent", "accent", 4.5),
    ]
    for label, fg_k, bg_k, req in pairs:
        if fg_k in colors and bg_k in colors:
            ratio = wcag_contrast_ratio(colors[fg_k], colors[bg_k])
            ok = ratio >= req
            contrast_results[label] = {"fg": colors[fg_k], "bg": colors[bg_k], "ratio": round(ratio, 2), "min": req, "pass": ok}
            if not ok:
                errors.append(f"Contrast FAIL on {label}: {colors[fg_k]} on {colors[bg_k]} = {ratio:.2f}:1 (need >= {req:.1f}:1).")

    typo = data.get("typography")
    if not isinstance(typo, dict):
        errors.append("Missing 'typography' section.")
    else:
        for tk in ("display", "body", "mono"):
            t = typo.get(tk)
            if not isinstance(t, dict) or t.get("$type") != "fontFamily" or not isinstance(t.get("$value"), str):
                errors.append(f"typography.{tk} must be a DTCG token with $type='fontFamily'.")

    payload = {
        "status": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "tokens": str(Path(args.tokens).resolve()),
        "contrast": contrast_results,
        "errors": errors,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Token Validation: {payload['status']} (errors={len(errors)}, warnings={len(warnings)})")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
    return 1 if errors else 0


def cmd_export_tokens(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.tokens).read_text(encoding="utf-8"))
    colors, errs = _extract_color_map(data)
    if errs:
        print("Cannot export invalid tokens: " + "; ".join(errs), file=sys.stderr)
        return 1
    typo = {k: v["$value"] for k, v in data.get("typography", {}).items() if isinstance(v, dict) and "$value" in v}
    radii = {k: v["$value"] for k, v in data.get("radius", {}).items() if isinstance(v, dict) and "$value" in v}

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. CSS
    css_lines = [":root {"]
    for k, v in colors.items():
        css_lines.append(f"  --color-{k.replace('_', '-')}: {v};")
    for k, v in typo.items():
        css_lines.append(f"  --font-{k.replace('_', '-')}: \"{v}\", sans-serif;")
    for k, v in radii.items():
        css_lines.append(f"  --radius-{k.replace('_', '-')}: {v};")
    css_lines.append("}")
    (out_dir / "tokens.css").write_text("\n".join(css_lines) + "\n", encoding="utf-8")

    # 2. Typst
    typ_lines = ["#let brand = ("]
    for k, v in colors.items():
        typ_lines.append(f'  {k}: rgb("{v}"),')
    for k, v in typo.items():
        typ_lines.append(f'  font_{k}: "{v}",')
    typ_lines.append(")")
    (out_dir / "tokens.typ").write_text("\n".join(typ_lines) + "\n", encoding="utf-8")

    # 3. D2 theme-overrides
    d2_lines = [
        "vars: {",
        "  d2-config: {",
        "    theme-overrides: {",
        f'      N1: "{colors.get("text", "#F8FAFC")}"',
        f'      N2: "{colors.get("muted", "#CBD5E1")}"',
        f'      N7: "{colors.get("background", "#0F172A")}"',
        f'      B1: "{colors.get("accent", "#38BDF8")}"',
        f'      B2: "{colors.get("surface", "#1E293B")}"',
        f'      B6: "{colors.get("surface", "#1E293B")}"',
        "    }",
        "  }",
        "}",
    ]
    (out_dir / "tokens.d2").write_text("\n".join(d2_lines) + "\n", encoding="utf-8")

    # 4. ASS BGR hex JSON
    ass_map = {k: hex_to_ass_bgr(v) for k, v in colors.items()}
    ass_map["back_box_75"] = hex_to_ass_bgr(colors.get("background", "#0F172A"), alpha_hex="40")
    (out_dir / "tokens.ass.json").write_text(json.dumps(ass_map, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "PASS",
                "exported": [
                    str((out_dir / "tokens.css").resolve()),
                    str((out_dir / "tokens.typ").resolve()),
                    str((out_dir / "tokens.d2").resolve()),
                    str((out_dir / "tokens.ass.json").resolve()),
                ],
            },
            indent=2,
        )
    )
    return 0


def cmd_mobile_proof(args: argparse.Namespace) -> int:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        print("ffmpeg and ffprobe are required on PATH.", file=sys.stderr)
        return 2

    src = Path(args.image)
    out = Path(args.out)
    if not src.is_file():
        print(f"Image not found: {src}", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)

    size_bytes = src.stat().st_size
    probe = run_cmd([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,pix_fmt", "-of", "json", str(src)])
    s = json.loads(probe.stdout)["streams"][0]
    w, h = int(s["width"]), int(s["height"])

    warnings: list[str] = []
    if args.profile == "youtube_16x9":
        if size_bytes > 2 * 1024 * 1024:
            warnings.append(f"Thumbnail file size {size_bytes / (1024*1024):.2f} MB exceeds 2.0 MB YouTube limit.")
        # Build 1360x760 proof canvas: left 960x540 annotated + right stacked 320x180 & 168x94 mobile shelf checks
        fc = (
            "[0:v]split=3[main][m1][m2];"
            "[main]scale=960:540:flags=lanczos,"
            "drawbox=x=0:y=0:w=iw:h=ih*0.05:color=red@0.25:t=fill,"
            "drawbox=x=0:y=ih*0.95:w=iw:h=ih*0.05:color=red@0.25:t=fill,"
            "drawbox=x=0:y=ih*0.05:w=iw*0.05:h=ih*0.90:color=red@0.25:t=fill,"
            "drawbox=x=iw*0.95:y=ih*0.05:w=iw*0.05:h=ih*0.90:color=red@0.25:t=fill,"
            "drawbox=x=iw*0.818:y=ih*0.815:w=iw*0.182:h=ih*0.185:color=red@0.55:t=fill,"
            "drawbox=x=iw*0.05:y=ih*0.05:w=iw*0.90:h=ih*0.90:color=lime@0.85:t=2,"
            "drawtext=text='16\\:9 Safe + Duration Pill (red)':x=12:y=12:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4[main_a];"
            "[m1]scale=320:180:flags=lanczos,drawtext=text='320x180 Mobile Feed':x=6:y=6:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.75:boxborderw=3[m1_a];"
            "[m2]scale=168:94:flags=lanczos[m2_a];"
            "color=c=0x18181b:s=1340x580:d=1[bg];"
            "[bg][main_a]overlay=20:20[b1];"
            "[b1][m1_a]overlay=1000:40[b2];"
            "[b2][m2_a]overlay=1000:280,drawtext=text='168x94 Mini Shelf':x=1000:y=256:fontsize=14:fontcolor=white[outv]"
        )
    else:
        # universal_9x16 proof: left 360x640 annotated (safe core + 4:5 crop dashed border) + right 202x360 & 135x240 mobile proofs
        fc = (
            "[0:v]split=3[main][m1][m2];"
            "[main]scale=360:640:flags=lanczos,"
            "drawbox=x=0:y=0:w=iw:h=ih*0.1563:color=red@0.28:t=fill,"
            "drawbox=x=0:y=ih*0.65:w=iw:h=ih*0.35:color=red@0.28:t=fill,"
            "drawbox=x=0:y=ih*0.1563:w=iw*0.1111:h=ih*0.4937:color=red@0.22:t=fill,"
            "drawbox=x=iw*0.8222:y=ih*0.1563:w=iw*0.1778:h=ih*0.4937:color=red@0.22:t=fill,"
            "drawbox=x=iw*0.1111:y=ih*0.1563:w=iw*0.7111:h=ih*0.4937:color=lime@0.85:t=2,"
            "drawbox=x=0:y=ih*0.1484:w=iw:h=ih*0.7031:color=yellow@0.75:t=2,"
            "drawtext=text='9\\:16 Safe (green) + 4\\:5 Grid (yellow)':x=8:y=8:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.75:boxborderw=3[main_a];"
            "[m1]scale=202:360:flags=lanczos,drawtext=text='202x360':x=6:y=6:fontsize=12:fontcolor=white:box=1:boxcolor=black@0.75:boxborderw=2[m1_a];"
            "[m2]scale=135:240:flags=lanczos[m2_a];"
            "color=c=0x18181b:s=640x680:d=1[bg];"
            "[bg][main_a]overlay=20:20[b1];"
            "[b1][m1_a]overlay=410:20[b2];"
            "[b2][m2_a]overlay=410:415,drawtext=text='135x240 Grid':x=410:y=395:fontsize=13:fontcolor=white[outv]"
        )

    res = run_cmd([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-threads", "4", "-i", str(src), "-filter_complex", fc, "-map", "[outv]", "-frames:v", "1", str(out)])
    if res.returncode != 0 or not out.is_file():
        print(f"Failed to generate mobile proof: {res.stderr.strip()}", file=sys.stderr)
        return 1

    payload = {
        "status": "PASS_WITH_WARNINGS" if warnings else "PASS",
        "source": str(src.resolve()),
        "proof_png": str(out.resolve()),
        "profile": args.profile,
        "dimensions": {"width": w, "height": h, "pix_fmt": s.get("pix_fmt")},
        "size_bytes": size_bytes,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Mobile Proof ({payload['status']}): {out} ({w}x{h}, {size_bytes/1024:.1f} KB)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Visual Designer DTCG token, WCAG contrast, and mobile legibility QA CLI.")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("contrast-check", help="Compute exact WCAG 2.x contrast ratio between two hex colors.")
    sp.add_argument("--fg", required=True)
    sp.add_argument("--bg", required=True)
    sp.add_argument("--large", action="store_true")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_contrast_check)

    sp = sub.add_parser("init-tokens", help="Initialize starter W3C DTCG 2025.10 brand-kit.tokens.json.")
    sp.add_argument("output")
    sp.add_argument("--brand", required=True)
    sp.add_argument("--force", action="store_true")
    sp.set_defaults(func=cmd_init_tokens)

    sp = sub.add_parser("validate-tokens", help="Validate DTCG schema, antislop palette discipline, and WCAG AA contrast.")
    sp.add_argument("tokens")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_validate_tokens)

    sp = sub.add_parser("export-tokens", help="Compile DTCG tokens into CSS, Typst, D2, and ASS exports.")
    sp.add_argument("tokens")
    sp.add_argument("--out-dir", required=True)
    sp.set_defaults(func=cmd_export_tokens)

    sp = sub.add_parser("mobile-proof", help="Generate safe-zone + mobile-shelf downscale legibility proof PNG.")
    sp.add_argument("image")
    sp.add_argument("--profile", default="youtube_16x9", choices=["youtube_16x9", "universal_9x16"])
    sp.add_argument("--out", required=True)
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_mobile_proof)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
