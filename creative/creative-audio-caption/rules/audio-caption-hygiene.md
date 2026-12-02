---
trigger: model_decision
description: >-
  Enforces CPU-only Indonesian/English audio and caption hygiene: commercial voice
  licensing guardrails (banning non-commercial Piper id_ID-news_tts-medium for commercial
  deliveries), edge-tts v7 WordBoundary requirement, two-pass linear EBU R 128 loudnorm
  verification, safe-zone caption margins/CPS limits, and non-destructive assets/audio/ outputs.
---

# Audio & Caption Hygiene

Apply these invariants on every voiceover, transcription, captioning, or audio mastering task:

1. **Non-destructive outputs only.** Never overwrite source audio/video in `src/`. Write all voiceovers, transcripts, subtitle files, and mastered mixes under `assets/audio/`.
2. **Commercial TTS licensing discipline.**
   - NEVER recommend or clear `OHF-Voice/piper1-gpl`'s `id_ID-news_tts-medium` voice for commercial work (derived from non-commercial `en_US-lessac-medium`, excluded from Piper's `COMMERCIAL_USE.md`); label it strictly draft/personal-only.
   - Do not claim Indonesian support in `kokoro-onnx` or `KittenTTS` (both have zero `id-ID` voices). Use `edge-tts` online or `sherpa-onnx` + **Supertonic 3** (OpenRAIL-M, `id` + `en`) offline.
3. **Explicit `WordBoundary` on `edge-tts` v7+.** Always pass `boundary="WordBoundary"` when synthesizing via `edge-tts` v7.4+ so word-level timestamps are emitted reliably for Audio-First timing locks and karaoke `.ass` generation.
4. **Indonesian/English pronunciation prep.** Normalize numbers, currencies (`Rp 50.000` -> `lima puluh ribu rupiah`), abbreviations (`UU`, `S.Kom.`, `API`), and pacing punctuation before synthesis so neural voices pronounce copy cleanly.
5. **Two-pass linear loudness mastering & real verification.** Never rely on single-pass dynamic `loudnorm` for final masters. Always measure Pass 1 (`print_format=json`), apply Pass 2 with `linear=true`, verify final Integrated LUFS and True Peak (`<= -1.0 dBTP`, prefer `-1.5 dBTP` for mobile social), and export 2-channel stereo/dual-mono for Apple Podcasts lossless uploads.
6. **Readable, safe-zone captions & `raw_natural` polish restraint.**
   - Keep subtitles `<= 2 lines`, `<= 28 chars/line` (9:16) or `<= 42 chars/line` (16:9), `<= 20 CPS`, WCAG AA contrast (dark outline/opaque box), and strictly inside `universal_9x16` / `youtube_16x9` safe-zone `PlayResX/Y` margins. Visually inspect a sample burned-in frame via `read_file` when burning captions.
   - Under `polish_tier: "raw_lofi"` (or when `excluded_elements[]` forbids BGM/karaoke/denoise), default to **`raw_natural` mode**: preserve authentic room tone, skip neural denoise/EQ/compression and BGM ducking, and output plain `.srt` or minimal static `.ass` (reserve `\kf` karaoke highlights for `studio_polished` or explicit user requests).
7. **CPU-only WSL & Python 3.14 hygiene.** Never install GPU/PyTorch stacks (`stable-ts` is paused; PyPI `DeepFilterLib` lacks Python 3.12–3.14 wheels; PyPI `pycaps` is an unrelated 2017 package). Use `faster-whisper==1.2.1`, `pysubs2==1.9.1`, `sherpa-onnx==2.0.3`, `edge-tts==7.4.2`, and local `ffmpeg`.
