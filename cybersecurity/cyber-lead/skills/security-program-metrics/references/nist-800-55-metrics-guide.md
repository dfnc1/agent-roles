# NIST SP 800-55 Vol. 1–2 Security Measurement Reference

## Three Measure Types (`NIST SP 800-55`, Dec 2024)

- **Implementation**: Measures execution/coverage of security policies and controls (`% deployed`).
- **Effectiveness / Efficiency**: Measures whether controls operate as intended and how fast teams detect/remediate (`MTTR`, `MTTC`, `% passing verification`).
- **Impact**: Measures business/mission outcomes (`open risks above appetite`, `customer-impacting security incidents`).

## Validated Metric Record Schema (`program_gate_tool.py`)

```json
{
  "schema_version": "1.0",
  "organization": "Acme Platform",
  "metrics": [
    {
      "id": "KPI-001",
      "name": "Critical Vulnerability Remediation Within SLA",
      "csf_function": "PR",
      "measure_type": "effectiveness",
      "formula": "(Critical CVEs remediated <= 14d / Total critical CVEs due) * 100",
      "unit": "percent",
      "direction": "higher_is_better",
      "baseline": 72.0,
      "current": 94.0,
      "target": 95.0,
      "red_threshold": 80.0,
      "data_source": "cyber-cve-researcher + remediation ledgers",
      "owner": "AppSec Engineering",
      "cadence": "monthly"
    }
  ]
}
```

## Directional Threshold Rules

- `higher_is_better`: `red_threshold < target` (Green: `current >= target`; Amber: `red_threshold <= current < target`; Red: `current < red_threshold`).
- `lower_is_better`: `red_threshold > target` (Green: `current <= target`; Amber: `target < current <= red_threshold`; Red: `current > red_threshold`).
