# CPU-Safe FFmpeg & `ffmpeg-skill` Delivery Presets

Use these verified settings on 8-core CPU-only Linux/WSL with FFmpeg 8.0.1 (`libx264`, `libvpx-vp9`, `aac`, `libass`):

## 1. Standard Platform Delivery Master (H.264 SDR BT.709 MP4)

```bash
ffmpeg -y -hide_banner -threads 4 -i <input> \
  -c:v libx264 -preset medium -crf 18 -profile:v high -level 4.1 \
  -pix_fmt yuv420p -g 60 -bf 2 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart -use_editlist 0 \
  out/final.mp4
```

- For rapid draft previews in `renders/edit/`, use `-preset veryfast -crf 23`.
- For 60 fps sources, set `-g 60` (1 s) or `-g 30` (0.5 s YouTube recommended closed GOP). For 30 fps, `-g 15` to `-g 30`.

## 2. Lightweight 720p CPU Proxy (For 4K / Heavy Sources)

```bash
ffmpeg -y -hide_banner -threads 4 -i src/4k_clip.mp4 \
  -vf "scale=-2:720:flags=bilinear" \
  -c:v libx264 -preset ultrafast -crf 24 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ar 48000 \
  renders/edit/4k_clip_proxy.mp4
```

## 3. Compositing Alpha Overlays (VP9 WebM / PNG) onto BT.709 Video

- Decode VP9 WebM alpha inputs with `-c:v libvpx-vp9` placed **before** `-i overlay.webm` (FFmpeg's default VP9 decoder strips alpha unless `libvpx-vp9` is explicitly chosen!).
- Preserve BT.709 colorimetry during overlay blending (`format=rgba` -> `overlay=format=auto:shortest=1` -> `scale=out_color_matrix=bt709,format=yuv420p`) to avoid BT.601 tint shifts.

## 4. Reframing 16:9 -> 9:16 Safe Options

- **Center / Smart Crop (`1080x1920`)**: `crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos` (shift `x` expression toward subject face/UI when off-center).
- **Blurred-Background Fit (for wide screen recordings / UI demos where cropping loses critical UI)**: split stream -> background `scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=24` + foreground `scale=1080:-2` centered inside the `universal_9x16` safe core (`y: 300..1248`).
