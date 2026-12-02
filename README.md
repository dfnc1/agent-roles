# Roles-Agent

Source repository for specialized Antigravity (`agy`) role agents. Each narrow role is packaged as one native Antigravity plugin (`plugin.json`, `skills/`, optional `rules/`, optional `agents/`, optional `mcp_config.json`) and installed globally across all workspaces.

## Conventions

- **One plugin per role**, named in lowercase kebab-case with a domain prefix (for example `cyber-cve-researcher`), because `agy plugin list` displays installed plugins in a flat global namespace.
- **Directory layout**: `<domain>/<role-name>/` contains the native plugin root.
- **Reuse first**: shared skills (such as `deep-research`, `role-builder`, `security-audit`, `pdf`, `antislop*`) and shared MCP servers (`ddg-search`, `fetch`, `codebase-memory-mcp`) live globally under `~/.gemini/config/` and are never duplicated inside individual plugins.
- **No global context pollution**: role-specific rules use `trigger: model_decision` or `trigger: glob` inside `rules/<name>.md`, not always-on `AGENTS.md`.
- **No secrets in files**: credentials are never committed or written into configs.

## Domains

| Domain | Catalog | Built Plugins |
|---|---|---|
| `cybersecurity` | [cybersecurity/README.md](cybersecurity/README.md) | 12 / 12 complete (`cyber-cve-researcher`, `cyber-auditor`, `cyber-architect`, `cyber-implementer`, `cyber-incident-responder`, `cyber-threat-intel`, `cyber-forensics`, `cyber-pentester`, `cyber-risk-manager`, `cyber-compliance`, `cyber-lead`, `cyber-educator` — `v0.1.0`–`v0.2.0`) |
| `creative` | [creative/README.md](creative/README.md) | 3 / 6 complete — Batch 1 installed (`creative-director`, `creative-video-editor`, `creative-motion-animator` `v0.1.0`); Batch 2 (`creative-audio-caption`, `creative-visual-designer`) & Batch 3 (`creative-3d-artist`) planned |

## Build and Install Workflow

Use the global `role-builder` skill to research, audit, assemble, validate (`agy plugin validate <dir> --strict` and `upk audit <dir> --agent agy`), install (`agy plugin install <dir>`), and test each new role plugin.
