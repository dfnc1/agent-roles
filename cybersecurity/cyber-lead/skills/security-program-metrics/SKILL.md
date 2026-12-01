---
name: security-program-metrics
description: >-
  Designs and validates cybersecurity KPI and KRI measurement programs aligned with
  NIST SP 800-55 Vol. 1 and Vol. 2 (Dec 2024), enforcing measure types (implementation,
  effectiveness, impact), denominators, baselines, targets, and red thresholds via
  program_gate_tool.py validate-metrics.
---

# Security Program Metrics (NIST SP 800-55 Vol. 1 & Vol. 2, Dec 2024)

Replaces vanity counts ("1,200 blocked pings") with decision-grade metrics that show whether security investments actually reduce risk.

Read [references/nist-800-55-metrics-guide.md](references/nist-800-55-metrics-guide.md) for the three NIST SP 800-55 measure tiers, balanced scorecard examples, and JSON schema.

## Procedure

### 1. Define Balanced Measures Across Three NIST SP 800-55 Tiers

1. **Implementation Measures**: *Are controls deployed?* (e.g., `% of production services with automated SBOM + CI hardening checks`, `% of workforce completing role-based training`).
2. **Effectiveness / Efficiency Measures**: *Do controls work quickly and reliably?* (e.g., `Median MTTR for critical KEV/EPSS vulnerabilities`, `MTTC for SEV1/SEV2 incidents`, `% of Tier-1 services passing pentest retest on first cycle`).
3. **Impact Measures**: *Is business risk declining?* (e.g., `Count of open risks above appetite threshold`, `Material security-incident downtime hours per quarter`).

### 2. Enforce Metric Hygiene & Validate Offline

Every metric (`KPI-NNN` / `KRI-NNN`) MUST define: `csf_function` (`GV`–`RC`), `measure_type`, `formula` (with clear denominator), `unit`, `direction` (`higher_is_better | lower_is_better`), `baseline`, `current`, `target`, `red_threshold`, `data_source`, `owner`, and `cadence`.

```bash
LEAD_CLI="$HOME/.gemini/config/plugins/cyber-lead/scripts/program_gate_tool.py"
[ -f "$LEAD_CLI" ] || LEAD_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-lead/scripts/program_gate_tool.py"

python3 -B "$LEAD_CLI" init-metrics security-metrics.json --org "<Org Name>"
python3 -B "$LEAD_CLI" validate-metrics security-metrics.json --strict --json
```
