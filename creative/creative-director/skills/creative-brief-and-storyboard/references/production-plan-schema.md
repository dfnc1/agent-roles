# Production Plan Schema (`production_plan.json`)

Every non-trivial production coordinated by `creative-director` uses one machine-validated `production_plan.json` file checked by `scripts/creative_gate_tool.py validate-plan`.

## Required Top-Level Fields

```json
{
  "schema_version": "1.0.0",
  "project_id": "promo-app-v1",
  "title": "App Launch 30s Vertical Explainer",
  "commercial": true,
  "workflow_mode": "audio_first",
  "polish_tier": "clean_simple",
  "excluded_elements": ["3d-renders", "bgm-ducking", "karaoke-kf", "decorative-gradients"],
  "delivery_profile": "universal_9x16",
  "target_duration_s": 30.0,
  "fps": 30,
  "copy_spine": {
    "viewer": "Indie developers tired of slow manual deployments",
    "promise": "Ship zero-downtime builds in under 60 seconds",
    "mechanism": "Single declarative CLI pipeline with instant rollback",
    "next_step": "Run the quickstart command linked below"
  },
  "shots": [
    {
      "shot_id": "SH-01",
      "scene": "Hook",
      "tc_in": 0.0,
      "tc_out": 3.5,
      "duration_s": 3.5,
      "owner_role": "creative-motion-animator",
      "shot_size": "UI",
      "camera_motion": "static",
      "visual_action": "Terminal command types in and green deployment badge snaps in.",
      "on_screen_text": "Deploy in 60s.",
      "vo_text": "Still babysitting broken deploys at midnight?",
      "sfx_music_cue": "subtle keyboard click + low percussive hit at 1.8s",
      "asset_refs": ["AST-001"],
      "status": "planned"
    }
  ],
  "assets": [
    {
      "asset_id": "AST-001",
      "kind": "font",
      "path": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
      "source_url": "https://github.com/liberationfonts/liberation-fonts",
      "license": "SIL-OFL-1.1",
      "attribution": "Liberation Fonts (SIL OFL 1.1)",
      "sha256": ""
    }
  ],
  "decision_log": [
    {
      "timestamp_utc": "2026-12-02T08:00:00Z",
      "category": "format",
      "subject": "delivery_profile",
      "decision": "Use universal_9x16 safe core for simultaneous Shorts/Reels/TikTok publishing",
      "rationale": "Avoids three separate caption/title layouts while keeping text clear of UI chrome."
    }
  ]
}
```

## Validation Rules Enforced by `creative_gate_tool.py`

1. **`workflow_mode`**: Must be `audio_first` or `visual_first`.
2. **`polish_tier`** *(optional, backward-compatible default `clean_simple`)*: Must be `raw_lofi`, `clean_simple`, or `studio_polished`. Assigning `creative-3d-artist` or `creative-motion-animator` under `raw_lofi` emits a scope-creep warning.
3. **`excluded_elements[]`** *(optional)*: Explicit list of non-empty strings naming aesthetics, effects, or layers specialists must NOT add (e.g., `"bgm"`, `"karaoke-kf"`, `"brand-kit-dtcg"`, `"3d"`).
4. **`delivery_profile`**: Must match a key in `delivery-profiles.json` (`youtube_16x9`, `universal_9x16`, `reels_9x16`, `tiktok_9x16`, `shorts_9x16`, `square_1x1`, `podcast_audio`).
3. **`shots[]`**:
   - Unique `shot_id` (`SH-01`, `SH-02`, ...), monotonic non-overlapping `tc_in < tc_out`, `abs((tc_out - tc_in) - duration_s) <= 0.05`.
   - `owner_role` must be one of the 5 specialist roles: `creative-video-editor`, `creative-motion-animator`, `creative-audio-caption`, `creative-visual-designer`, `creative-3d-artist`.
   - Every `asset_refs` entry must resolve to a declared `assets[].asset_id`.
   - Total shot timeline end must match `target_duration_s` within ±1.0 s (warn beyond ±0.5 s).
4. **`assets[]` Commercial License Gate**:
   - Allowed for `commercial: true`: `CC0`, `CC-BY-4.0`, `CC-BY-3.0`, `SIL-OFL-1.1`, `MIT`, `Apache-2.0`, `MPL-2.0`, `PUBLIC-DOMAIN`, `OWNED`, `COMMERCIAL-LICENSED`.
   - Blocked (ERROR) when `commercial: true`: `UNKNOWN`, `CC-BY-NC`, `CC-BY-NC-SA`, `CC-BY-NC-ND`, `CC-BY-ND`, `CC-BY-SA`.
   - Any `CC-BY-*` asset requires a non-empty `attribution` string (auto-compiled into `CREDITS.txt` via `render-credits`).
5. **`decision_log[]`**: Append-only entries recording `timestamp_utc`, `category`, `subject`, `decision`, and `rationale`.
