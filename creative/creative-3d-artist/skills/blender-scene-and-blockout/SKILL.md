---
name: blender-scene-and-blockout
description: >-
  Initializes non-destructive metric Blender 5.x scenes under assets/3d/ in dual
  mode (global blender MCP or headless blender.exe fallback), sets up clean
  Collections and naming, and builds procedural or Poly Haven CC0 product blockouts.
---

# Blender Scene Setup & Metric Blockout

Sets up reproducible, version-safe Blender 5.x scenes and clean metric product blockouts under `assets/3d/` using either the global `blender` MCP (Live GUI) or headless `blender.exe --background` via `scripts/blender_scene_tool.py`.

Read [references/blender-5-api-and-dual-mode.md](references/blender-5-api-and-dual-mode.md) for verified Blender 5.2 API differences, WSL-to-Windows path handling, and collection conventions.

## Procedure

### 1. Run Environment Preflight & Choose Execution Mode
Always inspect the host Blender environment before issuing `bpy` commands:
```bash
TOOL="$HOME/.gemini/config/plugins/creative-3d-artist/scripts/blender_scene_tool.py"
[ -f "$TOOL" ] || TOOL="/home/dian/projects/Roles-Agent/creative/creative-3d-artist/scripts/blender_scene_tool.py"

python3 -B "$TOOL" preflight --workdir <project-root> --json
```
- If `recommended_mode == "live_mcp"`, reuse the global `blender` MCP (`get_scene_info`, `execute_blender_code`, `search_assets`/`import_asset`, `look`).
- If `recommended_mode == "headless_cli"` (Blender GUI closed or batch build desired), author a deterministic `bpy` build script in `assets/3d/scripts/` and run it via `python3 -B "$TOOL" run-headless --script <script.py> --json`.

### 2. Initialize Clean Metric Scene & Collections
Never overwrite anything in `src/`. Create `assets/3d/` (and `assets/3d/scripts/`, `assets/3d/renders/`, `assets/3d/exports/`) and initialize the `.blend` file with:
- **Units:** `scene.unit_settings.system = 'METRIC'`, `scale_length = 1.0`. Real-world dimensions (e.g., beverage can `0.066m` diameter × `0.122m` height, smartphone `0.072m × 0.148m × 0.008m`, desk prop `0.15m–0.40m`).
- **Scene Collections:**
  - `00_Studio` (cyclorama backdrop, floor plane, turntables)
  - `10_Hero` (primary product/subject meshes, parented to a single `Hero_Root` Empty at `(0, 0, 0)`)
  - `20_Props` (supporting staging geometry)
  - `90_Cameras_Lights` (active render camera, QA angle cameras, area lights, `Target_Empty`)
- **Naming:** Descriptive `PascalCase` or `snake_case` names (`Hero_Bottle`, `Studio_Backdrop`, `Key_Softbox`), never leaving default `Cube.003` or `Cylinder.001`.

### 3. Build Procedural or Poly Haven CC0 Blockout
- **Procedural geometry first** for products, packaging, hardware enclosures, geometric icons, pedestals, and studio cycloramas: apply bevel modifiers (`width` + `segments >= 3`), smooth shading with weighted normals or bevels (avoiding faceted edges), and keep resting objects grounded cleanly at `Z = 0.0` (never floating or intersecting the floor).
- **External props (Live MCP):** Query `search_assets` with **Poly Haven** (100% CC0) first. Do **not** invoke paid cloud generators (`generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video`) without explicit user authorization.
- **Apply scale & origin hygiene:** Place object origins sensibly (bottom-center for resting products), run scale apply (`scale == (1.0, 1.0, 1.0)`) on finalized hero meshes so bevels, modifiers, and PBR UV scaling behave predictably.

### 4. Save Incremental `.blend` Snapshot & Silhouette Check
- Save `assets/3d/<scene>_v01.blend` (packing external textures if portable handoff is needed, or referencing relative paths under `assets/3d/textures/`).
- Verify silhouette and grounding immediately using **Workbench** or viewport clay shading (`look` with `mode="angles"` in Live MCP, or a fast headless Workbench render via `blender_scene_tool.py`) before spending time on shading or animation.
