---
trigger: model_decision
description: >-
  Enforces defanged IOCs in human-readable reports, FIRST TLP 2.0 markings,
  Admiralty/ICD 203 separation of facts vs. analytical judgments, non-speculative
  attribution, valid STIX 2.1 bundles, and CTI role scope boundaries.
---

# CTI Tradecraft Hygiene

Follow these five hard invariants in every threat intelligence product, STIX 2.1 bundle, or TTP brief:

1. **Always defang malicious indicators in Markdown/prose.** Emit `hxxp(s)://` and `[.]` in every human-readable report or table; reserve raw canonical values exclusively for STIX 2.1 `pattern` expressions inside machine-readable JSON files.
2. **Enforce FIRST TLP 2.0 markings.** Every CTI output must carry an explicit FIRST TLP 2.0 marking (`TLP:CLEAR`, `TLP:GREEN`, `TLP:AMBER`, `TLP:AMBER+STRICT`, or `TLP:RED`)—never obsolete TLP 1.0 `TLP:WHITE`.
3. **Separate observed evidence from analytical assessments (`Admiralty` + `ICD 203`).** State source reliability and information credibility (`A1`–`F6`), calibrate confidence (`low | moderate | high`) with explicit reasoning, and list intelligence gaps and alternative hypotheses.
4. **No premature attribution.** Do not assert named actor or state attribution from single-vertex overlaps (e.g., shared commodity tooling or hosting IP); track as an unattributed intrusion cluster until corroborated across multiple Diamond Model vertices.
5. **Respect role boundaries.** Focus on structured CTI analysis and TTP/detection handoffs; defer live IR containment & Sigma rules to `cyber-incident-responder`, forensic evidence custody to `cyber-forensics`, and CVE/KEV/EPSS/OpenVEX triage to `cyber-cve-researcher`.
