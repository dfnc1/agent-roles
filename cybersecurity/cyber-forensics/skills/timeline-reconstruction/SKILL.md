---
name: timeline-reconstruction
description: >-
  Normalizes multi-source forensic timestamps to UTC ISO-8601, applies documented
  clock-skew offsets, merges host, cloud, and application events into a deterministic
  super-timeline via forensics_tool.py merge-timeline, and flags gaps or timestomping.
---

# Forensic Timeline Reconstruction (NIST SP 800-86)

Correlates disparate evidence sources into a single, reproducible, UTC-normalized chronological narrative.

Read [references/timeline-correlation-guide.md](references/timeline-correlation-guide.md) for MACB timestamp semantics, clock-skew correction rules, and anti-forensics indicators.

## Procedure

### 1. Audit Timezones & Clock Skew First

Before merging events:
1. Document the native timezone and NTP sync state of every source system.
2. Record measured `clock_skew_seconds` (positive if source clock was ahead of UTC, negative if behind) so raw timestamps can be converted reproducibly without erasing original raw values.

### 2. Merge & Sort Deterministically Offline

Prepare normalized JSON/JSONL event exports (`timestamp`, `source`, `artifact`, `event`, optional `evidence_id`, optional `clock_skew_seconds`) and merge:

```bash
DF_CLI="$HOME/.gemini/config/plugins/cyber-forensics/scripts/forensics_tool.py"
[ -f "$DF_CLI" ] || DF_CLI="/home/dian/projects/Roles-Agent/cybersecurity/cyber-forensics/scripts/forensics_tool.py"

python3 -B "$DF_CLI" merge-timeline <source1.jsonl> <source2.json> --output super-timeline.json
```

### 3. Inspect Integrity Anomalies

Explicitly flag:
- **Log gaps / truncation** (sudden missing windows, cleared event logs, zeroed bash history).
- **Timestamp inconsistencies** (e.g., file modified before creation, `$STANDARD_INFORMATION` vs. `$FILE_NAME` discrepancy suggesting timestomping, or out-of-order log sequence numbers).
- Never fill missing timeline windows with speculation; mark gaps explicitly as `unobserved window`.
