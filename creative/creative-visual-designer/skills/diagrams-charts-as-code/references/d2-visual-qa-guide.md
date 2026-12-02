# D2 (`v0.10.1` + TALA) & Chart Visual QA Guide

`d2` v0.10.1 bundles the **TALA** layout engine under MPL-2.0 and renders **SVG, PNG, and GIF directly with ZERO browser dependency**.

## 1. Verified Zero-Browser Commands

```bash
# Crisp static PNG with TALA layout (zero Chromium!)
d2 --layout=tala --pad=40 assets/visuals/arch.d2 assets/visuals/arch.png

# Resolution-independent SVG (can also be rasterized at any width via resvg)
d2 --layout=tala --pad=40 assets/visuals/arch.d2 assets/visuals/arch.svg
resvg --width 1920 assets/visuals/arch.svg assets/visuals/arch_1920.png

# Dark-theme diagram using brand tokens
d2 --layout=tala --theme=200 --pad=40 assets/visuals/arch.d2 assets/visuals/arch_dark.png
```

## 2. Closed Visual-QA Loop (Adapted from D2 Craft Principles)

1. Keep diagrams scannable: max 7–12 primary nodes per view; group subsystems in clear containers rather than creating spaghetti arrows.
2. Choose layout intentionally: `--layout=tala` for clean architectural hierarchy, `--layout=elk` for dense orthogonal pipelines, `--layout=dagre` for simple linear flows.
3. Render PNG and **always inspect via `read_file`**: check for overlapping edge labels, clipped text inside nodes, unreadable dark-on-dark contrast, or awkward aspect ratio (adjust `direction: right` for 16:9 slides vs. `direction: down` for 9:16 vertical videos!).
4. For **real quantitative data charts** (bar, line, scatter, distribution), render via Python `matplotlib` (`uv run --no-project --with matplotlib`) to SVG -> `resvg` PNG, enforcing `antislop-ui` chart hygiene: question-driven title, direct labels, zero invented metrics, and `>= 3:1` adjacent series contrast.
