# AI, LLM & Agentic Threat Modeling Guide (STRIDE + MITRE ATLAS v2026.11 + OWASP LLM 2025)

Use this reference during **Q1/Q2/Q3 architecture reviews** whenever a system includes an LLM, RAG pipeline, persistent agent memory, tool/function calling, MCP servers/clients, or autonomous multi-agent delegation.

> **Scope boundary:** This guide covers **design-time architecture threat modeling** (trust boundaries, DFD flows, deterministic architectural controls, and Security ADRs). Post-hoc source-code hunting belongs to `cyber-auditor` paired with global `security-audit` (`AI-AND-LLM.md`).

## 1. Mandatory Trust Boundaries in AI / Agentic DFDs (Q1)

Model these explicit trust zones and data flows—never collapse an AI subsystem into one opaque box:

1. **Untrusted Content Plane**: External user prompts, retrieved RAG documents, web fetches, emails, issue/PR text, third-party MCP server tool descriptions and responses.
2. **Orchestration & Context Assembly Plane**: System prompt/policy store, conversation history, persistent memory store, and retrieval/reranking layer. Keep **control instructions** structurally separated from **untrusted data**.
3. **Model Inference Plane**: Hosted or self-hosted LLM/VLM endpoint (treat model outputs as **untrusted** until deterministically validated).
4. **Tool / MCP Dispatch & Execution Plane**: Schema validator, policy enforcement point (PEP), human-in-the-loop (HITL) approval binder, and downstream sinks (SQL, shell, filesystem, cloud/SaaS APIs).
5. **Model & Tool Supply Chain**: Model weights/registries, fine-tuning datasets, vector index ingestion pipelines, and external MCP/skill registries.

## 2. STRIDE × MITRE ATLAS (v2026.11) × OWASP LLM Top 10:2025 Mapping

| STRIDE | OWASP LLM 2025 | Verified MITRE ATLAS v2026.11 IDs | Architectural Failure Pattern | Concrete Deterministic Mitigation |
|---|---|---|---|---|
| **Spoofing / Elevation of Privilege** | `LLM01:2025` Prompt Injection, `LLM06:2025` Excessive Agency | `AML.T0051` (LLM Prompt Injection), `AML.T0051.001` (Indirect), `AML.T0053` (AI Agent Tool Invocation) | Untrusted retrieved text or user input steers tool calls under a broad service credential without requester-scoped authz or action binding. | Enforce PEP authorization per requesting principal on every tool handler; bind HITL confirmation to normalized tool name, exact arguments, resource ID, principal, and expiry; never rely on system-prompt guardrails as a security boundary. |
| **Tampering** | `LLM04:2025` Data & Model Poisoning, `LLM08:2025` Vector & Embedding Weaknesses | `AML.T0070` (RAG Poisoning), `AML.T0071` (False RAG Entry Injection), `AML.T0080.000` (AI Agent Context Poisoning: Memory), `AML.T0081` (Modify AI Agent Configuration) | Low-trust inputs write into shared RAG indices, persistent agent memory, or agent config files and alter future privileged sessions. | Partition vector indices and memory by tenant/ACL with provenance tags; enforce write authorization and schema validation on ingestion; make agent configs/policies immutable to model-invoked tools. |
| **Tampering / Supply Chain** | `LLM03:2025` Supply Chain | `AML.T0010.005` (Supply Chain Compromise: AI Agent Tool), `AML.T0109` (AI Supply Chain Rug Pull), `AML.T0110.000` (AI Agent Tool Poisoning: Definition & Instructions) | Unpinned MCP server or third-party tool changes behavior after install or embeds hidden instructions in tool metadata/descriptions. | Pin external MCP packages/skills to exact digests/versions; treat MCP tool descriptions/metadata as untrusted hints (never policy); enforce a deterministic server & tool allowlist at the client dispatcher. |
| **Tampering / Injection** | `LLM05:2025` Improper Output Handling | `AML.T0050` (Command & Scripting Interpreter), `AML.T0077` (LLM Response Rendering) | Model-generated SQL, shell args, HTML/Markdown, or URLs flow directly to sinks without strict validation or encoding. | Treat model outputs like untrusted user input: parameterized queries, typed allowlists, safe URL/SSRF egress filtering, and context-aware output encoding/CSP. |
| **Information Disclosure** | `LLM02:2025` Sensitive Info Disclosure, `LLM07:2025` System Prompt Leakage | `AML.T0069.002` (System Prompt), `AML.T0082` (RAG Credential Harvesting), `AML.T0083` (Credentials from AI Agent Config), `AML.T0086` (Exfiltration via AI Agent Tool Invocation) | Cross-tenant RAG/cache bleed, secrets embedded in prompts/agent configs, or indirect injection exfiltrating local data via Markdown image URLs or outbound tools. | Enforce tenant ACL filters inside vector queries and prompt caches; keep secrets out of prompts/context; restrict outbound egress domains and block unapproved image/link rendering in UIs. |
| **Repudiation** | `LLM06:2025` Excessive Agency, `LLM09:2025` Misinformation | `AML.T0092` (Manipulate User LLM Chat History), `AML.T0118` (Autonomous AI Agent Communication) | Delegated multi-step tool mutations lack immutable attribution linking requesting user, approval record, model turn, and executed action. | Emit tamper-evident structured audit logs binding `request_id`, authenticated `principal`, `tool_name`, argument digest (secret-redacted), policy decision, and outcome. |
| **Denial of Service** | `LLM10:2025` Unbounded Consumption | `AML.T0034.002` (Agentic Resource Consumption), `AML.T0101` (Data Destruction via AI Agent Tool Invocation) | Recursive agent loops, large context payloads, or destructive tool calls exhaust token budgets, API quotas, or delete production state. | Enforce hard per-request token, wall-clock, step-count, and cost budgets; require explicit confirmation and soft-delete/backup safeguards for destructive tools. |

## 3. NIST AI RMF 1.0 & AI 600-1 Alignment (Q3 ADRs)

When writing Security ADRs for AI/Agentic systems (`security-adr-requirements`), map risk decisions to:
- **NIST AI RMF 1.0 (`GOVERN`, `MAP`, `MEASURE`, `MANAGE`)** and **NIST AI 600-1 (Generative AI Profile)** for lifecycle governance, evaluation gates, and residual risk acceptance.
- **Concrete `Confirmation` test in every ADR**: Specify an automated negative test (e.g., cross-tenant RAG query returns 0 foreign chunks; prompt-injected tool call with unauthorized target resource is rejected `403` by handler PEP; unpinned MCP tool fails allowlist check) rather than relying on prompt wording.
