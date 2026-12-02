---
name: diagrams-charts-as-code
description: >-
  Creates clean, brand-themed architecture, workflow, sequence, and ER diagrams
  via D2 v0.10+ (bundled TALA layout, zero-browser PNG/SVG) and real-data charts
  via matplotlib + resvg, verified with a closed PNG visual-QA loop.
---

# Diagrams & Data Charts as Code

Produces crisp, publication-grade technical diagrams and quantitative charts directly from version-controlled source code without browser overhead.

Read [references/d2-visual-qa-guide.md](references/d2-visual-qa-guide.md) for D2 TALA/ELK layout choices, dark/light theme overrides, and chart craft standards.

## Procedure

1. **Technical & Architecture Diagrams (`d2` v0.10.1, zero browser):**
   - Set `direction: right` for 16:9 widescreen frames or `direction: down` for 9:16 vertical video frames.
   - Apply brand colors from `assets/visuals/tokens/tokens.d2` and keep each diagram focused (`<= 7–12` primary nodes per frame).
   - Render SVG and PNG directly:
     ```bash
     d2 --layout=tala --pad=40 assets/visuals/diagrams/arch.d2 assets/visuals/diagrams/arch.svg
     d2 --layout=tala --pad=40 assets/visuals/diagrams/arch.d2 assets/visuals/diagrams/arch.png
     ```
2. **Quantitative Data Charts (`matplotlib` -> SVG -> `resvg` PNG):**
   - Never invent or fabricate statistics (`antislop-ui`). Use real user-supplied data, write a question-driven chart title, label key values directly, and maintain `>= 3:1` contrast between adjacent series.
   - Export SVG from `matplotlib` and rasterize at exact target width via `resvg --width 1920 chart.svg chart.png`.
3. **Closed Visual-QA Loop (MANDATORY):**
   - Open every rendered PNG via `read_file` and verify zero overlapping labels, zero clipped node text, clear visual hierarchy, and comfortable safe-zone margins for the target video aspect ratio. Iterate the `.d2` / Python source until clean.
