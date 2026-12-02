#!/usr/bin/env python3
"""Deterministic CPU-only audio synthesis, STT alignment, caption building, and mastering CLI.

Core subcommands (`build-captions`, `master-audio`) use pure Python 3 stdlib + local ffmpeg/ffprobe.
Optional subcommands (`tts-edge`, `stt-align`) run cleanly via pinned `uv run --with ...` on Python 3.14.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any


PROFILE_ASS_SPECS: dict[str, dict[str, Any]] = {
    "universal_9x16": {
        "play_res_x": 1080,
        "play_res_y": 1920,
        "margin_l": 130,
        "margin_r": 200,
        "margin_v": 690,
        "font_size": 64,
        "max_chars": 24,
        "max_lines": 2,
        "max_cps": 20.0,
    },
    "reels_9x16": {
        "play_res_x": 1080,
        "play_res_y": 1920,
        "margin_l": 90,
        "margin_r": 90,
        "margin_v": 690,
        "font_size": 66,
        "max_chars": 26,
        "max_lines": 2,
        "max_cps": 20.0,
    },
    "tiktok_9x16": {
        "play_res_x": 1080,
        "play_res_y": 1920,
        "margin_l": 130,
        "margin_r": 190,
        "margin_v": 680,
        "font_size": 64,
        "max_chars": 24,
        "max_lines": 2,
        "max_cps": 20.0,
    },
    "shorts_9x16": {
        "play_res_x": 1080,
        "play_res_y": 1920,
        "margin_l": 80,
        "margin_r": 200,
        "margin_v": 690,
        "font_size": 64,
        "max_chars": 24,
        "max_lines": 2,
        "max_cps": 20.0,
    },
    "youtube_16x9": {
        "play_res_x": 1920,
        "play_res_y": 1080,
        "margin_l": 120,
        "margin_r": 120,
        "margin_v": 155,
        "font_size": 58,
        "max_chars": 40,
        "max_lines": 2,
        "max_cps": 20.0,
    },
    "square_1x1": {
        "play_res_x": 1080,
        "play_res_y": 1080,
        "margin_l": 80,
        "margin_r": 80,
        "margin_v": 175,
        "font_size": 58,
        "max_chars": 30,
        "max_lines": 2,
        "max_cps": 20.0,
    },
}


def run_cmd(cmd: list[str], timeout: int = 300) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required binary '{name}' not found on PATH.")
    return path


def probe_duration(media: Path) -> float | None:
    ffprobe = require_binary("ffprobe")
    res = run_cmd(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(media)]
    )
    try:
        val = float(res.stdout.strip())
        return val if math.isfinite(val) else None
    except ValueError:
        return None


def cmd_tts_edge(args: argparse.Namespace) -> int:
    try:
        import edge_tts  # type: ignore[import-not-found]
    except ImportError:
        print(
            'edge-tts not installed in active interpreter. Run with: uv run --no-project --with "edge-tts==7.4.2" python3 -B ...',
            file=sys.stderr,
        )
        return 2

    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8").strip()
    elif args.text:
        text = args.text.strip()
    else:
        print("Provide --text or --text-file.", file=sys.stderr)
        return 2

    if not text:
        print("Input speech text is empty.", file=sys.stderr)
        return 2

    out_audio = Path(args.out_audio)
    out_words = Path(args.out_words) if args.out_words else None
    out_audio.parent.mkdir(parents=True, exist_ok=True)
    if out_words:
        out_words.parent.mkdir(parents=True, exist_ok=True)

    async def _synthesize(mp3_path: Path) -> list[dict[str, Any]]:
        communicate = edge_tts.Communicate(
            text=text,
            voice=args.voice,
            rate=args.rate,
            pitch=args.pitch,
            boundary="WordBoundary",
        )
        words: list[dict[str, Any]] = []
        with mp3_path.open("wb") as fh:
            async for chunk in communicate.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    fh.write(chunk["data"])
                elif ctype == "WordBoundary":
                    start_s = chunk["offset"] / 10_000_000.0
                    dur_s = chunk["duration"] / 10_000_000.0
                    words.append(
                        {
                            "word": str(chunk["text"]).strip(),
                            "start": round(start_s, 4),
                            "end": round(start_s + dur_s, 4),
                            "prob": 1.0,
                        }
                    )
        return words

    last_err: Exception | None = None
    words_out: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as tmpd:
        tmp_mp3 = Path(tmpd) / "edge_raw.mp3"
        for attempt in range(1, args.retries + 1):
            try:
                words_out = asyncio.run(_synthesize(tmp_mp3))
                if tmp_mp3.stat().st_size > 0:
                    last_err = None
                    break
                last_err = RuntimeError("edge-tts returned empty audio.")
            except Exception as exc:
                last_err = exc
                if attempt < args.retries:
                    time.sleep(min(2.0 * attempt, 5.0))
        if last_err is not None:
            print(f"edge-tts failed after {args.retries} attempts: {last_err}", file=sys.stderr)
            return 1

        if out_audio.suffix.lower() == ".mp3":
            shutil.copy2(tmp_mp3, out_audio)
        else:
            ffmpeg = require_binary("ffmpeg")
            conv = run_cmd(
                [
                    ffmpeg,
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-threads",
                    "4",
                    "-i",
                    str(tmp_mp3),
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s16le",
                    str(out_audio),
                ]
            )
            if conv.returncode != 0:
                print(f"FFmpeg conversion failed: {conv.stderr.strip()}", file=sys.stderr)
                return 1

    dur = probe_duration(out_audio)
    if out_words:
        ledger = {
            "schema_version": "1.0.0",
            "source": f"edge-tts:{args.voice}",
            "language": args.voice[:5],
            "duration_s": round(dur, 4) if dur is not None else None,
            "word_count": len(words_out),
            "words": words_out,
        }
        out_words.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary = {
        "status": "PASS",
        "audio": str(out_audio.resolve()),
        "words_json": str(out_words.resolve()) if out_words else None,
        "voice": args.voice,
        "duration_s": round(dur, 3) if dur is not None else None,
        "word_count": len(words_out),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def cmd_stt_align(args: argparse.Namespace) -> int:
    try:
        from faster_whisper import WhisperModel  # type: ignore[import-not-found]
    except ImportError:
        print(
            'faster-whisper not installed in active interpreter. Run with: uv run --no-project --with "faster-whisper==1.2.1" python3 -B ...',
            file=sys.stderr,
        )
        return 2

    src = Path(args.input)
    if not src.is_file():
        print(f"Input file not found: {src}", file=sys.stderr)
        return 2

    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=int(args.threads))
    segments, info = model.transcribe(
        str(src),
        language=args.language if args.language != "auto" else None,
        beam_size=5,
        vad_filter=True,
        word_timestamps=True,
    )

    words: list[dict[str, Any]] = []
    low_conf: list[dict[str, Any]] = []
    for seg in segments:
        for w in seg.words or []:
            tok = str(w.word).strip()
            if not tok:
                continue
            item = {
                "word": tok,
                "start": round(float(w.start), 4),
                "end": round(float(w.end), 4),
                "prob": round(float(w.probability), 4),
            }
            words.append(item)
            if item["prob"] < 0.65:
                low_conf.append(item)

    out_words = Path(args.out_words)
    out_words.parent.mkdir(parents=True, exist_ok=True)
    ledger = {
        "schema_version": "1.0.0",
        "source": f"faster-whisper:{args.model}:int8",
        "language": getattr(info, "language", args.language),
        "duration_s": round(float(getattr(info, "duration", 0.0)), 4),
        "word_count": len(words),
        "low_confidence_count": len(low_conf),
        "words": words,
    }
    out_words.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "PASS",
                "words_json": str(out_words.resolve()),
                "language": ledger["language"],
                "duration_s": ledger["duration_s"],
                "word_count": len(words),
                "low_confidence_count": len(low_conf),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def _fmt_srt_ts(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fmt_ass_ts(sec: float) -> str:
    cs = max(0, int(round(sec * 100)))
    h, rem = divmod(cs, 360_000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _group_words(words: list[dict[str, Any]], max_chars: int, max_lines: int, max_dur_s: float) -> list[list[dict[str, Any]]]:
    max_cue_chars = max_chars * max_lines
    cues: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    cur_len = 0

    for w in words:
        tok = str(w.get("word", "")).strip()
        if not tok:
            continue
        start_s = float(w["start"])
        end_s = max(float(w["end"]), start_s + 0.05)
        w_norm = {"word": tok, "start": start_s, "end": end_s}

        if not cur:
            cur = [w_norm]
            cur_len = len(tok)
            continue

        gap = start_s - cur[-1]["end"]
        span = end_s - cur[0]["start"]
        prev_ends_sentence = cur[-1]["word"][-1:] in {".", "!", "?", ";"}
        if gap >= 0.65 or span > max_dur_s or (cur_len + 1 + len(tok) > max_cue_chars) or prev_ends_sentence:
            cues.append(cur)
            cur = [w_norm]
            cur_len = len(tok)
        else:
            cur.append(w_norm)
            cur_len += 1 + len(tok)

    if cur:
        cues.append(cur)
    return cues


def _wrap_cue_words(cue: list[dict[str, Any]], max_chars: int) -> list[list[dict[str, Any]]]:
    lines: list[list[dict[str, Any]]] = [[]]
    cur_len = 0
    for w in cue:
        wlen = len(w["word"])
        if lines[-1] and cur_len + 1 + wlen > max_chars and len(lines) < 2:
            lines.append([w])
            cur_len = wlen
        else:
            lines[-1].append(w)
            cur_len = wlen if len(lines[-1]) == 1 else cur_len + 1 + wlen
    return lines


def cmd_build_captions(args: argparse.Namespace) -> int:
    if args.profile not in PROFILE_ASS_SPECS:
        print(f"Unknown profile '{args.profile}'. Valid: {sorted(PROFILE_ASS_SPECS)}", file=sys.stderr)
        return 2
    spec = PROFILE_ASS_SPECS[args.profile]
    data = json.loads(Path(args.words_json).read_text(encoding="utf-8"))
    words = data.get("words", [])
    if not words:
        print("No words found in words.json.", file=sys.stderr)
        return 2

    cues = _group_words(words, spec["max_chars"], spec["max_lines"], args.max_cue_duration)

    # Ensure strictly monotonic non-overlapping cue boundaries
    for i in range(len(cues) - 1):
        if cues[i][-1]["end"] > cues[i + 1][0]["start"]:
            cues[i][-1]["end"] = max(cues[i][0]["start"] + 0.05, cues[i + 1][0]["start"] - 0.01)

    srt_blocks: list[str] = []
    ass_events: list[str] = []
    warnings: list[str] = []

    for idx, cue in enumerate(cues, start=1):
        c_start = cue[0]["start"]
        c_end = max(cue[-1]["end"], c_start + 0.10)
        wrapped = _wrap_cue_words(cue, spec["max_chars"])
        plain_lines = [" ".join(w["word"] for w in ln) for ln in wrapped]
        plain_text = "\n".join(plain_lines)

        cps = len("".join(plain_lines)) / max(c_end - c_start, 0.05)
        if cps > spec["max_cps"]:
            warnings.append(f"Cue #{idx} reading speed {cps:.1f} CPS exceeds {spec['max_cps']:.1f} CPS.")

        srt_blocks.append(f"{idx}\n{_fmt_srt_ts(c_start)} --> {_fmt_srt_ts(c_end)}\n{plain_text}\n")

        # Build karaoke ASS line with \kf centisecond sweeps
        ass_line_parts: list[str] = []
        cursor = c_start
        for ln in wrapped:
            tok_parts: list[str] = []
            for w in ln:
                gap_cs = max(0, int(round((w["start"] - cursor) * 100)))
                dur_cs = max(1, int(round((w["end"] - w["start"]) * 100)))
                safe_word = w["word"].replace("{", "(").replace("}", ")")
                prefix = f"{{\\k{gap_cs}}}" if gap_cs > 0 else ""
                tok_parts.append(f"{prefix}{{\\kf{dur_cs}}}{safe_word}")
                cursor = max(cursor, w["end"])
            ass_line_parts.append(" ".join(tok_parts))
        ass_text = r"\N".join(ass_line_parts)
        ass_events.append(
            f"Dialogue: 0,{_fmt_ass_ts(c_start)},{_fmt_ass_ts(c_end)},Default,,0,0,0,,{ass_text}"
        )

    if args.out_srt:
        p_srt = Path(args.out_srt)
        p_srt.parent.mkdir(parents=True, exist_ok=True)
        p_srt.write_text("\n".join(srt_blocks), encoding="utf-8")

    if args.out_ass:
        p_ass = Path(args.out_ass)
        p_ass.parent.mkdir(parents=True, exist_ok=True)
        ass_header = "\n".join(
            [
                "[Script Info]",
                "ScriptType: v4.00+",
                f"PlayResX: {spec['play_res_x']}",
                f"PlayResY: {spec['play_res_y']}",
                "WrapStyle: 2",
                "ScaledBorderAndShadow: yes",
                "",
                "[V4+ Styles]",
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
                (
                    f"Style: Default,{args.font},{spec['font_size']},"
                    f"{args.highlight_bgr},{args.primary_bgr},{args.outline_bgr},{args.back_bgr},"
                    f"-1,0,0,0,100,100,0,0,1,4,2,2,"
                    f"{spec['margin_l']},{spec['margin_r']},{spec['margin_v']},1"
                ),
                "",
                "[Events]",
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
            ]
        )
        p_ass.write_text(ass_header + "\n" + "\n".join(ass_events) + "\n", encoding="utf-8")

    payload = {
        "status": "PASS_WITH_WARNINGS" if warnings else "PASS",
        "profile": args.profile,
        "cue_count": len(cues),
        "out_srt": str(Path(args.out_srt).resolve()) if args.out_srt else None,
        "out_ass": str(Path(args.out_ass).resolve()) if args.out_ass else None,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Captions built: {payload['status']} (cues={len(cues)}, profile={args.profile})")
    return 0


def _parse_loudnorm_json(stderr: str) -> dict[str, str]:
    matches = list(re.finditer(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S))
    if not matches:
        raise RuntimeError("Could not parse loudnorm Pass 1 JSON from FFmpeg output.")
    return json.loads(matches[-1].group(0))


def cmd_master_audio(args: argparse.Namespace) -> int:
    ffmpeg = require_binary("ffmpeg")
    vo_path = Path(args.voice)
    out_path = Path(args.out)
    if not vo_path.is_file():
        print(f"Voice file not found: {vo_path}", file=sys.stderr)
        return 2
    out_path.parent.mkdir(parents=True, exist_ok=True)

    target_i = float(args.target_lufs)
    target_tp = float(args.target_tp)
    target_lra = float(args.target_lra)

    with tempfile.TemporaryDirectory() as tmpd:
        pre_wav = Path(tmpd) / "pre_master.wav"
        vocal_filters = ["highpass=f=80"]
        if args.denoise == "afftdn":
            vocal_filters.append("afftdn=nf=-25")
        vocal_filters.append("acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2")
        vocal_chain = ",".join(vocal_filters)

        if args.bgm:
            bgm_path = Path(args.bgm)
            if not bgm_path.is_file():
                print(f"BGM file not found: {bgm_path}", file=sys.stderr)
                return 2
            fc = (
                f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,{vocal_chain},asplit=2[vo_sc][vo_mix];"
                f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={float(args.bgm_gain_db):.1f}dB[bgm_lvl];"
                f"[bgm_lvl][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[bgm_duck];"
                f"[vo_mix][bgm_duck]amix=inputs=2:duration=first:normalize=0[mix]"
            )
            mix_res = run_cmd(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
                    "-i", str(vo_path), "-stream_loop", "-1", "-i", str(bgm_path),
                    "-filter_complex", fc, "-map", "[mix]",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(pre_wav),
                ]
            )
        else:
            mix_res = run_cmd(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
                    "-i", str(vo_path),
                    "-af", f"aformat=sample_rates=48000:channel_layouts=stereo,{vocal_chain}",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(pre_wav),
                ]
            )
        if mix_res.returncode != 0:
            print(f"Pre-master mix failed: {mix_res.stderr.strip()}", file=sys.stderr)
            return 1

        # Pass 1: measure loudnorm JSON
        p1 = run_cmd(
            [
                ffmpeg, "-hide_banner", "-nostats", "-threads", "4", "-i", str(pre_wav),
                "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
                "-f", "null", "-",
            ]
        )
        if p1.returncode != 0:
            print(f"loudnorm Pass 1 failed: {p1.stderr.strip()}", file=sys.stderr)
            return 1
        m = _parse_loudnorm_json(p1.stderr)

        # Pass 2: linear loudnorm
        ln_filter = (
            f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true:print_format=summary"
        )
        codec_args = (
            ["-c:a", "aac", "-b:a", "192k"]
            if out_path.suffix.lower() in {".m4a", ".aac", ".mp4"}
            else ["-c:a", "pcm_s16le"]
        )
        p2 = run_cmd(
            [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
                "-i", str(pre_wav), "-af", ln_filter,
                *codec_args, "-ar", "48000", "-ac", "2", str(out_path),
            ]
        )
        if p2.returncode != 0:
            print(f"loudnorm Pass 2 failed: {p2.stderr.strip()}", file=sys.stderr)
            return 1

    # Post-master verification pass (ebur128)
    ver = run_cmd(
        [
            ffmpeg, "-hide_banner", "-nostats", "-threads", "4",
            "-i", str(out_path), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-",
        ]
    )
    sum_idx = ver.stderr.rfind("Summary:")
    block = ver.stderr[sum_idx:] if sum_idx != -1 else ver.stderr
    m_i = re.search(r"Integrated loudness:\s*\n\s*I:\s*([-\d.]+)\s*LUFS", block)
    m_lra = re.search(r"Loudness range:\s*\n\s*LRA:\s*([-\d.]+)\s*LU", block)
    m_tp = re.search(r"True peak:\s*\n\s*Peak:\s*([-\d.]+)\s*dBFS", block)

    meas_i = float(m_i.group(1)) if m_i else None
    meas_tp = float(m_tp.group(1)) if m_tp else None
    meas_lra = float(m_lra.group(1)) if m_lra else None
    ok_tp = (meas_tp is not None) and (meas_tp <= -1.0)
    ok_i = (meas_i is not None) and (abs(meas_i - target_i) <= 1.5)
    status = "PASS" if (ok_tp and ok_i) else "PASS_WITH_WARNINGS"

    payload = {
        "status": status,
        "out": str(out_path.resolve()),
        "duration_s": round(probe_duration(out_path) or 0.0, 3),
        "target": {"lufs": target_i, "true_peak_dbtp": target_tp, "lra": target_lra},
        "measured_post_master": {
            "integrated_lufs": meas_i,
            "true_peak_dbtp": meas_tp,
            "lra_lu": meas_lra,
        },
        "bgm_ducked": bool(args.bgm),
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Mastered Audio ({status}): {out_path} | I={meas_i} LUFS, TP={meas_tp} dBTP, LRA={meas_lra} LU")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="CPU-only audio synthesis, alignment, captioning, and mastering CLI.")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("tts-edge", help="Synthesize voiceover + WordBoundary words.json via edge-tts.")
    sp.add_argument("--text", default=None)
    sp.add_argument("--text-file", default=None)
    sp.add_argument("--voice", default="id-ID-GadisNeural")
    sp.add_argument("--rate", default="+0%")
    sp.add_argument("--pitch", default="+0Hz")
    sp.add_argument("--retries", type=int, default=3)
    sp.add_argument("--out-audio", required=True)
    sp.add_argument("--out-words", default=None)
    sp.set_defaults(func=cmd_tts_edge)

    sp = sub.add_parser("stt-align", help="Transcribe speech on CPU int8 via faster-whisper to words.json.")
    sp.add_argument("input")
    sp.add_argument("--language", default="id")
    sp.add_argument("--model", default="small")
    sp.add_argument("--threads", type=int, default=4)
    sp.add_argument("--out-words", required=True)
    sp.set_defaults(func=cmd_stt_align)

    sp = sub.add_parser("build-captions", help="Generate .srt and safe-zone karaoke .ass from words.json.")
    sp.add_argument("words_json")
    sp.add_argument("--profile", default="universal_9x16")
    sp.add_argument("--out-srt", default=None)
    sp.add_argument("--out-ass", default=None)
    sp.add_argument("--font", default="Liberation Sans")
    sp.add_argument("--primary-bgr", default="&H00FFFFFF")
    sp.add_argument("--highlight-bgr", default="&H00F8BD38")
    sp.add_argument("--outline-bgr", default="&H002A170F")
    sp.add_argument("--back-bgr", default="&H600F172A")
    sp.add_argument("--max-cue-duration", type=float, default=3.2)
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_build_captions)

    sp = sub.add_parser("master-audio", help="Clean, optionally duck BGM, and two-pass loudnorm master audio.")
    sp.add_argument("voice")
    sp.add_argument("--out", required=True)
    sp.add_argument("--bgm", default=None)
    sp.add_argument("--bgm-gain-db", type=float, default=-16.0)
    sp.add_argument("--denoise", default="none", choices=["none", "afftdn"])
    sp.add_argument("--target-lufs", type=float, default=-14.0)
    sp.add_argument("--target-tp", type=float, default=-1.5)
    sp.add_argument("--target-lra", type=float, default=7.0)
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_master_audio)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
