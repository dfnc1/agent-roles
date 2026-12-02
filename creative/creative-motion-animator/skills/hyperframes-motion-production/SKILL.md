---
name: hyperframes-motion-production
description: >-
  Authors and renders deterministic CPU-only 2D motion graphics, kinetic typography,
  UI product demos, and transparent VP9 WebM/ProRes overlays using the local Apache-2.0
  HyperFrames CLI without telemetry or cloud dependencies.
---

# HyperFrames Motion Production (Local-First, Apache-2.0)

Builds deterministic HTML/CSS/SVG + GSAP/Anime.js animations and renders them locally on CPU via `hyperframes@0.10.8`.

Read [references/hyperframes-local-contract.md](references/hyperframes-local-contract.md) for the composition attributes, offline font discipline, CPU worker cap, and verified CLI commands.

## Procedure

1. **Ensure telemetry is disabled and project sits under `renders/motion/`:**
   - Run `hyperframes telemetry disable` once if not already disabled.
   - Keep all composition files self-contained in `renders/motion/<project>/` with local system fonts (`Liberation Sans`, `Ubuntu`, `DejaVu Sans`) or bundled `assets/` fonts—avoid external CDN failures.
2. **Author CPU-safe HTML/CSS/SVG motion code:**
   - Set exact `data-composition-id`, `data-start`, `data-duration`, `data-width`, and `data-height` matching the active delivery profile.
   - Keep all text, badges, and UI elements inside the active safe zone (`universal_9x16`: `x: 120..888`, `y: 300..1248` at 1080×1920) with WCAG AA contrast (`antislop-human`).
   - Animate compositor-friendly properties (`transform`, `opacity`, SVG `stroke-dashoffset`); avoid heavy WebGL shaders or animated full-frame CSS `filter: blur()`.
   - For transparent overlays (`--format webm` / ProRes `.mov`), leave `html, body { background: transparent; }` explicitly clear.
3. **Validate & render locally on CPU (`--workers 4`):**
   ```bash
   hyperframes lint renders/motion/<project>
   hyperframes check renders/motion/<project> --json
   hyperframes render renders/motion/<project> \
     --output renders/motion/<project>.mp4 \
     --fps 30 --workers 4
   ```
4. **Proceed immediately to `motion-qa-and-delivery`** (extract and inspect visual stills via `read_file` + `ffprobe` before handoff).
