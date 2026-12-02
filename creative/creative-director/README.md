# Creative Director (`creative-director`)

Coordinator and Delivery QA Gatekeeper plugin for the 6-role CPU-only Linux/WSL Creative Suite (`creative-director`, `creative-video-editor`, `creative-motion-animator`, `creative-audio-caption`, `creative-visual-designer`, and `creative-3d-artist`).

Strictly read-only on master media, key-free, zero extra MCP servers, pure Python 3 stdlib + local `ffmpeg`/`ffprobe` QA tooling.

## Contents

- **Declarative Agent** (`agents/creative-director.md`): `creative-director` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/creative-direction-hygiene.md`): `model_decision` rule enforcing the non-destructive folder contract, Audio-First lock, ITU-R BS.1770-5 / EBU R 128 loudness checks (`dualmono=true`), mandatory visual contact-sheet inspection before `PASS`, commercial asset licensing hygiene, and CPU-only boundaries.
- **Skills (4)**:
  - `creative-brief-and-storyboard` — Locks copy spine, 3-second hook, script, and validated `production_plan.json` (`references/production-plan-schema.md`).
  - `production-routing-and-handoffs` — Coordinates non-overlapping work orders across all 5 specialist roles (`references/creative-6-role-routing-map.md`).
  - `delivery-qa-release-gate` — Deterministic technical/loudness/defect/caption/license release gate + safe-zone contact sheet (`references/delivery-profiles.json`).
  - `reference-video-breakdown` — Objective structural/pacing analysis of local reference clips without copying copyrighted content.
- **Offline CLI** (`scripts/creative_gate_tool.py`): Pure Python 3 stdlib + local `ffmpeg`/`ffprobe` (`preflight`, `init-plan`, `validate-plan`, `audit-delivery`, `contact-sheet`, `check-captions`, `render-credits`).

## Offline CLI Usage (`scripts/creative_gate_tool.py`)

```bash
GATE_CLI="$HOME/.gemini/config/plugins/creative-director/scripts/creative_gate_tool.py"

python3 -B "$GATE_CLI" preflight --workdir . --json
python3 -B "$GATE_CLI" init-plan production_plan.json --title "Launch Promo" --profile universal_9x16
python3 -B "$GATE_CLI" validate-plan production_plan.json --json
python3 -B "$GATE_CLI" audit-delivery out/final.mp4 --profile universal_9x16 --genre explainer --plan production_plan.json --json
python3 -B "$GATE_CLI" contact-sheet out/final.mp4 --profile universal_9x16 --out renders/qa_contact_sheet.png
python3 -B "$GATE_CLI" check-captions assets/audio/captions.ass --profile universal_9x16 --json
python3 -B "$GATE_CLI" render-credits production_plan.json
```

## Example Invocations

```bash
agy --agent creative-director
```
