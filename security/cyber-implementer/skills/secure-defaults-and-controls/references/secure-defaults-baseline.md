# Secure-by-Default Baseline & Reusable Controls

Reference aligned with **NIST SP 800-218 SSDF v1.1 (`PW.4`, `PW.9.1`, `PW.9.2`)**, **OWASP Top 10 Proactive Controls 2024 (`C5`, `C8`, `C9`)**, **OWASP ASVS 5.0.0**, and **OWASP SAMM (*Secure Deployment*)**.

## 1. Fail-Closed Startup & Configuration (`SSDF PW.9`, `OWASP C5`)

Every service configuration loader should enforce these baseline defaults:

| Setting | Secure Default | Fail-Closed Rule |
|---|---|---|
| Debug / Dev Mode | `false` | Require explicit non-production flag; refuse `DEBUG=true` when `APP_ENV=production` |
| Signing / Encryption Key | No default | Abort startup if env var is unset or below minimum byte length (e.g., `< 32` bytes); never print key material |
| Authentication Middleware | Default-deny | All routes require auth unless explicitly registered in a small, reviewed public-route allowlist |
| CORS Policy | Explicit origin list (empty = disabled) | Reject `*` whenever credentials/cookies are enabled; never echo untrusted `Origin` header blindly |
| Bind Address (local/admin tools) | `127.0.0.1` | Require explicit opt-in before binding `0.0.0.0` |
| Request Body & Timeouts | Bounded (e.g., `1 MiB` JSON limit, `10s–30s` read/write timeouts) | Reject oversized payloads with `413` and slowloris/stalled connections cleanly |
| TLS Verification (outbound clients) | Enabled (`verify=True`, TLS 1.2+ / prefer TLS 1.3) | Ban `verify=False` / `InsecureSkipVerify: true` in production paths |

## 2. Browser & HTTP Security Headers (`OWASP C8`)

Apply centrally on every HTTP response (adjust CSP nonces/hashes to the app's exact scripts/styles):

```http
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), microphone=(), camera=(), payment=()
```

For pure JSON APIs that never render HTML, pair `Content-Type: application/json; charset=utf-8` with:

```http
Content-Security-Policy: default-src 'none'; frame-ancestors 'none'
X-Content-Type-Options: nosniff
Cache-Control: no-store
```

### Session Cookie Baseline (`OWASP C7`, `C8`)

- Name prefix: `__Host-session` (requires `Secure`, `Path=/`, and no `Domain` attribute).
- Attributes: `HttpOnly; Secure; SameSite=Lax` (or `SameSite=Strict` for sensitive admin panels) + explicit `Max-Age`.

## 3. Structured Security Event Logging (`OWASP C9`)

Emit machine-parseable JSON logs for security-relevant events:

- **Events to capture**: `auth.login.success`, `auth.login.failure`, `auth.logout`, `auth.mfa.failure`, `authz.denied`, `authz.role_changed`, `input.validation_rejected`, `rate_limit.exceeded`, `secret.rotation`.
- **Standard fields**: `timestamp` (UTC ISO-8601), `event`, `outcome` (`allow | deny | error`), `actor_id`, `tenant_id`, `source_ip`, `resource`, `action`, `request_id`, `reason_code`.
- **Hard redaction rules**:
  - Strip or redact headers (`Authorization`, `Cookie`, `Set-Cookie`, `X-API-Key`) and sensitive body fields (`password`, `token`, `secret`, `refresh_token`, `private_key`, `ssn`, `pan`).
  - Sanitize control characters (`\r`, `\n`, `\x00–\x1f`) in string fields before logging to prevent log forging (`CWE-117`).

## 4. Secret Injection Pattern (`OWASP SAMM SD Stream B`)

```python
import os
from pathlib import Path

def load_required_secret(env_name: str, file_env_name: str | None = None, min_bytes: int = 32) -> str:
    """Load a secret from a mounted secret file or environment variable, failing closed."""
    value = ""
    if file_env_name and os.environ.get(file_env_name):
        secret_path = Path(os.environ[file_env_name])
        value = secret_path.read_text(encoding="utf-8").strip()
    elif os.environ.get(env_name):
        value = os.environ[env_name].strip()

    if len(value.encode("utf-8")) < min_bytes:
        raise RuntimeError(
            f"Missing or undersized secret configuration: set {env_name}"
            + (f" or {file_env_name}" if file_env_name else "")
            + f" (minimum {min_bytes} bytes)."
        )
    return value
```

*Document required variable names in `.env.example` with empty values (`SIGNING_KEY=`) and keep `.env` in `.gitignore`.*
