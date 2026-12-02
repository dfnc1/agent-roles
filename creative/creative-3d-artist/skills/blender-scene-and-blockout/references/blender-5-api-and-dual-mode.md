# Blender 5.x API Compatibility & Dual-Mode Reference

Verified empirically on Windows host **Blender 5.2.2 LTS** accessed from WSL Linux.

## 1. Blender 5.x Breaking Changes (Version-Safe Patterns)

| Feature | Blender 4.2 – 4.x | Blender 5.0 – 5.2+ LTS | Version-Safe `bpy` Pattern |
|---|---|---|---|
| EEVEE engine enum | `'BLENDER_EEVEE_NEXT'` | `'BLENDER_EEVEE'` (`'BLENDER_EEVEE_NEXT'` raises `TypeError`) | `engine = 'BLENDER_EEVEE_NEXT' if (4, 2, 0) <= bpy.app.version < (5, 0, 0) else 'BLENDER_EEVEE'` |
| Compositor node tree | `scene.use_nodes = True; scene.node_tree` | `scene.compositing_node_group` (`scene.node_tree` removed) | Check `hasattr(scene, 'compositing_node_group')` before falling back to `scene.node_tree` |
| Bloom / Glare | Compositor Glare node (`use_bloom` removed) | Compositor Glare node (`use_bloom` removed) | Use subtle Glare (`FOG_GLOW`) in compositor only when motivated |
| Smooth shading | `bpy.ops.object.shade_smooth()` or `mesh.polygons.foreach_set('use_smooth', ...)` | `mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))` (headless-safe, no selection context issues) | Prefer direct data-API `foreach_set` over `bpy.ops` in headless scripts |
| Material / World nodes | `mat.use_nodes = True`; `world.use_nodes = True` | Node trees enabled by default (`use_nodes` emits `DeprecationWarning`, slated for removal in 6.0) | Set `use_nodes = True` only when `bpy.app.version < (5, 0, 0)` |
| OpenGL drawing | `gpu` module | `gpu` module (`bgl` removed) | Never import `bgl` |

## 2. Headless `bpy` Best Practices (No Context Errors)

In `--background` headless scripts, avoid operator calls that depend on active 3D viewport context (`bpy.ops.view3d.*`, `bpy.ops.object.mode_set` without an active object). Prefer direct `bpy.data` + `bmesh` APIs:

```python
import bmesh
import bpy

def select_eevee_engine() -> str:
    if (4, 2, 0) <= bpy.app.version < (5, 0, 0):
        return "BLENDER_EEVEE_NEXT"
    return "BLENDER_EEVEE"

def set_smooth_shading(mesh: bpy.types.Mesh, smooth: bool = True) -> None:
    if mesh.polygons:
        mesh.polygons.foreach_set("use_smooth", [smooth] * len(mesh.polygons))
        mesh.update()
```

## 3. WSL ↔ Windows Path Interop Rules

- When running Windows `blender.exe` from WSL, every path passed to `blender.exe` (both CLI arguments like `--python` / `.blend` and output paths like `scene.render.filepath` or `bpy.ops.export_scene.gltf(filepath=...)`) MUST be a Windows path (e.g., `\\wsl.localhost\Ubuntu\home\...` or `C:\...`).
- Use `scripts/blender_scene_tool.py win-path <linux-path> --ensure-parent` to convert output paths before passing them after `--` into a headless `bpy` script.
- Always pass `--python-exit-code 1` (built into `blender_scene_tool.py run-headless`) so Python tracebacks return a non-zero exit code instead of silently exiting `0`.

## 4. Dual Mode Selection (`live_mcp` vs `headless_cli`)

- **Live MCP (`mcp-for-blender`):** Best when the user has Blender GUI open and wants interactive staging, Poly Haven browser imports, or `look` multi-angle viewport captures. Always save `.blend` before destructive `execute_blender_code` calls.
- **Headless CLI (`blender_scene_tool.py run-headless`):** Best when Blender GUI is closed, when rendering deterministic multi-angle QA sheets, or when exporting `.glb` / PNG sequences in batch without disturbing a GUI session.
- **Forbidden without explicit user consent:** `generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video` (paid/cloud external generators in `mcp-for-blender`).
