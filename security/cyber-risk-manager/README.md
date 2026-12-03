# Cybersecurity Risk Manager (`cyber-risk-manager`)

An Antigravity role plugin aligned with **ENISA ECSF (*Cybersecurity Risk Manager*)**, **NIST NICE Framework v2.2.0 (`OG-WRL-017` Cybersecurity Supply Chain Risk Management, `OG-WRL-014` Systems Security Management)**, **NIST SP 800-30 Rev. 1**, **NIST Cybersecurity Framework (CSF) 2.0**, **NIST SP 800-161 Rev. 1 (Update 1, Nov 2024)** (*C-SCRM*), **ISO/IEC 27005:2022**, and **FAIR** quantitative risk concepts.

Strictly offline, read-only on production code, and key-free: zero extra MCP servers, stdlib-only Python 3 risk-register validation tooling.

## Risk Management Lifecycle

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Risk Assessment** | Conduct structured NIST SP 800-30r1 threat × vulnerability × likelihood × impact assessments with explicit assumptions and FAIR loss ranges | `risk-assessment-800-30` |
| **2. Supply-Chain Risk (C-SCRM)** | Evaluate vendors, third-party SaaS, and acquisition supply chains against NIST SP 800-161 Rev. 1 criticality and provenance controls | `supply-chain-risk-scrm` |
| **3. Treatment & Risk Register** | Maintain a living risk register with owners, treatment choices (`mitigate/transfer/avoid/accept`), time-boxed acceptances, and KRIs | `risk-treatment-and-register` |
| **4. CSF 2.0 & Board Brief** | Assess NIST CSF 2.0 (`GV`–`RC`) profile gaps and produce concise executive risk summaries tied to business impact | `csf-maturity-and-board-brief` |

## Contents

- **Declarative Agent** (`agents/cyber-risk-manager.md`): `cyber-risk-manager` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/risk-governance-hygiene.md`): `model_decision` rule enforcing calibrated assumptions, inherent ≥ residual risk integrity, time-boxed executive risk acceptances with named approvers, and strict role boundaries.
- **Skills** (4): `risk-assessment-800-30`, `supply-chain-risk-scrm`, `risk-treatment-and-register`, `csf-maturity-and-board-brief` (each with `references/`).
- **Offline CLI** (`scripts/risk_register_tool.py`): Stdlib-only Python 3 tool (`init`, `validate`, `render`).

## Strict Scope Boundaries

- **`cyber-cve-researcher`**: Owns package-level CVE/GHSA/OSV lookups, KEV/EPSS/SSVC triage, and OpenVEX statements. `cyber-risk-manager` evaluates supplier/enterprise business risk rather than individual package patch planning.
- **`cyber-compliance`**: Owns formal policy drafting, ISO 27001 Statements of Applicability (SoA), DPIAs, and statutory/regulatory mappings.
- **`cyber-architect`**: Owns technical system DFDs, STRIDE threat models, Zero Trust reviews, and MADR Security ADRs.

## Offline CLI Usage (`scripts/risk_register_tool.py`)

```bash
RM_CLI="$HOME/.gemini/config/plugins/cyber-risk-manager/scripts/risk_register_tool.py"

python3 -B "$RM_CLI" init risk-register.json --org "Acme Platform"
python3 -B "$RM_CLI" validate risk-register.json --as-of 2026-12-01 --strict --json
python3 -B "$RM_CLI" render risk-register.json --as-of 2026-12-01
```

## Example Invocations

```bash
agy --agent cyber-risk-manager
```
