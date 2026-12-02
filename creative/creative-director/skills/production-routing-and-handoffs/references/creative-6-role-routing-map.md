# Creative Suite 6-Role Routing & Handoff Map

All 6 plugins live in `/home/dian/projects/Roles-Agent/creative/<role>/` and share one non-destructive project layout.

## Shared Non-Destructive Folder Contract

```text
<project-root>/
  src/                 # READ-ONLY original user footage, logos, raw recordings
  assets/
    audio/             # creative-audio-caption: VO tracks, words.json, .srt/.ass, mastered audio
    visuals/           # creative-visual-designer: brand-kit.tokens.json, DESIGN.md, thumbnails, SVG/PNG plates, diagrams
    3d/                # creative-3d-artist: .blend scenes, Eevee/Workbench renders, turntable passes
  renders/             # creative-motion-animator & creative-video-editor intermediate exports (MP4/WebM alpha/proxies)
  out/                 # Final delivery masters & platform exports (immutable once QA-approved)
  production_plan.json # Single source of truth owned by creative-director
  qa-report.json       # Deterministic QA audit output from creative_gate_tool.py
  CREDITS.txt          # Rendered attribution / cue sheet from creative_gate_tool.py render-credits
```

## Role Ownership Matrix (Zero Overlap)

| Role Plugin | Exclusive Ownership | Primary Outputs | Never Does |
|---|---|---|---|
| **`creative-director`** | Brief, script, storyboard JSON, multi-role routing, licensing ledger, Delivery QA Gate | `production_plan.json`, `qa-report.json`, `CREDITS.txt`, QA contact-sheet PNGs | Never cuts video, renders animations, synthesizes VO, masters audio, or paints final graphics |
| **`creative-audio-caption`** | Voiceover (ID/EN), STT word timestamps, `.srt`/`.ass` stylized captions, denoise, BGM ducking, EBU R 128 loudness mastering | `assets/audio/vo.wav`, `words.json`, `captions.ass/.srt`, `master_mix.wav` | Never edits video timelines or authors motion HTML/Manim |
| **`creative-visual-designer`** | Brand kit (`tokens.json` + `DESIGN.md`), 16:9 thumbnails & 9:16 covers, vector plates, transparent overlays, D2/matplotlib diagrams | `assets/visuals/brand-kit.tokens.json`, `thumbnails/*.png`, `plates/*.svg|.png`, `diagrams/*.svg|.png` | Never animates video frames or masters audio |
| **`creative-motion-animator`** | 2D programmatic animation (HyperFrames HTML/SVG/GSAP, Manim `[typst]`, optional Remotion/D2 animated), kinetic typography, UI promos, lower-thirds | `renders/motion/*.mp4`, `renders/motion/*.webm` (VP9 alpha), keyframe snapshots | Never edits multi-camera live footage or synthesizes TTS |
| **`creative-3d-artist`** | 3D scene modeling, product staging, materials, lighting, camera animation, lightweight Eevee/Workbench renders via Blender MCP | `assets/3d/*.blend`, `assets/3d/renders/*.png|.mp4` | Never runs heavy Cycles GPU farms, edits final NLE timelines, or masters audio |
| **`creative-video-editor`** | Footage ingest/probing/proxies, silence/filler rough cuts (`auto-editor`), compositing & reframing (`ffmpeg-skill`), NLE export (`.otio`/`.fcpxml`/`.edl`), final delivery encode | `renders/edit/*.mp4`, `out/*.mp4`, `renders/edit/*.fcpxml|.otio` | Never rewrites scripts, designs brand kits, or self-certifies final Delivery QA |

## Standard Audio-First Execution Order

1. **`creative-director` (Pre-Production):** Lock copy spine, `workflow_mode`, delivery profile, and initial `production_plan.json` -> `validate-plan`.
2. **Parallel Track A (`creative-audio-caption`) + Track B (`creative-visual-designer`):**
   - `creative-audio-caption` synthesizes VO + generates `words.json` (locking real scene durations!).
   - `creative-visual-designer` locks `brand-kit.tokens.json`, `DESIGN.md`, static plates, diagrams, and thumbnail/cover concepts.
3. **Timing Lock (`creative-director`):** Update `production_plan.json` shot `tc_in`/`tc_out` from `words.json` (eliminating WPM drift) and log any change in `decision_log`.
4. **Parallel Production (`creative-motion-animator` + optional `creative-3d-artist`):** Render animated scenes, lower-thirds, and 3D passes matched to exact locked shot durations + brand tokens.
5. **Assembly & Mastering (`creative-video-editor` + `creative-audio-caption`):** Assemble timeline, composite overlays/captions, mix & duck BGM to target LUFS/True Peak, encode final master to `out/` (+ optional NLE `.fcpxml`/`.otio`).
6. **Final Release Gate (`creative-director`):** Run `creative_gate_tool.py audit-delivery`, `check-captions`, `render-credits`, and `contact-sheet`; visually inspect contact-sheet PNG via `read_file`; emit `PASS` / `PASS_WITH_WARNINGS` / `FAIL` with specialist remediation tickets.
