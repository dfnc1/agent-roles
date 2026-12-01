# RFC 3227 Order of Volatility & Chain-of-Custody Checklist

## Order of Volatility (Most → Least Volatile)

1. **Registers, CPU cache, RAM** (live process memory, decrypted secrets/payloads, active keys).
2. **Active network state & kernel tables** (sockets, ARP/routing tables, process table, open file descriptors).
3. **Temporary filesystems & ephemeral containers** (`/tmp`, `/run`, container overlay layers).
4. **Disks & cloud block volumes** (snapshot/image via hardware write-blocker or immutable cloud snapshot copy).
5. **Centralized logs & monitoring telemetry** (SIEM, cloud audit logs, IdP, DNS/proxy logs—freeze retention).
6. **Physical config, network topology, archival backups**.

## Required Chain-of-Custody Record Fields (`ISO/IEC 27037` / `NIST SP 800-86`)

- `case_id`, `evidence_id` (`EVD-001`), `description`, `source_system`, `source_timezone`, `measured_clock_skew_seconds`
- `acquisition_method` (read-only snapshot / write-blocked image / API export), `read_only_preserved: true`
- `sha256` (64 lowercase hex chars), `size_bytes`
- `custody_log`: chronologically ordered UTC transfers (`timestamp`, `actor`, `action`, `location`, `hash_verified`)
