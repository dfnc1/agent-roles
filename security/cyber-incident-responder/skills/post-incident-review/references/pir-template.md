# Blameless Post-Incident Review (PIR) Template

## Core Sections

1. **Executive Summary**: Incident ID, severity (`SEV1`–`SEV4`), business/customer impact, confirmed root cause, and current status.
2. **Verified UTC Timeline**: Chronological table (`Timestamp UTC | Source | Event | Fact/Hypothesis`).
3. **Response Metrics**: MTTD, MTTC, MTTR, and detection source (automated alert vs. external report).
4. **Systemic Root Cause & Contributing Factors**: Focus on missing guardrails, defaults, telemetry, and processes—never personal blame.
5. **What Went Well / What Needs Improvement**: Concrete observations from triage, containment, eradication, and recovery.
6. **Prioritized Action Items**:

| Action ID | CSF 2.0 Function | Description | Handoff Role | Owner | Due Date | Verification Criterion |
|---|---|---|---|---|---|---|
| `ACT-001` | `PR.AA` | Replace static CI deploy token with short-lived OIDC federation | `cyber-implementer` | Platform Eng | `YYYY-MM-DD` | Static key deleted; OIDC workflow passes `remediation_verify.py` |
| `ACT-002` | `DE.CM` | Promote Sigma rule for anomalous IAM key creation to `stable` | `cyber-incident-responder` | SecOps | `YYYY-MM-DD` | Positive test event alerts within 5 minutes |
