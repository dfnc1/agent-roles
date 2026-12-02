# MITRE ATLAS (v2026.11) CTI Mapping Guide

Use this reference alongside [diamond-attack-guide.md](diamond-attack-guide.md) whenever intrusion reporting, threat advisories, or incident artifacts target **AI models, LLM applications, RAG pipelines, MCP servers, or autonomous AI agents**.

## 1. Official MITRE ATLAS Tactics (`v2026.11`)

| Tactic ID | Tactic Name | Tactic ID | Tactic Name |
|---|---|---|---|
| `AML.TA0000` | AI Model Access | `AML.TA0008` | Discovery |
| `AML.TA0001` | AI Attack Adaptation | `AML.TA0009` | Collection |
| `AML.TA0002` | Reconnaissance | `AML.TA0010` | Exfiltration |
| `AML.TA0003` | Resource Development | `AML.TA0011` | Impact |
| `AML.TA0004` | Initial Access | `AML.TA0012` | Privilege Escalation |
| `AML.TA0005` | Execution | `AML.TA0013` | Credential Access |
| `AML.TA0006` | Persistence | `AML.TA0014` | Command and Control |
| `AML.TA0007` | Defense Evasion | `AML.TA0015` | Lateral Movement |

## 2. High-Signal AI & Agentic Technique IDs (Verified `v2026.11`)

Only cite sub-techniques (`AML.Txxxx.xxx`) when observed evidence supports the specific sub-technique; otherwise cite the parent (`AML.Txxxx`):

- **Prompt Injection & Evasion**: `AML.T0051` (LLM Prompt Injection), `AML.T0051.001` (Indirect), `AML.T0054` (LLM Jailbreak), `AML.T0068` (LLM Prompt Obfuscation), `AML.T0093` (Prompt Infiltration via Public-Facing Application), `AML.T0094` (Delay Execution of LLM Instructions).
- **Agent Execution & Tool Abuse**: `AML.T0053` (AI Agent Tool Invocation), `AML.T0050` (Command and Scripting Interpreter), `AML.T0101` (Data Destruction via AI Agent Tool Invocation), `AML.T0102` (Generate Malicious Commands), `AML.T0118` (Autonomous AI Agent Communication).
- **RAG, Context & Memory Poisoning**: `AML.T0070` (RAG Poisoning), `AML.T0071` (False RAG Entry Injection), `AML.T0080` (AI Agent Context Poisoning), `AML.T0080.000` (Memory), `AML.T0081` (Modify AI Agent Configuration), `AML.T0099` (AI Agent Tool Data Poisoning).
- **Supply Chain & Tool Poisoning**: `AML.T0010` (Supply Chain Compromise), `AML.T0010.005` (AI Agent Tool), `AML.T0011.002` (Poisoned AI Agent Tool), `AML.T0109` (AI Supply Chain Rug Pull), `AML.T0110` (AI Agent Tool Poisoning), `AML.T0110.000` (Definition and Instructions), `AML.T0115.002` (Publish Poisoned AI Artifacts: AI Agent Tools).
- **Discovery, Credential Access & Exfiltration**: `AML.T0069.002` (Discover LLM System Information: System Prompt), `AML.T0082` (RAG Credential Harvesting), `AML.T0083` (Credentials from AI Agent Configuration), `AML.T0084.001` (Discover AI Agent Configuration: Tool Definitions), `AML.T0086` (Exfiltration via AI Agent Tool Invocation), `AML.T0098` (AI Agent Tool Credential Harvesting), `AML.T0136` (Exfiltration via AI User Interface).
- **Impact**: `AML.T0034.002` (Agentic Resource Consumption), `AML.T0130` (AI Agent Response Biasing).

## 3. Diamond Model & Dual ATT&CK + ATLAS Correlation

Real-world AI intrusions almost always combine **MITRE ATLAS** techniques (AI/agent manipulation) with classic **MITRE ATT&CK** techniques (cloud IAM abuse, credential access, lateral movement):

- **Adversary**: Track neutral cluster (`CLUSTER-YYYY-NNN`) unless multi-vertex evidence corroborates a named actor.
- **Capability**: Document both the AI payload/artifact (indirect prompt payload, poisoned MCP tool definition, manipulated RAG entry) and classic post-exploitation tooling.
- **Infrastructure**: Defang external MCP endpoints, model/package registries, exfiltration webhooks (`hxxps://`), and poisoned content hosts (`[.]`).
- **Victim**: Record the AI stack surface (model provider, orchestration framework, RAG vector DB, MCP client/server, CI agent runner).

## 4. Handoff Rules

- Hand **detection hunting requirements** (e.g., anomalous tool invocation chains, unexpected egress from agent runners, MCP registry drift) to `cyber-incident-responder` — never write production SIEM/Sigma rules here.
- Hand **architectural threat patterns** (e.g., active exploitation of `AML.T0110.000` or `AML.T0070`) to `cyber-architect` to update STRIDE/ATLAS threat models and Security ADRs.
- Keep all reports labeled with **FIRST TLP 2.0**, Admiralty source ratings (`A1`–`F6`), and ICD 203 confidence levels (`low | moderate | high`).
