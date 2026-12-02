# Indonesian & English CPU-Only TTS Reference (2026)

## 1. Engine Selection Matrix

| Engine | Mode | `id-ID` Voices | `en-US/GB` Voices | License & Commercial Notes | Python 3.14 (`uv`) |
|---|---|---|---|---|---|
| **`edge-tts==7.4.2`** (Primary Online) | Online WebSocket (0 local RAM) | `id-ID-GadisNeural` (female), `id-ID-ArdiNeural` (male) | `en-US-AvaNeural`, `en-US-AndrewNeural`, `en-GB-SoniaNeural`, etc. | Client `LGPL-3.0 / MIT`; Microsoft consumer service ToS. **Must pass `boundary="WordBoundary"`** in v7+ and retry transient 1006 drops. | Native (`py3-none-any`) |
| **`sherpa-onnx==2.0.3` + Supertonic 3** (Primary Offline ID+EN) | 100% Offline CPU INT8 ONNX (~300–500 MB RAM) | 10 speakers (`lang="id"`, 24 kHz INT8 / 44.1 kHz native) | 10 speakers (`lang="en"`, 31 languages total) | `sherpa-onnx` Apache-2.0; Supertonic 3 weights **BigScience Open RAIL-M** (commercial allowed w/ responsible-AI clauses). | Native (`cp314` wheel) |
| **`kokoro-onnx==0.6.1`** (EN-Only Commercial Offline) | 100% Offline CPU (~80–300 MB) | **None (0 ID voices)** | `af_heart`, `af_bella`, `am_michael`, `bf_emma` (24 kHz) | Wrapper MIT; Kokoro-82M weights **Apache-2.0**. | Requires `uv run --python 3.12` (`<3.14`) |
| **`piper-tts==1.8.0`** (`id_ID-news_tts-medium`) | 100% Offline CPU | Only 1 voice (22.05 kHz) | Many CC0/CC-BY voices | **NON-COMMERCIAL RED FLAG for Indonesian:** `id_ID-news_tts-medium` is fine-tuned from non-commercial `en_US-lessac-medium` and excluded from `COMMERCIAL_USE.md`. Personal/draft use ONLY. | Native (`cp39-abi3`) |

## 2. Pre-TTS Indonesian Text Normalization Checklist

Normalize script text before calling TTS (keep original display spelling for subtitles!):
- Currency & numbers: `Rp 150.000` -> `seratus lima puluh ribu rupiah`; `9:16` -> `sembilan banding enam belas`; `30%` -> `tiga puluh persen`.
- Abbreviations: `dgn` -> `dengan`, `yg` -> `yang`, `s/d` -> `sampai dengan`, `API` -> `A P I` (if misread as "api"/fire in Indonesian!).
- Pacing: insert commas or short sentence breaks (`.`) instead of long run-on clauses; trim leading/trailing dead air after synthesis before locking Audio-First timing.
