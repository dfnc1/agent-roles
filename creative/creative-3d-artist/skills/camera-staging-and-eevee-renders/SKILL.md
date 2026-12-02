---
name: camera-staging-and-eevee-renders
description: >-
  Frames 16:9 and 9:16 safe-zone cameras, animates smooth turntables or camera
  moves locked to production_plan.json, renders lightweight EEVEE/Workbench
  RGBA stills or PNG sequences, and encodes VP9 alpha WebM or BT.709 MP4 passes.
---

# Camera Staging & Lightweight EEVEE Renders

Configures product/explainer cameras, timing-locked turntable or camera-track animations, and fast CPU/iGPU-safe **EEVEE** or **Workbench** renders in Blender 5.x, then packages clean transparent WebM or BT.709 MP4 handoffs for `creative-video-editor`.

Read [references/eevee-render-and-handoff-specs.md](references/eevee-render-and-handoff-specs.md) for safe-zone framing tables, EEVEE sample budgets, and FFmpeg handoff settings.

## Procedure

### 1. Match Resolution, FPS, and Duration to `production_plan.json`
Never invent arbitrary frame counts when rendering for a multi-agent video project:
- Read target shot duration (`tc_out - tc_in`), `fps` (default `30`), and `delivery_profile` (`16:9` `1920×1080`, `9:16` `1080×1920`, or `1:1` `1080×1080`) from `production_plan.json`.
- Compute `frame_start = 1`, `frame_end = round(duration_sec * fps)`, and set `scene.render.fps = fps`, `scene.render.resolution_percentage = 100`.
- For rapid look-dev previews, temporarily set `resolution_percentage = 50` and `taa_render_samples = 16`, then restore `100%` and `32–64` samples for final delivery.

### 2. Frame Hero Cameras Within Safe Zones
- Use flattering product focal lengths (`50mm–85mm` lens; avoid ultra-wide `<28mm` distortion on products) aimed at `Target_Empty` via a `TRACK_TO` constraint.
- Respect **Creative Suite Safe Zones:**
  - **16:9 (`1920×1080`):** Keep hero silhouette clear of bottom lower-third band (`bottom 180px`) and bottom-right thumbnail duration box (`350×200px`) when designing thumbnail hero plates.
  - **`universal_9x16` (`1080×1920`):** Keep hero centered inside the middle safe corridor (`top >= 270px`, `bottom >= 390px`, `right >= 160px`, `left >= 70px`) so TikTok/Reels/Shorts UI chrome and karaoke captions never cover the product.

### 3. Animate Clean Turntables or Camera Moves
- **Turntable (`Hero_Root` Z-rotation):** Keyframe `rotation_euler.z = 0` at `frame_start` and `2 * math.pi` at `frame_end + 1` with `LINEAR` interpolation for a seamless loop (or `BEZIER` ease-in-out for a 90°–180° showcase reveal).
- **Camera Push-In / Orbit:** Parent the camera to a `Cam_Rig` Empty at the hero center and animate subtle orbit/dolly with smooth easing—never jerky hand-keyed jitter.
- **Avoid heavy physics/cloth/fluid sims** on CPU/iGPU hosts unless explicitly requested and baked into a short cache.

### 4. Render Lightweight EEVEE / Workbench Passes
- **Engine:** Always use the version-safe selector (`'BLENDER_EEVEE'` on Blender 5.x, `'BLENDER_EEVEE_NEXT'` on 4.2–4.x). Use `'BLENDER_WORKBENCH'` for clay/wireframe/technical blockout animations.
- **Never queue multi-frame Cycles renders** on CPU-only/iGPU hosts; reserve Cycles exclusively for explicit opt-in single still hero shots with OpenImageDenoise enabled (`<= 64–128` samples).
- **Transparent Overlay Pass:** Set `scene.render.film_transparent = True`, `image_settings.file_format = 'PNG'`, `image_settings.color_mode = 'RGBA'`, `image_settings.color_depth = '8'` (or `'16'` for compositing gradients) and write to `assets/3d/renders/<shot>/frame_####.png`.
- **Opaque Still / Sequence:** Keep `film_transparent = False` with cyclorama backdrop; render PNG stills or PNG sequences first (so interrupted animations resume without losing completed frames).

### 5. Package Video Handoff for `creative-video-editor`
Encode rendered PNG sequences deterministically using `scripts/blender_scene_tool.py`:
```bash
TOOL="$HOME/.gemini/config/plugins/creative-3d-artist/scripts/blender_scene_tool.py"
[ -f "$TOOL" ] || TOOL="/home/dian/projects/Roles-Agent/creative/creative-3d-artist/scripts/blender_scene_tool.py"

# Transparent 3D overlay -> VP9 Alpha WebM (yuva420p)
python3 -B "$TOOL" png-seq-to-video \
  --pattern assets/3d/renders/sh01_alpha/frame_%04d.png \
  --fps 30 --alpha \
  --out assets/3d/renders/sh01_overlay.webm --json

# Opaque 3D studio shot -> BT.709 H.264 MP4 (faststart, zero edit list)
python3 -B "$TOOL" png-seq-to-video \
  --pattern assets/3d/renders/sh02_studio/frame_%04d.png \
  --fps 30 \
  --out assets/3d/renders/sh02_studio.mp4 --json
```
Inspect at least one hero frame (or multi-angle contact sheet) via `read_file` before handing the pass to `creative-video-editor` or `creative-visual-designer`.
