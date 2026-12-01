# Diamond Model & MITRE ATT&CK Mapping Guide

## Diamond Model Event Table

| Event # | Phase / Tactic | MITRE ATT&CK | Adversary | Capability | Infrastructure (Defanged) | Victim / Target | Evidence Basis |
|---|---|---|---|---|---|---|---|
| 1 | Initial Access | `T1190` | `CLUSTER-2026-01` | Public-facing API exploit | `198[.]51[.]100[.]10` | Internet-facing edge service | Proxy & WAF logs |
| 2 | Persistence | `T1098.001` | `CLUSTER-2026-01` | Cloud CLI API call | `198[.]51[.]100[.]10` | Cloud IAM service account | CloudTrail `CreateAccessKey` |

## Attribution Discipline

- **Single-vertex overlap** (same commodity tool OR same VPS provider) = **Insufficient for attribution**.
- **Multi-vertex corroboration** (overlapping unique tooling + infrastructure lineage + victimology/timing across campaigns) = **Candidate cluster linkage** (state explicit confidence level & alternative hypotheses).
