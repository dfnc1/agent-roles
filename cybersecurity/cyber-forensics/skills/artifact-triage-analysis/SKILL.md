---
name: artifact-triage-analysis
description: >-
  Performs strictly read-only, offline static triage of collected digital artifacts
  (logs, archives, SQLite databases in read-only mode, config files, scripts, and
  binary headers) without executing untrusted samples or uploading artifacts externally.
---

# Read-Only Static Artifact Triage (NIST SP 800-86 & SWGDE)

Extracts verifiable forensic facts from working copies of collected artifacts while strictly avoiding execution or contamination.

Read [references/static-artifact-triage.md](references/static-artifact-triage.md) for safe read-only inspection techniques across logs, archives, SQLite databases, scripts, and binaries.

## Procedure

### 1. Confirm Working Copy & Hash Integrity

Verify the SHA-256 digest of the working copy matches the Chain-of-Custody manifest (`forensics_tool.py verify-manifest`) before inspecting any file.

### 2. Inspect Artifacts Strictly Read-Only

1. **Logs & Structured Data (JSON/JSONL/CSV/syslog)**: Search for anomalous auth flows, privilege changes, process execution lines, outbound connections, and error bursts; preserve exact line numbers/byte offsets.
2. **Archives (`zip`/`tar`)**: List member names, timestamps, sizes, and permissions **without extracting blindly** (check for zip-slip `../` paths and zip-bomb compression ratios first).
3. **SQLite Databases** (browser history, app state, package DBs): Open strictly in immutable read-only URI mode (`file:<path>?mode=ro&immutable=1`) so SQLite never mutates `-wal`/`-shm` sidecar files!
4. **Scripts & Binaries**: Inspect file magic bytes, ELF/PE headers, embedded strings, and Shannon entropy statically—**NEVER execute** an untrusted binary, shell script, macro, or archive payload.

### 3. Record Verifiable Artifact Citations

Every extracted finding must cite: `evidence_id`, `path`, `sha256`, exact offset/line/table row, UTC timestamp, and defanged indicators (`hxxps://`, `[.]`). Hand off extracted hostile IOCs/TTPs to `cyber-threat-intel` for intelligence enrichment.
