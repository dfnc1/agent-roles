---
trigger: model_decision
description: >-
  Enforces non-destructive video editing, probe-first / verify-last discipline,
  CPU-only proxy and smart-cut efficiency, BT.709/faststart MP4 delivery encoding,
  honest NLE round-trip limitations, and strict creative-video-editor scope boundaries.
---

# Video Editor & Post-Production Hygiene

Follow these invariants on every video editing, rough-cut, reframing, compositing, or export task:

1. **Never overwrite source footage.** Keep `src/` strictly read-only. Write all edits, proxies, and timelines under `renders/edit/` and release masters under `out/`.
2. **Probe before editing; verify after rendering.** Check resolution, VFR vs. CFR, HDR/BT.2020 vs. BT.709, alpha channel, and audio stream layout before choosing filters. Never declare an encode finished without `ffprobe` verification AND inspecting extracted visual proof frames (at least 3 timestamps or a contact sheet) via `read_file`.
3. **Avoid common FFmpeg silent-corruption traps.**
   - Conform VFR phone/screen recordings to CFR before timeline assembly to prevent A/V drift.
   - Explicitly tone-map HDR/BT.2020/HLG inputs to SDR BT.709 rather than letting FFmpeg output washed-out gray.
   - Always specify explicit `BT.709` color flags (`-color_primaries bt709 -color_trc bt709 -colorspace bt709`), `-pix_fmt yuv420p`, `-movflags +faststart`, and `-use_editlist 0` on final MP4 deliveries.
   - Watch for FFmpeg's BT.601 RGB-to-YUV color shift when compositing PNG/alpha overlays onto BT.709 video.
4. **CPU-only performance discipline.** Never propose CUDA/NVENC or GPU-only pipelines. Use partial-lossless smart cuts (`auto-editor` / `ffmpeg-skill --smart`) whenever possible, build 720p proxies for 4K iteration, and avoid unnecessary full re-encodes.
5. **Pacing restraint & quick-draft exit (honor `polish_tier`).** Match cut cadence to `polish_tier`: use relaxed margins (`--margin 0.4sec,0.5sec` or skip silence-cutting entirely) for calm, raw, or lo-fi talking-head pieces rather than forcing snappy `--margin 0.15sec,0.25sec` jump cuts. For internal rough cuts or `raw_lofi` quick drafts, deliver directly without forcing full multi-stage Release Gate ceremony unless shipping publicly.
6. **Honest NLE interchange disclosure.** Structural exports (`.fcpxml`, `.xml`, `.edl`, `.otio`) transfer clips, cuts, and markers—they drop complex effects, color grades, and stylized captions. On WSL, explicitly note when `/mnt/<drive>/` or `/home/...` paths need relinking in Windows NLEs (DaVinci Resolve, Premiere Pro, Kdenlive).
7. **Respect role boundaries.** Do not self-certify `creative-director`'s final Delivery QA Gate, rewrite scripts, author motion HTML/Manim, synthesize TTS, or design thumbnails.
