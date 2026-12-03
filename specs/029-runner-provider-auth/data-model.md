# Data model: runners prove their provider logins

No migration. Every shape below lives in existing JSONB columns or in job
packets.

## Runtime login state (runner → plane → console)

Reported per configured runtime on `POST /api/runner/v1/register` at protocol
≥ 18 as `runtime_auth`:

```json
{
  "claude": {"state": "ok", "checked_at": "2026-10-09T18:40:03Z", "detail": ""},
  "codex":  {"state": "failed", "checked_at": "2026-10-09T18:40:21Z",
             "detail": "unexpected status 401 Unauthorized: Missing bearer or basic authentication in header"}
}
```

| Field | Type | Rule |
|---|---|---|
| key | runtime name | one of the runner's configured runtimes (`claude`, `codex`, `gemini`); unknown names are dropped by the plane |
| `state` | `ok` \| `failed` \| `inconclusive` | anything else is dropped |
| `checked_at` | RFC 3339 UTC | the runner's clock; the plane also records `reported_at` from its own clock |
| `detail` | string ≤ 300 | empty for `ok`; redacted by the runner (`SECRETISH`) and again by the plane (`atc.redact`), cut to 300 |

Stored in `runner_capabilities.inventory` beside `reported`:

```json
{
  "repo_ids": [...], "repos": [...], "runtimes": ["claude"], "max_concurrent_jobs": 5,
  "reported": {"repos": [...], "runtimes": ["claude"], "max_concurrent_jobs": 5},
  "runtime_auth": {
    "claude": {"state": "ok", "checked_at": "…", "detail": "", "reported_at": "…"},
    "codex":  {"state": "failed", "checked_at": "…", "detail": "…", "reported_at": "…",
               "failed_since": "2026-10-09T09:29:12Z"}
  }
}
```

`failed_since` is the plane's first-seen time of the current failure streak
(kept while consecutive reports stay `failed`, cleared by `ok`). An inventory
without `runtime_auth` (a runner below protocol 18, or written before this
feature) means "not reported" for every runtime. `runtimes` (the claimable
set) stays `policy ∩ runtimes_ready`; the runner omits a `failed` runtime from
`runtimes_ready`, so no second gate is needed on the plane.

Served by `GET /workspaces/{ws}/runners` as `capabilities.runtime_auth`
(the same map, or `{}` when not reported).

## Login escalation (plane)

One row in `escalations` per runner and runtime:

| Column | Value |
|---|---|
| `scope` | `runner:<runner id>/runtime:<runtime>` |
| `reason` | `runner-provider-auth` |
| `status` | `open` \| `resolved` |
| `project_id` | NULL (a runner belongs to the workspace, not a project) |
| `evidence` | `{"reason": <detail line>, "runner_id", "runner_name", "runtime", "failed_since", "count"}` |
| `created_at` | first open of the current streak |
| `resolved_at` | set when a passing report resolves it |

Audit events: `runner_auth_escalation_opened`, `runner_auth_escalation_resolved`
(`identity_store.audit` shape, detail `{runner_id, runtime}`), written in the
registration's transaction.

`GET /workspaces/{ws}/escalations` rows gain two optional fields for this
reason: `runner_name` and `runtime` (from `evidence`), so the console can say
"runner macmini-1 · codex login failed" and link to `/runners`. Other reasons
leave them absent.

## Provider login fault (runner → plane)

A run subtype, `provider_auth_fault`, on the reported `run` block
(`RunOutcome.to_wire`) of any flow. Carried where today's subtypes are:
`detail.run.subtype` (implement, pr_review, address_review) and
`detail.pre_review.run.subtype` (pre_review, with `detail.pre_review.result =
"provider_auth_fault"` and `reviewer_healthy: false`). The report also carries:

| Field | Where | Value |
|---|---|---|
| `run.subtype` | run block | `provider_auth_fault` |
| `run.terminal_reason` | run block | one redacted line of the refusal (≤ 300) |
| `run.provider` | run block (new, this feature) | the runtime that refused |
| `runner_name` | top level of `detail` (new) | the runner's configured name |

## Fault count (plane)

On the queued job's packet, under the logical key the job already has:

```json
"auth_faults": {
  "count": 2,
  "faults": [
    {"runner": "macmini-1", "runtime": "codex", "line": "…401 Unauthorized…", "at": "…"},
    {"runner": "macmini-1", "runtime": "codex", "line": "…", "at": "…"}
  ]
}
```

Reset implicitly: a job that ends any other way is not requeued by this path,
so the next job built for the key starts without `auth_faults`. The third
fault (count 3) stops the job as `needs_human` with the escalation
`provider-auth-fault-cap` and the comment that lists `faults`.

## State transitions

```
runtime login state (per runner, runtime)
  not reported ──register(ok)──▶ ok ──probe failed──▶ failed ──probe ok──▶ ok
                                 │                      │
                                 └── inconclusive ◀─────┘   (readiness unchanged; escalation unchanged)

escalation runner-provider-auth
  none ──register(failed)──▶ open(count=1) ──register(failed)──▶ open(count+1) ──register(ok)──▶ resolved

job on provider_auth_fault
  leased ──report(fault)──▶ skipped (refund, status pending) ──count<3──▶ new job (same key, count+1)
                                                              └─count==3─▶ needs_human (comment, label)
```
