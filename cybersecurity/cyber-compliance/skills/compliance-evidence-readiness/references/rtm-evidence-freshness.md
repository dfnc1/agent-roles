# RTM Evidence Freshness SLAs & Readiness Schema

## Typical Evidence Freshness Windows (`evidence_max_age_days`)

| Evidence Type | Recommended Max Age | Examples |
|---|---|---|
| Continuous / CI-CD / Vulnerability Scanning | `30–90` days | Dependency scan reports, CI hardening checks, secret-scan status |
| User Access & Privileged IAM Reviews | `90` days | Quarterly RBAC/admin access review sign-off |
| Backup Restore & DR / IR Tabletop Drills | `180–365` days | Verified restore test logs, NIST 800-61r3 PIR or tabletop minutes |
| Policies, Risk Register, Pentest, Vendor Reviews | `365` days | Signed policies, Risk Register review, external pentest + retest report |

## Compliance Matrix JSON Schema (`compliance_matrix_tool.py`)

```json
{
  "schema_version": "1.0",
  "organization": "Acme Platform",
  "primary_framework": "ISO/IEC 27001:2022",
  "controls": [
    {
      "control_id": "A.5.15",
      "framework": "ISO/IEC 27001:2022",
      "title": "Access Control",
      "applicable": true,
      "exclusion_justification": "",
      "status": "implemented",
      "owner": "Security Engineering",
      "evidence_refs": ["docs/policies/access-control-policy.md"],
      "evidence_collected_date": "2026-11-15",
      "evidence_max_age_days": 365,
      "mapped_frameworks": ["SOC 2 CC6.1", "NIST SP 800-53r5 AC-2", "EU NIS2 Art. 21(2)(i)"]
    }
  ]
}
```
