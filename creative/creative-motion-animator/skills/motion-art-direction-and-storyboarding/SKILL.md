---
name: motion-art-direction-and-storyboarding
description: >-
  Translates locked production_plan.json shots into frame-accurate 2D motion timing
  sheets, easing choreography, safe-zone layouts, and deterministic engine selection
  (HyperFrames vs. Manim [typst] vs. D2 vs. license-gated Remotion).
---

# Motion Art Direction & Engine Gate

Plans timing, visual hierarchy, choreography, and engine selection before writing any animation code.

Read [references/engine-selection-and-motion-craft.md](references/engine-selection-and-motion-craft.md) for the verified engine matrix, Remotion license gate, and motion craft standards.

## Procedure

1. **Consume upstream contracts:**
   - Read locked shot durations (`tc_in`, `tc_out`, `duration_s`) and `delivery_profile` from `production_plan.json` (and `assets/audio/words.json` when Audio-First is active).
   - Read brand colors, typography, and spacing from `assets/visuals/brand-kit.tokens.json` / `DESIGN.md` (applying global `antislop-ui` and `antislop-human` standards when no brand kit exists yet).
2. **Run the Static-First & Engine Selection Gate:**
   - **Static-First Check (`motion_budget`: `none` | `subtle` | `full`):** Under `polish_tier: "raw_lofi"`—or whenever a static plate or hard cut communicates more cleanly—set `motion_budget = none`, decline spinning up an animation project, and hand back to `creative-visual-designer` / `creative-video-editor`. Under `clean_simple`, cap motion to 1 primary moving object per beat with static backgrounds.
   - Default to **HyperFrames** (`hyperframes-motion-production`, Apache-2.0) for UI promos, kinetic typography, lower-thirds, SaaS demos, charts, and social overlays.
   - Select **Manim `[typst]`** (`manim-technical-explainers`, MIT) for math derivations, algorithms, graph/tree visualizations, or smooth Bézier vector morphs.
   - Only consider **Remotion** if the user explicitly requests React video code AND confirms eligibility under Remotion's `<= 3 employees` Free License (or paid Company License).
3. **Lock the frame-accurate beat sheet:**
   - Map every shot into concrete seconds/frames (`entrance`, `readable_hold >= 1.2s`, `emphasis_beat`, `exit`), explicit easing curves, and safe-zone coordinates before authoring code.
