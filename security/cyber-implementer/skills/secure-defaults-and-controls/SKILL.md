---
name: secure-defaults-and-controls
description: >-
  Implements reusable security controls and secure-by-default runtime configurations
  (fail-closed auth middleware, browser/HTTP security headers, safe structured security
  logging, rate/size limits, and environment/vault secret injection) aligned with NIST
  SP 800-218 SSDF PW.4/PW.9 and OWASP Top 10 Proactive Controls C5, C8, and C9.
---

# Secure Defaults & Reusable Controls (SSDF PW.4, PW.9 & OWASP C5, C8, C9)

Hardens application and service defaults so out-of-the-box deployments fail closed, enforce defense-in-depth headers and limits, log security events safely, and eliminate static credentials.

Read [references/secure-defaults-baseline.md](references/secure-defaults-baseline.md) for concrete baseline settings, header directives, cookie attributes, logging schemas, and secret-injection templates.

## Procedure

### 1. Audit Current Defaults & Reusable Security Helpers

1. Use `codebase-memory-mcp` to locate configuration loaders, HTTP server/middleware setup, auth interceptors, logging configuration, and secret loading paths.
2. Identify insecure-by-default flags (e.g., `DEBUG=True`, wildcard CORS `Access-Control-Allow-Origin: *` with credentials, permissive bind `0.0.0.0` for local-only admin services, missing request/timeout limits, permissive cookie attributes, or default fallback passwords/keys).

### 2. Implement Secure-by-Default Configuration (`SSDF PW.9`, `OWASP C5`)

1. **Fail closed on missing config**: Startup MUST abort with a clear error when required security settings (signing key, TLS cert, auth issuer, allowed origins) are missing—never silently fall back to `"dev-secret"`, empty keys, or disabled authentication.
2. **Safe defaults with explicit opt-out**:
   - Disable debug/dev endpoints, directory listings, stack traces, and verbose server banners by default.
   - Enforce explicit HTTP client/server timeouts, maximum request body/header/upload sizes, and bounded pagination/query limits.
   - Restrict CORS to an explicit origin allowlist (never reflect arbitrary `Origin` headers or combine `*` with `Access-Control-Allow-Credentials: true`).
3. **Document every security setting (`PW.9.2`)**: Update configuration docs/schemas (`.env.example` with empty placeholders only) describing each setting's purpose, secure default, and operational impact.

### 3. Implement Reusable Defense Controls (`SSDF PW.4`, `OWASP C8`, `C9`)

1. **Browser & HTTP Security Headers (`C8`)**: Apply via central middleware:
   - `Strict-Transport-Security: max-age=31536000; includeSubDomains` (HTTPS responses).
   - `Content-Security-Policy` tailored to the app (default-deny `default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`; avoid `'unsafe-inline'`/`'unsafe-eval'` in scripts).
   - `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, and strict `Permissions-Policy`.
   - Session cookies: `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict`), explicit `Max-Age`/`Expires`, and `__Host-` prefix where supported.
2. **Structured Security Logging (`C9`)**:
   - Log authentication successes/failures, authorization denials, privilege/role changes, token/secret lifecycle events, and input-validation rejections in structured JSON with UTC timestamp, event type, actor ID, tenant ID, target resource, outcome, and correlation ID.
   - **Strict redaction & anti-log-injection**: Strip/encode newlines/control characters from untrusted fields (preventing `CWE-117`) and NEVER log passwords, session tokens, API keys, authorization headers, private keys, or raw regulated PII.
3. **Secret Injection (`OWASP SAMM SD Stream B`)**:
   - Load secrets from OS environment variables, mounted tmpfs secret files, or a secret-manager SDK—never commit literal values or hardcode defaults.
   - Validate non-empty minimum entropy/length at startup without printing the secret value on failure.

### 4. Verify Controls

Run `security-regression-testing` to add automated tests asserting fail-closed startup, security headers/cookie flags, CORS rejection, and secret redaction in logs.

## Scope Boundary

- Defer architecture-wide Zero Trust and ADR decisions to `cyber-architect`, and independent post-hoc config/secrets audits to `cyber-auditor` + global `security-audit`.
