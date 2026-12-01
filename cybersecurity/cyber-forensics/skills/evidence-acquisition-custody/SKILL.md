---
name: evidence-acquisition-custody
description: >-
  Plans RFC 3227 order-of-volatility evidence collection, enforces read-only
  preservation, generates cryptographic SHA-256 evidence manifests, and validates
  Chain-of-Custody logs aligned with NIST SP 800-86 and ISO/IEC 27037 using
  forensics_tool.py.
---

# Evidence Acquisition & Chain of Custody (RFC 3227 & ISO/IEC 27037)

Plans forensically sound evidence collection from most-volatile to least-volatile sources and creates cryptographically verifiable SHA-256 Chain-of-Custody records.

Read [references/rfc3227-volatility-custody.md](references/rfc3227-volatility-custody.md) for the RFC 3227 volatility order, write-blocker/snapshot guidance, and required Chain-of-Custody fields.

## Procedure

### 1. Plan Collection by Order of Volatility (`RFC 3227`)

Sequence acquisition strictly from most volatile to least volatile:
1. CPU registers / cache & physical memory (RAM) / live network sockets & routing tables / running process list.
2. Ephemeral container filesystems, `/tmp`, `/proc`, cloud instance metadata & short-lived session state.
3. Persistent disks/volumes (cloud snapshot or write-blocked raw/E01 image) & local logs.
4. Remote/central logs (SIEM, CloudTrail/Audit Logs, IdP, proxy, CI/CD audit logs), backups, and archival media.

### 2. Generate & Verify SHA-256 Manifests Offline

```bash
DF_CLI="$HOME/.gemini/config/plugins/cyber-forensics/scripts/forensics_tool.py"
[ -f "$DF_CLI" ] || DF_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-forensics/scripts/forensics_tool.py"

python3 -B "$DF_CLI" hash-manifest <evidence-dir-or-file> --output manifest.json --case <CASE-ID> --collector "<Analyst>"
python3 -B "$DF_CLI" verify-manifest manifest.json --root <evidence-dir-or-file> --json
```

### 3. Record Chain-of-Custody Transfers

For every acquisition or custody handoff, record: evidence ID (`EVD-001`), SHA-256 digest, exact acquisition method/tool/version, UTC timestamp, source system/timezone, collector, recipient, storage location, and read-only verification status. Validate with `forensics_tool.py validate-custody`.
