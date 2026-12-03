---
name: containment-eradication-recovery
description: >-
  Produces and tracks evidence-preserving containment, credential revocation,
  root-cause eradication, and verified recovery playbooks aligned with NIST SP 800-61
  Rev. 3 (CSF 2.0 RS.MI and RC.RP) without tipping off adversaries prematurely or
  destroying forensic evidence.
---

# Containment, Eradication & Verified Recovery (NIST SP 800-61r3 RS.MI / RC.RP)

Sequences defensive response actions so active adversary access is severed cleanly while preserving forensic evidence and preventing rapid re-compromise.

Read [references/containment-playbooks.md](references/containment-playbooks.md) for scenario playbooks (compromised cloud/CI token, compromised web/container workload, compromised user identity).

## Procedure

### 1. Short-Term Containment (Evidence-Preserving First)

1. **Snapshot/preserve before isolation where feasible**: Capture cloud audit logs, VM/volume snapshots, container inspect output, and active session lists.
2. **Quarantine, do not wipe**: Apply deny-all egress/ingress quarantine security groups or Kubernetes `NetworkPolicy` (keeping forensic access only if required), cordon compromised nodes, and block hostile C2 indicators (defanged in notes).
3. **Coordinate credential & session cutover**: Revoke active sessions, refresh tokens, OAuth grants, API keys, and cloud temporary credentials **simultaneously** after identifying persistence paths so the attacker cannot silently mint replacement credentials.

### 2. Eradication

1. Remove all verified persistence mechanisms (rogue IAM users/roles/access keys, unauthorized SSH keys, malicious cron/systemd units, tampered CI workflows/webhooks, backdoored container images).
2. Patch or mitigate the initial access vector (hand off durable code/IaC fixes to `cyber-implementer` and vulnerable dependency plans to `cyber-cve-researcher`).
3. Rebuild compromised hosts/containers from known-good, immutable, digest-pinned artifacts rather than attempting to "clean" a compromised OS in place.

### 3. Verified Recovery (`CSF 2.0 RC.RP`)

Do NOT return systems to full production until every gate passes:
- Known-good build/image integrity verified.
- All exposed credentials, signing keys, and secrets rotated.
- Enhanced detection rules (`detection-rule-engineering`) deployed and tested for the observed TTPs.
- Functional smoke tests and anomaly monitoring show clean baseline behavior.

Update the incident ledger (`contained_at`, `eradicated_at`, `recovered_at`, `eradication_verified`, `recovery_verified`) and verify via `ir_ledger_tool.py validate`.
