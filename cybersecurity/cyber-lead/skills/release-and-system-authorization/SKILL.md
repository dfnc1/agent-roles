---
name: release-and-system-authorization
description: >-
  Runs formal Go-Live and Authority-to-Operate (ATO) security release gates (NIST
  NICE OG-WRL-013), synthesizing specialist sign-offs from architecture, audit,
  remediation, pentest, risk, and compliance plugins and validating gate integrity
  via program_gate_tool.py.
---

# Release & Systems Authorization Gate (ATO / Go-Live — NIST NICE OG-WRL-013)

Provides a disciplined, auditable Go-Live / Authority-to-Operate decision checkpoint before shipping major systems, Tier-1 features, or cloud environments.

Read [references/ato-release-gate-checklist.md](references/ato-release-gate-checklist.md) for the required cross-role evidence bundle, conditional approval rules, and decision states.

## Procedure

### 1. Gather Required Specialist Sign-Offs

For a Tier-1 launch or major architectural change, collect concrete evidence artifacts (never verbal assurances):
- `cyber-architect`: Validated Threat Model JSON + MADR Security ADRs + ASVS matrix.
- `cyber-implementer`: Validated `remediation-ledger.json` + passing security regression tests + `check-hardening` pass.
- `cyber-cve-researcher`: Zero unaddressed CISA KEV / `Act` SSVC dependencies.
- `cyber-auditor`: Independent source/secrets/config/800-53A assessment.
- `cyber-pentester`: Authorized staging/lab validation & `retest_passed` for critical/high findings.
- `cyber-compliance`: DPIA / policy / SoA readiness check.
- `cyber-risk-manager`: Residual risk assessment & time-boxed executive acceptance for any non-blocking exceptions.

### 2. Validate & Render Authorization Memorandum Offline

```bash
LEAD_CLI="$HOME/.gemini/config/plugins/cyber-lead/scripts/program_gate_tool.py"
[ -f "$LEAD_CLI" ] || LEAD_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-lead/scripts/program_gate_tool.py"

python3 -B "$LEAD_CLI" init-gate release-gate.json --system "<System Name>"
python3 -B "$LEAD_CLI" validate-gate release-gate.json --as-of YYYY-MM-DD --strict --json
python3 -B "$LEAD_CLI" render-gate release-gate.json --as-of YYYY-MM-DD
```

Never mark `decision: "approved"` while any specialist sign-off is `blocked` or `pending`, or while any `critical`/`high` blocker remains `open`.
