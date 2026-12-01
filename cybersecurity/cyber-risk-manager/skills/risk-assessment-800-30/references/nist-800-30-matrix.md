# NIST SP 800-30 Rev. 1 & FAIR Scoring Reference

## Calibrated 5×5 Rubric

| Score | Likelihood (Annualized Event Frequency) | Impact (Business / Operational / Regulatory) |
|---|---|---|
| **1 (Very Low)** | `< 1%` / yr (highly improbable) | Negligible disruption; minor internal effort |
| **2 (Low)** | `1%–10%` / yr | Limited non-critical outage or minor internal data exposure |
| **3 (Moderate)** | `10%–35%` / yr | Material service degradation, moderate financial/reputational loss |
| **4 (High)** | `35%–70%` / yr | Major outage, significant regulated data breach, contractual penalty |
| **5 (Very High)** | `> 70%` / yr (expected / active targeting) | Severe/existential operational, financial, safety, or regulatory harm |

## Composite Banding (`score = likelihood × impact`)

- **Critical**: `20–25` · **High**: `12–19` · **Medium**: `6–11` · **Low**: `1–5`

## FAIR Decomposition Prompts

- **Loss Event Frequency (LEF)** = Threat Event Frequency (TEF) × Vulnerability (Control Strength vs. Threat Capability).
- **Loss Magnitude (LM)** = Primary Loss (productivity, response, replacement) + Secondary Loss (fines, judgments, competitive/reputational attrition).
