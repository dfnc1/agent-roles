# NIST SP 800-207 & NIST SP 800-160 Vol. 1 Rev. 1 Checklist

## 1. NIST SP 800-207 — Seven Zero Trust Tenets

| # | Tenet (NIST SP 800-207 §2.1) | Architecture Review Questions | Common Anti-Patterns to Flag |
|---|---|---|---|
| **T1** | All data sources and computing services are considered resources. | Are APIs, queues, caches, object buckets, CI runners, and SaaS endpoints all modeled as protected `CMP-*` resources? | Treating internal queues, Redis, or metrics endpoints as unauthenticated "plumbing". |
| **T2** | All communication is secured regardless of network location. | Do both cross-zone (`crosses_boundary: true`) and east-west intra-VPC flows enforce authenticated encryption (TLS 1.3 / mTLS)? | Plaintext HTTP/gRPC inside a VPC or cluster relying solely on perimeter TLS termination. |
| **T3** | Access to individual enterprise resources is granted on a per-session basis. | Are tokens/certificates short-lived, audience-scoped, and bound to least privilege per resource? | Long-lived wildcard API keys, shared service accounts, or permanent static DB passwords. |
| **T4** | Access is determined by dynamic policy (identity, service, asset, context). | Does the PE evaluate workload/user identity, tenant context, and posture attributes before granting access? | IP allowlists or VPC CIDR rules used as the sole authorization boundary. |
| **T5** | The enterprise monitors and measures integrity and security posture of all assets. | Does the design emit structured posture, identity, and policy-decision telemetry without logging secrets? | Blind spots on service-to-service failures or unmonitored admin break-glass paths. |
| **T6** | All resource authentication and authorization are dynamic and strictly enforced before access is allowed. | Is every request mediated by a non-bypassable PEP with fail-closed policy evaluation? | Direct network reachability to backend services bypassing the API gateway/PEP; fail-open auth middleware. |
| **T7** | Collect state information across assets, infrastructure, and communications to improve posture. | Are PEP decisions, auth denials, and policy changes fed back into detection and policy refinement? | Uncorrelated logs missing actor/tenant/request IDs across hops. |

## 2. Logical Component Separation (NIST SP 800-207 §3.1)

- **Policy Engine (PE)**: Central or distributed policy decision logic (e.g., OPA/Cedar/IAM policy evaluator) fed by identity and posture signals.
- **Policy Administrator (PA)**: Control-plane component instructing PEPs and minting ephemeral session tokens/SVIDs.
- **Policy Enforcement Point (PEP)**: Gateway, sidecar proxy, or verified application middleware terminating and authorizing each session.
- **Check**: Confirm no component in an `untrusted` or `low` trust zone can reach the PE/PA control plane directly, and no data-plane path bypasses the PEP.

## 3. NIST SP 800-160 Vol. 1 Rev. 1 — SecDOP Design Priority Ladder

Evaluate mitigations in descending order of structural strength:

1. **Tier 1 — Eliminate (Strongest)**
   - Remove unnecessary data collection, storage, endpoints, or ambient permissions so the loss scenario cannot exist.
   - Example: Tokenize payment cards at the client/PSP boundary instead of ingesting PANs into `CMP-02`.
2. **Tier 2 — Alter Architecture**
   - Shrink implicit trust zones, split control/data planes, enforce tenant isolation at the data layer, replace static credentials with ephemeral OIDC/mTLS workload identities, or isolate untrusted parsers in unprivileged sandboxes.
   - Example: Replace shared DB superuser credentials with per-service short-lived IAM/mTLS identities and row-level security.
3. **Tier 3 — Engineer Controls (Necessary Residual Layer)**
   - Apply defense-in-depth preventive, detective, and recovery controls (strict schema validation, rate limiting, tamper-evident audit trails, circuit breakers, automated secret rotation) with explicit fail-closed semantics and automated verification tests.
