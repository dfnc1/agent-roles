# Studio Lighting & Color Management Reference (Blender 5.x)

## 1. Exact sRGB Hex to Blender Linear RGB Conversion

Blender shader inputs (`Principled BSDF` Base Color, Emission Color, Light Color) operate in **linear scene-referred RGB**, whereas CSS / `brand-kit.tokens.json` hex strings are **sRGB**. Assigning raw `int(hex, 16) / 255.0` washes out colors dramatically.

```python
def srgb_channel_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_to_linear_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.strip().lstrip("#")
    r = srgb_channel_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_channel_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_channel_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)
```

## 2. Verified Color Management Matrix (Blender 5.2.2 LTS)

| Goal | `view_transform` | `look` | Notes |
|---|---|---|---|
| Hero studio product render (cinematic) | `'AgX'` | `'AgX - Medium High Contrast'` or `'AgX - Punchy'` | Smooth highlight rolloff, no harsh channel clipping |
| Soft editorial / pastel packaging | `'AgX'` | `'AgX - Base Contrast'` | Preserves delicate midtones |
| Brand-hex-accurate product / web glTF parity | `'Khronos PBR Neutral'` | `'None'` | Industry standard for matching exact brand sRGB swatches + Three.js/glTF viewers |
| Flat graphic / stylized 2.5D UI icon | `'Standard'` | `'None'` | 1:1 sRGB mapping for flat matte/emissive graphics |

## 3. EEVEE Studio 3-Point Rig Baseline (Subject ~`0.2m`–`0.4m` tall at Origin)

| Light | Type | Position `(X, Y, Z)` m | Size / Spread | Power (W) | Color Tint |
|---|---|---|---|---|---|
| `Key_Softbox` | `AREA` (`RECTANGLE`) | `(1.1, -1.2, 1.3)` | `1.0m × 0.8m` | `90–140` | Neutral-warm `(1.0, 0.98, 0.95)` |
| `Fill_Softbox` | `AREA` (`RECTANGLE`) | `(-1.3, -0.9, 0.7)` | `1.4m × 1.0m` | `25–45` | Cool-neutral `(0.94, 0.97, 1.0)` |
| `Rim_Strip` | `AREA` (`RECTANGLE`) | `(-0.4, 1.3, 1.2)` | `0.35m × 1.1m` | `65–110` | Crisp white `(0.98, 0.99, 1.0)` |

- Aim every studio light at `Target_Empty` (`(0, 0, subject_mid_z)`) via a `TRACK_TO` constraint (`track_axis = 'TRACK_NEGATIVE_Z'`, `up_axis = 'UP_Y'`) so lights stay aimed accurately when repositioning.
- Always inspect contact shadows under the object base: ensure `scene.eevee.use_shadows = True` and keep the resting mesh's lowest vertex at `Z = 0.0` (verified by bounding box `min_z`).

## 4. Poly Haven CC0 Asset Policy

- Poly Haven HDRIs, PBR textures, and models are published under **CC0 1.0** (`https://polyhaven.com/license`) — safe for commercial delivery with zero attribution requirement (still log `license: "CC0"` + source URL in `production_plan.json` for audit completeness).
- Prefer `1K` or `2K` HDRIs and textures for EEVEE product scenes; avoid `8K`/`16K` maps that bloat RAM and slow headless startup on CPU/iGPU hosts.
