---
name: risk-treatment-and-register
description: >-
  Maintains a machine-validated cybersecurity Risk Register with explicit treatment
  decisions (mitigate, transfer, avoid, accept), named owners, time-boxed risk
  acceptance approvals, KRIs, and overdue-review tracking via risk_register_tool.py.
---

# Risk Treatment & Risk Register Governance (ISO/IEC 27005 & NIST CSF 2.0 GV.RM)

Turns risk assessments into tracked, accountable organizational decisions with automated consistency enforcement.

Read [references/risk-register-schema.md](references/risk-register-schema.md) for the Risk Register JSON schema, treatment definitions, and KRI examples.

## Procedure

### 1. Select Explicit Risk Treatment

Assign exactly one treatment decision per `RSK-NNN`:
- **`mitigate`**: Implement specific preventive/detective/corrective controls (name target role handoff, e.g., `cyber-implementer` or `cyber-architect`, plus target completion date).
- **`transfer`**: Share financial impact via cyber insurance or contractual indemnity (note that operational/reputational residual risk always remains!).
- **`avoid`**: Decommission the risky asset/feature or remove the unnecessary data collection/integration.
- **`accept`**: Explicitly tolerate residual risk within organizational risk appetite—MUST name an accountable executive `approver`, written rationale, and finite `acceptance_expiry` date (`YYYY-MM-DD`).

### 2. Define Measurable KRIs (Key Risk Indicators)

Attach concrete leading indicators (e.g., `% of Tier 1 vendors overdue on annual review`, `count of open critical CVEs past SLA`, `count of production IAM accounts without phishing-resistant MFA`) with alert thresholds.

### 3. Validate & Render Offline

```bash
RM_CLI="$HOME/.gemini/config/plugins/cyber-risk-manager/scripts/risk_register_tool.py"
[ -f "$RM_CLI" ] || RM_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-risk-manager/scripts/risk_register_tool.py"

python3 -B "$RM_CLI" init risk-register.json --org "<Org Name>"
python3 -B "$RM_CLI" validate risk-register.json --as-of YYYY-MM-DD --strict --json
python3 -B "$RM_CLI" render risk-register.json --as-of YYYY-MM-DD
```
