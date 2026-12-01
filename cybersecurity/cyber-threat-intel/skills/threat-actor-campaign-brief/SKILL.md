---
name: threat-actor-campaign-brief
description: >-
  Produces decision-ready cyber threat intelligence briefs using FIRST TLP 2.0
  markings, Admiralty Code (A1-F6) source/information evaluation, ICD 203 calibrated
  confidence and likelihood language, alternative hypotheses, and intelligence gaps.
---

# Threat Actor & Campaign Intelligence Brief (Admiralty & ICD 203)

Produces structured strategic/operational CTI assessments tailored to security leadership, detection engineers, and architects.

Read [references/admiralty-icd203-guide.md](references/admiralty-icd203-guide.md) for the Admiralty Source/Info rating grid, ICD 203 estimative probability scale, and brief template.

## Procedure

### 1. Apply TLP 2.0 & Source Evaluation

1. Mark the top and bottom of the brief with the exact **FIRST TLP 2.0** classification (`TLP:CLEAR`, `TLP:GREEN`, `TLP:AMBER`, `TLP:AMBER+STRICT`, or `TLP:RED`).
2. Rate every supporting source with an explicit **Admiralty Code** (`A`–`F` source reliability + `1`–`6` information credibility, e.g., `B2` — usually reliable source, probably true).

### 2. Draft Calibrated Key Judgments (`ICD 203`)

1. Lead with 2–4 concise **Key Judgments** using standard estimative probability wording (*almost certainly, very likely, likely, roughly even chance, unlikely, very unlikely*) paired with an explicit **confidence level** (`high | moderate | low`) and the exact basis for that rating.
2. Explicitly separate **Observed Facts** from **Analytical Assessments**.
3. Include **Alternative Hypotheses** (Analysis of Competing Hypotheses / ACH summary) and **Intelligence Gaps** explaining what new evidence would raise or lower confidence.

### 3. Document Organizational Relevance & Next Steps

Tie the campaign directly to the organization's tech stack/sector and emit clear role handoffs (`cyber-incident-responder`, `cyber-architect`, `cyber-cve-researcher`, `cyber-risk-manager`).
