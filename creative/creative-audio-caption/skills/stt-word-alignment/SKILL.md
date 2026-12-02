---
name: stt-word-alignment
description: >-
  Transcribes Indonesian and English speech on CPU using faster-whisper int8
  (native Python 3.14, zero PyTorch) with Silero VAD and word_timestamps=True,
  outputting canonical words.json ledgers for Audio-First locks and karaoke captions.
---

# CPU Speech-to-Text & Word-Level Alignment

Produces word-accurate timestamps (`assets/audio/words.json`) from recorded talking-head footage, podcasts, or offline-synthesized voiceovers on CPU-only Linux/WSL.

## Procedure

### 1. Run `faster-whisper==1.2.1` on CPU (`int8`, Zero PyTorch)
Use `large-v3-turbo` (`int8`, ~1.6–2 GB RAM) for highest Indonesian accuracy, or `small` (`int8`, ~1.5 GB RAM) for fast drafts:

```bash
AUDIO_CLI="$HOME/.gemini/config/plugins/creative-audio-caption/scripts/audio_caption_tool.py"
[ -f "$AUDIO_CLI" ] || AUDIO_CLI="/home/dian/projects/Roles-Agent/creative/creative-audio-caption/scripts/audio_caption_tool.py"

uv run --no-project --with "faster-whisper==1.2.1" python3 -B "$AUDIO_CLI" stt-align \
  src/talk.mp4 \
  --language id \
  --model small \
  --threads 4 \
  --out-words assets/audio/words.json
```

- Always keep `vad_filter=True` and `word_timestamps=True` enabled so silent gaps don't hallucinate words.
- Flag words with low probability (`prob < 0.65`)—especially Indonesian/English code-switching, brand names, and technical terms—so the user or script can correct spelling before caption generation.
- **Zero-Python fallback:** If ultra-low RAM (<1 GB) is needed, run `whisper.cpp` (or `auto-editor whisper`) against a 16 kHz mono PCM WAV copy in `assets/audio/`.
- **Do not install `stable-ts`** (indefinitely paused + heavy PyTorch CPU bloat).
