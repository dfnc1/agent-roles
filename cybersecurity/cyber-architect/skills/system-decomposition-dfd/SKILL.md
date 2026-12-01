---
name: system-decomposition-dfd
description: >-
  Decomposes a proposed design or existing repository into trust zones, classified
  assets, typed components, and numbered data flows to answer Threat Modeling
  Manifesto Q1, producing a validated Threat-Modeling-as-Code JSON ledger and
  deterministic Mermaid DFD.
---

# System Decomposition & Data Flow Diagram (Q1)

Answers Threat Modeling Manifesto **Q1 (*What are we working on?*)** by building a structured, referentially sound system model before any threat elicitation begins.

## When to Use

- Starting a security architecture review for a new design doc, RFC, or service boundary.
- Mapping an existing codebase into trust boundaries, assets, and data flows prior to `threat-model-stride` or `zero-trust-architecture-review`.

## Procedure

### 1. Gather System Evidence (Greenfield vs. Existing Codebase)

- **Existing repository**: Query `codebase-memory-mcp` first (`get_architecture`, `search_graph` for routes/handlers/clients/repositories, `trace_path` for ingress-to-storage paths, and `check_index_coverage` on candidate paths). Read IaC, API specs, or deployment manifests only where needed to confirm network boundaries and auth mechanisms. Never modify production source code.
- **Proposed design / RFC**: Extract stated actors, services, data stores, protocols, identity providers, and explicit out-of-scope boundaries. Surface unstated assumptions explicitly.

### 2. Define the Decomposition Ledger

Assign stable, unique IDs to every element:

1. **Trust Zones (`TZ-01`, `TZ-02`, ...)**: Distinct privilege or network-trust domains with `trust_level` in `untrusted | low | medium | high | restricted`.
2. **Assets (`AST-01`, `AST-02`, ...)**: Data, credentials, keys, or state worth protecting, with `classification` in `public | internal | confidential | restricted`.
3. **Components (`CMP-01`, `CMP-02`, ...)**:
   - `external_entity`: Users, third-party APIs, external IdPs, webhooks outside system control.
   - `process`: Compute workloads, gateways, microservices, workers, policy enforcement points.
   - `data_store`: Databases, object buckets, caches, message queues, secret vaults, logs.
   - Every component belongs to exactly one `trust_zone`.
4. **Numbered Data Flows (`DF-01`, `DF-02`, ...)**:
   - Bind `source` (`CMP-*`), `destination` (`CMP-*`), `protocol`, `data_assets` (`[AST-*]`), `auth`, `encryption`, and `crosses_boundary` (`true` iff `source.trust_zone != destination.trust_zone`).
5. **Assumptions**: Explicit operational, organizational, or upstream boundaries relied upon by the model.

### 3. Materialize & Validate the JSON Ledger

Locate the offline CLI (installed path first, source path fallback):

```bash
TM_CLI="$HOME/.gemini/config/plugins/cyber-architect/scripts/threat_model_tool.py"
[ -f "$TM_CLI" ] || TM_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-architect/scripts/threat_model_tool.py"

# Starter scaffold (if starting from scratch)
python3 -B "$TM_CLI" init <model.json> --name "<System Name>"

# Validate schema, unique IDs, referential integrity, and crosses_boundary consistency
python3 -B "$TM_CLI" validate <model.json>

# Render deterministic Mermaid flowchart LR DFD
python3 -B "$TM_CLI" render <model.json> --format mermaid
```

Use `python3 -B` so no `__pycache__` directory is written inside the plugin directory.

## Output Checklist

1. **Scope & Target ASVS Level**: Explicit in-scope/out-of-scope statement and `OWASP ASVS 5.0.0` level (`L1`, `L2`, or `L3`).
2. **Decomposition Ledger**: Tables for Trust Zones (`TZ-*`), Assets (`AST-*`), Components (`CMP-*`), Numbered Data Flows (`DF-*`), and Assumptions.
3. **Validated JSON Ledger** (`validate` exits `0` with 0 errors).
4. **Deterministic Mermaid DFD** rendered via `threat_model_tool.py render --format mermaid` (thick `==>` arrows highlight trust-boundary crossings).

## Handoff

- Next step: pass `<model.json>` into `threat-model-stride` (Q2 & Q4) and `zero-trust-architecture-review`.
- Out of scope here: do not scan dependencies for CVEs (hand off to `cyber-cve-researcher`) or run SAST/secrets/config audits (hand off to `cyber-auditor` + global `security-audit`).
