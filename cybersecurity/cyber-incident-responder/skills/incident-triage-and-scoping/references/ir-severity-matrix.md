# Incident Severity Matrix & Triage Checklist (NIST SP 800-61 Rev. 3)

## Severity Classification (`SEV1`–`SEV4`)

| Severity | Criteria | Target Containment Cadence | Escalation |
|---|---|---|---|
| **SEV1 (Critical)** | Active ransomware/wiper, confirmed production data exfiltration, root/cloud-org admin compromise, or wide customer-impacting outage | Immediate (`< 1h`) | Incident Commander, Exec/CISO, Legal/Privacy (`cyber-compliance`), `cyber-forensics` |
| **SEV2 (High)** | Confirmed single-service/CI compromise, exposed production secret/token with observed misuse, or high-value lateral movement | Urgent (`< 4h`) | Incident Commander, Service Owner, Security Engineering |
| **SEV3 (Medium)** | Contained commodity malware on isolated endpoint, credential stuffing with blocked access, or exposed non-prod secret without observed abuse | Same business day (`< 24h`) | SOC / On-call Security Responder & System Owner |
| **SEV4 (Low)** | Policy violation, recon/scanning noise with no compromise, or benign anomaly requiring tuning | Standard queue (`< 72h`) | Detection tuning / backlog |

## Evidence Preservation Gate (Before Any Destructive Step)

1. Capture volatile state first (active network connections, running processes, cloud session/audit logs, container metadata) or snapshot disk/memory.
2. Freeze log retention (prevent log rotation/deletion on affected cloud audit trails, IdP, proxy, and CI logs).
3. Record exact UTC timestamps and hand off forensic imaging/chain-of-custody to `cyber-forensics`.
