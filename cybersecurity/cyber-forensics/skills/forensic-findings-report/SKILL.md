---
name: forensic-findings-report
description: >-
  Validates Chain-of-Custody integrity records and produces factual, court- and
  audit-ready digital forensics reports strictly separating hash-verified artifact
  observations from analytical conclusions via forensics_tool.py.
---

# Forensic Findings Report (NIST SP 800-86 & SWGDE)

Produces an objective, reproducible forensic investigation report suitable for incident commanders, legal counsel, auditors, or formal proceedings.

Read [references/forensic-report-template.md](references/forensic-report-template.md) for the required report structure, evidence citation rules, and caveats section.

## Procedure

### 1. Validate Chain-of-Custody & Evidence Integrity

Run offline validation on the case record and evidence manifests:

```bash
DF_CLI="$HOME/.gemini/config/plugins/cyber-forensics/scripts/forensics_tool.py"
[ -f "$DF_CLI" ] || DF_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-forensics/scripts/forensics_tool.py"

python3 -B "$DF_CLI" validate-custody case-record.json --strict --json
python3 -B "$DF_CLI" render-report case-record.json
```

Ensure **0 errors**: every evidence item has a valid 64-hex SHA-256 digest, documented acquisition method, read-only preservation flag, and chronologically valid UTC custody log.

### 2. Maintain Strict Objectivity

1. **Direct Observations vs. Analytical Conclusions**: Present raw hash-backed observations (file paths, log lines, UTC timestamps) in one section and analytical interpretations in a clearly labeled separate section.
2. **Limitations & Alternative Explanations**: Disclose unobserved log gaps, clock skew, overwritten/rotated evidence, or plausible alternative causes.
3. **Defang all hostile indicators** (`hxxps://`, `[.]`) and redact live credentials/PII unless legally required in a sealed annex.
