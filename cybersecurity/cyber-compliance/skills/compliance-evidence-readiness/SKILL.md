---
name: compliance-evidence-readiness
description: >-
  Assembles and validates audit-readiness Requirements Traceability Matrices (RTMs),
  tracks control owners, evidence freshness SLAs, and compliance gaps, and renders
  deterministic readiness reports via compliance_matrix_tool.py without fabricating
  evidence or premature compliance claims.
---

# Compliance Evidence Readiness & RTM Tracking

Prepares organized, verifiable evidence packages ahead of external ISO 27001, SOC 2, or regulatory assessments while exposing stale evidence and unowned controls early.

Read [references/rtm-evidence-freshness.md](references/rtm-evidence-freshness.md) for evidence freshness SLAs by control type, JSON schema fields, and audit-readiness exit criteria.

## Procedure

### 1. Collect & Link Real Evidence Artifacts

For every applicable control in the compliance matrix (`compliance-soa.json`):
1. Assign a single accountable `owner`.
2. Link ONLY real, verifiable `evidence_refs` (policy docs, access review exports, CI/CD logs, `cyber-auditor` 800-53A assessment outputs, `cyber-implementer` regression ledgers, `cyber-pentester` retest reports).
3. Record exact `evidence_collected_date` (`YYYY-MM-DD`) and `evidence_max_age_days` (e.g., `90` for quarterly access reviews/scans, `365` for annual policy reviews and pentests).
4. Mark controls lacking fresh evidence as `partial`, `planned`, or `gap`—never `implemented`.

### 2. Validate Freshness, Exclusions & File Paths Offline

```bash
CM_CLI="$HOME/.gemini/config/plugins/cyber-compliance/scripts/compliance_matrix_tool.py"
[ -f "$CM_CLI" ] || CM_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-compliance/scripts/compliance_matrix_tool.py"

python3 -B "$CM_CLI" validate compliance-soa.json --as-of YYYY-MM-DD --check-paths . --strict --json
python3 -B "$CM_CLI" render compliance-soa.json --as-of YYYY-MM-DD
```

### 3. Route Gaps to Execution & Verification Roles

- Engineering/control implementation gaps → `cyber-implementer`
- Independent technical control effectiveness checks → `cyber-auditor`
- Risk acceptance decisions for open gaps → `cyber-risk-manager`
