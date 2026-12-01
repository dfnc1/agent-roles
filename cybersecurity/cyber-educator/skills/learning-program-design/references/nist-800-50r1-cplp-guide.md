# NIST SP 800-50 Rev. 1 CPLP Reference (Sep 2024)

## Four-Phase Learning Program Lifecycle

1. **Plan and Strategy**: Align program charter with organizational mission, risk, privacy obligations (`CSF 2.0 PR.AT`), and stakeholder sponsorship.
2. **Analysis and Design**: Perform role-based needs analysis, define measurable learning objectives, and map content to audience roles and NICE v2.2.0 competencies.
3. **Development and Implementation**: Build engaging, role-specific content (micro-modules, hands-on labs, tabletops) and deliver at onboarding, role changes, and recurring cadences.
4. **Evaluation**: Measure knowledge retention and behavior change (`Kirkpatrick Levels 1–4`), retire stale content, and update after real PIRs/audits.

## Audience-Tailored Focus Matrix

| Audience Role | Core Topics | Preferred Delivery |
|---|---|---|
| `all_staff` | Phishing/social engineering recognition, safe reporting, MFA/password hygiene, data classification | Short interactive micro-modules (15–20m) |
| `developers` | OWASP Top 10 Proactive Controls, CWE root-cause fixes, authz/IDOR, secrets hygiene, regression tests | Hands-on code-review labs & workshops (60–90m) |
| `devops_sre` | CI/CD SHA pinning, OIDC vs static keys, NIST SP 800-190 container/K8s hardening, least-privilege IAM | Guided hardening labs (60–90m) |
| `executives` | Risk appetite trade-offs, incident escalation & breach notification governance, tabletop decisions | Focused executive briefings & TTX (45–60m) |
| `security_ops` | NIST SP 800-61r3 triage/containment, RFC 3227 evidence preservation, Sigma tuning, TLP 2.0 handling | Scenario drills & tabletop exercises (90m) |
| `privacy_legal` | Privacy-by-design, DPIA triggers, breach notification clocks (GDPR/NIS2), evidence preservation handoffs | Regulatory scenario workshops & TTX (60m) |
