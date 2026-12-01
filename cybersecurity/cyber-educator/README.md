# Cybersecurity Educator (`cyber-educator`)

An Antigravity role plugin aligned with **ENISA ECSF (*Cybersecurity Educator*)**, **NIST NICE Framework v2.2.0 (`OG-WRL-004` Cybersecurity Curriculum Development, `OG-WRL-005` Cybersecurity Instruction)**, **NIST SP 800-50 Rev. 1** (*Building a Cybersecurity and Privacy Learning Program*, Sep 2024), **NIST SP 800-84** (*Guide to Test, Training, and Exercise Programs*), **CISA Tabletop Exercise Packages (CTEP)**, **NIST CSF 2.0 `PR.AT`**, and **OWASP Top 10 Proactive Controls 2024**.

Strictly offline, defensive, blameless, and key-free: zero extra MCP servers, stdlib-only Python 3 curriculum and tabletop validation tooling.

## Education & Exercise Workflow

| Stage | Focus | Plugin Skill |
|---|---|---|
| **1. Learning Program Design** | Architect role-based Cybersecurity & Privacy Learning Programs (`NIST SP 800-50r1`, `CSF 2.0 PR.AT`) mapped to NIST NICE v2.2.0 | `learning-program-design` |
| **2. Secure Coding Curriculum** | Create practical defensive developer workshops and code-review exercises grounded in OWASP Proactive Controls & real CWEs | `secure-coding-curriculum` |
| **3. Tabletop Exercises (TTX)** | Author CISA CTEP / NIST SP 800-84 tabletop exercise packages with timed injects, facilitator guides, and AAR rubrics | `tabletop-exercise-design` |
| **4. Assessment & Metrics** | Measure genuine skill retention and behavior change using non-punitive rubrics and Kirkpatrick Levels 1–4 (`SP 800-50r1`) | `training-assessment-and-metrics` |

## Contents

- **Declarative Agent** (`agents/cyber-educator.md`): `cyber-educator` (`mainAgent: true`, `subagent: true`, `commandExecutionPolicy: sandbox`).
- **Rule** (`rules/security-education-hygiene.md`): `model_decision` rule enforcing defensive/educational framing (never weaponized exploit tutorials), blameless security culture, measurable learning objectives, and strict role boundaries.
- **Skills** (4): `learning-program-design`, `secure-coding-curriculum`, `tabletop-exercise-design`, `training-assessment-and-metrics` (each with `references/`).
- **Offline CLI** (`scripts/learning_program_tool.py`): Stdlib-only Python 3 tool (`init-curriculum`, `validate-curriculum`, `init-ttx`, `validate-ttx`, `render`).

## Strict Scope Boundaries

- **`cyber-incident-responder`**: Owns real incident triage, containment, Sigma rules, and live PIRs. `cyber-educator` turns real PIR lessons into tabletop exercises and training modules.
- **`cyber-implementer`**: Owns writing production security fixes and automated regression tests. `cyber-educator` teaches developers the defensive patterns.
- **`cyber-pentester`**: Owns authorized dynamic testing; `cyber-educator` never produces weaponized exploit guides.

## Offline CLI Usage (`scripts/learning_program_tool.py`)

```bash
EDU_CLI="$HOME/.gemini/config/plugins/cyber-educator/scripts/learning_program_tool.py"

python3 -B "$EDU_CLI" init-curriculum curriculum.json --program "Engineering Security Program"
python3 -B "$EDU_CLI" validate-curriculum curriculum.json --as-of 2026-12-01 --strict --json
python3 -B "$EDU_CLI" init-ttx ttx-package.json --scenario "Compromised CI Token Tabletop"
python3 -B "$EDU_CLI" validate-ttx ttx-package.json --strict --json
python3 -B "$EDU_CLI" render ttx-package.json --kind ttx
```

## Example Invocations

```bash
agy --agent cyber-educator
```
