---
name: tabletop-exercise-design
description: >-
  Authors customizable cybersecurity tabletop exercise (TTX) packages aligned with
  CISA CTEP and NIST SP 800-84, including scenario narratives, chronological injects,
  facilitator discussion prompts, expected role decisions, and After-Action Report
  criteria validated via learning_program_tool.py validate-ttx.
---

# Tabletop Exercise Design & Facilitation (CISA CTEP & NIST SP 800-84)

Tests human decision-making, escalation paths, and cross-team coordination in a safe, discussion-based simulation before a real incident strikes.

Read [references/cisa-ctep-ttx-template.md](references/cisa-ctep-ttx-template.md) for the CISA CTEP module structure, blameless ground rules, inject design principles, and After-Action Report (AAR) format.

## Procedure

### 1. Define Scope, Objectives & Participating Roles

Specify 2–4 concrete exercise objectives (e.g., *"Verify evidence-preserving containment escalation between Engineering, IR, and Legal within 60 minutes"*), target roles (`Incident Commander`, `Engineering Lead`, `SecOps`, `Legal/Compliance`, `Exec Sponsor`), and explicit **blameless ground rules**.

### 2. Author Chronological Timed Injects

Build 3–5 escalating injects (`INJ-001`..`INJ-005`) with monotonically increasing `elapsed_minutes` (`T+0`, `T+15`, `T+35`, `T+60`), each containing:
- Realistic observable telemetry/scenario update (defanged indicators, zero real credentials).
- Targeted `target_roles` (all drawn from `participating_roles`).
- Open-ended `discussion_questions` and `expected_decisions` (testing containment vs. evidence preservation, communication channels, legal/notification triggers, and recovery gates).

### 3. Validate & Render Facilitator Package Offline

```bash
EDU_CLI="$HOME/.gemini/config/plugins/cyber-educator/scripts/learning_program_tool.py"
[ -f "$EDU_CLI" ] || EDU_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-educator/scripts/learning_program_tool.py"

python3 -B "$EDU_CLI" init-ttx ttx-package.json --scenario "<Scenario Title>"
python3 -B "$EDU_CLI" validate-ttx ttx-package.json --strict --json
python3 -B "$EDU_CLI" render ttx-package.json --kind ttx
```

Close every exercise with a structured **After-Action Report (AAR)** feeding verified playbook/control gaps to `cyber-incident-responder`, `cyber-implementer`, and `cyber-lead`.
