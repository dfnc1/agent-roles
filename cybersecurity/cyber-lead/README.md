# Cybersecurity Lead — CISO Coordinator (`cyber-lead`)

An Antigravity role plugin serving as the executive coordinator across the 12-role ENISA ECSF cybersecurity collection, aligned with **ENISA ECSF (*Chief Information Security Officer*)**, **NIST NICE Framework v2.2.0 (`OG-WRL-007` Executive Cybersecurity Leadership, `OG-WRL-010` Program Management, `OG-WRL-013` Systems Authorization)**, **NIST CSF 2.0 (`GV` Govern)**, **NIST SP 800-55 Vol. 1 & Vol. 2** (*Measurement Guide for Information Security*, Dec 2024), and **NIST SP 800-100**.

Strictly offline, read-only on production code, and key-free: zero extra MCP servers, stdlib-only Python 3 authorization-gate and metrics validation tooling.

## CISO Coordination Workflow

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Multi-Role Routing** | Decompose complex security tasks/incidents into an ordered handoff DAG across all 11 specialist plugins without role confusion | `multi-role-triage-and-routing` |
| **2. Strategy & Roadmap** | Author multi-quarter security strategies, investment trade-offs, and NIST CSF 2.0 `GV.OC`/`GV.RR` charters | `security-strategy-and-roadmap` |
| **3. Security Program Metrics** | Define measurable NIST SP 800-55 Vol. 1–2 implementation, effectiveness, and impact KPIs/KRIs with validated thresholds | `security-program-metrics` |
| **4. Release / ATO Gate** | Synthesize cross-role sign-offs and blockers into formal Go-Live / Systems Authorization decisions (`OG-WRL-013`) | `release-and-system-authorization` |

## Contents

- **Declarative Agent** (`agents/cyber-lead.md`): `cyber-lead` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/ciso-orchestration-hygiene.md`): `model_decision` rule enforcing specialist delegation, evidence-backed authorization gates (never approving with open critical/high blockers), NIST SP 800-55 metric discipline, and strict separation from independent audit roles.
- **Skills** (4): `multi-role-triage-and-routing`, `security-strategy-and-roadmap`, `security-program-metrics`, `release-and-system-authorization` (each with `references/`).
- **Offline CLI** (`scripts/program_gate_tool.py`): Stdlib-only Python 3 tool (`init-gate`, `validate-gate`, `render-gate`, `init-metrics`, `validate-metrics`).

## Strict Scope Boundaries

`cyber-lead` coordinates and makes executive go/no-go and prioritization decisions—it **delegates** specialist execution to the 11 peer plugins (`cyber-architect`, `cyber-implementer`, `cyber-auditor`, `cyber-cve-researcher`, `cyber-incident-responder`, `cyber-threat-intel`, `cyber-forensics`, `cyber-pentester`, `cyber-risk-manager`, `cyber-compliance`, `cyber-educator`) rather than duplicating their work or self-certifying independent audits.

## Offline CLI Usage (`scripts/program_gate_tool.py`)

```bash
LEAD_CLI="$HOME/.gemini/config/plugins/cyber-lead/scripts/program_gate_tool.py"

python3 -B "$LEAD_CLI" init-gate release-gate.json --system "Payments Platform v2"
python3 -B "$LEAD_CLI" validate-gate release-gate.json --as-of 2026-12-01 --strict --json
python3 -B "$LEAD_CLI" render-gate release-gate.json --as-of 2026-12-01

python3 -B "$LEAD_CLI" init-metrics security-metrics.json --org "Acme Platform"
python3 -B "$LEAD_CLI" validate-metrics security-metrics.json --strict --json
```

## Example Invocations

```bash
agy --agent cyber-lead
```
