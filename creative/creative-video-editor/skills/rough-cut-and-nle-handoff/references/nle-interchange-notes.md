# NLE Timeline Interchange Notes (CPU-Only WSL)

## Tool Priority for Timeline Export

1. **`auto-editor --export <target>` (Primary for rough cuts & transcript cuts — zero Python deps)**
   - Supports direct export (and import) for:
     - `premiere` (FCP7 XML `.xml`)
     - `resolve` / `final-cut-pro` (FCPXML 1.10 / 1.11 `.fcpxml`)
     - `shotcut` (`.mlt`)
     - `kdenlive` (`.kdenlive`)
     - `clip-sequence` / CMX 3600 `.edl`
   - Supports timeline markers (`--marker`) to highlight review points or B-roll cues inside the NLE.
2. **`ffmpeg-skill` `render --export-timeline` (Primary for multi-clip editorial assemblies)**
   - Exports native `.otio`, `.fcpxml`, and `.edl` directly using pure Python stdlib (native Python 3.14, zero C++ build).
3. **`OpenTimelineIO` Python API (Fallback ONLY for complex custom timeline transforms)**
   - **Python 3.14 wheel warning:** `OpenTimelineIO==0.18.1` ships prebuilt Linux wheels up to `cp313` only. Always invoke via `uv run --python 3.13 --with OpenTimelineIO==0.18.1 --with OpenTimelineIO-Plugins ...` so `uv` uses prebuilt wheels instead of compiling C++/CMake.

## Round-Trip Fidelity Reality Check

- **Preserved reliably:** Track structure, clip in/out cuts, gaps, basic speed changes, clip names, and timeline markers.
- **Dropped or approximated across NLEs:** Color grading/LUTs, third-party VFX plugins, complex keyframed motion transforms, and ASS/karaoke captions. Always disclose this to the user before handoff.

## WSL ↔ Windows NLE Path Handling

- When exporting a timeline that the user will open in **Windows DaVinci Resolve, Premiere Pro, or Kdenlive**, Linux `/home/<user>/...` paths appear as `Media Offline` unless either:
  - Source media is placed in a shared project folder copied/accessible via `\\wsl$\Ubuntu\home\...` or `/mnt/c/...` (after Linux rendering finishes), OR
  - The user uses the NLE's **Relink Media** dialog pointing to the `src/` folder (standard 2-click studio workflow).
