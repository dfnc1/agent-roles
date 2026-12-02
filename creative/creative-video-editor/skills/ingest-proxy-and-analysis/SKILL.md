---
name: ingest-proxy-and-analysis
description: >-
  Probes incoming video footage for resolution, VFR/CFR, HDR/BT.709 color tags,
  alpha channels, and audio layout via ffmpeg-skill, generates lightweight 720p CPU
  proxies for 4K sources, and runs local scene/beat detection or rough transcription.
---

# Ingest, Proxy & Media Analysis

Inspects source clips in `src/` before editing so VFR drift, HDR washout, and 4K CPU bottlenecks are caught up front.

## Procedure

1. **Probe every source file first** via the `ffmpeg-skill` MCP probe tool (or `ffprobe -v error -print_format json -show_format -show_streams <src>`):
   - Record resolution, aspect ratio, codec, `pix_fmt`, `color_primaries`/`color_transfer`/`color_space` (flag HDR/HLG/Dolby Vision needing BT.709 tone-mapping), `r_frame_rate` vs. `avg_frame_rate` (flag VFR drift > 0.5%), duration, and audio channels/sample rate.
2. **Generate 720p CPU proxies for 4K or heavy long-GOP footage** into `renders/edit/proxies/` (never touching `src/`):
   - Use `ffmpeg-skill` proxy workflow or `-vf scale=-2:720 -c:v libx264 -preset ultrafast -crf 24` so visual iterations stay fast on 8 CPU cores; render final cuts from original `src/` once approved.
3. **Optional deterministic timing cues (only when requested by the edit):**
   - **Scene & beat timestamps**: use `ffmpeg-skill` scene/beat detection (`scenes --beats`) for music-driven cut grids.
   - **Rough speech transcript for word/filler cutting**: run local `auto-editor whisper` (`whisper.cpp` / Parakeet GGUF on CPU) when doing talking-head editorial cuts; defer final polished captions and SRT/ASS styling to `creative-audio-caption`.
