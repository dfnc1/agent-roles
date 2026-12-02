---
name: voiceover-synthesis-id-en
description: >-
  Synthesizes natural Indonesian and English voiceovers on CPU with word-level
  timestamps (words.json) using edge-tts (WordBoundary) primary and sherpa-onnx
  Supertonic-3 offline fallback, enforcing Indonesian text normalization and commercial
  TTS license safety.
---

# Bilingual Voiceover Synthesis (`id-ID` & `en-US/GB`)

Generates clean voiceover tracks (`assets/audio/vo.wav`) paired with word-level timestamps (`assets/audio/words.json`) so `creative-director` can lock the Audio-First master clock before motion animation and editing.

Read [references/tts-id-en-guide.md](references/tts-id-en-guide.md) for Indonesian text normalization rules, exact voice IDs, and commercial license boundaries (including why Piper `id_ID-news_tts-medium` is NOT cleared for commercial deliveries).

## Procedure

### 1. Normalize Script for Speech Pronunciation
- Keep display spelling intact for captions, while normalizing spoken text for numbers, currencies (`Rp 50.000` -> `lima puluh ribu rupiah`), abbreviations (`yg` -> `yang`, `dgn` -> `dengan`), and English loanwords.

### 2. Synthesize Voiceover + Word Timestamps (`edge-tts==7.4.2`, Online Primary)
Use the bundled CLI (runs pinned `edge-tts==7.4.2` via `uv run`, automatically enforcing `boundary="WordBoundary"` and retry logic):

```bash
AUDIO_CLI="$HOME/.gemini/config/plugins/creative-audio-caption/scripts/audio_caption_tool.py"
[ -f "$AUDIO_CLI" ] || AUDIO_CLI="/home/dian/projects/Roles-Agent/creative/creative-audio-caption/scripts/audio_caption_tool.py"

uv run --no-project --with "edge-tts==7.4.2" python3 -B "$AUDIO_CLI" tts-edge \
  --text-file assets/audio/script_spoken.txt \
  --voice id-ID-GadisNeural \
  --rate "+0%" \
  --out-audio assets/audio/vo.wav \
  --out-words assets/audio/words.json
```

Recommended voices:
- **Indonesian:** `id-ID-GadisNeural` (female, natural explainer), `id-ID-ArdiNeural` (male)
- **English:** `en-US-AvaNeural`, `en-US-AndrewNeural`, `en-GB-SoniaNeural`

### 3. Offline CPU Fallback (Zero Internet / Rate-Limit Resilience)
- **Offline ID + EN (commercial-capable OpenRAIL-M):** run `sherpa-onnx==2.0.3` (`cp314` native) with **Supertonic 3** INT8 ONNX (`lang="id"` or `lang="en"`, 10 speakers), then run `stt-word-alignment` to emit `words.json`.
- **Offline EN-only (Apache-2.0):** `uv run --python 3.12 --with "kokoro-onnx==0.6.1" ...` (remember: zero Indonesian voices).
- **Never clear Piper `id_ID-news_tts-medium` for commercial release.**

### 4. Handoff for Audio-First Lock
Report exact `vo.wav` duration (`ffprobe`) and `assets/audio/words.json` back to `creative-director` so `production_plan.json` shot timings lock to real speech before motion/edit begins.
