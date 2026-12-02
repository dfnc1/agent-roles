---
name: styled-captions-srt-ass
description: >-
  Generates readable .srt/.vtt subtitles and stylized karaoke word-highlight .ass
  captions from words.json with WCAG contrast, PlayRes safe-zone margins (9:16/16:9/1:1),
  reading-speed QC, and FFmpeg libass visual proof verification.
---

# Styled Captions & Karaoke Subtitles (`.srt` / `.ass`)

Converts `assets/audio/words.json` into broadcast-clean `.srt` and high-impact word-highlight karaoke `.ass` captions aligned with the active delivery profile and brand kit colors.

Read [references/ass-safe-zone-styles.md](references/ass-safe-zone-styles.md) for exact `PlayResX/Y`, `MarginL/R/V` safe-zone values, and ASS `&HAABBGGRR` BGR color formatting.

## Procedure

### 1. Generate `.srt` + Stylized Karaoke `.ass`
```bash
AUDIO_CLI="$HOME/.gemini/config/plugins/creative-audio-caption/scripts/audio_caption_tool.py"
[ -f "$AUDIO_CLI" ] || AUDIO_CLI="/home/dian/projects/Roles-Agent/creative/creative-audio-caption/scripts/audio_caption_tool.py"

python3 -B "$AUDIO_CLI" build-captions assets/audio/words.json \
  --profile universal_9x16 \
  --out-srt assets/audio/captions.srt \
  --out-ass assets/audio/captions.ass \
  --highlight-bgr "&H00F8BD38" \
  --json
```
- Groups words into punchy, balanced phrases (`<= 2 lines`, `<= 24–28 chars/line` on 9:16, `<= 42 chars/line` on 16:9, `<= 20 CPS`).
- Uses `\kf` word-fill highlight cues so the spoken word pops cleanly while remaining legible inside the `universal_9x16` safe core (`MarginV=690`, `MarginL=130`, `MarginR=200`).
- When advanced custom subtitle transforms are needed, use `uv run --no-project --with "pysubs2==1.9.1"`.

### 2. Validate & Visual Burn-In Check
- Cross-check timing, overlaps, line lengths, and reading speed with `creative-director`'s `creative_gate_tool.py check-captions`.
- When previewing burned-in captions with `ffmpeg -vf "ass=assets/audio/captions.ass"`, extract a single still PNG to `renders/` and inspect via `read_file` to verify zero tofu glyphs, zero overflow outside safe zones, and readable contrast over background video.
