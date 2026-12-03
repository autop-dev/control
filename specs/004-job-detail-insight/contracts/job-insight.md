# Job insight contracts

Three contracts. Each names its producer, its consumers and the story that
introduces it. All are additive.

## 1. Console API: job detail additions

`GET /api/v1/workspaces/{workspace_id}/jobs/{job_id}`. Producer: `atc`.
Consumer: `web`. Existing fields are unchanged. All times are ISO 8601 UTC, as
the existing `created_at`. Seconds are whole numbers, floored, never negative.

### 1.1 Timing (story 1)

Added to the job object:

```json
"timing": {
  "as_of": "2026-10-02T12:10:00+00:00",
  "queued_seconds": 30,
  "first_started_at": "2026-10-02T12:00:30+00:00",
  "ended_at": "2026-10-02T12:01:35+00:00",
  "execution_seconds": 65,
  "running": false,
  "heartbeat_at": null,
  "lease_expires_at": null
}
```

Added to each attempt: `runner_name`, `started_at`, `ended_at`, `execution_seconds`.

| Field | Rule |
|---|---|
| `timing.as_of` | Plane clock when the response was built. |
| attempt `started_at` | `attempts.created_at` (the claim). |
| attempt `ended_at` | `attempts.execution_ended_at`; when that is NULL and the attempt state is not one of `active`, `leased`, `running`, `reconciling`: `attempts.updated_at`; otherwise null. |
| attempt `execution_seconds` | `ended_at − started_at`; for an attempt without `ended_at`: `min(as_of, lease.expires_at) − started_at`, or `as_of − started_at` when it has no lease row. |
| attempt `runner_name` | The name of the runner with that `runner_id` in this workspace; null when it no longer exists. |
| `timing.first_started_at` | The first attempt's `started_at`; null with no attempts. |
| `timing.queued_seconds` | `(first_started_at or as_of) − job.created_at`. |
| `timing.execution_seconds` | Sum of attempt `execution_seconds`; null with no attempts. |
| `timing.running` | True when the job has a lease row. |
| `timing.heartbeat_at`, `timing.lease_expires_at` | The job's lease row values; null without one. |
| `timing.ended_at` | Null while the job is not terminal; otherwise `jobs.finished_at`, or the last attempt's `ended_at` when that column is NULL. |

`attempts.execution_ended_at` is written exactly once, as
`COALESCE(execution_ended_at, <end>)`, in the statement that moves the attempt
out of an active state: `<end>` is `CURRENT_TIMESTAMP` on finish and
`complete_attempt`, and `LEAST(lease.expires_at, CURRENT_TIMESTAMP)` on lease
expiry.

### 1.2 Spend (story 5)

Added to each attempt: `"service_info"` — the stored snapshot of section 2,
unchanged, or null.

Added to the job object:

```json
"spend": {
  "state": "final",
  "tokens": {"input": 100, "output": 20, "cache_read": null, "cache_creation": null,
             "total": 120, "complete": true},
  "cost": {"usd": 0.0123, "complete": true, "sources": ["provider_reported"]}
}
```

Let *claimed* be the job's attempts and *invocations* every invocation of
every stored snapshot of those attempts.

| Field | Rule |
|---|---|
| `tokens.<category>` | Sum of the non-null values of that category over invocations; null when no invocation has one. |
| `tokens.total` | Sum of the four non-null category sums; null when all four are null. |
| `tokens.complete` | True when every claimed attempt has a snapshot, there is at least one invocation, and every invocation has non-null `input` and `output`. |
| `cost.usd` | Sum of non-null invocation `cost.usd`; null when none. |
| `cost.complete` | True when every claimed attempt has a snapshot, there is at least one invocation, and every invocation has a non-null `cost.usd`. |
| `cost.sources` | Distinct `cost.source` values of invocations with a non-null `usd`, in the order `provider_reported`, `rate_table`. |
| `state` | `not_started`: no attempts. Otherwise `so_far`: `timing.running` is true. Otherwise `unavailable`: no attempt has a snapshot. Otherwise `final`: every attempt's snapshot has `final` true and `tokens.complete` is true. Otherwise `partial`. |

The plane never recomputes a cost and never reads job events to build `spend`.

## 2. Runner protocol 8: `detail.service_info` (stories 4 and 6)

Producer: `runner`. Consumer: `atc`. Keep `PROTOCOL_MAX` at least 8 without
lowering its current value in
`atc/atc/protocol.py` (story 4) and `runner/autop_runner/protocol.py`
(story 6); `PROTOCOL_MIN` stays 1. The feature constant is `SERVICE_INFO = 8`.
Nothing else on the wire changes.

