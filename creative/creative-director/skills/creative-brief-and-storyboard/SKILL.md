---
name: creative-brief-and-storyboard
description: >-
  Turns a user concept into a tight creative brief, Audio-First script with 3-second hook,
  asset licensing ledger, and machine-validated production_plan.json storyboard using
  creative_gate_tool.py.
---

# Creative Brief, Script & Storyboard

Establishes the single source of truth (`production_plan.json`) before any specialist renders frames, cuts footage, or synthesizes audio.

Read [references/production-plan-schema.md](references/production-plan-schema.md) for the exact JSON schema, shot-list fields, and commercial license rules.

## Procedure

### 1. Lock the Creative Brief & Copy Spine
1. Reuse global `antislop-copywriting` principles: ban generic AI marketing hype, hollow hooks, and filler openings.
2. Lock the 4-line **Copy Spine** before writing scenes:
   - **Viewer**: exact audience and pain point.
   - **Promise**: concrete outcome delivered by the end of the piece.
   - **Mechanism**: how it works (proof/demo/step, not slogans).
   - **Next Step**: one clear CTA.
3. Choose the **Polish Tier (Hard Ceiling)** and **Anti-Brief (`excluded_elements[]`)**:
   - `raw_lofi`: authentic UGC/natural/draft aesthetic (hard cuts, native/plain `.srt`, no 3D/kinetic motion/BGM/DTCG brand kit).
   - `clean_simple` *(default)*: crisp, docs-first/editorial clarity (solid palette, static or minimal motion, restrained audio).
   - `studio_polished` *(opt-in only)*: full commercial staging (DTCG tokens, choreographed motion, 3-point EEVEE 3D, BGM ducking, stylized captions).
   - Replace vague style adjectives (`modern`, `sleek`, `cinematic`) with concrete positive anchors + explicit `excluded_elements[]` ("what NOT to add").
4. Choose the **Workflow Mode**:
   - `audio_first` *(default for narrated explainers, tutorials, promos, talking-head)*: script -> VO + word timestamps (`creative-audio-caption`) -> lock shot durations -> motion/edit.
   - `visual_first` *(only for silent loops, BPM-locked music montages, or raw footage recuts)*.
5. Pick a versioned `delivery_profile` (`youtube_16x9`, `universal_9x16`, `reels_9x16`, `tiktok_9x16`, `shorts_9x16`, `square_1x1`, `podcast_audio`). Default to `universal_9x16` whenever shipping simultaneously to Shorts, Reels, and TikTok.

### 2. Draft the Script, Shot List & Subtractive Trim (`production_plan.json`)
1. Write a hook that earns attention in the **first 3 seconds** (clear visual + spoken premise—no long logo intro).
2. Break the script into numbered shots (`SH-01`, `SH-02`, ...), assigning each shot to one `owner_role` (`creative-video-editor`, `creative-motion-animator`, `creative-audio-caption`, `creative-visual-designer`, or `creative-3d-artist`), target `tc_in`/`tc_out`/`duration_s`, `visual_action`, `on_screen_text`, `vo_text`, and `sfx_music_cue`.
3. **Run a mandatory Subtractive Pass (cuts only, zero additions):** Before validating or routing, cut or simplify ~30% of non-essential effects, decorative transitions, extra text, or unneeded specialist roles that exceed `polish_tier` or push downstream engines past their clean native strengths.
4. Register every external font, BGM track, SFX, stock clip, or image in `assets[]` with its exact `source_url`, `license`, and required `attribution`. Never leave commercial deliverables with `UNKNOWN`, `CC-BY-NC*`, `CC-BY-ND`, or `CC-BY-SA` assets.
5. Record major scope or creative choices in the append-only `decision_log[]`.

### 3. Validate Programmatically
```bash
GATE_CLI="$HOME/.gemini/config/plugins/creative-director/scripts/creative_gate_tool.py"
[ -f "$GATE_CLI" ] || GATE_CLI="/home/dian/projects/Roles-Agent/creative/creative-director/scripts/creative_gate_tool.py"

python3 -B "$GATE_CLI" init-plan production_plan.json --title "<Project Title>" --profile universal_9x16 --polish-tier clean_simple
python3 -B "$GATE_CLI" validate-plan production_plan.json --json
```
Resolve every validation error before routing to specialists.
