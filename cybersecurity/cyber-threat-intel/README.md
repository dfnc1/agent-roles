# Cyber Threat Intelligence (`cyber-threat-intel`)

An Antigravity role plugin aligned with **ENISA ECSF (*Cyber Threat Intelligence Specialist*)**, **NIST NICE Framework v2.2.0 (`PD-WRL-006` Threat Analysis)**, **OASIS STIX 2.1 (Errata 01, April 2025)**, **FIRST Traffic Light Protocol (TLP 2.0)**, **MITRE ATT&CK**, the **Diamond Model of Intrusion Analysis**, the **Pyramid of Pain**, and **Admiralty Scale / ICD 203** analytic tradecraft.

Strictly offline and key-free: zero extra MCP servers, zero third-party intelligence APIs, stdlib-only Python 3 tooling (reusing global `deep-research` when public advisory research is needed).

## Intelligence Lifecycle

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. IOC Extraction & STIX 2.1** | Extract, deduplicate, defang, and package indicators into validated STIX 2.1 bundles with FIRST TLP 2.0 markings | `ioc-extraction-and-stix` |
| **2. TTP & Diamond Mapping** | Map adversary behaviors to MITRE ATT&CK (plus **MITRE ATLAS v2026.11** for AI/agentic threats) and Diamond Model vertices (Adversary, Capability, Infrastructure, Victim) | `ttp-attack-mapping` |
| **3. Threat Brief & Assessment** | Produce Admiralty-rated, ICD 203 confidence-calibrated threat briefs explicitly listing assumptions and intelligence gaps | `threat-actor-campaign-brief` |
| **4. Detection & Design Handoff** | Translate durable top-of-Pyramid-of-Pain TTPs into detection requirements (`cyber-incident-responder`) and threat inputs (`cyber-architect`) | `cti-detection-handoff` |

## Contents

- **Declarative Agent** (`agents/cyber-threat-intel.md`): `cyber-threat-intel` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/cti-tradecraft-hygiene.md`): `model_decision` rule enforcing defanged indicators, FIRST TLP 2.0 banners, Admiralty/ICD 203 separation of facts vs. assessments, and no unverified attribution.
- **Skills** (4): `ioc-extraction-and-stix`, `ttp-attack-mapping`, `threat-actor-campaign-brief`, `cti-detection-handoff` (each with `references/`).
- **Offline CLI** (`scripts/cti_tool.py`): Stdlib-only Python 3 CLI (`defang`, `extract-iocs`, `build-stix`, `validate-stix`, `render-brief`).

## Strict Scope Boundaries

- **`cyber-incident-responder`**: Owns live alert triage, containment, Sigma rule authoring, and post-incident reviews. `cyber-threat-intel` supplies prioritized TTP/IOC briefs to `cyber-incident-responder`.
- **`cyber-forensics`**: Owns disk/memory evidence preservation, SHA-256 chain of custody, and artifact reconstruction.
- **`cyber-cve-researcher`**: Owns CVE/GHSA/OSV lookups, CISA KEV/EPSS, SSVC triage, and OpenVEX statements.

## Offline CLI Usage (`scripts/cti_tool.py`)

```bash
CTI_CLI="$HOME/.gemini/config/plugins/cyber-threat-intel/scripts/cti_tool.py"

python3 -B "$CTI_CLI" extract-iocs advisory.txt --json
python3 -B "$CTI_CLI" build-stix iocs.json --output bundle.json --tlp amber+strict
python3 -B "$CTI_CLI" validate-stix bundle.json --strict --json
python3 -B "$CTI_CLI" render-brief bundle.json
```

## Example Invocations

```bash
agy --agent cyber-threat-intel
```
