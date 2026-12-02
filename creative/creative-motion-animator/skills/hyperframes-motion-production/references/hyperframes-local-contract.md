# HyperFrames Local-First Composition Contract (`v0.10.8`, Apache-2.0)

Strictly local CLI workflow — zero telemetry (`hyperframes telemetry disable`), zero cloud uploads, zero HeyGen credit prompts.

## 1. Project Structure (`renders/motion/<project>/`)

```text
renders/motion/<project>/
  index.html          # Root composition with data-composition-id, data-start, data-duration, data-width, data-height
  assets/             # Local fonts (.ttf/.woff2), SVGs, PNG plates, audio tracks (no external CDN flakiness)
```

## 2. Deterministic Frame-Seek Contract

HyperFrames renders deterministically by seeking paused timelines frame-by-frame via Chrome's `BeginFrame` API:

- Declare root composition metadata on a container element:
  - `data-composition-id="main"`
  - `data-start="0"`
  - `data-duration="<seconds>"` (locked to `production_plan.json` / `words.json`)
  - `data-width="1080"` and `data-height="1920"` (or `1920`×`1080`)
- Register a paused GSAP timeline (or pure CSS `@keyframes` / WAAPI animation) onto `window.__timelines`:
  ```html
  <script>
    window.__timelines = window.__timelines || {};
    // Build a paused timeline or pure-JS frame updater keyed by composition id
  </script>
  ```
- **Pure CSS/SVG animations work zero-dependency offline** (no external CDN needed at render time!) when driven deterministically via CSS `@keyframes` + `animation-play-state` / `data-duration`, or bundle local GSAP/Anime.js into `assets/` so renders work 100% offline.
- Use installed local system fonts (`Liberation Sans`, `Ubuntu`, `DejaVu Sans`) or local `.ttf`/`.woff2` files in `assets/` via `@font-face` — never rely on unreachable web fonts during offline renders.

## 3. Verified Local CLI Commands

```bash
# One-time hygiene (disable anonymous usage telemetry)
hyperframes telemetry disable

# 1. Static lint & layout/contrast/overflow check
hyperframes lint renders/motion/<project>
hyperframes check renders/motion/<project> --json

# 2. Extract visual QA stills at critical timestamps (inspect with read_file!)
hyperframes snapshot renders/motion/<project> --at 0.5,2.5,4.5 --out renders/motion/<project>/qa_stills

# 3. Deterministic CPU render (cap workers at 4 on 8-core / 15 GB WSL)
# Standard H.264 MP4:
hyperframes render renders/motion/<project> \
  --output renders/motion/<project>.mp4 \
  --fps 30 \
  --workers 4

# Transparent overlay WebM (VP9 yuva420p) for compositing in creative-video-editor:
hyperframes render renders/motion/<project> \
  --output renders/motion/<project>.webm \
  --format webm \
  --fps 30 \
  --workers 4
```

*(If `hyperframes` ever fails to launch Chrome with `EACCES`, ensure execute permission on the cached `chrome-headless-shell` binary or run `hyperframes doctor`.)*
