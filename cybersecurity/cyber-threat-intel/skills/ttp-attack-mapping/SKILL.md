---
name: ttp-attack-mapping
description: >-
  Maps intrusion events, malware behaviors, and threat advisories to MITRE ATT&CK
  tactics and techniques and correlates adversary activity across the four Diamond
  Model vertices (Adversary, Capability, Infrastructure, Victim) to identify durable
  analytical pivots.
---

# TTP Mapping (MITRE ATT&CK & Diamond Model)

Structures behavioral evidence beyond atomic IOCs so defenders can track adversary operations even when IP addresses and file hashes rotate.

Read [references/diamond-attack-guide.md](references/diamond-attack-guide.md) for the Diamond Model vertex mapping template, meta-features, and ATT&CK sub-technique precision checklist.

## Procedure

### 1. Map Observed Behaviors to MITRE ATT&CK

1. For each observed intrusion step, map to the most specific **sub-technique** (`Txxxx.xxx`) supported by evidence—never invent sub-technique IDs when evidence only supports the parent technique (`Txxxx`).
2. Cite the concrete behavioral observation supporting every mapped technique (e.g., `T1098.001` — Additional Cloud Credentials, evidenced by unauthorized `iam:CreateAccessKey`).
3. Distinguish **confirmed observed techniques** from **assessed/inferred techniques**.

### 2. Construct the Diamond Model Event Graph

Populate all four core vertices plus meta-features:
- **Adversary**: Tracked cluster ID (`CLUSTER-YYYY-NNN`) or corroborated actor name (never speculate without multi-vertex evidence).
- **Capability**: Exploited vulnerability/tooling, scripts, living-off-the-land binaries, or custom malware families.
- **Infrastructure**: Defanged staging hosts, C2 domains/IPs, rogue OAuth apps, or abused SaaS services.
- **Victim**: Targeted persona, organization sector, cloud platform, or technology stack.
- **Meta-features**: UTC timestamps, intrusion phase, result (`success | blocked | unknown`), direction, methodology, and resources.

### 3. Identify Pivot Hypotheses

List concrete, testable analytical pivots across vertices (e.g., shared TLS certificate / ASN infrastructure pivot, shared tooling artifact / capability pivot) and separate confirmed links from open collection gaps.
