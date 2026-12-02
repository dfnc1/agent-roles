---
name: rough-cut-and-nle-handoff
description: >-
  Performs fast CPU-only automated silence, motion, and word-based rough cutting
  with partial-lossless smart cuts using WyattBlue/auto-editor, and exports structural
  timelines (.fcpxml, .xml, .edl, .otio) for DaVinci Resolve, Premiere Pro, or Kdenlive.
---

# Rough Cut & NLE Timeline Handoff

Removes dead air, stumbles, and long pauses rapidly on CPU using `auto-editor` v31.11.0 (multi-threaded Nim static binary) and exports editable timelines when human polish in an NLE is desired.

Read [references/nle-interchange-notes.md](references/nle-interchange-notes.md) for NLE format choices, Python 3.13 OTIO fallback rules, and WSL↔Windows relinking notes.

## Procedure

### 1. Silence & Pacing Rough Cut (`auto-editor`)
Keep `src/` read-only and write outputs to `renders/edit/`:

```bash
# Talking-head / tutorial silence trim with natural breathing margin
auto-editor src/talk.mp4 \
  --edit audio:threshold=4% \
  --margin 0.15sec,0.25sec \
  --output renders/edit/talk_rough.mp4
```

- Adjust `--margin` tighter (`0.08sec,0.12sec`) for energetic Shorts/Reels/TikTok, or looser (`0.2sec,0.35sec`) for calm tutorials/podcasts.
- Use `--edit "(or audio:4% motion:2%)"` for screen recordings where silent UI actions should be preserved.
- Inspect the output duration and check 3+ contact-sheet frames before chaining further edits.

### 2. Export Structural NLE Timelines (`.fcpxml` / `.xml` / `.edl` / `.otio`)
- From `auto-editor`: add `--export resolve` (`.fcpxml`), `--export premiere` (`.xml`), `--export kdenlive`, `--export shotcut`, or `--export clip-sequence`.
- From multi-clip `ffmpeg-skill` assemblies: use `ffmpeg-skill` timeline export to write native `.otio`, `.fcpxml`, or `.edl` (zero extra Python deps).
- Always state honestly in the handoff note that structural timeline exports preserve cuts/clips/markers while dropping color grades, complex filters, and stylized captions, and note WSL path relinking if opening in a Windows NLE.
