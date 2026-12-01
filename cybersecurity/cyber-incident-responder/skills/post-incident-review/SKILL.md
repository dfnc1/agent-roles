---
name: post-incident-review
description: >-
  Conducts blameless post-incident reviews aligned with NIST SP 800-61 Rev. 3 (CSF 2.0
  RS.MA/RC.CO), computes MTTD/MTTC/MTTR metrics, verifies timeline consistency, and
  produces concrete control-gap action items and cross-role handoffs via ir_ledger_tool.py.
---

# Post-Incident Review & Lessons Learned (NIST SP 800-61r3)

Transforms a resolved incident into systemic resilience improvements without individual blame.

Read [references/pir-template.md](references/pir-template.md) for the blameless PIR structure, CSF 2.0 gap mapping, and role handoff matrix.

## Procedure

### 1. Reconcile UTC Timeline & Response Metrics

1. Audit every timestamp in the incident ledger (`occurred_at`, `detected_at`, `triaged_at`, `contained_at`, `eradicated_at`, `recovered_at`, `closed_at`) in UTC ISO-8601 format, flagging clock skew or unverified gaps.
2. Compute operational metrics:
   - **MTTD** (*Mean Time to Detect*): `detected_at - occurred_at`
   - **MTTC** (*Mean Time to Contain*): `contained_at - detected_at`
   - **MTTR** (*Mean Time to Recover*): `recovered_at - detected_at`

### 2. Root-Cause & Control-Gap Analysis (Blameless)

Evaluate contributing systemic factors across **NIST CSF 2.0** functions (`GV`, `ID`, `PR`, `DE`, `RS`, `RC`):
- What worked well during detection, containment, and communication?
- Which preventive, detective, or recovery control failed or was absent?
- What telemetry gap slowed scoping or root-cause confirmation?

### 3. Assign Concrete Action Items & Validate Closure

Every PIR action item must name an **owner**, **target due date**, **CSF 2.0 category**, and **concrete handoff role**:
- Code/config/hardening fix → `cyber-implementer`
- Architectural redesign / trust boundary change → `cyber-architect`
- Deep artifact/root-cause evidence → `cyber-forensics`
- Threat/TTP tracking → `cyber-threat-intel`
- Risk register update → `cyber-risk-manager`
- Regulatory/breach notification assessment → `cyber-compliance`

Validate and render the final PIR report offline:

```bash
IR_CLI="$HOME/.gemini/config/plugins/cyber-incident-responder/scripts/ir_ledger_tool.py"
[ -f "$IR_CLI" ] || IR_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-incident-responder/scripts/ir_ledger_tool.py"

python3 -B "$IR_CLI" validate incident-ledger.json --strict --json
python3 -B "$IR_CLI" render incident-ledger.json --format markdown
```
