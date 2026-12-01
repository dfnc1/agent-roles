# Cyber Incident Responder (`cyber-incident-responder`)

An Antigravity role plugin aligned with **ENISA ECSF (*Cyber Incident Responder*)**, **NIST NICE Framework v2.2.0 (`PD-WRL-003` Incident Response, `PD-WRL-001` Defensive Cybersecurity)**, **NIST SP 800-61 Rev. 3** (*Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*, April 2025), **FIRST CSIRT Services Framework**, **MITRE ATT&CK**, and **Sigma**.

Strictly offline and key-free: zero extra MCP servers, zero external network calls, stdlib-only Python 3 tooling.

## Incident Lifecycle Workflow

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Triage & Scope** | Correlate alerts, classify severity (`SEV1`–`SEV4`), scope blast radius, preserve volatile evidence | `incident-triage-and-scoping` |
| **2. Contain, Eradicate, Recover** | Sequence evidence-preserving containment, credential/token revocation, eradication, and verified recovery gates | `containment-eradication-recovery` |
| **3. Detection Engineering** | Author portable Sigma rules and log hunting queries mapped to MITRE ATT&CK with false-positive notes | `detection-rule-engineering` |
| **4. Post-Incident Review** | Produce blameless PIR, UTC timeline, root-cause analysis, and CSF 2.0 / remediation handoffs | `post-incident-review` |

## Contents

- **Declarative Agent** (`agents/cyber-incident-responder.md`): `cyber-incident-responder` (`mainAgent: true`, `subagent: true`).
- **Rule** (`rules/incident-response-hygiene.md`): `model_decision` rule enforcing evidence preservation before destructive containment, UTC ISO-8601 timelines, defanged IOCs, verified eradication/recovery gates, and role boundaries.
- **Skills** (4): `incident-triage-and-scoping`, `containment-eradication-recovery`, `detection-rule-engineering`, `post-incident-review` (each with structured `references/`).
- **Offline CLI** (`scripts/ir_ledger_tool.py`): Stdlib-only Python 3 tool (`init`, `validate`, `render`, `check-sigma`).

## Strict Scope Boundaries

- **`cyber-forensics`**: Owns deep forensic disk/memory acquisition, RFC 3227 chain-of-custody evidence preservation, artifact parsing, and court-ready forensic reports. `cyber-incident-responder` preserves volatile evidence and hands off deep investigations to `cyber-forensics`.
- **`cyber-threat-intel`**: Owns STIX 2.1 packaging, actor/campaign attribution, Diamond Model analysis, and Admiralty/ICD 203 intelligence briefs. `cyber-incident-responder` consumes TTP/detection handoffs from `cyber-threat-intel`.
- **`cyber-implementer`**: Owns writing durable application/IaC/CI security code fixes and regression tests after PIR action items are defined.

## Offline CLI Usage (`scripts/ir_ledger_tool.py`)

```bash
IR_CLI="$HOME/.gemini/config/plugins/cyber-incident-responder/scripts/ir_ledger_tool.py"

python3 -B "$IR_CLI" init incident-ledger.json --incident "Compromised API Token"
python3 -B "$IR_CLI" validate incident-ledger.json --strict --json
python3 -B "$IR_CLI" render incident-ledger.json --format markdown
python3 -B "$IR_CLI" check-sigma ./detections/rule.yml --strict --json
```

## Example Invocations

```bash
agy --agent cyber-incident-responder
```
