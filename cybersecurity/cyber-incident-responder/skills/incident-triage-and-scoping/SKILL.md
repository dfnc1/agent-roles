---
name: incident-triage-and-scoping
description: >-
  Triages security alerts and suspected breaches, classifies incident severity
  (SEV1-SEV4), scopes blast radius across identities, hosts, and data, and initializes
  a validated NIST SP 800-61 Rev. 3 incident ledger via ir_ledger_tool.py.
---

# Incident Triage & Blast-Radius Scoping (NIST SP 800-61r3 DE.AE / RS.MA)

Rapidly validates whether alerts represent a true security incident, assigns severity and escalation urgency, bounds affected scope, and starts an auditable UTC timeline.

Read [references/ir-severity-matrix.md](references/ir-severity-matrix.md) for the SEV1–SEV4 classification matrix, scoping checklist, and evidence preservation gates.

## Procedure

### 1. Validate Signal & Classify Severity

1. Inspect raw telemetry (auth logs, cloud audit trails, EDR/process trees, WAF/proxy logs, CI/CD logs) and classify as **True Positive**, **Benign True Positive**, or **False Positive** with explicit evidence.
2. Assign severity (`sev1` critical, `sev2` high, `sev3` medium, `sev4` low) using [references/ir-severity-matrix.md](references/ir-severity-matrix.md), evaluating active exploitation, privilege level compromised, data sensitivity, and customer/regulatory impact.
3. Map initial observed behaviors to **MITRE ATT&CK** technique IDs (`Txxxx` or `Txxxx.xxx`) and defang all hostile IOCs (`hxxps://`, `[.]`).

### 2. Scope Blast Radius

Inventory all four blast-radius dimensions before recommending containment:
- **Identities**: Compromised users, service accounts, API keys, OAuth/OIDC tokens, SSH keys, or federated roles.
- **Workloads & Assets**: Affected hosts, containers, cloud accounts/projects, CI runners, and repositories.
- **Lateral Movement & Persistence**: Newly created accounts/roles, scheduled tasks/cron, SSH authorized keys, webhooks, or modified CI workflows.
- **Data Exposure**: Which data stores/buckets/secrets were accessed or exfiltrated (flag potential regulated/PII impact for `cyber-compliance` / legal escalation).

### 3. Initialize & Validate Incident Ledger

```bash
IR_CLI="$HOME/.gemini/config/plugins/cyber-incident-responder/scripts/ir_ledger_tool.py"
[ -f "$IR_CLI" ] || IR_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-incident-responder/scripts/ir_ledger_tool.py"

python3 -B "$IR_CLI" init incident-ledger.json --incident "<Short Incident Title>"
python3 -B "$IR_CLI" validate incident-ledger.json --json
```

Record UTC timestamps (`occurred_at`, `detected_at`, `triaged_at`), confirmed facts vs. open hypotheses, and trigger `cyber-forensics` early if legal/preservation requirements apply.
