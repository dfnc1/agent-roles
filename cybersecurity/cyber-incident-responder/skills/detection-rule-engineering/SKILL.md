---
name: detection-rule-engineering
description: >-
  Authors portable Sigma detection rules and behavioral log hunting queries mapped to
  MITRE ATT&CK tactics and techniques, documents tuning and false-positive filters,
  and validates Sigma syntax offline using ir_ledger_tool.py check-sigma.
---

# Detection Rule Engineering (Sigma & MITRE ATT&CK)

Converts incident behaviors and `cyber-threat-intel` TTP handoffs into durable, behavior-focused Sigma detection rules rather than brittle single-IP/hash rules.

Read [references/sigma-authoring-guide.md](references/sigma-authoring-guide.md) for Sigma v2 field requirements, MITRE ATT&CK tag syntax, condition operators, and false-positive tuning guidance.

## Procedure

### 1. Target High-Value Behavior (Top of Pyramid of Pain)

1. Identify the durable adversary technique (process parent-child anomaly, cloud IAM privilege escalation, suspicious OAuth consent, anomalous container exec/mount, encoded script execution) rather than ephemeral IP addresses.
2. Confirm which log source (`category`, `product`, `service`) captures the required fields with acceptable latency and retention.

### 2. Author Portable Sigma Rule

Include every required Sigma field:
- `title`: Specific, action-oriented behavior description.
- `id`: Deterministic lowercase UUIDv4 string.
- `status`: `experimental | test | stable`.
- `description`: Exact behavior detected, why it matters, and triage starting point.
- `references`: Official advisories, ATT&CK technique URLs, or internal incident IDs.
- `author` & `date` (`YYYY-MM-DD`).
- `tags`: Valid MITRE ATT&CK tags (`attack.<tactic_slug>` and `attack.t1xxx` / `attack.t1xxx.xxx`).
- `logsource`: Explicit `category`, `product`, and/or `service`.
- `detection`: Well-named `selection_*` and `filter_*` blocks plus an explicit `condition:` referencing only defined selection/filter names.
- `falsepositives`: Concrete benign administrative/CI scenarios and how to tune them.
- `level`: `informational | low | medium | high | critical`.

### 3. Validate Offline

```bash
IR_CLI="$HOME/.gemini/config/plugins/cyber-incident-responder/scripts/ir_ledger_tool.py"
[ -f "$IR_CLI" ] || IR_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-incident-responder/scripts/ir_ledger_tool.py"

python3 -B "$IR_CLI" check-sigma <rule.yml-or-dir> --strict --json
```

Pair every rule with at least one benign negative log example (should not fire) and one malicious positive log example (must fire) before promoting from `experimental` to `test`/`stable`.
