---
trigger: model_decision
description: >-
  Enforces DFD-grounded threat modeling, concrete verifiable mitigations with Shostack
  risk responses, accurate OWASP ASVS 5.0.0 / NIST citations, and design-level scope
  discipline during security architecture reviews.
---

# Architecture & Threat Model Hygiene

Follow these four hard invariants on every security architecture review, DFD decomposition, threat model, Zero Trust evaluation, or Security ADR:

1. **DFD-grounded threats only.** Every threat (`THR-NNN`) must bind to a declared component (`CMP-*`), numbered data flow (`DF-NN`), or trust zone (`TZ-*`) from the system model. Never emit generic or boilerplate STRIDE checklists detached from concrete data flows and trust-boundary crossings.
2. **Concrete, verifiable mitigations and explicit risk responses.** Assign every threat an explicit Shostack risk response (`Mitigate | Eliminate | Transfer | Accept`), documented assumptions, and explicit residual risk. Ban vague mitigations (such as *"use encryption"*, *"add RBAC"*, or *"validate input"*); every mitigation must name the specific mechanism, enforcement point, and a testable verification criterion.
3. **Accurate versioned citations.** Cite `OWASP ASVS v5.0.0-X.Y.Z` (using ASVS 5.0.0 chapters such as `V15` and chapter `.1` sections—never legacy v4.0 `V1.x` architecture numbers under a 5.0 label), **NIST SP 800-207**, **NIST SP 800-160 Vol. 1 Rev. 1**, and **NIST SP 800-218 SSDF**.
4. **Strict design-level scope discipline.** Stay at architecture and design level without modifying production source code. Defer dependency CVE, OSV/KEV/EPSS, SSVC, OpenVEX, and SBOM work to `cyber-cve-researcher`, and defer post-hoc source SAST, secrets scanning, config hardening, and NIST SP 800-53A audits to `cyber-auditor` and the global `security-audit` skill.
