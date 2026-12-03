# agent-roles

A collection of modular, single-responsibility AI agent roles organized by domain. Each role is packaged as a self-contained plugin combining declarative agent prompts, progressive-disclosure skills, scoped hygiene rules, and deterministic local CLI tooling.

The plugins follow the native Antigravity (`agy`) plugin specification (`plugin.json`), while keeping every skill (`SKILL.md`), agent profile, and Python helper script portable for other coding agent harnesses.

## Domains

| Domain | Roles | Versions | Scope & Highlights | Catalog |
|---|---|---|---|---|
| `security` | 12 | `v0.1.0` - `v0.2.0` | Full ENISA ECSF 12-role map aligned with NIST NICE v2.2.0, OWASP ASVS/LLM, MITRE ATT&CK/ATLAS, and key-free local scanners (`opengrep`, `trivy`, `zizmor`, `betterleaks`, `osv-scanner`, `syft`) | [security/README.md](security/README.md) |
| `creative` | 6 | `v0.2.0` | CPU-only Linux/WSL production suite (video editing, 2D motion, ID/EN voiceover & captions, static visuals/diagrams, Blender 5.x 3D staging) with `polish_tier` anti-over-design ceilings and deterministic FFmpeg QA | [creative/README.md](creative/README.md) |

<details>
<summary>All 18 roles at a glance</summary>

### Security (`security/`)
- `cyber-lead`: CISO coordinator, multi-role routing, NIST SP 800-55 metrics, Go-Live/ATO release gates (`v0.1.0`)
- `cyber-auditor`: Read-only secrets, IaC/CI-CD hardening, and NIST SP 800-53A control assessments (`v0.2.0`)
- `cyber-cve-researcher`: OSV/GHSA/KEV/EPSS dossiers, SBOM reachability, SSVC prioritization, OpenVEX (`v0.2.0`)
- `cyber-architect`: DFD decomposition, STRIDE/LINDDUN, MITRE ATLAS & OWASP LLM threat modeling, Security ADRs (`v0.2.0`)
- `cyber-implementer`: CWE root-cause fixes, build/runtime hardening, automated security regression tests (`v0.2.0`)
- `cyber-threat-intel`: IOC extraction/defanging, STIX 2.1 + TLP 2.0 bundles, ATT&CK/ATLAS & Diamond Model mapping (`v0.2.0`)
- `cyber-incident-responder`: Alert triage, evidence-preserving containment, Sigma detection rules, post-incident reviews (`v0.1.0`)
- `cyber-forensics`: Read-only evidence manifests, SHA-256 chain of custody, UTC super-timelines, static triage (`v0.1.0`)
- `cyber-pentester`: Authorized/lab-scope RoE planning, attack surface mapping, minimal-impact PoCs, CVSS v4.0 reports (`v0.1.0`)
- `cyber-risk-manager`: NIST SP 800-30r1 risk assessments, C-SCRM vendor reviews, risk register governance (`v0.1.0`)
- `cyber-compliance`: ISO/IEC 27001:2022 SoA crosswalks, DPIAs, security policies, audit readiness matrices (`v0.1.0`)
- `cyber-educator`: Role-based security curricula, defensive coding labs, CISA CTEP tabletop exercises (`v0.1.0`)

### Creative (`creative/`)
- `creative-director`: Creative briefs, Audio-First scripts, shot-list validation, 5-role routing, delivery QA gate (`v0.2.0`)
- `creative-video-editor`: Non-destructive rough cuts (`auto-editor`), `ffmpeg-skill` MCP compositing, NLE export (`.fcpxml`/`.edl`/`.otio`) (`v0.2.0`)
- `creative-motion-animator`: CPU-only 2D motion graphics via local HyperFrames CLI and LaTeX-free Manim (`manim[typst]`) (`v0.2.0`)
- `creative-audio-caption`: Indonesian/English TTS (`edge-tts`, `sherpa-onnx`), `faster-whisper` word alignment, `.srt`/`.ass` captions, EBU R 128 mastering (`v0.2.0`)
- `creative-visual-designer`: W3C DTCG design tokens, high-CTR thumbnails with mobile-shelf legibility QA, Typst/Satori/resvg plates, D2 diagrams (`v0.2.0`)
- `creative-3d-artist`: Metric Blender 5.x blockouts, PBR studio lighting, EEVEE/Workbench renders, glTF/GLB export (`v0.2.0`)

