# High-CTR Thumbnail & Vertical Cover Safe Zones

## 1. YouTube 16:9 Thumbnail (`1920x1080` or `1280x720`)

- **File size hard cap:** `< 2 MB` (export crisp PNG or quality-92 JPEG/WebP if photo-heavy).
- **Outer safe margin:** `5%` (`96 px` left/right, `54 px` top/bottom on `1920x1080`).
- **YouTube duration-pill exclusion zone:** Keep **bottom-right `350 x 200 px`** (`x >= 1570, y >= 880` on 1920×1080) completely free of text, badges, or critical focal details.
- **CTR Craft Rules:**
  - Maximum **2–4 punchy words** that complement (never repeat verbatim) the video title.
  - Display headline height `>= 10–12%` of canvas height (`>= 110–140 px` on 1080p) in bold sans-serif.
  - Single unambiguous focal subject + dark/light directional gradient scrim behind text to guarantee WCAG AA (`>= 4.5:1` / `>= 3.0:1` large) across worst-spot pixels.
  - **Mandatory mobile-shelf proof:** Render and inspect `visual_qa_tool.py mobile-proof` at `320x180` AND `168x94` — if the headline or focal subject turns to mush at `168x94`, simplify immediately.

## 2. Vertical 9:16 Cover — Shorts / Reels / TikTok (`1080x1920`)

- **Universal UI safe core:** Top `300 px`, bottom `672 px`, left `120 px`, right `192 px` clear of platform chrome.
- **Instagram 4:5 profile-grid crop (`1080x1350`, `y: 285..1635`):** Center the main cover headline and subject inside both the `universal_9x16` safe core AND the 4:5 center crop (`y: 300..1248`) so the grid thumbnail never chops off words.
