# creative-3d-artist

Native Antigravity (`agy`) role plugin for **3D scene modeling, product staging, PBR studio lighting, lightweight EEVEE/Workbench rendering, multi-angle visual QA, and glTF/GLB delivery** using local **Blender 5.x** (reusing the global `blender` MCP or running headless `blender.exe --background` from WSL).

## Architecture & Guardrails

- **0 New MCP Servers:** Reuses the existing global `blender` MCP (`mcp-for-blender` v2.4.1) when Blender GUI + addon socket are active, and falls back seamlessly to headless `blender.exe --background --python` via `scripts/blender_scene_tool.py` when the GUI is closed.
- **Blender 5.x Version-Safe:** Uses `BLENDER_EEVEE` on Blender `>= 5.0` (with `BLENDER_EEVEE_NEXT` fallback for `4.2–4.x`), `scene.compositing_node_group` (replacing removed `scene.node_tree`), and supports `AgX` plus `Khronos PBR Neutral` color management.
- **No dGPU Required:** Defaults to fast **EEVEE** (`16–64` samples) and **Workbench** renders; bans heavy Cycles GPU-farm animations on CPU-only/iGPU hosts.
- **Key-Free & Commercial-Safe:** Prioritizes **Poly Haven** (100% CC0) for HDRIs, textures, and models. Paid/cloud generator tools (`generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video`) in `mcp-for-blender` are strictly prohibited unless explicitly requested by the user.
- **Non-Destructive Contract:** Never overwrites `src/`. Writes exclusively under `assets/3d/` (`*.blend`, `assets/3d/scripts/`, `assets/3d/renders/`, `assets/3d/exports/`).

## Included Components

- **Agent:** `agents/creative-3d-artist.md`
- **Rule (`trigger: model_decision`):** `rules/3d-artist-hygiene.md`
- **Helper CLI (Python stdlib):** `scripts/blender_scene_tool.py` (`preflight`, `win-path`, `run-headless`, `contact-sheet`, `png-seq-to-video`)
- **4 Skills:**
  1. `blender-scene-and-blockout`
  2. `pbr-materials-and-studio-lighting`
  3. `camera-staging-and-eevee-renders`
  4. `3d-asset-qa-and-gltf-export`

## Dependencies

- Host **Blender** (verified on Windows **Blender 5.2.2 LTS** via WSL interop or native Linux `blender`)
- Local `ffmpeg` / `ffprobe` and Python 3.10+ (stdlib only for `blender_scene_tool.py`)
- Optional on-demand glTF inspector: `npx -y @gltf-transform/cli@4.5.1` (MIT, key-free)
- Global `blender` MCP (`mcp-for-blender`) for live interactive sessions
