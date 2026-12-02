# CPU-Only FFmpeg & Sherpa-ONNX Audio Mastering Chains

## 1. Loudness Targets (ITU-R BS.1770-5 / EBU R 128)

| Delivery Target | Integrated (`I`) | True Peak (`TP`) | Loudness Range (`LRA`) | Channels |
|---|---|---|---|---|
| **YouTube / Social (`youtube_16x9`, `universal_9x16`)** | `-14.0 LUFS` | `-1.5 dBTP` *(safe headroom <= -1.0)* | `<= 11 LU` (`7` for punchy shorts) | Stereo 48 kHz |
| **Apple Podcasts / Speech-Safe (`podcast_audio`)** | `-16.0 LUFS` | `-1.5 dBTP` *(<= -1.0)* | `<= 7 LU` | **2-ch Stereo / Dual-Mono** 48 kHz |
| **EBU R 128 Broadcast** | `-23.0 LUFS` | `-1.0 dBTP` | `<= 10 LU` | Stereo 48 kHz |

## 2. Vocal Cleanup & Polish Chain (FFmpeg CPU)

- **Light studio noise**: `highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2`
- **Moderate/heavy room noise (offline neural, native Python 3.14)**:
  - **`sherpa-onnx` + DPDFNet 48 kHz** (`Apache-2.0`, `dpdfnet2_48khz_hr.onnx` or `dpdfnet8_48khz_hr.onnx`, with `attenuation_limit_db` to preserve vocal naturalness).
  - Fast lightweight fallback: `ffmpeg -af "arnndn=m=<model>.rnnn"` using public-domain models from `GregorR/rnnoise-models`.

## 3. BGM Auto-Ducking (`sidechaincompress`)

Duck music cleanly underneath narration (voiceover = `[0:a]`, music = `[1:a]`):

```bash
ffmpeg -y -hide_banner -threads 4 -i assets/audio/vo_clean.wav -i assets/audio/bgm.mp3 \
  -filter_complex "[0:a]asplit=2[vo_sc][vo_mix];[1:a]volume=-14dB[bgm_lvl];[bgm_lvl][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[bgm_duck];[vo_mix][bgm_duck]amix=inputs=2:duration=first:normalize=0[mix]" \
  -map "[mix]" -c:a pcm_s16le -ar 48000 -ac 2 assets/audio/pre_master.wav
```

## 4. Strict Two-Pass Linear `loudnorm`

Pass 1 measures exact `input_i`, `input_tp`, `input_lra`, `input_thresh`, and `target_offset` (`loudnorm=...:print_format=json`); Pass 2 applies `measured_*` values with **`linear=true`** so dynamics stay natural without pumping, followed by an `ebur128=peak=true` verification check. Use `scripts/audio_caption_tool.py master-audio` to execute this automatically.
