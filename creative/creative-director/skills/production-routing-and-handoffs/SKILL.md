---
name: production-routing-and-handoffs
description: >-
  Orchestrates non-overlapping creative work orders across creative-audio-caption,
  creative-visual-designer, creative-motion-animator, creative-3d-artist, and
  creative-video-editor while enforcing Audio-First timing locks and non-destructive folders.
---

# Multi-Role Creative Routing & Handoffs

Decomposes an approved `production_plan.json` into clear, non-overlapping specialist handoffs so no role duplicates work or overwrites source files.

Read [references/creative-6-role-routing-map.md](references/creative-6-role-routing-map.md) for the shared folder contract, role ownership matrix, and standard Audio-First execution order.

## Procedure

### 1. Enforce the Shared Project Layout & Environment Preflight
Run preflight before dispatching specialist renders:
```bash
GATE_CLI="$HOME/.gemini/config/plugins/creative-director/scripts/creative_gate_tool.py"
[ -f "$GATE_CLI" ] || GATE_CLI="/home/dian/projects/Roles-Agent/creative/creative-director/scripts/creative_gate_tool.py"

python3 -B "$GATE_CLI" preflight --workdir <project-root> --json
```
- Confirm `src/` is strictly read-only and outputs write only to `assets/`, `renders/`, and `out/`.
- If `preflight` warns that `<project-root>` is on slow WSL `/mnt/<drive>/`, recommend moving active render scratch to native Linux ext4 (`/home/...`) to avoid 5–10x 9P I/O slowdown.

### 2. Dispatch Minimum Viable Role Subset in Dependency Order
Never fan out across all 5 specialists by default. Pick the **minimum viable role subset** matched to `polish_tier`:
- **Single-Role Fast-Path (`raw_lofi` or simple single-tool edits):** Skip `production_plan.json` ceremony and dispatch directly to the 1 owning specialist (e.g., `creative-video-editor` for a quick silence cut or `creative-visual-designer` for one plain plate/diagram).
- **Multi-Role Production:** For every specialist handoff, pass:
  - Exact shot IDs (`SH-*`) and output file paths under `assets/` or `renders/`
  - Active `polish_tier` (`raw_lofi` | `clean_simple` | `studio_polished`) and `excluded_elements[]` ceiling
  - Active `delivery_profile` (resolution, fps, safe zones, LUFS target)
  - Applicable `assets[]` license entries (requiring the specialist to log any new font/music/SFX/stock asset back into `production_plan.json`)
  - Strict CPU-only constraint (no GPU/CUDA pipelines or unapproved paid APIs)

Follow the **Audio-First Lock** when `workflow_mode == "audio_first"` (skipping any specialist not required by `shots[]` or `polish_tier`):
1. Dispatch `creative-audio-caption` (VO + `words.json`) and `creative-visual-designer` (brand kit + static plates/thumbnails) in parallel.
2. Lock actual shot durations in `production_plan.json` using real timestamps from `words.json` (never WPM guesses). Append a `decision_log` entry recording the locked master runtime.
3. Dispatch `creative-motion-animator` (and `creative-3d-artist` if 3D shots exist) against locked durations + brand tokens.
4. Dispatch `creative-video-editor` (assembly, compositing, reframing, optional `.fcpxml`/`.otio` handoff, final encode to `out/`) + `creative-audio-caption` (BGM ducking & two-pass loudness mastering).
5. Hold release until `delivery-qa-release-gate` passes.

### 3. Handle Mid-Run Changes Cleanly
When the user changes aspect ratio, script lines, voice, or music mid-project, append a superseding entry to `decision_log[]` keyed by `(category, subject)` and re-run `validate-plan` before re-dispatching only the affected downstream specialists.
