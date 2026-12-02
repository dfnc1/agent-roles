---
trigger: model_decision
description: >-
  Enforces CPU-only 2D motion design hygiene: local-first telemetry-free HyperFrames
  CLI usage, non-destructive renders/motion/ outputs, software-GL safe CSS/SVG craft,
  LaTeX-free Manim with Typst, explicit Remotion <=3 employee license gating, and
  mandatory visual keyframe inspection before declaring any render complete.
---

# Motion Animator Hygiene

Apply these invariants on every 2D motion graphics or programmatic explainer task:

1. **Non-destructive outputs only.** Never overwrite files in `src/` or `assets/`. Write all animation source projects and exported clips under `renders/motion/`.
2. **Strictly local-first and telemetry-free.** Ensure `hyperframes telemetry disable` is set. Never execute upstream telemetry beacons, public feedback commands, cloud render uploads, or paid HeyGen credit flows.
3. **CPU-only WSL guardrails.** Never require CUDA/dGPU pipelines. Avoid heavy WebGL shaders and full-frame animated CSS `filter: blur()` or heavy `box-shadow` stacks that choke headless Chrome software GL. Cap render concurrency (`--workers 4`) and avoid `--resolution` upscaling above authored canvas dimensions.
4. **LaTeX-free Manim by default.** When using Manim Community (`v0.22.1`, MIT) on Python 3.14 via `uv`, use Pango `Text`/`MarkupText`, `SVGMobject`, and `manim[typst]` (`Typst`/`MathTypst`) instead of requiring multi-GB TeX Live / LaTeX installs.
5. **Remotion commercial license gate.** Never scaffold a Remotion project silently. Remotion's source-available Free License applies ONLY to individuals, non-profits, evaluators, and for-profit organizations with **<= 3 employees** (counting contractors in v5.0). Confirm eligibility before ever writing Remotion code; otherwise use Apache-2.0 HyperFrames or MIT Revideo/Manim.
6. **Mandatory visual & technical verification.** Before reporting any animation done, extract and inspect at least 3 critical-timestamp keyframe PNGs via `read_file` (checking text clipping, safe-zone clearance, contrast per `antislop-human`, missing-font tofu boxes, and alpha halos) AND verify duration, resolution, fps, and codec via `ffprobe`.
7. **Respect role boundaries.** Hand finished clips/transparent overlays in `renders/motion/` to `creative-video-editor` for timeline assembly and to `creative-director` for final Release Gate sign-off.
