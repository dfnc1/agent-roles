# ASS Caption Safe-Zone Styles & QC Reference

## Safe-Zone `PlayRes` & Margins

Use explicit `PlayResX` / `PlayResY` matching the video canvas so font sizes and safe-zone margins scale identically across FFmpeg `libass` renders:

| Profile | `PlayResX` × `PlayResY` | `MarginL` / `MarginR` | `MarginV` (Bottom Alignment `2`) | Max Chars / Line | Font Size (`Liberation Sans` Bold) |
|---|---|---|---|---|---|
| **`universal_9x16`** (Shorts/Reels/TikTok) | `1080 × 1920` | `L=130, R=200` *(clears right action rail!)* | **`690`** *(sits cleanly above 35% / 672 px bottom UI chrome!)* | `<= 24–28` | `64–72` |
| **`youtube_16x9`** | `1920 × 1080` | `L=120, R=120` | **`155`** *(clears bottom 14% player scrub bar)* | `<= 42` | `54–62` |
| **`square_1x1`** | `1080 × 1080` | `L=80, R=80` | **`175`** *(clears 15% feed caption bar)* | `<= 32` | `56–62` |

## ASS Color Format Reminder (`&HAABBGGRR`)

- ASS colors are **BGR** (reversed RGB!) with leading alpha (`00` = opaque, `FF` = transparent):
  - Crisp white text: `&H00FFFFFF`
  - High-contrast cyan highlight (`#38BDF8`): `&H00F8BD38`
  - High-contrast amber highlight (`#FBBF24`): `&H0024BFFB`
  - Deep slate outline (`#0F172A`): `&H002A170F`
  - Semi-opaque dark pill box (`BorderStyle=3`, 75% opacity): `BackColour=&H400F172A`
- Always keep outline (`Outline=4`) or opaque box (`BorderStyle=3`) so captions pass WCAG AA (`>=4.5:1`) even over bright footage.
- Use `\kf<cs>` (fill sweep) or `\k<cs>` (instant word pop) in centiseconds (`10 ms` units) derived directly from `words.json`.
