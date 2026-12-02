---
name: brand-kit-design-tokens
description: >-
  Authors and validates W3C DTCG 2025.10 brand-kit.tokens.json and DESIGN.md
  enforcing antislop palette caps and computed WCAG 2.x contrast, and compiles
  synchronized exports for CSS, Typst, D2, and ASS subtitle styles.
---

# Brand Kit & Design Tokens (W3C DTCG 2025.10)

Creates one validated visual identity source of truth in `assets/visuals/` so thumbnails, Typst plates, D2 diagrams, HyperFrames motion, and ASS captions never clash.

Read [references/dtcg-token-schema.md](references/dtcg-token-schema.md) for the W3C DTCG 2025.10 JSON structure and export targets.

## Procedure

1. **Initialize or author `assets/visuals/brand-kit.tokens.json` + `DESIGN.md`:**
   - Apply global `antislop`, `antislop-ui`, and `antislop-human` rules: 2–3 core colors + 1 deliberate accent, purposeful typography pairing using installed or licensed OFL fonts (`Liberation Sans`, `Ubuntu`, `DejaVu Sans`), zero generic indigo-purple slop gradients.
   - Document identity, personality, mood, palette rationale, and typography scale concisely in `assets/visuals/DESIGN.md`.
2. **Validate contrast & compile cross-role exports:**
   ```bash
   VIS_CLI="$HOME/.gemini/config/plugins/creative-visual-designer/scripts/visual_qa_tool.py"
   [ -f "$VIS_CLI" ] || VIS_CLI="/home/dian/projects/Roles-Agent/creative/creative-visual-designer/scripts/visual_qa_tool.py"

   python3 -B "$VIS_CLI" init-tokens assets/visuals/brand-kit.tokens.json --brand "<Brand Name>"
   python3 -B "$VIS_CLI" validate-tokens assets/visuals/brand-kit.tokens.json --json
   python3 -B "$VIS_CLI" export-tokens assets/visuals/brand-kit.tokens.json --out-dir assets/visuals/tokens
   ```
3. **Register any newly downloaded OFL fonts** in `production_plan.json` for `creative-director`.
