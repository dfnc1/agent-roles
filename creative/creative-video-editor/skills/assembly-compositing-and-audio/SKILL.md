---
name: assembly-compositing-and-audio
description: >-
  Assembles video timelines, composites B-roll and alpha motion overlays, reframes
  16:9/9:16/1:1 aspect ratios within safe zones, tone-maps HDR to BT.709, and muxes
  mastered audio and captions via ffmpeg-skill MCP with a guarded FFmpeg escape hatch.
---

# Assembly, Compositing & Reframing

Builds clean, deterministic video assemblies from locked `production_plan.json` shots, motion-graphics passes (`renders/motion/`), 3D passes (`assets/3d/`), visual plates (`assets/visuals/`), and mastered audio/captions (`assets/audio/`).

Read [references/ffmpeg-cpu-presets.md](references/ffmpeg-cpu-presets.md) for verified CPU encoding flags, VP9 alpha decoding (`-c:v libvpx-vp9`), BT.709 overlay preservation, and 16:9→9:16 reframe recipes.

## Procedure

1. **Prefer one direct `ffmpeg-skill` MCP call per standard edit:**
   - Trim/cut (`--smart` partial-lossless when codec/GOP permits), join/concat, speed ramp, overlay/PiP/lower-third compositing, 16:9↔9:16↔1:1 reframing, HDR→SDR BT.709 conversion, and audio/caption muxing.
   - Respect the active `delivery_profile` safe zones (`universal_9x16`: keep critical text/UI inside `x: 120..888, y: 300..1248` at 1080×1920).
2. **Decode alpha motion overlays properly:**
   - When compositing transparent VP9 WebM overlays from `creative-motion-animator`, ensure the input decoder explicitly uses `libvpx-vp9` so the alpha channel (`yuva420p`) is preserved rather than flattened to black.
3. **Use raw `ffmpeg` ONLY as a guarded escape hatch:**
   - When a requested editorial primitive (such as a custom multi-track J-cut / L-cut audio overlap) is unavailable in `ffmpeg-skill`, construct an explicit, list-escaped FFmpeg filtergraph targeting `renders/edit/` (never `src/`), cap `-threads 4`, preserve BT.709 colorimetry, and immediately verify with `ffprobe` + visual frames.
4. **Keep loudness & caption authoring in `creative-audio-caption`:**
   - Mux the mastered audio and styled `.ass`/`.srt` files supplied by `creative-audio-caption` rather than rewriting caption timings or guessing loudness filters.
