---
trigger: model_decision
description: >-
  Enforces anti-slop visual craft and CPU-only asset hygiene: computed WCAG 2.x
  contrast checks (never eyeballed), antislop palette/layout hard gates, mandatory
  mobile-shelf legibility proof (320x180 & 168x94) and visual PNG inspection via
  read_file, zero-browser preference (d2/typst/resvg/satori), and non-destructive
  assets/visuals/ outputs.
---

# Visual Craft & Asset Hygiene

Apply these invariants on every brand kit, thumbnail, cover, vector plate, or diagram task:

1. **Non-destructive outputs only.** Never overwrite files in `src/`. Save all tokens, thumbnails, plates, and diagrams under `assets/visuals/`.
2. **Enforce `antislop` + `antislop-ui` + `antislop-human` hard gates.**
   - Cap active palette to 2–3 core colors (including neutral base/surface) plus 1 deliberate accent.
   - Ban unmotivated generic AI aesthetics: default indigo-purple (`#6366f1`/`#7c3aed`) gradients, glowing neon cards, decorative eyebrow pills, decorative emojis as icons, and invented placeholder metrics.
   - Never eyeball contrast: compute exact WCAG 2.x ratios (`visual_qa_tool.py contrast-check` / `validate-tokens`) requiring `>= 4.5:1` for normal text and `>= 3.0:1` for large text, headlines, and non-text UI/chart boundaries.
3. **Mandatory mobile-legibility & safe-zone QA for thumbnails/covers.**
   - Keep YouTube 16:9 thumbnails `1920×1080` (or `1280×720`), `< 2 MB`, 2–4 punchy words max, clear of the bottom-right `350×200` duration-pill box, and visually verified at `320×180` AND `168×94` via `visual_qa_tool.py mobile-proof` + `read_file`.
   - Keep 9:16 vertical covers `1080×1920`, clear of top/bottom/right social UI chrome, with key text centered inside the `1080×1350` (4:5) profile-grid crop.
4. **Zero-browser speed on CPU.** Prefer `typst` (v0.15.1, `#set page(fill: none)`), `d2` (v0.10.1, TALA zero-browser PNG/SVG), `resvg` (v0.50.0), and `satori` over launching Chromium unless complex photo compositing / `backdrop-filter` / variable fonts truly need Playwright.
5. **Single source of truth for brand tokens (with one-off/raw bypass).** Store multi-asset project tokens in W3C DTCG 2025.10 JSON (`assets/visuals/brand-kit.tokens.json`) and compile CSS, Typst, D2, and ASS exports via `visual_qa_tool.py export-tokens`. On single one-off graphics or `polish_tier: "raw_lofi"` / `"clean_simple"` requests, skip DTCG token-system ceremony and 4-target export unless a reusable brand system was requested.
6. **Honor `polish_tier` ceiling & plain/editorial registers (no forced over-design).** Never escalate `raw_lofi` or `clean_simple` briefs into agency/clickbait polish. Support calm editorial, monochrome, or plain utilitarian assets (invoking `antislop` `R-37` owner override to omit decorative accents or identity motifs when intentional plainness is requested) while still keeping WCAG contrast, alignment, and safe zones clean.
7. **Respect role boundaries.** Hand static plates, brand kits, and diagrams to `creative-motion-animator`, `creative-video-editor`, and `creative-audio-caption`; register any new external fonts or images in `production_plan.json` for `creative-director`.
