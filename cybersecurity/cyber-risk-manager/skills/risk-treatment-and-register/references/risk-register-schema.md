# Risk Register JSON Schema & Governance Rules

```json
{
  "schema_version": "1.0",
  "organization": "Acme Platform",
  "risk_appetite_threshold": 9,
  "risks": [
    {
      "id": "RSK-001",
      "title": "Single-Region Payment Processor Outage & Concentration Risk",
      "csf_category": "GV.SC",
      "scenario": "If Tier 1 payment vendor suffers a prolonged regional outage, checkout processing halts across all tenants.",
      "likelihood": 3,
      "impact": 5,
      "existing_controls": "Automated status monitoring and manual fallback runbook.",
      "residual_likelihood": 3,
      "residual_impact": 4,
      "treatment": "mitigate",
      "status": "in_treatment",
      "owner": "VP Engineering",
      "review_due_date": "2027-03-01",
      "approver": "",
      "acceptance_expiry": "",
      "kri": "Failover drill pass rate and secondary processor readiness (< 90 days target)."
    }
  ]
}
```

## Enforced Invariants (`risk_register_tool.py`)
1. `likelihood`, `impact`, `residual_likelihood`, `residual_impact` are integers `1..5`, and `residual_likelihood * residual_impact <= likelihood * impact`.
2. `csf_category` matches valid **NIST CSF 2.0** category codes (`GV.*`, `ID.*`, `PR.*`, `DE.*`, `RS.*`, `RC.*`).
3. `treatment == "accept"` or `status == "accepted"` requires non-empty `approver` and valid future `acceptance_expiry` (`YYYY-MM-DD`).
4. Any `review_due_date` or `acceptance_expiry` earlier than `--as-of` raises a warning.
