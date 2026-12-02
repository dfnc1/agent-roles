---
name: threat-model-stride
description: >-
  Performs DFD-grounded STRIDE-per-Element and STRIDE-per-Interaction threat modeling
  (with optional LINDDUN privacy lens and Attack Trees) to answer Threat Modeling
  Manifesto Q2 and verifies completeness for Q4 using threat_model_tool.py.
---

# Threat Modeling with STRIDE, LINDDUN & Q4 Validation (Q2 & Q4)

Answers Threat Modeling Manifesto **Q2 (*What can go wrong?*)** and **Q4 (*Did we do a good enough job?*)** by systematically eliciting threats anchored to an existing Decomposition Ledger and verifying coverage programmatically.

Read [references/stride-linddun-guide.md](references/stride-linddun-guide.md) for the exact STRIDE-per-Element matrix, STRIDE-per-Interaction boundary rules, LINDDUN privacy triggers, Attack Tree notation, and Q4 exit criteria. When the target architecture includes LLMs, RAG pipelines, persistent agent memory, or MCP/tool-calling agents, also read [references/ai-agentic-threat-guide.md](references/ai-agentic-threat-guide.md).

## Prerequisites

- A valid Q1 model JSON (`trust_zones`, `assets`, `components`, `data_flows`, `assumptions`) produced by `system-decomposition-dfd`. If none exists, run `system-decomposition-dfd` first—never elicit ungrounded threats.

## Procedure

### 1. Elicit Threats (Q2)

Work systematically across the declared DFD; every threat (`THR-001`, `THR-002`, ...) MUST bind to a real `target_type` (`component | data_flow | trust_zone`) and `target_id`:

1. **STRIDE-per-Interaction (Trust-Boundary Crossings First)**: Inspect every flow with `crosses_boundary: true` (`DF-*`). Evaluate Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, and Elevation of Privilege across the sender, channel, receiver, and carried `data_assets`.
2. **STRIDE-per-Element**: Walk declared `external_entity`, `process`, and `data_store` components using the applicability matrix in [references/stride-linddun-guide.md](references/stride-linddun-guide.md).
3. **LINDDUN Privacy Lens (When PII / Personal Data Is in Scope)**: Tag affected threats with applicable LINDDUN codes (`L`, `I`, `Nr`, `D`, `Dd`, `U`, `Nc`) whenever personal, behavioral, or regulated user data crosses a boundary or enters storage/logs.
4. **AI / Agentic Lens (When LLMs, RAG, Memory, or MCP Tools Are in Scope)**: Cross-check boundary crossings between untrusted content, model/memory context, and privileged tool sinks against **MITRE ATLAS (v2026.11)** (`AML.T0051.001`, `AML.T0053`, `AML.T0070`, `AML.T0080.000`, `AML.T0086`, `AML.T0110.000`) and **OWASP Top 10 for LLM Applications 2025** (`LLM01:2025`–`LLM10:2025`) per [references/ai-agentic-threat-guide.md](references/ai-agentic-threat-guide.md). Treat model output and MCP metadata as untrusted; require deterministic architectural controls (PEP authz, action binding, tenant-scoped retrieval, egress controls) rather than prompt-only guardrails.
5. **Attack Trees (Optional for Critical Chains)**: For `critical` or high-impact multi-step compromise paths (e.g., token theft → privilege escalation → data exfiltration), add a concise AND/OR Attack Tree showing concrete preconditions and chokepoints.

### 2. Record Concrete Responses & Verification Criteria

For each `THR-NNN`:

- State realistic **preconditions** and **impact** tied to named `AST-*` assets.
- Choose one explicit Shostack risk response: `Mitigate | Eliminate | Transfer | Accept`.
- For `Mitigate`: specify concrete mechanism + scope + enforcement point (ban bare phrases like *"use encryption"* or *"add RBAC"*) AND a testable `verification` criterion.
- For `Accept` or `Transfer`: document explicit `residual_risk` and approving ownership assumption.
- Map to accurate versioned standards (`OWASP ASVS v5.0.0-X.Y.Z`, `NIST SP 800-207`, `NIST SP 800-160 Vol. 1 Rev. 1`, `NIST SP 800-218 SSDF`).

### 3. Verify Q4 Completeness Programmatically

Run the offline validator and renderer:

```bash
TM_CLI="$HOME/.gemini/config/plugins/cyber-architect/scripts/threat_model_tool.py"
[ -f "$TM_CLI" ] || TM_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-architect/scripts/threat_model_tool.py"

python3 -B "$TM_CLI" validate <model.json> --json
python3 -B "$TM_CLI" render <model.json> --format all
```

Review every error and warning:

- **0 errors required**: All IDs unique, all `target_id` / `data_assets` / `trust_zone` references valid, `crosses_boundary` consistent.
- **Address Q4 warnings**: Ensure every boundary-crossing flow has at least one evaluated threat, inspect any missing STRIDE category (justify if genuinely N/A), replace vague mitigations, add verification tests, and surface all open `critical`/`high` threats for decision.

## Handoff & Scope Boundary

- Feed mitigated/eliminated/accepted threats into `security-adr-requirements` (Q3) and `zero-trust-architecture-review`.
- Do not perform dependency CVE/OSV/KEV/EPSS/SSVC/OpenVEX triage (`cyber-cve-researcher`) or post-hoc SAST/secrets/config audits (`cyber-auditor` + global `security-audit`).
