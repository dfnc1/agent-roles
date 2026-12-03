# NIST CSF 2.0 Security Strategy & Charter Reference

## Strategic Pillar Template

| Horizon | Initiative | CSF 2.0 | Risk Addressed | Lead Role(s) | Measurable Exit Criterion |
|---|---|---|---|---|---|
| **Now (0–90d)** | Eliminate static CI secrets & enforce SHA-pinned workflows | `PR.AA`, `GV.SC` | `RSK-002` | `cyber-implementer`, `cyber-auditor` | 100% production repos pass `remediation_verify.py` |
| **Next (3–6m)** | Standardize pre-design threat models & ASVS L2 on Tier-1 services | `ID.RA`, `PR.PS` | `RSK-004` | `cyber-architect`, `cyber-educator` | ≥90% Tier-1 launches carry validated MADR Security ADRs |
| **Later (6–12m)** | Achieve ISO/IEC 27001:2022 readiness & quarterly TTX drills | `GV.OV`, `RS.MA` | `RSK-007` | `cyber-compliance`, `cyber-educator` | ≥95% applicable SoA controls implemented with fresh evidence |

## RACI Clarity (`NIST CSF 2.0 GV.RR`)

- **Responsible**: Executing team (`cyber-implementer`, platform/app engineering, SecOps).
- **Accountable**: Single named executive/owner (never "everyone" or a committee).
- **Consulted**: Specialist advisors (`cyber-architect`, `cyber-risk-manager`, `cyber-compliance`).
- **Informed**: Leadership, product stakeholders, affected teams.
