---
name: manim-technical-explainers
description: >-
  Authors and renders LaTeX-free mathematical, algorithmic, graph, and vector-morphing
  explainer animations on CPU-only Python 3.14 using Manim Community (manim[typst], MIT)
  and optional D2 animated SVGs.
---

# Manim Technical Explainers (LaTeX-Free, CPU-Only)

Creates crisp vector explainer animations for algorithms, data structures, math derivations, and smooth shape morphs without installing multi-GB TeX Live.

Read [references/manim-typst-recipes.md](references/manim-typst-recipes.md) for exact `uv run --with "manim[typst]==0.22.1"` flags, vertical 9:16 resolution overrides, and LaTeX-free mobject rules.

## Procedure

1. **Author clean Python scene scripts under `renders/motion/`:**
   - Use Pango `Text` / `MarkupText` (with local fonts such as `Liberation Sans` or `Ubuntu`), `Typst` / `MathTypst` for equations, and `SVGMobject` for imported diagrams—never invoke `Tex` / `MathTex`.
   - Respect brand palette hex colors and safe-zone padding (`frame_width` / `frame_height` configured explicitly for 9:16 vs. 16:9).
2. **Iterate fast, then render final:**
   - Draft quickly at `-ql` (`480p15`) to verify pacing and layout before spending CPU time on `-qh` (`1080p30`) or `-t` (transparent overlay).
   - For simple multi-step architecture/flowchart animations where full Manim choreography is overkill, prefer `d2 --animate-interval` (when `d2` is installed) for sub-second SVG/GIF/MP4 output.
3. **Proceed to `motion-qa-and-delivery`** to inspect extracted stills via `read_file` and verify stream specs via `ffprobe`.
