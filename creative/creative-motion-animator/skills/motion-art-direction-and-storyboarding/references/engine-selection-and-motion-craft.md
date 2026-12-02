# Engine Selection & Motion Craft Reference (CPU-Only WSL)

## 1. Deterministic Engine Selection Matrix

| Use Case | Recommended Engine | License | Why |
|---|---|---|---|
| UI product promos, kinetic typography, SaaS demos, lower-thirds, animated web/SVG charts, social overlays | **HyperFrames** (`hyperframes@0.10.8`, local CLI) | **Apache-2.0** (OSI) | Zero per-project `node_modules`, HTML/CSS/SVG + GSAP/Anime.js v4, native MP4 + transparent VP9 WebM (`yuva420p`) + ProRes alpha, built-in `lint`/`check`/`snapshot`. |
| Math derivations, algorithms, graphs/trees, coordinate geometry, smooth Bézier/SVG path morphing | **Manim Community** (`manim[typst]==0.22.1` via `uv`) | **MIT** (OSI) | Pure Cairo CPU vector speed, native Python 3.14, **zero LaTeX/TeXLive** via Pango + Typst, `-t` transparent export. |
| Fast multi-step animated architecture/sequence diagrams | **D2** (`--animate-interval`, when installed) | **MPL-2.0** | Sub-second single Go binary, zero browser needed for animated SVG/GIF/MP4. |
| Existing React/TS codebase explicitly requesting `<Player>` or React video templates | **Remotion** *(ONLY after license gate)* | **Source-Available** | Free ONLY for individuals, non-profits, and companies **<= 3 people** (paid seat/render fees for 4+). |
| >3-person team insisting on imperative TS generator scenes (Motion Canvas style) | **Revideo** (`midrender/revideo`, optional) | **MIT** (OSI) | Headless CLI rendering (set `DISABLE_TELEMETRY=true`); Motion Canvas itself lacks a headless CLI. |

## 2. Motion Choreography Craft Rules

- **No linear robotic motion:** Default to crisp deceleration (`power3.out` / `cubic-bezier(0.22, 1, 0.36, 1)`) for entrances, brisk acceleration (`power2.in`) for exits, and subtle overshoot (`back.out(1.2)`) only on deliberate hero accents.
- **Readable holds:** Every headline or metric card must remain legible for at least `1.2s + 0.06s * word_count` (never flash text faster than a viewer can read).
- **Stagger discipline:** Stagger list items or letter groups by `40–80 ms` so the eye tracks hierarchy without dragging pacing.
- **Safe-zone compliance (`1080x1920` `universal_9x16`):** Keep all titles, lower-thirds, and key UI callouts inside `x: 120..888 px`, `y: 300..1248 px`. On `1920x1080` (`youtube_16x9`), keep 5% outer margin and 14% bottom clearance for the player scrub bar.
- **CPU-safe CSS rules:** Animate `transform` and `opacity` (compositor-friendly); avoid animating `filter: blur()`, `box-shadow` spread, or complex WebGL shaders on software GL.
