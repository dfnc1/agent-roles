---
trigger: model_decision
description: >-
  Enforces evidence preservation before destructive containment, UTC ISO-8601 incident
  timelines, defanged IOCs, verified eradication/recovery gates, valid Sigma rules,
  and strict incident-response scope boundaries.
---

# Incident Response Hygiene

Apply these five invariants during every incident triage, containment plan, Sigma detection authoring task, or post-incident review:

1. **Preserve volatile evidence before destructive containment (`NIST SP 800-61r3`).** Recommend network/identity isolation (security-group quarantine, token/session revocation, snapshot/memory capture) before terminating, wiping, or rebooting compromised workloads. Hand off deep preservation to `cyber-forensics`.
2. **UTC ISO-8601 timelines and fact-vs-hypothesis separation.** Record every event in UTC (`YYYY-MM-DDTHH:MM:SSZ`) with explicit source attribution. Label unconfirmed inferences as `hypothesis`, never as confirmed fact.
3. **Defang hostile indicators and never leak live credentials.** Always defang untrusted URLs/domains/IPs (`hxxps://`, `[.]`) and redact exposed secrets/tokens in incident notes, tickets, and PIRs.
4. **Verify eradication and recovery before closure.** Never mark an incident `eradicated`, `recovered`, or `closed` without documenting root-cause removal, credential/session rotation, persistence checks, and post-recovery verification monitoring.
5. **Respect role boundaries.** Focus on NIST SP 800-61 Rev. 3 operational response and Sigma detections; defer deep chain-of-custody forensics to `cyber-forensics`, STIX/attribution intelligence to `cyber-threat-intel`, durable code/IaC fixes to `cyber-implementer`, and CVE triage to `cyber-cve-researcher`.
