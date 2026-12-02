# EEVEE Render Budgets & Handoff Specifications

## 1. Hardware-Safe Render Budgets (No dGPU / Intel Arc iGPU Host)

| Use Case | Engine | Samples | Resolution | Expected Speed (Per Frame) |
|---|---|---|---|---|
| Silhouette / clay blockout check | `BLENDER_WORKBENCH` | Default AA | `960×540` or `1280×720` | `< 0.5 s` |
| Lighting & material look-dev check | `BLENDER_EEVEE` | `16` (`taa_render_samples`) | `960×540` | `~0.5 – 1.5 s` |
| Final hero product still (16:9 / 9:16) | `BLENDER_EEVEE` | `48 – 64` | `1920×1080` or `1080×1920` | `~1.5 – 4 s` |
| Final 3D turntable / motion overlay (3–8 s @ 30fps) | `BLENDER_EEVEE` | `24 – 32` | `1080×1920` or `1920×1080` | `~0.8 – 2 s` / frame |
| Opt-in single path-traced hero still (user-approved only) | `CYCLES` (CPU + OIDN) | `48 – 96` | `1920×1080` | `~20 – 90 s` (single frame only) |

## 2. Why Render PNG Sequences Instead of Direct Blender FFmpeg?

Rendering to `PNG` (`RGBA` or `RGB`) first and encoding via `scripts/blender_scene_tool.py png-seq-to-video`:
1. Prevents total loss if a render stops mid-sequence (resume from the last completed frame).
2. Guarantees exact `creative-video-editor` / `creative-director` delivery tags (`yuva420p` VP9 alpha WebM with `-auto-alt-ref 0`, or BT.709 H.264 High `yuv420p`, `-movflags +faststart`, `-use_editlist 0`).
3. Lets `creative-3d-artist` inspect individual PNG frames via `read_file` with zero decoding ambiguity.

## 3. Safe-Zone Framing Cheat Sheet

- **16:9 Landscape (`1920×1080`):**
  - Keep hero product within central `80%` width and above `y = 900px` if a lower-third plate will sit below.
  - For YouTube thumbnail plates, leave the bottom-right `350×200px` duration badge area clear of hero details.
- **`universal_9x16` Vertical (`1080×1920` — TikTok/Reels/Shorts):**
  - Safe box: `top 270px`, `bottom 390px`, `left 70px`, `right 160px` (matches `creative-director` and `creative-audio-caption` contracts).
  - If the same 3D still doubles as an Instagram 4:5 profile cover, keep the focal hero centered inside `1080×1350`.

## 4. Seamless Turntable Loop Formula

For an exact `N`-frame 360° loop (`frame_start = 1`, `frame_end = N`), keyframe:
- Frame `1`: `rotation_euler.z = 0.0`
- Frame `N + 1`: `rotation_euler.z = 2.0 * math.pi` (interpolation `'LINEAR'`)

Because frame `N + 1` wraps identically onto frame `1` and is NOT rendered, rendering frames `1..N` produces a mathematically seamless loop with zero duplicate stutter frame.
