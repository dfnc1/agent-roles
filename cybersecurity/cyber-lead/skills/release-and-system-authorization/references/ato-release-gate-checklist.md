# Go-Live / Systems Authorization (ATO) Gate Checklist

## Decision States

| Decision | When Permitted | Required Metadata |
|---|---|---|
| **`approved`** | Zero `blocked`/`pending` sign-offs, zero open `critical`/`high` blockers, ≥2 specialist approvals | `authorizing_official`, finite `authorization_expiry` (`YYYY-MM-DD`) |
| **`conditional_approval`** | Zero `blocked` sign-offs, zero open `critical` blockers; minor/medium follow-ups tracked | `authorizing_official`, finite `authorization_expiry`, explicit `conditions` (`id`, `description`, `owner`, `due_date`) |
| **`deferred`** | Pending specialist evidence or in-progress remediation | Clear list of pending sign-offs/blockers |
| **`rejected`** | Unacceptable residual risk or unresolved critical/high blockers | Explicit remediation prerequisites before re-submission |
