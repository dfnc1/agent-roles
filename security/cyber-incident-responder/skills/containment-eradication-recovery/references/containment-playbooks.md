# Evidence-Preserving Containment & Recovery Playbooks

## 1. Compromised Cloud / CI Token
1. **Preserve**: Export IdP/cloud audit logs (CloudTrail/Audit Logs) and CI run artifacts for the full suspected window.
2. **Scope**: Enumerate every role assumed, secret read, artifact published, and repo/workflow modified by the token.
3. **Contain**: Revoke the exposed token/session, disable compromised service principal/deploy key, and block unauthorized OIDC trust policies.
4. **Eradicate**: Audit newly created IAM keys/roles/webhooks/runners; revoke downstream secrets the token could read.
5. **Recover**: Re-issue scoped short-lived OIDC credentials, verify artifact provenance/hashes, and enable anomaly alerts on token use.

## 2. Compromised Container / Web Workload
1. **Preserve**: Capture pod/container metadata, stdout/stderr logs, reverse-proxy logs, and node-level volatile telemetry before termination.
2. **Contain**: Apply a deny-all `NetworkPolicy` to isolate the pod/workload; remove it from load-balancer rotation without deleting forensic volumes.
3. **Eradicate**: Rotate all secrets mounted in that workload's namespace/env; trace and patch the initial exploit vector (`cyber-implementer`).
4. **Recover**: Redeploy from a freshly built, digest-pinned, non-root image with `readOnlyRootFilesystem: true` and verify telemetry.

## 3. Compromised User / Admin Identity
1. **Preserve**: Export sign-in logs, MFA registration events, mail/forwarding rules, and OAuth app consents.
2. **Contain**: Revoke all active IdP refresh tokens/sessions, disable or force password + MFA reset (invalidate rogue MFA devices/passkeys).
3. **Eradicate**: Remove malicious OAuth consents, forwarding/inbox rules, API tokens, and unauthorized SSH/GPG keys.
4. **Recover**: Re-enroll phishing-resistant MFA (FIDO2/WebAuthn), verify least-privilege group memberships, and monitor for impossible-travel or token-replay alerts.
