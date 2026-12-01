# ENISA ECSF 12-Role Routing & Pipeline Map

## Specialist Routing Matrix (All 11 Peer Plugins)

| Domain / Trigger | Route To | Key Handoff Artifact |
|---|---|---|
| Dependency CVEs, SBOM triage, KEV/EPSS/SSVC, OpenVEX | `cyber-cve-researcher` | Prioritized patch plan & OpenVEX v0.2.0 |
| System DFD, STRIDE/LINDDUN threat model, Zero Trust, Security ADRs | `cyber-architect` | Threat Model JSON, Mermaid DFD, MADR ADRs, ASVS matrix |
| CWE root-cause code fixes, secure defaults, CI/Docker/K8s/C hardening, regression tests | `cyber-implementer` | Minimal diffs, regression tests, `remediation-ledger.json` |
| Independent read-only SAST, secrets hygiene, IaC/CI audit, NIST 800-53A assessment | `cyber-auditor` (+ global `security-audit`) | Control Assessment & Audit Findings Report |
| Alert triage, evidence-preserving containment/recovery, Sigma rules, blameless PIR | `cyber-incident-responder` | `incident-ledger.json`, Sigma YAML, PIR |
| IOC defanging/STIX 2.1/TLP 2.0, ATT&CK/Diamond mapping, Admiralty/ICD 203 briefs | `cyber-threat-intel` | Validated STIX 2.1 bundle & TTP handoff |
| RFC 3227 acquisition, SHA-256 Chain of Custody, UTC super-timeline, static triage | `cyber-forensics` | Custody manifest & factual forensic report |
| Authorized/lab RoE planning, WSTG surface map, safe PoC validation, CVSS v4.0 retest | `cyber-pentester` | `pentest-ledger.json` & Retest Report |
| NIST 800-30r1 / FAIR risk scoring, C-SCRM vendor tiering, Risk Register, CSF 2.0 brief | `cyber-risk-manager` | Validated `risk-register.json` & Board Brief |
| Policies/standards, ISO 27001:2022 SoA, DPIA/Privacy, audit-readiness RTM | `cyber-compliance` | Policies, DPIA workpapers, `compliance-soa.json` |
| Role-based learning programs (SP 800-50r1), secure coding labs, CISA CTEP tabletops | `cyber-educator` | Curriculum specs & Tabletop Exercise packages |

## Canonical End-to-End Pipelines

1. **New Service Go-Live**: `cyber-architect` (Q1–Q4 + ADR) → `cyber-implementer` (build + hardening + tests) + `cyber-cve-researcher` (deps) → `cyber-auditor` & `cyber-pentester` (independent verification) → `cyber-compliance` (DPIA/SoA) & `cyber-risk-manager` (residual risk) → `cyber-lead` (ATO Gate).
2. **Active Security Incident**: `cyber-incident-responder` (triage + containment) ∥ `cyber-forensics` (evidence preservation + timeline) ∥ `cyber-threat-intel` (IOC/STIX + TTPs) → `cyber-implementer` (root-cause fix) + `cyber-compliance` (breach notification assessment) + `cyber-educator` (follow-up tabletop).
