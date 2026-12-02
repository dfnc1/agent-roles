# Creative Motion Animator (`creative-motion-animator`)

CPU-only Linux/WSL 2D motion designer and programmatic animator plugin pairing local **HyperFrames CLI (`v0.10.8`, Apache-2.0, telemetry disabled)** and LaTeX-free **Manim Community (`manim[typst]==0.22.1`, MIT, native Python 3.14 via `uv`)**.

Strictly local-first, key-free, zero extra MCP servers, zero upstream telemetry beacons or HeyGen cloud upsells.

## Contents

- **Declarative Agent** (`agents/creative-motion-animator.md`): `creative-motion-animator` (`mainAgent: true`, `subagent: true`).
- **Rule** (`rules/motion-animator-hygiene.md`): `model_decision` rule enforcing non-destructive `renders/motion/` outputs, telemetry-free local CLI usage, CPU-safe CSS/SVG rendering (`--workers 4`), LaTeX-free Manim `[typst]`, explicit Remotion `<= 3 employees` Free License gating, and mandatory visual keyframe inspection.
- **Skills (4)**:
  - `motion-art-direction-and-storyboarding` — Beat-locked motion timing sheets, choreography rules, and engine selection gate (`references/engine-selection-and-motion-craft.md`).
  - `hyperframes-motion-production` — Local-first HTML/CSS/SVG + GSAP/Anime.js composition contract and MP4/WebM(alpha)/ProRes rendering (`references/hyperframes-local-contract.md`).
  - `manim-technical-explainers` — LaTeX-free Manim Community + Typst scenes for math/algorithms/graphs (`references/manim-typst-recipes.md`).
  - `motion-qa-and-delivery` — Mandatory `lint`/`check`, keyframe visual inspection via `read_file`, and `ffprobe` verification before handoff.

## Example Invocations

```bash
agy --agent creative-motion-animator
```
