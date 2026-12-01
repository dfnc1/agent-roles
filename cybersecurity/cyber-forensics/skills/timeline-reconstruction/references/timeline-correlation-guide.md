# Timeline Correlation & Anti-Forensics Reference

## MACB Filesystem Timestamps

- **M (Modified)**: File content last changed (easily spoofed by `touch` / timestomping).
- **A (Accessed)**: File last read (often disabled via `noatime`/`relatime`).
- **C (Changed / inode metadata)**: Permissions, ownership, link count, or metadata changed (harder to forge without raw disk/kernel tampering).
- **B (Birth / Created)**: File creation time (supported on ext4/APFS/NTFS).

## Anomaly Indicators to Flag Explicitly

1. `mtime` predates `btime` or `ctime` significantly on a newly dropped binary/script → possible timestomping.
2. Sequence number jump or abrupt logging gap on a compromised host compared to central proxy/cloud logs → possible log tampering (`T1070`).
3. Sub-second clock drift across hosts → preserve raw timestamp alongside UTC-adjusted timestamp (`raw_timestamp` + `timestamp_utc`).
