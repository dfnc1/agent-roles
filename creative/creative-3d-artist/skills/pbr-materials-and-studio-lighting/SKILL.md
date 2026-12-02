---
name: pbr-materials-and-studio-lighting
description: >-
  Authors Principled BSDF PBR materials, 3-point studio and cyclorama lighting
  rigs, Poly Haven CC0 HDRIs, and intentional AgX vs. Khronos PBR Neutral color
  management synchronized with brand-kit.tokens.json.
---

# PBR Materials & Studio Lighting

Builds physically plausible materials, clean studio lighting, and brand-faithful color management in Blender 5.x without noisy multi-bounce GPU renders or generic plastic/neon AI aesthetics.

Read [references/studio-lighting-and-color-management.md](references/studio-lighting-and-color-management.md) for linear sRGB conversion, Principled BSDF material ranges, and 3-point lighting recipes.

## Procedure

### 1. Choose Color Management Deliberately
Configure `scene.view_settings` before dialing in light intensities or material colors:
- **Cinematic / Photoreal Product Staging:** `view_transform = 'AgX'`, `look = 'AgX - Medium High Contrast'` (or `'AgX - Punchy'` for bold editorial contrast; `'AgX - Base Contrast'` for soft packaging).
- **Brand-Color-Exact Product / E-Commerce / glTF Web Parity:** `view_transform = 'Khronos PBR Neutral'`, `look = 'None'` — prevents AgX hue/saturation shifts on exact brand hex colors while still handling specular highlights cleanly.
- **Flat Stylized / Motion-Overlay 3D Icons:** `view_transform = 'Standard'`, `look = 'None'` when matching flat 2D `creative-visual-designer` brand plates 1:1.

### 2. Sync Brand Palette from `brand-kit.tokens.json`
When the project has `assets/visuals/brand-kit.tokens.json`, pull exact hex colors from it instead of inventing new colors.
- Always convert sRGB hex (`#RRGGBB`) to **linear RGB** (`c_lin = ((c + 0.055) / 1.055) ** 2.4` for `c > 0.04045`, else `c / 12.92`) before assigning `Principled BSDF.inputs["Base Color"].default_value = (r, g, b, 1.0)`.
- Follow `antislop` restraint: avoid unmotivated dark-void cyan/magenta neon rim lights and oversaturated rainbow emissive glows unless explicitly specified in the creative brief.

### 3. Author Clean Principled BSDF Materials
Use Blender's **Principled BSDF** (node trees are enabled by default in Blender 5.x; only set `use_nodes = True` when `bpy.app.version < (5, 0, 0)`) with realistic micro-variation:
- **Matte / Powder-Coated / Ceramic:** `Metallic = 0.0`, `Roughness = 0.45–0.75`, subtle `Coat Weight = 0.0–0.15`.
- **Anodized / Brushed Metal:** `Metallic = 1.0`, `Roughness = 0.18–0.38`, realistic albedo (`0.55–0.90` linear luminance — real metals are rarely pure dark black or clipped `1.0`).
- **Clear Glass / Acrylic (EEVEE-safe):** `Roughness = 0.02–0.08`, `IOR = 1.49–1.52`, `Transmission Weight = 0.85–0.95` (enable EEVEE raytracing `scene.eevee.use_raytracing = True` if glass refractions are hero features; otherwise use crisp specular reflection + subtle alpha to keep render times under seconds).
- **Textures (CC0):** Import PBR texture sets (`Base Color`, `Roughness`, `Normal`) from **Poly Haven** (100% CC0) when surface grain/fabric/wood is needed; ensure non-color maps (`Roughness`, `Metallic`, `Normal`) have `image.colorspace_settings.name = 'Non-Color'`.

### 4. Stage Studio Lighting & World Environment
Choose one clean lighting approach matched to the shot:
- **3-Point Studio Softbox Rig (Default for Products):**
  - **Key Area Light (`RECTANGLE`):** Warm-neutral (`5400–6000K` / subtle warm tint), 35–45° off camera axis, elevated 30–40°, large softbox size (`1.2m–2.0m`) for smooth specular rolloff.
  - **Fill Area Light (`RECTANGLE`):** Cooler/neutral subtle fill on opposite side at `25–40%` of key power (maintains form modeling instead of flat wash).
  - **Rim / Back Area Light (`RECTANGLE`):** Crisp edge separation from behind/above (`45–70%` of key power) so dark or matte silhouettes pop cleanly off dark or transparent backgrounds.
- **Cyclorama Backdrop vs. Transparent Alpha:**
  - For opaque hero stills/turntables, place a smooth curved L-cyclorama (`Studio_Backdrop`) in `00_Studio` with matte `Roughness = 0.85`.
  - For transparent compositing passes handed to `creative-video-editor` or `creative-motion-animator`, hide the cyclorama and set `scene.render.film_transparent = True`.
- **HDRI Environment:** Use a subtle Poly Haven CC0 studio HDRI (or clean gradient World shader at `strength = 0.25–0.5`) to feed realistic metallic reflections without washing out key/rim contrast.

### 5. Verify Lighting Visually
Render a quick 16-sample EEVEE check frame (or call `look` with `shading="rendered"` in Live MCP) and inspect highlights, shadow grounding (contact shadow under the hero base), and brand hex legibility before locking final renders.
