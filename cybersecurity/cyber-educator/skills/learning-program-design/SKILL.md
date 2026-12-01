---
name: learning-program-design
description: >-
  Architects role-based Cybersecurity and Privacy Learning Programs (CPLP) aligned
  with NIST SP 800-50 Rev. 1 (Sep 2024), NIST CSF 2.0 PR.AT, and NIST NICE v2.2.0,
  and validates curriculum specs offline via learning_program_tool.py.
---

# Cybersecurity & Privacy Learning Program Design (NIST SP 800-50 Rev. 1)

Replaces generic one-size-fits-all annual compliance videos with structured, role-tailored learning tracks driven by actual organizational risks and PIR lessons.

Read [references/nist-800-50r1-cplp-guide.md](references/nist-800-50r1-cplp-guide.md) for the NIST SP 800-50 Rev. 1 four-phase CPLP lifecycle and audience-role curriculum matrix.

## Procedure

### 1. Run Needs Analysis by Audience Role

Map learning needs to concrete organizational roles (`all_staff`, `developers`, `devops_sre`, `executives`, `security_ops`, `privacy_legal`) informed by recent audit findings (`cyber-auditor`), incidents (`cyber-incident-responder`), and top risks (`cyber-risk-manager`).

### 2. Author Measurable Curriculum Modules

For each module (`MOD-NNN`), specify:
- Exact `audience_role`, `delivery_format` (`workshop | lab | self_paced | briefing | tabletop`), and realistic `duration_minutes`.
- Actionable **learning objectives** using measurable verbs (*identify, implement, verify, escalate, apply*—not vague *"understand security"*).
- Explicit standard references (`NIST SP 800-50r1`, `NIST CSF 2.0 PR.AT`, `NIST NICE v2.2.0`, `OWASP Proactive Controls`).
- Practical `assessment_type` and `kirkpatrick_levels` extending beyond passive Level 1 completion.

### 3. Validate & Render Offline

```bash
EDU_CLI="$HOME/.gemini/config/plugins/cyber-educator/scripts/learning_program_tool.py"
[ -f "$EDU_CLI" ] || EDU_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-educator/scripts/learning_program_tool.py"

python3 -B "$EDU_CLI" init-curriculum curriculum.json --program "<Program Name>"
python3 -B "$EDU_CLI" validate-curriculum curriculum.json --as-of YYYY-MM-DD --strict --json
python3 -B "$EDU_CLI" render curriculum.json --kind curriculum
```
