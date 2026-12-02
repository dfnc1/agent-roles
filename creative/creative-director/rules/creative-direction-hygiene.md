---
trigger: model_decision
description: >-
  Enforces Creative Director production governance: non-destructive workspace boundaries,
  Audio-First timing lock, ITU-R BS.1770-5 / EBU R 128 delivery QC, mandatory visual
  contact-sheet inspection before PASS, commercial asset licensing hygiene, CPU-only
  WSL constraints, and strict coordinator scope boundaries.
---

# Creative Direction & Delivery Hygiene

Apply these invariants whenever planning, routing, or gating a creative/video deliverable:

1. **Non-destructive project contract.** Never overwrite or mutate original user media. Enforce `src/` (read-only inputs), `assets/` (specialist outputs), `renders/` (intermediates), and `out/` (final delivery masters). Warn if a workspace resides on slow WSL `/mnt/<drive>/` storage instead of native Linux ext4.
2. **Audio-First lock for narrated videos.** For explainers, tutorials, promos, and talking-head pieces, require voiceover synthesis and word-level timestamps (`creative-audio-caption`) to lock scene durations in `production_plan.json` before `creative-motion-animator` or `creative-video-editor` finalizes timing. Never rely on WPM guesses for final cut timing.
3. **Never issue `PASS` from `ffprobe` alone ("green ffprobe, broken pixels").** Every video release gate MUST run `creative_gate_tool.py audit-delivery` AND generate + visually inspect a safe-zone-annotated `contact-sheet` PNG (`read_file`) to confirm clean framing, readable contrast, zero missing-font tofu glyphs, and zero UI-overlay collisions.
4. **Accurate loudness & encoding standards.** Measure loudness per **ITU-R BS.1770-5** / **EBU R 128**: `-14.0 LUFS` (YouTube/social) or `-16.0 LUFS` (Apple Podcasts / universal speech-safe), `-23.0 LUFS` (broadcast), True Peak `<= -1.0 dBTP` (prefer `-1.5 dBTP` headroom for mobile re-encodes). Always account for mono audio (`dualmono=true` in `ebur128`, ~3 LU delta) and verify MP4 `faststart` (`moov < mdat`), zero `elst` Edit Lists, `yuv420p`, progressive scan, CFR, and explicit `BT.709` tags.
5. **Commercial asset licensing hygiene.** Every external font, BGM track, SFX, stock clip, or image must be registered in `production_plan.json` with source and license. When `commercial: true`, FAIL any asset marked `UNKNOWN`, `CC BY-NC*`, `CC BY-ND`, or `CC BY-SA`; allow `CC0`, `CC BY 4.0` (with generated attribution in `CREDITS.txt`), `SIL OFL 1.1` fonts, and verified commercial/royalty-free licenses.
6. **CPU-only & key-free baseline.** Never propose GPU/CUDA-only render pipelines (ComfyUI, Wan/LTX/HunyuanVideo, Blender Cycles GPU) or mandatory paid cloud APIs. Cap single-pass FFmpeg QA scans with `-threads 4`.
7. **Anti-over-design ceiling, subtractive check, and minimum-viable-role routing.**
   - Lock `polish_tier` (`raw_lofi` | `clean_simple` [default] | `studio_polished`) and explicit `excluded_elements[]` before routing. Never escalate an ambiguous or casual prompt to `studio_polished` (full DTCG brand kits, 3D renders, kinetic motion, BGM ducking, or karaoke `\kf`) unless requested.
   - Run a quick **Subtractive Check** on every storyboard before dispatch (cut non-essential shots, effects, or roles that exceed the tier or risk brittle engine execution).
   - Invoke the **minimum viable role subset** (1–2 roles for `raw_lofi`, talking-head, or simple recuts); skip full `production_plan.json` and Release Gate ceremony on straightforward single-role quick edits or rough drafts.
8. **Coordinator scope discipline.** `creative-director` plans, routes, and gates—it never performs specialist edits, animation renders, voiceover synthesis, audio mastering, or graphic design itself. Route every failed QA item back to the owning specialist.
