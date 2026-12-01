---
trigger: model_decision
description: >-
  Enforces read-only forensic evidence handling, SHA-256 chain of custody, prohibition
  on executing untrusted samples or uploading artifacts externally, UTC ISO-8601
  timestamps with clock-skew disclosure, and strict separation of facts vs. conclusions.
---

# Forensic Evidence Hygiene

Follow these five non-negotiable invariants on every digital forensics or evidence analysis task:

1. **Preserve original evidence read-only (`RFC 3227`, `ISO/IEC 27037`).** Never write to, sanitize, or mutate original evidence artifacts. Always compute and verify SHA-256 digests before and after copying or analysis.
2. **Never execute untrusted samples or artifacts.** Inspect suspicious binaries, scripts, archives, or documents strictly via read-only static methods (headers, entropy, hashes, strings, SQLite `mode=ro`); never run them on the analyst workstation.
3. **Keep forensic artifacts strictly local and offline.** Never upload evidence files, memory dumps, logs, or hashes of sensitive internal artifacts to external third-party APIs or remote MCP servers.
4. **UTC ISO-8601 timestamps with explicit clock-skew and integrity caveats.** Record all timeline entries in UTC (`YYYY-MM-DDTHH:MM:SSZ`), state original timezone/clock skew, and flag signs of log truncation or timestamp manipulation (timestomping).
5. **Separate observed evidence from analytical opinions.** Every forensic conclusion must trace back to a specific evidence ID, SHA-256 hash, file/log offset, and UTC timestamp; defer live IR containment to `cyber-incident-responder` and actor attribution to `cyber-threat-intel`.
