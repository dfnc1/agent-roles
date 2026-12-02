# Creative Suite Role Plugins (CPU-Only Linux/WSL)

Modular 6-role creative production suite engineered for **CPU-only Linux/WSL (0 dGPU, 0 mandatory paid API keys)** with non-destructive project contracts (`src/` read-only, `assets/`, `renders/`, `out/`), Audio-First timing locks, and deterministic technical + visual QA gates.

## Role Plugins (6-Role Roadmap)

| Plugin Name | Role Profile | Core Tools (Key-Free, CPU-Only) | Batch | Status |
|---|---|---|---|---|
| `creative-director` | Creative Director & Video Producer (Coordinator) | Python stdlib `creative_gate_tool.py` + `ffmpeg`/`ffprobe` 8 (ITU-R BS.1770-5, MP4 atom QC, safe-zone contact sheets, CC/OFL license gate) | 1 | Installed & Tested (`v0.1.0`) |
| `creative-video-editor` | Video Editor & Post-Production Specialist | Exclusive pinned `ffmpeg-skill@4.39.0` MCP (12 tools, MIT) + `auto-editor` v31.11.0 (Nim static binary) + `.fcpxml`/`.xml`/`.edl`/`.otio` export | 1 | Installed & Tested (`v0.1.0`) |
| `creative-motion-animator` | 2D Motion Designer & Programmatic Animator | Local `hyperframes@0.10.8` CLI (Apache-2.0, telemetry disabled) + LaTeX-free `manim[typst]==0.22.1` (MIT, Python 3.14 via `uv`) | 1 | Installed & Tested (`v0.1.0`) |
| `creative-audio-caption` | Voiceover (ID/EN), STT, Captions & Audio Post | `edge-tts==7.4.2` (`WordBoundary`), `sherpa-onnx==2.0.3` (Supertonic-3 ID/EN + DPDFNet 48 kHz), `faster-whisper==1.2.1` (`int8`), `pysubs2==1.9.1`, `ffmpeg` two-pass `loudnorm`/`sidechaincompress` | 2 | Installed & Tested (`v0.1.0`) |
| `creative-visual-designer` | Brand Kits, High-CTR Thumbnails & Vector/Diagrams | W3C DTCG 2025.10 tokens (`antislop` + WCAG), `d2` v0.10.1 (TALA, zero-browser), `typst` v0.15.1, `resvg` v0.50.0, `satori`, Playwright + mobile-shelf QA | 2 | Installed & Tested (`v0.1.0`) |
| `creative-3d-artist` | 3D Artist & Product Staging (Blender 5.x) | Global `blender` MCP (`mcp-for-blender`, 0 new MCPs) + headless `blender.exe --background` (`blender_scene_tool.py`), version-safe `BLENDER_EEVEE`/`Workbench`, `AgX`/`Khronos PBR Neutral`, Poly Haven CC0, on-demand `@gltf-transform/cli@4.5.1` | 3 | Installed & Tested (`v0.1.0`) |

## Global Skills, Subagents & MCPs Reused (Not Duplicated)

- **Skills & Subagents:** `antislop`, `antislop-ui`, `antislop-copywriting`, `antislop-human`, `deep-research`, and `image-generator` subagent.
- **Global MCP:** `blender` (`mcp-for-blender`) reused directly by `creative-3d-artist` without duplicating an MCP server definition.
