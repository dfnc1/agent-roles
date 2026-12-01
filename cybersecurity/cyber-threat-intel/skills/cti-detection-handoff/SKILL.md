---
name: cti-detection-handoff
description: >-
  Translates cyber threat intelligence and top-of-Pyramid-of-Pain TTPs into concrete
  detection requirements, hunting hypotheses, and architectural threat inputs for
  cyber-incident-responder, cyber-architect, and cyber-cve-researcher.
---

# CTI-to-Detection & Defensive Handoff (Pyramid of Pain)

Closes the intelligence cycle so CTI outputs drive measurable defensive improvements instead of sitting unused as static PDFs.

Read [references/pyramid-handoff-guide.md](references/pyramid-handoff-guide.md) for the Pyramid of Pain prioritization tiers and structured cross-role handoff payloads.

## Procedure

### 1. Prioritize Indicators by Pyramid of Pain Durability

Rank every intelligence artifact from highest defensive leverage to lowest:
1. **TTPs (Tough — Top Priority)**: Behavioral patterns mapped to MITRE ATT&CK (`Txxxx.xxx`) → hand off to `cyber-incident-responder` for Sigma rule authoring and to `cyber-architect` for threat-model updates.
2. **Tools & Host/Network Artifacts (Challenging / Annoying)**: Distinctive CLI patterns, user agents, registry/file paths, TLS JA4/cert patterns → hand off to `cyber-incident-responder` for threat hunting.
3. **Domains & IP Addresses (Simple / Easy)**: Short-TTL watchlist blocking/alerting with explicit expiry dates (`7–30 days`).
4. **File Hashes (Trivial)**: Exact-match retro-hunt and blocklist only; never rely on hashes alone.

### 2. Produce Actionable Role Handoff Package

Emit targeted handoffs without crossing role lanes:
- **To `cyber-incident-responder`**: Behavioral hunting hypothesis, required log sources/fields, ATT&CK technique IDs, expected benign noise, and validated STIX 2.1 watchlist (`cti_tool.py`).
- **To `cyber-architect`**: Emerging attack paths/trust-boundary abuses to incorporate into STRIDE threat models.
- **To `cyber-cve-researcher`**: Actively exploited CVE IDs cited in threat reporting for KEV/EPSS/SSVC patch prioritization.
- **To `cyber-risk-manager`**: Shifts in threat-actor targeting/likelihood for enterprise risk register reassessment.
