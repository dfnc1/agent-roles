---
name: risk-assessment-800-30
description: >-
  Conducts structured cybersecurity risk assessments aligned with NIST SP 800-30
  Rev. 1, ISO/IEC 27005:2022, and FAIR concepts, decomposing scenarios into threat
  events, vulnerabilities, likelihood, business impact, and calibrated inherent vs.
  residual risk ratings.
---

# Cybersecurity Risk Assessment (NIST SP 800-30 Rev. 1 & FAIR)

Converts technical findings (from `cyber-auditor`, `cyber-architect`, `cyber-pentester`, or `cyber-threat-intel`) into structured, transparent risk scenarios suitable for prioritization and investment decisions.

Read [references/nist-800-30-matrix.md](references/nist-800-30-matrix.md) for the calibrated 5×5 likelihood/impact rubric, FAIR loss-magnitude decomposition, and scenario statement formula.

## Procedure

### 1. Frame Clear Risk Scenarios

Write every risk (`RSK-NNN`) using the causal formula:
> *"If **[threat source/event]** exploits **[vulnerability / control gap]** affecting **[business asset / process]**, then **[concrete operational, financial, legal, or safety impact]** occurs."*

### 2. Score Inherent & Residual Risk with Explicit Evidence

1. **Inherent Risk** (`likelihood` 1–5 × `impact` 1–5 = `1–25`): Assess exposure before counting new/proposed treatments, citing real evidence (threat-intel targeting, audit/pentest results, architecture exposure).
2. **Existing Verified Controls**: Name only active, verified controls (never planned or unverified controls) to justify any reduction.
3. **Residual Risk** (`residual_likelihood` 1–5 × `residual_impact` 1–5): Must satisfy `residual_score <= inherent_score`.
4. **Optional FAIR Calibration** (for `high`/`critical` scenarios): Estimate low / most-likely / high Loss Event Frequency (LEF) and Loss Magnitude (primary + secondary loss: downtime, IR cost, regulatory fines, churn) with stated assumptions.

### 3. Feed into Risk Register

Record assessed scenarios in `risk-register.json` and validate via `risk_register_tool.py validate`.
