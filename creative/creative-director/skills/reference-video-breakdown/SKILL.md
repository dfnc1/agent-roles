---
name: reference-video-breakdown
description: >-
  Analyzes a user-supplied local reference video offline via creative_gate_tool.py to
  extract pacing, duration, loudness profile, technical specs, and a frame contact sheet
  as structural inspiration without copying copyrighted creative content.
---

# Reference Video Breakdown

Extracts objective structural measurements from a local reference clip when the user asks to match a pacing style, aspect ratio, or delivery feel.

## Safety & Copyright Invariant

- Extract **structural mechanics only** (cut rhythm, shot duration ranges, aspect ratio, loudness range, typography placement, visual density). Never copy copyrighted scripts, music, logos, or proprietary designs.
- Operate strictly read-only on the supplied reference clip; write only a temporary contact-sheet PNG to `renders/`.

## Procedure

1. Measure technical specs and signal profile using `creative_gate_tool.py`:
   ```bash
   GATE_CLI="$HOME/.gemini/config/plugins/creative-director/scripts/creative_gate_tool.py"
   [ -f "$GATE_CLI" ] || GATE_CLI="/home/dian/projects/Roles-Agent/creative/creative-director/scripts/creative_gate_tool.py"

   python3 -B "$GATE_CLI" audit-delivery <src/reference.mp4> --profile universal_9x16 --genre fast_social --json
   python3 -B "$GATE_CLI" contact-sheet <src/reference.mp4> --profile universal_9x16 --cols 4 --rows 3 --out renders/ref_breakdown.png
   ```
2. Inspect `renders/ref_breakdown.png` via `read_file` to note:
   - Hook structure in the first 3 seconds (text density, motion cue, focal framing)
   - Average visual change cadence (e.g., new visual beat every 2–4 s)
   - Safe-zone compliance and caption placement style
   - Loudness & dynamic energy (`integrated_lufs`, `lra_lu`, `true_peak_dbtp`)
3. Translate those structural patterns into original `copy_spine`, `shots[]`, and `decision_log[]` entries inside `production_plan.json` (`creative-brief-and-storyboard`).
