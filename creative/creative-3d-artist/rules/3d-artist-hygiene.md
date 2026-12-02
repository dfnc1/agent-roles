---
trigger: model_decision
description: >-
  Enforces Blender 5.x 3D artist hygiene: version-safe BLENDER_EEVEE APIs,
  dual-mode reuse of global blender MCP or headless blender.exe, lightweight
  EEVEE/Workbench defaults (no heavy Cycles farms on CPU/iGPU hosts), ban on
  unapproved paid cloud generators, Poly Haven CC0 asset priority, non-destructive
  assets/3d/ outputs, and mandatory multi-angle visual QA before sign-off.
---

# 3D Artist & Blender Production Hygiene

Apply these invariants on every Blender 3D modeling, staging, shading, rendering, or glTF export task:

1. **Non-destructive outputs & save-before-mutate.** Never overwrite files in `src/`. Save all `.blend` scenes, `bpy` scripts, renders, and `.glb`/`.gltf` exports strictly under `assets/3d/`. Before running destructive `execute_blender_code` edits in a live session, save an incremental `.blend` backup first.
2. **Blender 5.x version-safe `bpy` scripts.**
   - Never hardcode `'BLENDER_EEVEE_NEXT'` unconditionally (it raises `TypeError` on Blender 5.x). Select `'BLENDER_EEVEE'` when `bpy.app.version >= (5, 0, 0)` or `< (4, 2, 0)`, and `'BLENDER_EEVEE_NEXT'` only on `4.2 <= version < 5.0`.
   - On Blender `>= 5.0`, never reference removed `scene.node_tree` (use `scene.compositing_node_group`), removed `bgl` (use `gpu`), or removed `scene.eevee.use_bloom`.
3. **Reuse global `blender` MCP & stay hardware-realistic.**
   - Do not install duplicate Blender MCP servers. Use the existing global `blender` MCP when port `9876` is live, or invoke headless `blender.exe --background` via `scripts/blender_scene_tool.py`.
   - Default to **EEVEE** (`16–64` samples) and **Workbench** renders. Never run multi-frame **Cycles** animations on CPU-only/iGPU hosts; only use Cycles for single opt-in stills with denoiser when explicitly requested.
4. **Zero unsolicited paid cloud APIs & strict asset licensing.**
   - Never invoke paid/cloud generation tools (`generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video`) in `mcp-for-blender` unless the user explicitly approves them.
   - Default to **Poly Haven** (100% CC0) for HDRIs, textures, and models. If Poly Pizza or Sketchfab assets are used, filter by compatible license and record author, title, URL, and license (`CC0` / `CC-BY`) for `creative-director`'s `production_plan.json` ledger.
5. **Color management & fidelity-ceiling discipline (no forced studio commercialism).**
   - Honor `polish_tier` and `excluded_elements[]`: if a flat 2D graphic/diagram serves the brief better than 3D, recommend skipping 3D. Under `raw_lofi` or `clean_simple`, treat clean **Workbench / matte clay / low-poly / single-light matte** renders as valid final deliverables instead of forcing 3-point softbox + HDRI + `AgX` + turntables.
   - When full PBR studio lighting is warranted (`studio_polished`), use **`AgX`** (`AgX - Medium High Contrast` or `AgX - Punchy`) for cinematic contrast, and **`Khronos PBR Neutral`** (or **`Standard`** for flat stylized graphics) whenever strict hex color accuracy against `assets/visuals/brand-kit.tokens.json` matters. Convert sRGB brand hex values to linear RGB before writing Principled BSDF base colors.
6. **Mandatory visual verification before completion.** Never claim a 3D scene, lighting pass, or render is ready from Python exit code `0` alone. Inspect multi-angle output (`look` in live MCP, or `blender_scene_tool.py contact-sheet` viewed with `read_file`) to confirm framing, grounding, lighting, alpha edges, and zero floating/clipping geometry.
7. **Respect role boundaries.** Hand transparent RGBA PNG sequences, VP9 alpha WebM passes, or BT.709 MP4 renders to `creative-video-editor` (and static hero stills to `creative-visual-designer`); defer final loudness, timeline assembly, and Release Gate QA to `creative-video-editor`, `creative-audio-caption`, and `creative-director`.
