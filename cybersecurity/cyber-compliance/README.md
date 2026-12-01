# Cyber Legal, Policy & Compliance Officer (`cyber-compliance`)

An Antigravity role plugin aligned with **ENISA ECSF (*Cyber Legal, Policy & Compliance Officer*)**, **NIST NICE Framework v2.2.0 (`OG-WRL-002` Cybersecurity Policy and Planning, `OG-WRL-008` Privacy Compliance, `OG-WRL-006` Cybersecurity Legal Advice)**, **ISO/IEC 27001:2022**, **NIST Privacy Framework**, **NIST SP 800-53 Rev. 5** (policy/control mapping), **SOC 2 Trust Services Criteria**, **GDPR**, and **EU NIS2**.

> **Non-Legal-Advice Notice**: This plugin drafts technical-compliance structures, policies, control crosswalks, and DPIA workpapers; statutory interpretation and formal legal opinions must always be reviewed by qualified legal counsel.

Strictly offline, read-only on production code, and key-free: zero extra MCP servers, stdlib-only Python 3 SoA/RTM validation tooling.

## Compliance & Privacy Workflow

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Policies & Standards** | Draft clear, auditable security policies, technical standards, exception workflows, and review cadences (`CSF 2.0 GV.PO`) | `policy-and-standard-drafting` |
| **2. Framework Mapping & SoA** | Build ISO/IEC 27001:2022 Statements of Applicability (SoA) and multi-framework crosswalks (SOC 2, NIST 800-53r5, NIS2) | `framework-control-mapping` |
| **3. Privacy & DPIA** | Conduct NIST Privacy Framework & GDPR DPIA assessments covering lawful basis, minimization, retention, transfers, and rights | `privacy-impact-assessment` |
| **4. Audit Readiness & Evidence** | Maintain a machine-validated Requirements Traceability Matrix (RTM) checking evidence freshness, owners, and handoffs | `compliance-evidence-readiness` |

## Contents

- **Declarative Agent** (`agents/cyber-compliance.md`): `cyber-compliance` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/compliance-governance-hygiene.md`): `model_decision` rule enforcing non-attorney disclaimers, exact versioned framework clauses, zero fabricated evidence/certifications, justified SoA exclusions, and strict role boundaries.
- **Skills** (4): `policy-and-standard-drafting`, `framework-control-mapping`, `privacy-impact-assessment`, `compliance-evidence-readiness` (each with `references/`).
- **Offline CLI** (`scripts/compliance_matrix_tool.py`): Stdlib-only Python 3 tool (`init`, `validate`, `render`).

## Strict Scope Boundaries

- **`cyber-auditor` + global `security-audit`**: Own technical source-code SAST, secrets scanning, IaC/CI audits, and independent NIST SP 800-53A control effectiveness tests. `cyber-compliance` manages policy, mapping, privacy governance, and audit-readiness packages—it never replaces an independent technical audit.
- **`cyber-risk-manager`**: Owns enterprise risk scoring (NIST SP 800-30r1 / FAIR), C-SCRM vendor tiering (NIST SP 800-161r1), and board risk registers.
- **`cyber-implementer`**: Owns writing technical code/config controls to close compliance gaps.

## Offline CLI Usage (`scripts/compliance_matrix_tool.py`)

```bash
CM_CLI="$HOME/.gemini/config/plugins/cyber-compliance/scripts/compliance_matrix_tool.py"

python3 -B "$CM_CLI" init compliance-soa.json --org "Acme Platform" --framework "ISO/IEC 27001:2022"
python3 -B "$CM_CLI" validate compliance-soa.json --as-of 2026-12-01 --strict --json
python3 -B "$CM_CLI" render compliance-soa.json --as-of 2026-12-01
```

## Example Invocations

```bash
agy --agent cyber-compliance
```
