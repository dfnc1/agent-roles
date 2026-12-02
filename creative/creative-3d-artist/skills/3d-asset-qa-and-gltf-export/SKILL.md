---
name: 3d-asset-qa-and-gltf-export
description: >-
  Runs mandatory multi-angle visual QA (live MCP look or headless 4-angle
  contact sheet inspected via read_file), checks geometry/scale/normals hygiene,
  exports clean glTF/GLB assets verified by @gltf-transform/cli@4.5.1, and logs
  commercial asset licenses for creative-director.
---

# 3D Asset Visual QA & glTF/GLB Export

Closes the visual and technical quality loop on every Blender 3D asset before handoff to `creative-video-editor`, `creative-visual-designer`, web frontends, or `creative-director`'s Release Gate.

Read [references/gltf-and-license-qa-checklist.md](references/gltf-and-license-qa-checklist.md) for mesh hygiene thresholds, glTF exporter flags, and commercial license logging requirements.

## Procedure

### 1. Run Deterministic Geometry & Scene Hygiene Checks
Before final render or `.glb` export, verify in `bpy`:
- **Scale & Transforms:** All finalized hero meshes have uniform unit scale `(1.0, 1.0, 1.0)` (no negative scales causing inverted normals).
- **Grounding:** Resting hero geometry touches `Z = 0.0` within `±0.002m` (no floating gap or sunken clipping through the floor).
- **Geometry Budget:** Check polygon/triangle counts stay lean for EEVEE and web glTF (`<= 50k` triangles for typical hero product props unless high-res close-up detail is justified).
- **Materials & Textures:** Every hero mesh has a valid Principled BSDF material (glTF-compatible metallic-roughness workflow; avoid unsupported Blender-only procedural shader hacks when exporting `.glb` unless baked to textures).

### 2. Perform Mandatory Multi-Angle Visual QA
Never sign off on a 3D asset from Python exit code `0` alone.
- **In Live MCP Mode:** Call `look(mode="angles")` (multi-angle sheet) and `look(mode="camera", shading="rendered")` to inspect silhouette, proportions, lighting, and contact shadows from every side.
- **In Headless CLI Mode:** Render 4 canonical QA views (`front`, `three_quarter`, `side`, `top` or `back`) to `assets/3d/renders/qa/` and assemble a 2×2 studio matte contact sheet:
```bash
TOOL="$HOME/.gemini/config/plugins/creative-3d-artist/scripts/blender_scene_tool.py"
[ -f "$TOOL" ] || TOOL="/home/dian/projects/Roles-Agent/creative/creative-3d-artist/scripts/blender_scene_tool.py"

python3 -B "$TOOL" contact-sheet \
  --inputs assets/3d/renders/qa/angle_hero.png \
           assets/3d/renders/qa/angle_front.png \
           assets/3d/renders/qa/angle_side.png \
           assets/3d/renders/qa/angle_top.png \
  --out assets/3d/renders/qa/contact_sheet_4angle.png --json
```
- **Inspect the PNG visually via `read_file`:** Confirm clean framing, no clipped meshes, no dark/unlit faces, clean bevel speculars, visible grounding shadow (or clean alpha edges if transparent), and faithful brand colors. Fix defects and re-render before sign-off.

### 3. Export Clean `.glb` / `.gltf` & Inspect with `@gltf-transform/cli@4.5.1`
When web/3D interchange delivery is requested (or to validate reusable 3D hero props):
- Export only the `10_Hero` collection (excluding studio cyclorama, cameras, and area lights unless requested) with Blender's native glTF 2.0 exporter:
  - `export_format='GLB'`, `use_selection=True` (or `use_active_collection=True`), `export_apply=True` (bakes Bevel/Subsurf modifiers), `export_materials='EXPORT'`, `export_yup=True`.
- Inspect the exported `.glb` on CPU with pinned `@gltf-transform/cli@4.5.1` (MIT, key-free):
```bash
npx -y @gltf-transform/cli@4.5.1 inspect assets/3d/exports/<asset>.glb
```
- Verify expected mesh count, primitive vertex/triangle counts, material count, bounding box dimensions (in meters), and file size (optimize with `npx -y @gltf-transform/cli@4.5.1 optimize` if web delivery size exceeds budget).

### 4. Record Asset Provenance & License Ledger for `creative-director`
Before completing handoff, report every external 3D model, HDRI, or PBR texture used in the scene so `creative-director` can include it in `production_plan.json` and `CREDITS.txt`:
- **Procedural meshes created in `bpy`:** `license: "Original (procedural bpy)"`, commercial safe.
- **Poly Haven HDRIs/textures/models:** `license: "CC0"`, commercial safe, attribution not required (include source URL).
- **Poly Pizza / Sketchfab assets:** Verify `CC0` or `CC-BY` license before import; never ship `CC-BY-NC` or `NoDerivs` assets for commercial client deliverables; record exact author, asset title, license, and URL.
