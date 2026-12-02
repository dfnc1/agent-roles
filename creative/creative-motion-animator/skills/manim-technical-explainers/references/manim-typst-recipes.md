# LaTeX-Free Manim Community (`manim[typst]==0.22.1`) Recipes

Manim Community `v0.22.1` (MIT) supports **Python 3.14 natively** and renders cleanly on CPU via Cairo/Pango + **Typst** with **zero LaTeX/TeXLive install**.

## 1. Invocation via `uv` (Pinned, No Global Venv Pollution)

```bash
# Fast low-quality draft (480p15) for rapid layout iteration:
uv run --with "manim[typst]==0.22.1" manim -ql \
  --media_dir renders/motion/manim_media \
  renders/motion/scene.py ExplainerScene

# Final 1080p30 opaque MP4 (or add -t for transparent MOV/PNG overlay):
uv run --with "manim[typst]==0.22.1" manim -qh --fps 30 \
  --media_dir renders/motion/manim_media \
  renders/motion/scene.py ExplainerScene

# Vertical 9:16 (1080x1920 @ 30fps):
uv run --with "manim[typst]==0.22.1" manim -r 1080,1920 --fps 30 \
  --media_dir renders/motion/manim_media \
  renders/motion/scene.py VerticalExplainerScene
```

## 2. LaTeX-Free Text, Equations & Vector Rules

- **Never use `Tex()` or `MathTex()`** (they require `latex`/`dvisvgm` from TeX Live).
- **Use Pango `Text()` / `MarkupText()`** for clean labels with installed fonts (`font="Liberation Sans"` or `"Ubuntu"`).
- **Use `Typst()` / `MathTypst()`** (bundled with `manim[typst]`) for equations, formulas, and structured technical callouts.
- **Use `SVGMobject()`** to import vector icons or diagrams exported by `creative-visual-designer` (`d2` / `typst`) and animate them smoothly with `DrawBorderThenFill`, `TransformMatchingShapes`, and `LaggedStart`.
- Always check extracted frames with `ffmpeg` + `read_file` to verify zero overlapping labels and safe-zone clearance.
