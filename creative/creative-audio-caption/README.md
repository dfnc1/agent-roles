# Creative Audio & Caption Producer (`creative-audio-caption`)

CPU-only Linux/WSL voiceover, STT word alignment, stylized `.srt`/`.ass` karaoke subtitling, BGM ducking, and two-pass ITU-R BS.1770-5 / EBU R 128 loudness mastering plugin (Indonesian `id-ID` + English `en-US/GB`, Python 3.14 native via `uv`, zero extra MCP servers, zero paid API keys).

## Contents

- **Declarative Agent** (`agents/creative-audio-caption.md`): `creative-audio-caption` (`mainAgent: true`, `subagent: true`).
- **Rule** (`rules/audio-caption-hygiene.md`): `model_decision` rule enforcing commercial TTS license boundaries (never clearing Piper `id_ID-news_tts-medium` for commercial release), `edge-tts` v7+ `WordBoundary`, two-pass linear `loudnorm` verification, and safe-zone caption readability.
- **Skills (4)**:
  - `voiceover-synthesis-id-en` — Indonesian/English TTS via `edge-tts==7.4.2` (`WordBoundary`) primary + `sherpa-onnx==2.0.3` Supertonic-3 offline fallback (`references/tts-id-en-guide.md`).
  - `stt-word-alignment` — CPU `int8` transcription via `faster-whisper==1.2.1` (zero PyTorch) outputting canonical `words.json`.
  - `styled-captions-srt-ass` — `.srt` & karaoke `\kf` `.ass` captions with WCAG contrast and `PlayResX/Y` safe-zone margins (`references/ass-safe-zone-styles.md`).
  - `audio-cleanup-ducking-master` — Vocal polish, optional `sherpa-onnx` DPDFNet 48 kHz / `arnndn` denoise, `sidechaincompress` BGM ducking, and two-pass linear `loudnorm` (`references/ffmpeg-audio-chains.md`).
- **CLI Tool** (`scripts/audio_caption_tool.py`): `tts-edge`, `stt-align`, `build-captions`, and `master-audio`.

## Example Invocations

```bash
agy --agent creative-audio-caption
```
