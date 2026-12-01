# Cyber Forensics Investigator (`cyber-forensics`)

An Antigravity role plugin aligned with **ENISA ECSF (*Digital Forensics Investigator*)**, **NIST NICE Framework v2.2.0 (`PD-WRL-002` Digital Forensics, `IN-WRL-002` Digital Evidence Analysis)**, **NIST SP 800-86** (*Guide to Integrating Forensic Techniques into Incident Response*), **IETF RFC 3227 (BCP 55)** (*Guidelines for Evidence Collection and Archiving*), **ISO/IEC 27037:2012**, and **SWGDE** best practices.

Strictly read-only on evidence, offline, and key-free: zero extra MCP servers, zero remote uploads of sensitive artifacts, stdlib-only Python 3 tooling.

## Forensic Investigation Workflow

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Acquisition & Custody** | Plan RFC 3227 order-of-volatility collection, preserve originals read-only, hash with SHA-256, and track Chain of Custody | `evidence-acquisition-custody` |
| **2. Timeline Reconstruction** | Normalize multi-source timestamps to UTC ISO-8601, document clock skew, and build a verifiable super-timeline | `timeline-reconstruction` |
| **3. Static Artifact Triage** | Inspect logs, archives, SQLite DBs, configs, scripts, and binary headers read-only without executing untrusted samples | `artifact-triage-analysis` |
| **4. Forensic Findings Report** | Produce factual, hash-referenced forensic reports strictly separating direct artifact observations from analytical conclusions | `forensic-findings-report` |

## Contents

- **Declarative Agent** (`agents/cyber-forensics.md`): `cyber-forensics` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/forensic-evidence-hygiene.md`): `model_decision` rule enforcing read-only evidence preservation, never executing untrusted samples, UTC timestamps, SHA-256 provenance, and no third-party artifact uploads.
- **Skills** (4): `evidence-acquisition-custody`, `timeline-reconstruction`, `artifact-triage-analysis`, `forensic-findings-report` (each with `references/`).
- **Offline CLI** (`scripts/forensics_tool.py`): Stdlib-only Python 3 tool (`hash-manifest`, `verify-manifest`, `merge-timeline`, `validate-custody`, `render-report`).

## Strict Scope Boundaries

- **`cyber-incident-responder`**: Owns live containment, eradication, recovery, Sigma detection rules, and PIR action items.
- **`cyber-threat-intel`**: Owns STIX 2.1 packaging, actor/campaign attribution, and Admiralty/ICD 203 intelligence briefs.
- **`cyber-compliance`**: Owns legal/regulatory notification assessments and statutory policies.

## Offline CLI Usage (`scripts/forensics_tool.py`)

```bash
DF_CLI="$HOME/.gemini/config/plugins/cyber-forensics/scripts/forensics_tool.py"

python3 -B "$DF_CLI" hash-manifest ./evidence --output custody-manifest.json --case CASE-2026-01 --collector "DFIR Analyst"
python3 -B "$DF_CLI" verify-manifest custody-manifest.json --root ./evidence --json
python3 -B "$DF_CLI" merge-timeline host-events.jsonl cloud-events.json --output super-timeline.json
python3 -B "$DF_CLI" validate-custody case-record.json --strict --json
python3 -B "$DF_CLI" render-report case-record.json
```

## Example Invocations

```bash
agy --agent cyber-forensics
```
