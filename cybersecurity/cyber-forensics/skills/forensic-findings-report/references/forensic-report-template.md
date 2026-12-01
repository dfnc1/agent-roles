# Forensic Findings Report Structure (NIST SP 800-86 / SWGDE)

1. **Case Metadata & Scope**: Case ID, requesting authority, examination dates (UTC), examiner, and scope of questions answered.
2. **Evidence Inventory & Chain of Custody**: Table listing `Evidence ID | Artifact Path | Size | SHA-256 | Acquisition Method | Read-Only Verified | Custody Transfers`.
3. **Methodology & Tooling**: Exact read-only tools/versions and commands used so another qualified examiner can reproduce identical results.
4. **Observed Artifact Evidence (Facts Only)**: Chronological UTC timeline and direct artifact citations (file/line/row + SHA-256 reference).
5. **Analytical Findings & Conclusions**: Explicit answers to investigative questions tied to cited evidence IDs, stating confidence and alternative explanations.
6. **Limitations, Gaps & Handoffs**: Clock skew, missing/rotated logs, and structured handoffs to `cyber-incident-responder`, `cyber-threat-intel`, or `cyber-compliance`.
