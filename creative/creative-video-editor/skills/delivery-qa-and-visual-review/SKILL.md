---
name: delivery-qa-and-visual-review
description: >-
  Encodes final platform-ready MP4 masters (H.264 High, yuv420p, BT.709, faststart,
  zero edit lists) to out/, verifies streams and visual contact sheets locally, and
  hands off to creative-director for independent Release Gate sign-off.
---

# Delivery Encode & Visual Self-Check

Produces clean final MP4 deliverables in `out/` and verifies technical + visual integrity before handing back to `creative-director`.

## Procedure

1. **Encode final delivery master into `out/`** using the profile specs in `production_plan.json` (see `assembly-compositing-and-audio/references/ffmpeg-cpu-presets.md`):
   - H.264 High Profile (`libx264`), `yuv420p`, progressive CFR, explicit `-color_primaries bt709 -color_trc bt709 -colorspace bt709`, `-movflags +faststart`, `-use_editlist 0`, AAC-LC 48 kHz, `-threads 4`.
2. **Run local self-check BEFORE handoff:**
   - Run `ffmpeg-skill` `check` / `ffprobe` to confirm exact resolution, fps, codec, `pix_fmt`, BT.709 tags, duration, and A/V sync (`<= 0.10 s`).
   - Generate a contact sheet (`ffmpeg-skill` `look` or 3+ keyframe stills in `renders/edit/preview.png`) and inspect it with `read_file` to verify zero clipped subjects, missing overlays, or black frames.
3. **Hand off to `creative-director`:**
   - Report the exact output path (`out/<name>.mp4`), measured `ffprobe` summary, and any optional NLE timeline file (`renders/edit/<name>.fcpxml`/`.otio`).
   - Do **not** self-issue final Release Gate `PASS`—`creative-director` runs the independent `creative_gate_tool.py audit-delivery` + safe-zone contact-sheet gate.
