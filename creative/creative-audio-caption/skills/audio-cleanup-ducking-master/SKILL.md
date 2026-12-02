---
name: audio-cleanup-ducking-master
description: >-
  Cleans speech audio on CPU (FFmpeg HPF/compression/arnndn or sherpa-onnx DPDFNet
  48 kHz), ducks background music underneath narration via sidechaincompress, and
  masters with strict two-pass linear EBU R 128 loudnorm verified by measurement.
---

# Audio Cleanup, BGM Ducking & Two-Pass Mastering

Delivers clean, broadcast-consistent audio mixes (`assets/audio/master_mix.wav` / `.m4a`) hitting exact ITU-R BS.1770-5 / EBU R 128 targets without single-pass loudness pumping.

Read [references/ffmpeg-audio-chains.md](references/ffmpeg-audio-chains.md) for platform LUFS targets, neural denoising options (`sherpa-onnx` DPDFNet 48 kHz), and sidechain ducking parameters.

## Procedure

### 1. Optional Neural Denoise (Only for Noisy Room Recordings)
- Clean TTS voiceovers do NOT need denoising.
- For noisy human mic recordings:
  - Light stationary hiss: pass `--denoise afftdn` to `master-audio`.
  - Heavy ambient noise on Python 3.14 CPU: run `sherpa-onnx==2.0.3` with Apache-2.0 **DPDFNet 48 kHz** (`dpdfnet2_48khz_hr.onnx`) first, writing `assets/audio/vo_denoised.wav` (never install PyPI `DeepFilterLib` on Python 3.14).

### 2. Vocal Polish, Optional BGM Ducking & Two-Pass Linear `loudnorm`
```bash
AUDIO_CLI="$HOME/.gemini/config/plugins/creative-audio-caption/scripts/audio_caption_tool.py"
[ -f "$AUDIO_CLI" ] || AUDIO_CLI="/home/dian/projects/Roles-Agent/creative/creative-audio-caption/scripts/audio_caption_tool.py"

python3 -B "$AUDIO_CLI" master-audio assets/audio/vo.wav \
  --out assets/audio/master_mix.wav \
  --bgm assets/audio/bgm.mp3 \
  --bgm-gain-db -16 \
  --target-lufs -14.0 \
  --target-tp -1.5 \
  --target-lra 7.0 \
  --json
```
- Automatically runs:
  1. Vocal chain (`highpass=f=80`, gentle `acompressor`) + optional `sidechaincompress` ducking on BGM (triggering from speech, fast attack 15 ms, smooth release 350 ms).
  2. **Pass 1** `loudnorm=print_format=json` to measure exact `input_i`, `input_tp`, `input_lra`, `input_thresh`, and `target_offset`.
  3. **Pass 2** `loudnorm=linear=true` to 48 kHz 2-channel stereo (`pcm_s16le` or `aac`), avoiding single-pass pumping and Apple Podcasts mono-lossless rejection.
  4. **Post-master verification** via `ebur128=peak=true` confirming final Integrated LUFS and True Peak `<= -1.0 dBTP`.
- Verify every BGM/SFX file is logged in `production_plan.json` with a commercially compatible license before handoff to `creative-video-editor`.
