---
name: motion-qa-and-delivery
description: >-
  Verifies rendered 2D animations before handoff using HyperFrames lint/check,
  extracted keyframe PNG visual inspection via read_file, and ffprobe validation of
  duration, resolution, fps, codec, and VP9 alpha channels.
---

# Motion Visual QA & Delivery Handoff

Ensures every animation pass in `renders/motion/` is visually crisp, safe-zone compliant, and technically valid before handing off to `creative-video-editor` or `creative-director`.

## Procedure

1. **Extract at least 3 critical-timestamp stills** (opening settle, mid-action peak, closing hold):
   - For HyperFrames projects:
     ```bash
     hyperframes snapshot renders/motion/<project> --at 0.5,<mid>,<end-0.3> --out renders/motion/<project>/qa_stills
     ```
   - Or from any rendered MP4/WebM (Manim / HyperFrames):
     ```bash
     ffmpeg -y -hide_banner -loglevel error -threads 4 -i renders/motion/<clip>.mp4 \
       -vf "fps=1,scale=360:-2,tile=3x2:padding=4:margin=4:color=0x18181b" \
       -frames:v 1 renders/motion/<clip>_qa.png
     ```
2. **Inspect stills visually via `read_file`:**
   - Confirm zero clipped/overlapping text, zero tofu/missing-font glyphs, readable WCAG contrast (`antislop-human`), clean alignment inside safe zones, and no unintended black backgrounds on alpha exports.
3. **Verify technical stream metadata via `ffprobe`:**
   - Confirm exact width/height, CFR fps, duration matching `production_plan.json` (±0.10 s), and `pix_fmt` (`yuv420p` for opaque MP4, or `yuva420p` verified with `-c:v libvpx-vp9` before `-i` for transparent WebM overlays).
4. **Hand off cleanly** to `creative-video-editor` (listing exact file path, duration, fps, and whether alpha channel is present) and register any new fonts/assets in `production_plan.json`.
