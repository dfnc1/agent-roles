# Creative Suite Role Plugins (CPU-Only Linux/WSL)

Modular 6-role creative production suite engineered for **CPU-only Linux/WSL (0 dGPU, 0 mandatory paid API keys)** with non-destructive project contracts (`src/` read-only, `assets/`, `renders/`, `out/`), Audio-First timing locks, and deterministic technical + visual QA gates.

## Role Plugins (6-Role Roadmap)

| Plugin Name | Role Profile | Core Tools (Key-Free, CPU-Only) | Batch | Status |
|---|---|---|---|---|
| `creative-director` | Creative Director & Video Producer (Coordinator) | Python stdlib `creative_gate_tool.py` + `ffmpeg`/`ffprobe` 8 (ITU-R BS.1770-5, MP4 atom QC, safe-zone contact sheets, CC/OFL license gate) | 1 | Installed & Tested (`v0.1.0`) |
| `creative-video-editor` | Video Editor & Post-Production Specialist | Exclusive pinned `ffmpeg-skill@4.39.0` MCP (12 tools, MIT) + `auto-editor` v31.11.0 (Nim static binary) + `.fcpxml`/`.xml`/`.edl`/`.otio` export | 1 | Installed & Tested (`v0.1.0`) |
| `creative-motion-animator` | 2D Motion Designer & Programmatic Animator | Local `hyperframes@0.10.8` CLI (Apache-2.0, telemetry disabled) + LaTeX-free `manim[typst]==0.22.1` (MIT, Python 3.14 via `uv`) | 1 | Installed & Tested (`v0.1.0`) |
| `creative-audio-caption` | Voiceover (ID/EN), STT, Captions & Audio Post | `edge-tts` (`WordBoundary`), `sherpa-onnx` (Supertonic-3 ID/EN + DPDFNet 48 kHz), `faster-whisper` (`int8`), `pysubs2`, `ffmpeg` two-pass `loudnorm`/`sidechaincompress` | 2 | Planned (Researched) |
| `creative-visual-designer` | Brand Kits, High-CTR Thumbnails & Vector/Diagrams | W3C DTCG 2025.10 tokens (`antislop` + WCAG), `d2` v0.9+ (TALA, zero-browser), `typst`, `satori`+`resvg`, Playwright + Pillow mobile QA | 2 | Planned (Researched) |
| `creative-3d-artist` | 3D Artist & Product Staging (Blender) | Global `blender` MCP (Windows host Blender, lightweight Eevee/Workbench renders) | 3 | Planned (Phase A/B pending) |

## Global Skills & Subagents Reused (Not Duplicated)

- `antislop`, `antislop-ui`, `antislop-copywriting`, `antislop-human`, `deep-research`, and `image-generator` subagent.
