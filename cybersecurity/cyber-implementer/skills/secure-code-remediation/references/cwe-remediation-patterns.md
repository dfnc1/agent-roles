# CWE Root-Cause Remediation Patterns

Reference aligned with **NIST SP 800-218 SSDF v1.1 (`PW.5`, `RV.2`, `RV.3`)** and **OWASP Top 10 Proactive Controls 2024 (`C1`, `C2`, `C3`, `C7`, `C10`)**.

## High-Frequency CWE Pattern Matrix

| CWE | OWASP Control | Anti-Pattern (Reject) | Root-Cause Fix (Implement) |
|---|---|---|---|
| **CWE-89** SQL Injection | `C3` | String concat/f-string SQL; regex stripping `'` or `UNION` | Parameterized prepared statements (`?`, `$1`, `:param`); allowlist-mapped enum for dynamic `ORDER BY` / column names |
| **CWE-78** OS Command Injection | `C3` | `subprocess.run(cmd, shell=True)`, `exec("grep " + user)` | Native library call first; otherwise `argv` array with `shell=False` (`subprocess.run(["grep", "--", term, path], shell=False)`), `--` end-of-options separator, strict allowlist validation |
| **CWE-79** Cross-Site Scripting (XSS) | `C3`, `C8` | `innerHTML`, `dangerouslySetInnerHTML`, regex stripping `<script>` | Context-aware auto-escaping template engine (`textContent` in DOM), strict HTML sanitizer library (e.g., DOMPurify) only when rich HTML is required, paired with strict CSP |
| **CWE-22** Path Traversal | `C3` | Checking `if "../" in name:` or `replace("../", "")` | Reject null bytes/absolute paths, resolve canonical path (`Path.resolve()` / `realpath`), verify `resolved.is_relative_to(base.resolve())` (and reject symlinks escaping base if untrusted) |
| **CWE-639 / CWE-862** IDOR / Missing Authz | `C1` | Checking only `is_authenticated`; trusting body/query `user_id` or `tenant_id` | Central default-deny authz guard + scope every DB query by authenticated `principal.tenant_id` and `principal.id` (`WHERE id = $1 AND tenant_id = $2`) |
| **CWE-918** SSRF | `C10` | Regex on URL string; trusting DNS check before redirects | Explicit scheme (`https` only) + host allowlist; resolve all A/AAAA records and block loopback, RFC 1918 private, link-local (`169.254.0.0/16`, `fe80::/10`), CGNAT (`100.64.0.0/10`), IPv4-mapped IPv6 (`::ffff:127.0.0.1`), and multicast; disable auto-redirects (or re-validate every hop) and pin resolved IP on connect to prevent DNS rebinding |
| **CWE-327 / CWE-916** Broken Crypto / Weak Password Hash | `C2` | `MD5`/`SHA-1`/`SHA-256` for passwords, `AES-ECB`, static IV/nonce, custom crypto | `Argon2id` (or `scrypt`/`bcrypt`) for passwords; AEAD (`AES-256-GCM` or `ChaCha20-Poly1305`) with unique CSPRNG nonces; key rotation via key IDs (`kid`) |
| **CWE-330 / CWE-208** Weak Randomness / Timing Leak | `C2`, `C7` | `Math.random()`, Python `random`, `==` on tokens/HMACs | CSPRNG (`secrets.token_urlsafe(32)`, `crypto.randomBytes(32)`); constant-time comparison (`hmac.compare_digest`, `crypto.timingSafeEqual`) |
| **CWE-287 / CWE-347 / CWE-384** Auth & Session Flaws | `C7` | Accepting `alg: none` JWTs, `jwt.decode` without algorithm allowlist, keeping pre-login session ID | Explicit `algorithms=["ES256"]` (or `["RS256"]`/`["HS256"]` never mixed symmetric/asymmetric), verify `iss`/`aud`/`exp`/`nbf`, regenerate session ID on login/privilege change, revoke tokens on logout/reset |
| **CWE-502** Insecure Deserialization | `C3` | `pickle.loads`, `yaml.load` (unsafe Loader), Java `ObjectInputStream` on untrusted bytes | Structured data formats (`json.loads`, `yaml.safe_load`) + strict schema validation (Pydantic/Zod/JSON Schema) |
| **CWE-611** XXE | `C3` | Default XML parser with DTD/external entities enabled | Disable DTDs and external entities (`defusedxml` in Python, `FEATURE_SECURE_PROCESSING` + disallow doctype decl in Java) |
| **CWE-209 / CWE-755** Info Leak / Fail-Open Exceptions | `C3` | Returning stack traces/SQL errors to client; `except Exception: return True` | Fail closed (`return False` / deny), return opaque error code + correlation ID to client, log sanitized details internally |

## Quick Idiomatic Fix Examples

### SQL Injection (`CWE-89`) + Tenant Isolation (`CWE-639`)

```python
# Safe: parameterized query bound to authenticated tenant and user
row = conn.execute(
    "SELECT id, amount_cents, status FROM invoices WHERE id = ? AND tenant_id = ?",
    (invoice_id, auth.tenant_id),
).fetchone()
```

### Canonical Path Containment (`CWE-22`)

```python
from pathlib import Path

def safe_resolve_child(base_dir: Path, untrusted_rel: str) -> Path:
    if "\x00" in untrusted_rel or Path(untrusted_rel).is_absolute():
        raise ValueError("invalid path")
    root = base_dir.resolve(strict=True)
    candidate = (root / untrusted_rel).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("path escapes base directory")
    return candidate
```

### Outbound URL Validation Against SSRF (`CWE-918`)

```python
import ipaddress
import socket
from urllib.parse import urlparse

def validate_outbound_url(raw_url: str, allowed_hosts: set[str]) -> tuple[str, str]:
    parsed = urlparse(raw_url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("disallowed url structure")
    host = parsed.hostname.lower().rstrip(".")
    if host not in allowed_hosts:
        raise ValueError("host not allowlisted")
    infos = socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
    if not infos:
        raise ValueError("unresolvable host")
    for _, _, _, _, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if not ip.is_global:
            raise ValueError(f"blocked non-global address: {ip}")
    return host, infos[0][4][0]
```

*Note:* Pair DNS validation with disabled auto-redirects (or per-hop revalidation) and connect using the validated IP while preserving TLS SNI/certificate hostname verification to eliminate DNS rebinding.