A runner whose attempt negotiated 8 or higher may add the member
`service_info` to a `detail` event that also carries at least one other member.
It is the cumulative snapshot of the whole attempt, not a delta:

```json
{
  "version": 1,
  "final": false,
  "truncated": false,
  "invocations": [
    {
      "id": "i1",
      "runtime": "claude",
      "model": "claude-fable-5-1",
      "model_source": "actual",
      "effort": "high",
      "thinking_tokens": null,
      "reasoning_source": "configured",
      "turns": 12,
      "tokens": {"input": 100, "output": 20, "cache_read": null, "cache_creation": null},
      "cost": {"usd": 0.0123, "source": "provider_reported", "rate_date": null},
      "state": "finished"
    }
  ]
}
```

Every key shown is required; no other key is allowed at any level.

| Field | Allowed value |
|---|---|
| `version` | The integer 1. |
| `final`, `truncated` | Booleans. `final` is true only on the snapshot sent when the attempt ends. |
| `invocations` | List of 0–32 objects in launch order. |
| `id` | `[A-Za-z0-9_.:-]{1,64}`, unique in the snapshot. |
| `runtime` | `[a-z0-9_-]{1,40}`. |
| `model` | null, or `[A-Za-z0-9_.:/@+\[\]-]{1,120}`. Null exactly when `model_source` is `unavailable`. |
| `model_source` | `actual`, `configured`, `unavailable`. |
| `effort` | null, or `[A-Za-z0-9_-]{1,40}`. |
| `thinking_tokens` | null, or an integer 0–10^9. |
| `reasoning_source` | `configured`, `provider_default`, `not_applicable`, `unavailable`. |
| `turns` | null, or an integer 0–10^6. |
| `tokens.input`, `.output`, `.cache_read`, `.cache_creation` | null, or an integer 0–10^12. Categories do not overlap: `input` excludes cached input. |
| `cost.usd` | null, or a finite number 0–10^6. Null exactly when `cost.source` is `unavailable`. |
| `cost.source` | `provider_reported`, `rate_table`, `unavailable`. |
| `cost.rate_date` | `YYYY-MM-DD` exactly when `cost.source` is `rate_table`; otherwise null. |
| `state` | `running`, `finished`, `interrupted`. |

A boolean is never a valid integer or number. The JSON-serialized snapshot is
at most 32 KiB. Null means not reported; 0 means reported zero.

Plane handling, inside the existing `append_events` transaction and only for
events that are newly stored (sequence equals the expected one):

1. The `service_info` member is removed from every event before the event is stored.
2. It is rejected with reason `kind` on a non-`detail` event, `protocol` when
   the attempt's negotiated protocol is below 8, `size`, `version`, `shape`
   (wrong type, missing or unknown key, pattern mismatch, duplicate id, more
   than 32 invocations) or `bounds` (number out of range, non-finite, or an
   inconsistent null rule). The stored event then gets the member
   `service_info_rejected: "<reason>"`; nothing else from the payload is kept
   or logged. The batch is not failed.
3. The last valid snapshot of the batch is written to `attempts.service_info`
   once, replacing the previous value, with `workspace_id` in the statement.

Runner rules: usage reports inside one launch are cumulative and replace that
invocation's values; each launch is a new invocation `i<n>`; an observed value
is never replaced by null; a snapshot is attached at most once every 10
seconds, and once more with `final` true on a `detail` event with the member
`usage_reported` when the attempt ends. From the 33rd launch on, usage is added
into entry 32 and `truncated` is true. At negotiated protocols 1–7 no
`service_info` member is sent.

## 3. Runner-internal sink fields (story 6)

`EventSink.update(**fields)` gains a convention, not a wire change: a field
whose name starts with `_` is consumed by the lease session's tracker and
never emitted. Fields:

- `_invocation={"runtime", "model", "effort", "thinking_tokens"}` — a launch starts. An invocation still open is closed as `interrupted` first.
- `_invocation_end={"state": "finished" | "interrupted"}` — the open launch ends; ignored when none is open.
- `_cost_reported=True` — the `cost_usd` value in the same update was reported by the provider.
- `_model_reported=True` — the `model` value in the same update was reported by the runtime's own output, not copied from configuration.

Public fields the tracker reads from the same updates: `model` (as the actual
model only with `_model_reported`), `num_turns`,
`input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_creation_tokens`
(token fields only when the update carries `usage_reported=True`) and
`cost_usd` (only with `_cost_reported`).
