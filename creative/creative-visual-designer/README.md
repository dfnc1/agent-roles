# Creative Visual Designer (`creative-visual-designer`)

CPU-only Linux/WSL visual designer and static asset producer plugin combining **W3C DTCG 2025.10** design tokens (validated against `antislop` + WCAG 2.x), zero-browser **`typst` v0.15.1** (transparent vector plates), **`d2` v0.10.1** (bundled TALA layout, zero-browser PNG/SVG), **`resvg` v0.50.0**, **`satori`**, and Playwright + mobile-shelf legibility proof QA.

Strictly local-first, key-free, zero extra MCP servers, reusing global `antislop`, `antislop-ui`, `antislop-human`, and `image-generator`.

## Contents

- **Declarative Agent** (`agents/creative-visual-designer.md`): `creative-visual-designer` (`mainAgent: true`, `subagent: true`).
- **Rule** (`rules/visual-craft-hygiene.md`): `model_decision` rule enforcing `antislop` hard gates, computed WCAG contrast, mandatory `320x180`/`168x94` mobile-legibility proof inspection, zero-browser preference, and non-destructive `assets/visuals/` outputs.
- **Skills (4)**:
  - `brand-kit-design-tokens` — W3C DTCG 2025.10 `brand-kit.tokens.json`, `DESIGN.md`, WCAG validation, and multi-target CSS/Typst/D2/ASS exports (`references/dtcg-token-schema.md`).
  - `high-ctr-thumbnails-covers` — 16:9 YouTube thumbnails (`<2 MB`) & 9:16 covers with mobile-shelf legibility proof (`references/thumbnail-safe-zones.md`).
  - `vector-plates-overlays` — Transparent RGBA plates, lower-thirds, and title cards via `typst` (`#set page(fill: none)`) and `satori`+`resvg`.
  - `diagrams-charts-as-code` — `d2` v0.10.1 TALA diagrams and `matplotlib`+`resvg` charts with closed visual QA (`references/d2-visual-qa-guide.md`).
- **CLI Tool** (`scripts/visual_qa_tool.py`): `contrast-check`, `init-tokens`, `validate-tokens`, `export-tokens`, and `mobile-proof`.

## Example Invocations

```bash
agy --agent creative-visual-designer
```
