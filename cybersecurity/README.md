# Cybersecurity Role Plugins

Taxonomy anchored on two verified official frameworks:
- **Primary role map**: [ENISA European Cybersecurity Skills Framework (ECSF)](https://www.enisa.europa.eu/topics/skills-and-competences/skills-development/european-cybersecurity-skills-framework-ecsf) — 12 standard Role Profiles (`ECSF_v1.json`).
- **Granular task/skill reference**: [NIST NICE Workforce Framework for Cybersecurity Components v2.2.0](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center/nice-framework-current-versions) (released 28 April 2026) — 5 Work Role Categories, 42 Work Roles, and Task/Knowledge/Skill (TKS) statements.

## Cybersecurity Role Plugins (12/12 ENISA ECSF)

| Plugin Name | ENISA ECSF Profile | NIST NICE v2.2.0 Alignment | Batch | Status |
|---|---|---|---|---|
| `cyber-cve-researcher` | Cybersecurity Researcher | Vulnerability Analysis (PD-WRL-007), Tech R&D (DD) | 1 | Installed & Tested (`v0.2.0`; declarative agent + `syft`/`osv-scanner`/`trivy vuln` + `supply-chain-risk-auditor`) |
| `cyber-auditor` | Cybersecurity Auditor | Software Security Assessment (DD), Security Control Assessment (OG) | 1 | Installed & Tested (`v0.2.0`; Cloudflare `security-audit` + `opengrep`/`betterleaks`/`zizmor`/`trivy config`/SARIF) |
| `cyber-architect` | Cybersecurity Architect | Cybersecurity Architecture (DD) | 1 | Installed & Tested (`v0.2.0`; STRIDE/LINDDUN + MITRE ATLAS v2026.11 / OWASP LLM 2025) |
| `cyber-implementer` | Cybersecurity Implementer | Secure Software/Systems Development (DD-WRL-003, DD-WRL-004), Systems Security Analysis (IO-WRL-006) | 1–2 | Installed & Tested (`v0.2.0`; `remediation_verify.py` + `opengrep`/`zizmor`/`trivy config`/`betterleaks`) |
| `cyber-incident-responder` | Cyber Incident Responder | Defensive Cybersecurity (PD-WRL-001), Incident Response (PD-WRL-003) | 2 | Installed & Tested (`v0.1.0`) |
| `cyber-threat-intel` | Cyber Threat Intelligence Specialist | Threat Analysis (PD-WRL-006) | 2 | Installed & Tested (`v0.2.0`; MITRE ATT&CK + MITRE ATLAS v2026.11 + STIX 2.1/TLP 2.0) |
| `cyber-forensics` | Digital Forensics Investigator | Digital Forensics (PD-WRL-002), Digital Evidence Analysis (IN-WRL-002) | 2–3 | Installed & Tested (`v0.1.0`) |
| `cyber-pentester` | Penetration Tester *(authorized/lab scope only)* | Vulnerability Analysis (PD-WRL-007), Systems Testing & Evaluation (DD-WRL-007) | 2–3 | Installed & Tested (`v0.1.0`) |
| `cyber-risk-manager` | Cybersecurity Risk Manager | C-SCRM (OG-WRL-017), Systems Security Management (OG-WRL-014) | 3 | Installed & Tested (`v0.1.0`) |
| `cyber-compliance` | Cyber Legal, Policy & Compliance Officer | Cybersecurity Policy & Planning (OG-WRL-002), Privacy Compliance (OG-WRL-008), Legal Advice (OG-WRL-006) | 3 | Installed & Tested (`v0.1.0`) |
| `cyber-lead` | Chief Information Security Officer (CISO) | Executive Cybersecurity Leadership (OG-WRL-007), Program Management (OG-WRL-010), Systems Authorization (OG-WRL-013) | Coordinator | Installed & Tested (`v0.1.0`) |
| `cyber-educator` | Cybersecurity Educator | Cybersecurity Curriculum Development (OG-WRL-004), Cybersecurity Instruction (OG-WRL-005) | Optional | Installed & Tested (`v0.1.0`) |

## Paired Global Skills & Local CLI Scanners (Key-Free)

- **Global Security Skills (`~/.gemini/config/skills/`, 0 `upk audit` findings)**: `security-audit` (Cloudflare, MIT), `opengrep` (MIT), plus curated Trail of Bits skills (CC-BY-SA-4.0): `differential-review`, `sarif-parsing`, `variant-analysis`, `fp-check`, `supply-chain-risk-auditor`, and `agentic-actions-auditor`.
- **Local Deterministic CLI Engines (`~/.local/bin/`, 0 API keys, 0 MCP context overhead)**: `opengrep`, `trivy`, `zizmor`, `betterleaks`, `osv-scanner`, `syft`, and `jq`.
