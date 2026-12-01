---
name: training-assessment-and-metrics
description: >-
  Designs fair, scenario-based knowledge assessments, hands-on grading rubrics, and
  NIST SP 800-50 Rev. 1 Kirkpatrick Level 1-4 behavior-change evaluation metrics while
  avoiding vanity completion metrics and punitive security-awareness traps.
---

# Training Assessment & Behavior-Change Metrics (NIST SP 800-50r1 & Kirkpatrick)

Measures whether cybersecurity education actually builds lasting skill and safer engineering/operational habits.

Read [references/kirkpatrick-behavior-metrics.md](references/kirkpatrick-behavior-metrics.md) for Kirkpatrick Level 1–4 metric examples, scenario-question design rules, and anti-patterns to avoid.

## Procedure

### 1. Write Realistic Scenario Assessments (Not Trivia)

Design short, fair assessments testing real decisions engineers/staff face (e.g., *"Spot the broken authorization assumption in this PR"*, *"Choose the right escalation channel for a suspected token leak"*) with clear rationales explaining *why* the safe choice protects the system.

### 2. Define Multi-Level Evaluation Metrics (`Kirkpatrick Levels 1–4`)

Pair every learning program with metrics across at least two levels beyond simple attendance:
- **Level 1 (Reaction)**: Relevance and clarity feedback from participants (`target >= 4.2/5`).
- **Level 2 (Learning)**: Pre/post scenario check or hands-on lab rubric pass rate.
- **Level 3 (Behavior)**: Observable workflow shifts (e.g., proactive reporting speed, PR security-review catch rate, reduction in hardcoded secrets or unpinned CI workflows).
- **Level 4 (Results)**: Downstream risk outcomes coordinated with `cyber-lead` (fewer repeat CWE regressions, faster TTX/incident containment decisions).
