# Creative Video Editor (`creative-video-editor`)

Non-destructive, CPU-only Linux/WSL video editor and post-production specialist plugin pairing pinned **`ffmpeg-skill@4.39.0`** (MIT, 12-tool stdio MCP exclusive to this plugin), **`WyattBlue/auto-editor` v31.11.0** (Public Domain static Nim binary), and local **FFmpeg 8**.

## Contents

- **Declarative Agent** (`agents/creative-video-editor.md`): `creative-video-editor` (`mainAgent: true`, `subagent: true`).
- **Exclusive MCP** (`mcp_config.json`): Pinned `ffmpeg-skill@4.39.0` (`npx -y ffmpeg-skill@4.39.0 mcp`, 12 core tools, Python stdlib + local FFmpeg, zero API keys, `-protocol_whitelist file`).
- **Rule** (`rules/video-editor-hygiene.md`): `model_decision` rule enforcing non-destructive `src/` protection, probe-first / verify-last workflow, CPU proxy & smart-cut efficiency, BT.709 + `+faststart` + `-use_editlist 0` delivery encoding, and honest NLE handoff limits.
- **Skills (4)**:
  - `ingest-proxy-and-analysis` — Probing (VFR/HDR/alpha/audio), 720p CPU proxies, scene/beat detection, and rough speech transcripts.
  - `rough-cut-and-nle-handoff` — `auto-editor` silence/motion rough cuts and `.fcpxml`/`.xml`/`.edl`/`.otio` NLE export (`references/nle-interchange-notes.md`).
  - `assembly-compositing-and-audio` — `ffmpeg-skill` assembly, alpha overlay compositing, safe-zone reframing, HDR→SDR, and guarded FFmpeg escape hatch (`references/ffmpeg-cpu-presets.md`).
  - `delivery-qa-and-visual-review` — Final MP4 encode to `out/`, local `ffprobe` + contact-sheet check, and handoff to `creative-director`.

## Local CLI Prerequisites (Key-Free)

- `ffmpeg` & `ffprobe` (system)
- `auto-editor` v31.11.0 (`~/.local/bin/auto-editor`)
- `npx -y ffmpeg-skill@4.39.0` (Node >= 22)

## Example Invocations

```bash
agy --agent creative-video-editor
```
