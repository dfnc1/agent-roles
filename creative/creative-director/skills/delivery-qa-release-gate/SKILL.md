---
name: delivery-qa-release-gate
description: >-
  Runs the deterministic final release gate on video and audio masters using
  creative_gate_tool.py (ffprobe, MP4 faststart/elst atoms, single-pass ITU-R BS.1770-5
  loudness and defect scan, caption QC, license check, and safe-zone contact-sheet review).
---

# Delivery QA Release Gate

Verifies that a candidate release master in `out/` meets technical platform specs, loudness targets, visual safe-zone craft, caption readability, and commercial licensing requirements before shipping.

Read [references/delivery-profiles.json](references/delivery-profiles.json) for exact platform specs, ITU-R BS.1770-5 / EBU R 128 loudness targets, and official vs. empirical safe-zone margins.

## Mandatory Release Gate Procedure

### 1. Run Deterministic Technical, Signal & Plan Audit
```bash
GATE_CLI="$HOME/.gemini/config/plugins/creative-director/scripts/creative_gate_tool.py"
[ -f "$GATE_CLI" ] || GATE_CLI="/home/dian/projects/Roles-Agent/creative/creative-director/scripts/creative_gate_tool.py"

python3 -B "$GATE_CLI" audit-delivery <out/master.mp4> \
  --profile universal_9x16 \
  --genre explainer \
  --plan production_plan.json \
  --json > qa-report.json
```
Verify all automated checks:
- **Container & Atoms**: `.mp4` `faststart` (`moov` before `mdat`), zero `elst` Edit Lists on YouTube profiles.
- **Video Stream**: H.264 High Profile, `yuv420p`, progressive scan, explicit `BT.709` color tags (`primaries`, `trc`, `space`), CFR drift `<= 0.5%`, A/V duration delta `<= 0.10 s`, start offset `<= 0.045 s`, GOP interval sanity.
- **Audio & Loudness (ITU-R BS.1770-5 / EBU R 128)**: 48 kHz AAC-LC, integrated loudness within profile tolerance (`-14.0 LUFS` YouTube/social, `-16.0 LUFS` Apple Podcasts/speech-safe), True Peak `<= -1.0 dBTP`, automatic `dualmono=true` correction when mono, and no mono lossless WAV/FLAC on `podcast_audio`.
- **Single-Pass Defects**: decode errors, head/tail black frames (`blackdetect`), accidental freezes (`freezedetect`, genre-aware for `explainer` vs `fast_social`), and dead air (`silencedetect`).

### 2. Audit Captions & Compile Credits (When Present)
```bash
python3 -B "$GATE_CLI" check-captions assets/audio/captions.ass --profile universal_9x16 --json
python3 -B "$GATE_CLI" render-credits production_plan.json > CREDITS.txt
```

### 3. Generate & Visually Inspect Safe-Zone Contact Sheet (MANDATORY)
Never pass a video purely from `ffprobe` metrics ("green ffprobe, broken pixels"):
```bash
python3 -B "$GATE_CLI" contact-sheet <out/master.mp4> \
  --profile universal_9x16 \
  --out renders/qa_contact_sheet.png
```
Open `renders/qa_contact_sheet.png` with `read_file` and inspect every tile for:
- Text, captions, or key UI clipped by red platform danger bands (`universal_9x16` top/bottom/right UI chrome)
- Broken typography, missing-font tofu boxes, overlapping overlays, or low contrast (`antislop-human`)
- Washed-out HDR→SDR colors or unintended black/blank transition frames

### 4. Issue Gate Verdict & Specialist Remediation Tickets
- **`PASS`**: Zero `FAIL` checks in `qa-report.json`, zero license violations, and visual contact-sheet inspection confirmed clean.
- **`PASS_WITH_WARNINGS`**: Zero `FAIL` checks; document warnings explicitly for user sign-off.
- **`FAIL`**: Do NOT fix media yourself. Emit a concise remediation ticket naming the exact failing check, measured value vs. threshold, and owning specialist (`creative-audio-caption`, `creative-motion-animator`, `creative-visual-designer`, `creative-3d-artist`, or `creative-video-editor`).
