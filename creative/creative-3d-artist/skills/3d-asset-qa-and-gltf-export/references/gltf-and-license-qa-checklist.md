# 3D Asset QA, glTF 2.0 Export & License Checklist

## 1. Visual QA Inspection Criteria (Mandatory Before Sign-Off)

Inspect both the **hero render** and the **4-angle contact sheet** (`front`, `three_quarter`, `side`, `top`) via `read_file` or MCP `look`:
- [ ] **Proportions & Silhouette:** Subject reads cleanly at thumbnail scale; no stretched axes or unintended facets.
- [ ] **Grounding & Intersections:** Base rests cleanly on `Z = 0.0` with natural contact shadow (or crisp alpha contour on `film_transparent = True`); zero z-fighting or intersecting parts.
- [ ] **Materials & Color Accuracy:** Highlights roll off smoothly; brand hex colors match `brand-kit.tokens.json` under the chosen `view_transform` (`AgX` or `Khronos PBR Neutral`).
- [ ] **Lighting & Readability:** Clear separation between hero and backdrop via key/fill/rim hierarchy; no blown-out clipped whites or crushed unreadable blacks.
- [ ] **Safe-Zone Framing:** Hero fits cleanly inside 16:9 or `universal_9x16` safe zones without edge cropping.

## 2. Blender 5.x glTF 2.0 Export Snippet (`assets/3d/exports/*.glb`)

```python
import bpy

# Select only hero meshes (exclude studio backdrop, cameras, and lights)
bpy.ops.object.select_all(action="DESELECT")
hero_col = bpy.data.collections.get("10_Hero")
if hero_col:
    for obj in hero_col.all_objects:
        if obj.type in {"MESH", "EMPTY"}:
            obj.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=win_glb_path,          # Windows path via wslpath -w when running blender.exe
    export_format="GLB",
    use_selection=True,
    export_apply=True,              # Apply modifiers (Bevel, Subdivision, Solidify)
    export_yup=True,                # Standard glTF +Y up
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False,
)
```

## 3. `@gltf-transform/cli@4.5.1` Verification Commands (MIT, Key-Free)

```bash
# Inspect scenes, meshes, vertex counts, bounding box, materials, textures
npx -y @gltf-transform/cli@4.5.1 inspect assets/3d/exports/hero.glb

# Optional web-delivery optimization (dedup, prune, weld, quantize)
npx -y @gltf-transform/cli@4.5.1 optimize assets/3d/exports/hero.glb assets/3d/exports/hero.opt.glb
```

## 4. Commercial Asset License Matrix

| Source | Default License | Commercial Delivery Allowed? | Required `production_plan.json` Entry |
|---|---|---|---|
| Procedural `bpy` mesh | Original | Yes | `"license": "Original"` |
| Poly Haven (HDRI / texture / model) | **CC0 1.0** | Yes (no attribution required) | `"source": "Poly Haven"`, `"license": "CC0"`, `"url": "..."` |
| Poly Pizza | CC-BY 3.0 / CC0 (varies) | Yes if CC0 or CC-BY (with credit) | Author, asset title, license, URL for `CREDITS.txt` |
| Sketchfab | Mixed (CC0 / CC-BY / **CC-BY-NC** / Standard) | **ONLY** if verified CC0 or CC-BY; **BLOCK** NC / Editorial | Exact license check + author + URL before import |
| Paid Cloud Generators (`generate_*` in `mcp-for-blender`) | Third-party ToS / credits | **BLOCKED** unless user explicitly approves | Explicit user consent record required |
