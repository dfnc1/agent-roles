---
name: high-ctr-thumbnails-covers
description: >-
  Designs and renders 16:9 YouTube thumbnails (1920x1080, <2 MB) and 9:16 vertical
  covers (1080x1920, 4:5 crop-safe) with WCAG contrast verification and mandatory
  mobile-shelf legibility proof (320x180 and 168x94) inspected via read_file.
---

# High-CTR Thumbnails & Vertical Covers

Builds thumb-stopping 16:9 thumbnails and 9:16 covers verified at actual phone feed sizes before handoff.

Read [references/thumbnail-safe-zones.md](references/thumbnail-safe-zones.md) for exact duration-pill exclusion zones, 4:5 profile-grid crop alignment, and CTR hierarchy rules.

## Procedure

1. **Plan focal hierarchy first:**
   - Pick **1 focal visual** (product UI crop, clean diagram, or artwork from global `image-generator` subagent) + **2–4 bold headline words** (never repeat the full video title).
   - Pull exact colors and fonts from `assets/visuals/tokens/tokens.css` or `tokens.typ`.
2. **Render crisp master PNG into `assets/visuals/thumbnails/`:**
   - **Fast zero-browser path (editorial / geometric / typographic covers):** render directly via `typst compile --format png --ppi 144` or `satori` + `resvg`.
   - **Rich-CSS / photo-composited path:** render via Playwright/Chromium against an HTML/CSS layout with directional contrast scrims behind text.
3. **Run Mandatory Mobile-Legibility & Safe-Zone Proof:**
   ```bash
   VIS_CLI="$HOME/.gemini/config/plugins/creative-visual-designer/scripts/visual_qa_tool.py"
   [ -f "$VIS_CLI" ] || VIS_CLI="/home/dian/projects/Roles-Agent/creative/creative-visual-designer/scripts/visual_qa_tool.py"

   python3 -B "$VIS_CLI" mobile-proof assets/visuals/thumbnails/thumb_16x9.png \
     --profile youtube_16x9 \
     --out assets/visuals/thumbnails/thumb_16x9_proof.png \
     --json
   ```
4. **Inspect `thumb_16x9_proof.png` via `read_file`:**
   - Confirm file size `< 2 MB`, zero text colliding with the red duration-pill or social UI chrome bands, sharp readability at **`320x180`** and **`168x94`**, and computed WCAG contrast `>= 4.5:1` / `>= 3.0:1` (`visual_qa_tool.py contrast-check`). Iterate if cramped at phone scale.
