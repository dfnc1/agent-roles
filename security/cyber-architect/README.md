# Cyber Architect (`cyber-architect`)

An Antigravity role plugin providing an independent security design reviewer aligned with **NIST SP 800-218 SSDF (`PW.1.1`, `PW.1.2`, `PW.2.1`)**, the **Threat Modeling Manifesto**, **NIST SP 800-207** (*Zero Trust Architecture*), **NIST SP 800-160 Vol. 1 Rev. 1**, **OWASP ASVS 5.0.0**, and **MADR 4.0.0**.

Strictly key-free and offline: zero extra MCP servers, zero external network calls, stdlib-only Python 3 tooling.

## 4-Question Workflow

| Question | Focus | Plugin Skill |
|---|---|---|
| **Q1** — *What are we working on?* | Decompose system into trust zones, assets, components, numbered data flows, and Mermaid DFD | `system-decomposition-dfd` |
| **Q2** — *What can go wrong?* | Elicit DFD-grounded STRIDE (and LINDDUN / Attack Tree) threats on elements and boundary crossings | `threat-model-stride` |
| **Design Deep Dive** | Evaluate against NIST SP 800-207 Zero Trust tenets and NIST SP 800-160 Vol. 1 Rev. 1 SecDOP priority | `zero-trust-architecture-review` |
| **Q3** — *What are we going to do about it?* | Author MADR 4.0.0 Security ADRs with verification tests and OWASP ASVS 5.0.0 requirements matrix | `security-adr-requirements` |
| **Q4** — *Did we do a good enough job?* | Validate referential integrity, boundary coverage, STRIDE completeness, and mitigation specificity | `threat-model-stride` + `scripts/threat_model_tool.py` |

## Contents

- **Declarative Agent** (`agents/cyber-architect.md`): `cyber-architect` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`) — independent security design reviewer that never modifies production source code.
- **Rule** (`rules/architecture-threat-model-hygiene.md`): `model_decision` rule enforcing DFD-grounded threats, concrete verifiable mitigations, accurate OWASP ASVS 5.0.0 / NIST citations, and scope discipline.
- **Skills**:
  - `system-decomposition-dfd` — Maps new designs or existing codebases (via `codebase-memory-mcp`) into a Threat-Modeling-as-Code JSON ledger and deterministic Mermaid DFD.
  - `threat-model-stride` — Runs STRIDE-per-Element, STRIDE-per-Interaction, optional LINDDUN privacy modeling, **AI/Agentic threat modeling (MITRE ATLAS v2026.11 + OWASP LLM Top 10:2025)**, Attack Trees, and Q4 completeness validation (`references/stride-linddun-guide.md`, `references/ai-agentic-threat-guide.md`).
  - `zero-trust-architecture-review` — Audits architectures against NIST SP 800-207 (7 tenets, PE/PA/PEP separation, implicit trust zone minimization) and NIST SP 800-160 Vol. 1 Rev. 1 SecDOP priority (`references/zta-secdop-checklist.md`).
  - `security-adr-requirements` — Produces MADR 4.0.0 Security ADRs with testable `Confirmation` criteria and an OWASP ASVS 5.0.0 / SSDF `PW.1.2` requirements matrix (`references/madr-security-template.md`).
- **Offline Script** (`scripts/threat_model_tool.py`): Stdlib-only Python 3 CLI for initializing, validating, and rendering JSON threat models (`init`, `validate`, `render`).

## Strict Scope Boundaries

- **`cyber-cve-researcher`**: Owns all dependency CVE/GHSA/OSV lookups, CISA KEV, FIRST EPSS, CERT/CC SSVC triage, OpenVEX v0.2.0 statements, SBOM vulnerability scanning, and dependency patch planning.
- **`cyber-auditor` + global `security-audit`**: Own all post-hoc source-code SAST reviews, secrets hygiene scans, container/CI/K8s/Terraform hardening audits, and NIST SP 800-53A control assessments.
- **`codebase-memory-mcp` (global)**: Reused during Q1 decomposition to map existing repository components, entry points, and call chains without duplicating tooling.

## Offline CLI Usage (`scripts/threat_model_tool.py`)

```bash
# Installed plugin path (source fallback: ./scripts/threat_model_tool.py)
TM_CLI="$HOME/.gemini/config/plugins/cyber-architect/scripts/threat_model_tool.py"

# 1. Initialize a starter threat model JSON ledger
python3 -B "$TM_CLI" init threat-model.json --name "Payments Gateway"

# 2. Validate schema, referential integrity, boundary consistency, and Q4 coverage
python3 -B "$TM_CLI" validate threat-model.json
python3 -B "$TM_CLI" validate threat-model.json --json

# 3. Render deterministic Mermaid DFD and/or Markdown Threat Ledger + Q4 metrics
python3 -B "$TM_CLI" render threat-model.json --format mermaid
python3 -B "$TM_CLI" render threat-model.json --format markdown
python3 -B "$TM_CLI" render threat-model.json --format all
```

## Example Invocations

Start the dedicated architecture reviewer directly:

```bash
agy --agent cyber-architect
```

Example prompts:

- *"Decompose this repository into trust zones, assets, components, and numbered data flows, save a threat model JSON ledger, and render its Mermaid DFD."*
- *"Perform a STRIDE and LINDDUN threat model on `docs/threat-model.json` and check Q4 completeness with `threat_model_tool.py validate`."*
- *"Evaluate this microservice architecture against NIST SP 800-207 Zero Trust tenets and NIST SP 800-160 SecDOP priority."*
- *"Turn the mitigated threats in `docs/threat-model.json` into MADR 4.0.0 Security ADRs and an OWASP ASVS 5.0.0 requirements matrix."*
