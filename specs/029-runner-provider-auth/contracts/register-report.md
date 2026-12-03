# Contract: runner registration carries each runtime's login state

**Protocol**: 18 (`RUNTIME_AUTH = 18` in `atc/atc/protocol.py`; the runner's
`PROTOCOL_MAX = 18`). Negotiated below 18 the field is absent and the plane
records "not reported". A plane below 18 ignores the field (the request model
drops unknown keys).

## Request — `POST /api/runner/v1/register`

Existing body plus one optional key:

```json
{
  "protocol_min": 1, "protocol_max": 18, "build_tag": "autop-runner/0.1.5",
  "name": "macmini-1", "os": "linux", "arch": "aarch64", "labels": [],
  "max_concurrent_jobs": 2,
  "repos_ready": ["autop-dev/atc", "autop-dev/web"],
  "runtimes_ready": ["claude"],
  "runtime_auth": {
    "claude": {"state": "ok", "checked_at": "2026-10-09T18:40:03Z", "detail": ""},
    "codex":  {"state": "failed", "checked_at": "2026-10-09T18:40:21Z",
               "detail": "unexpected status 401 Unauthorized: Missing bearer or basic authentication in header"}
  }
}
```

Rules the runner follows (FR-005…FR-008):

- `runtime_auth` has one entry per configured runtime; `runtimes_ready` lists
  only the runtimes whose last conclusive probe passed (a never-conclusive
  runtime counts as passed).
- `detail` is the probe's one line, redacted and ≤ 300 characters; empty for `ok`.
- The runner registers again whenever a probe changes a runtime's `state`, and
  not otherwise (a timer tick that confirms the state sends nothing).
- Up to 10 entries (the existing `runtimes_ready` bound); longer keys or
  unknown states are dropped by the plane, never an error.

## Response

Unchanged (`capabilities.runtimes` is `policy ∩ runtimes_ready`, so a failed
runtime is absent).

## Plane effects, in the registration's transaction

1. `runner_capabilities.inventory.runtime_auth` ← the normalised map (plus
   `reported_at`, `failed_since`), see data-model.md.
2. For each runtime whose state is `failed`: open or count the escalation
   `scope=runner:<id>/runtime:<rt>`, `reason=runner-provider-auth`
   (audit `runner_auth_escalation_opened` when it opens).
3. For each runtime whose state is `ok` with an open escalation: resolve it
   (audit `runner_auth_escalation_resolved`).
4. `inconclusive` changes neither readiness nor escalations.

## Read side

- `GET /api/v1/workspaces/{ws}/runners[/{id}]` — `capabilities.runtime_auth`:
  the stored map, `{}` when not reported.
- `GET /api/v1/workspaces/{ws}/escalations` — rows with
  `policy_id: "runner-provider-auth"` carry `runner_name` and `runtime`.