</details>

## Repository Layout

Each plugin lives under `<domain>/<role-name>/` with a predictable anatomy:

```text
agent-roles/
├── security/
│   ├── README.md
│   └── cyber-<role>/
│       ├── plugin.json          # Plugin manifest (MIT)
│       ├── README.md            # Role docs and local CLI examples
│       ├── agents/<role>.md     # Declarative agent profile (mainAgent + subagent)
│       ├── rules/<hygiene>.md   # Scoped model_decision / glob guardrails
│       ├── skills/<skill>/      # Progressive-disclosure SKILL.md + references/
│       └── scripts/*.py         # Offline stdlib Python helpers & validators
└── creative/
    ├── README.md
    └── creative-<role>/
        ├── plugin.json
        ├── agents/
        ├── rules/
        ├── skills/
        ├── scripts/
        └── mcp_config.json      # Optional plugin-scoped MCP (creative-video-editor only)
```

## Quick Start

### Install with Antigravity (`agy`)

Clone the repository and install only the roles you need, or install a whole domain:

```bash
git clone https://github.com/dfnc1/agent-roles.git
cd agent-roles

# Install individual roles
agy plugin install ./security/cyber-auditor
agy plugin install ./security/cyber-cve-researcher
agy plugin install ./creative/creative-director

# Or install an entire domain
for dir in ./security/cyber-*; do agy plugin install "$dir"; done
for dir in ./creative/creative-*; do agy plugin install "$dir"; done
```

Verify installed plugins:

```bash
agy plugin list
```

### Use in Any Workspace

Run a role directly as the primary agent inside a target project:

```bash
cd /path/to/your-project
agy --agent cyber-auditor
```

Or invoke a role from your normal chat session by name:

- Specialist task: *"Use `cyber-auditor` to check this repository for hardcoded secrets, Dockerfile risks, and GitHub Actions hardening gaps."*
- Multi-role coordination: *"Use `cyber-lead` to plan and sequence a pre-release security review for this project."*
- Media workflow: *"Use `creative-director` with `polish_tier: clean_simple` to plan a 60-second product walkthrough."*

### Using with Other Agent Harnesses

Every role keeps its workflows in standard `skills/<name>/SKILL.md`, persona definitions in `agents/<name>.md`, and deterministic helpers in `scripts/*.py`. You can copy or point other agent tools (Claude Code, Codex, OpenCode, Cursor, or universal packagers such as `upk`) directly at any role directory or its `skills/` folder.

## Design Conventions

- **One plugin per role**: Named in lowercase kebab-case with a domain prefix (`cyber-*`, `creative-*`) so flat global namespaces stay collision-free.
- **Deterministic tooling first**: Roles pair instructions with key-free local CLIs and stdlib Python scripts for repeatable audits, ledgers, and QA gates instead of relying on prose alone.
- **No global context pollution**: Role rules live in `rules/<name>.md` with `trigger: model_decision` or `trigger: glob`, never always-on global instruction files.
- **Reuse shared dependencies**: Global skills (such as `security-audit`, `opengrep`, `antislop*`, `deep-research`) and shared MCP servers (`codebase-memory-mcp`, `blender`) are referenced instead of duplicated per plugin.
- **No committed secrets or host-specific paths**: Credentials stay outside the repo, and script fallbacks use portable relative paths.

## Validation Workflow

Before committing updates to a role plugin, validate the manifest and audit skill hygiene:

```bash
agy plugin validate <domain>/<role-name> --strict
upk audit <domain>/<role-name> --agent agy
```

## License

This repository and all bundled plugins are released under the [MIT License](LICENSE). Optional external CLI tools, MCP servers, and third-party shared skills referenced by individual plugins retain their respective upstream licenses.
