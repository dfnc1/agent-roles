---
name: vector-plates-overlays
description: >-
  Builds crisp resolution-independent SVG/PNG title cards, lower-thirds, callout
  badges, carousel slides, and transparent alpha overlays on CPU using Typst
  (#set page(fill: none)), Satori (CSS Grid/Flexbox), and resvg with zero browser overhead.
---

# Vector Plates & Transparent Overlays

Creates sharp, zero-browser vector plates and transparent alpha overlays ready for compositing in `creative-motion-animator` and `creative-video-editor`.

## Procedure

1. **Choose the cleanest zero-browser engine:**
   - **`typst` (`v0.15.1`, Apache-2.0 — default for plates, cards, lower-thirds, slides, math):**
     - Set `#set page(width: 1080pt, height: 320pt, margin: 0pt, fill: none)` to emit **true transparent RGBA PNG / SVG** overlays (remember: default `fill: auto` paints an opaque white background!).
     - Import `assets/visuals/tokens/tokens.typ` so palette and fonts match the brand kit identically.
     - Compile cleanly in milliseconds (pass `--root assets/visuals` whenever importing `../tokens/tokens.typ` across sibling folders):
       ```bash
       typst compile --root assets/visuals --format svg assets/visuals/plates/lower_third.typ assets/visuals/plates/lower_third.svg
       typst compile --root assets/visuals --format png --ppi 144 assets/visuals/plates/lower_third.typ assets/visuals/plates/lower_third.png
       ```
   - **`satori` (`v0.64.3`, Rust Taffy CSS Grid + Flexbox) + `resvg` (`v0.50.0`):**
     - Use for batch/templated data-driven social cards or HTML-like JSX plates without launching Chromium; rasterize any SVG deterministically with `resvg --width <px> input.svg output.png`.
2. **Verify alpha & visuals before handoff:**
   - Confirm alpha channel (`rgba` / `pal8`) via `ffprobe` when building transparent overlays.
   - Open the rendered PNG via `read_file` to verify alignment, padding, contrast (`antislop-human`), and zero text truncation.
