# Data model

## Stored (PostgreSQL, `attempts`)

| Column | Type | Written by | Meaning |
|---|---|---|---|
| `execution_ended_at` | `TIMESTAMPTZ NULL` | US1, in the statement that ends the attempt | When the attempt stopped executing. Written once (`COALESCE`). Lease expiry writes the lease's expiry time. NULL for active attempts and for attempts that ended before migration 0006. |
| `service_info` | `JSONB NULL` | US4, in `append_events` | The last accepted snapshot (contract §2), validated and stored unchanged. NULL means the runner never reported one: unavailable, never zero. |

`attempts` already carries `workspace_id`; every statement that touches these columns includes it. No new table, index or tenant relation. Existing rows are not rewritten. `prune_event_details` does not touch `attempts`, so both columns outlive event pruning.

## Derived on the plane (not stored)

- **Attempt timing** — `started_at`, `ended_at`, `execution_seconds`, `runner_name` (contract §1.1).
- **Job timing** — `as_of`, `queued_seconds`, `first_started_at`, `ended_at`, `execution_seconds`, `running`, `heartbeat_at`, `lease_expires_at`.
- **Job spend** — `state`, `tokens`, `cost` summed over this job's attempt snapshots (contract §1.2). A re-run is a different job with its own attempts and totals.

## Snapshot (runner → plane → console)

One snapshot per attempt: `version`, `final`, `truncated`, and up to 32 **invocations**. An invocation is one runtime launch: `id`, `runtime`, `model` + `model_source`, `effort`, `thinking_tokens`, `reasoning_source`, `turns`, `tokens` (four non-overlapping categories), `cost` (`usd`, `source`, `rate_date`), `state`. Null is "not reported"; 0 is "reported zero".

State transitions of an invocation: `running` → `finished` (the process ended by itself) or `interrupted` (the runner stopped it, a new launch began while it was open, or the attempt ended while it was open). A snapshot replaces the previous one as a whole; values only become more complete.

## Runner (in memory, per lease session)

- **Tracker** — ordered launches of the attempt, the open launch, the time of the last attached snapshot. Dies with the session; the plane's stored snapshot is the durable copy.
- **Rate** — `model`, `input_per_million`, `cached_input_per_million`, `output_per_million`, `rate_date`, `source` (official URL). Code-owned, non-secret.

## Console (in memory, per page)

- **Plane clock** — `as_of` plus monotonic time elapsed since the response arrived.
- **Progress view** — for the highest attempt number seen on the stream: latest `last_action`, `num_turns`, `occurred_at`. Not persisted anywhere.
