# Research: Job detail insight

Read-only evidence gathered on 2026-10-02 from the sibling checkouts (`atc` `bedb798`, `runner` `dcd51ab`, `web` `360b190`), issue `autop-dev/atc#2`, draft PR `autop-dev/atc#4` and control spec 001.

## Why issue #2 stalled

- It was one story with 12 tasks across three repositories. Its plane half on `feat/issue-2` added 525 production lines (473 in `atc/store/service_info.py`) and 1,796 lines in total. The implement job ran 55 minutes, hit the pytest gate timeout, and left the card Blocked with `needs-human` and human task `autop-dev/atc#3`.
- Control decision C8 (2026-10-02) caps a story at 300 changed production lines. The issue predates it.
- **Decision**: split by independently verifiable outcome into ten repo-local stories. **Rejected**: finishing the large branch by hand (the operator chose to start fresh) and porting it in slices (same choice).

## What made the plane half large, and what removes it

- The 001 snapshot carried totals, a job-level completeness and a cost total beside the invocations, so the plane validated arithmetic consistency, regression against the previous snapshot and rate-source URLs.
- **Decision**: the snapshot carries invocations only; the plane derives totals and completeness (contract §1.2). The runner owns "never forget an observed value". The rate source URL stays in the runner's table and documentation; only the rate date crosses the wire. **Rejected**: keeping runner-supplied totals (duplicate truth, more validation).

## Timing needs no protocol change

- `attempts.created_at` is the claim; attempts end in three statements (`_expire_lease`, `complete_attempt`, `finish`); `attempts.updated_at` moves on later updates, so it cannot serve as the end. `jobs.finished_at` exists. The lease row has `heartbeat_at` and `expires_at`.
- **Decision**: one nullable `execution_ended_at`, written once in the ending statement; a lost attempt ends at its lease expiry. **Rejected**: job `created_at`→`updated_at` as duration (includes queue and gaps); backfilling old rows (locks `attempts` while runners heartbeat, and invents data).

## Progress needs no plane change

- The console already receives every event of the job over the stream, including `detail` events with `last_action` (set by each flow and by publication checkpoints) and the usage counters with `num_turns`. Events of active attempts are never pruned. `useJobStream` de-duplicates by cursor.
- **Decision**: fold progress in the browser from the stream; take heartbeat freshness from `timing`. **Rejected**: a stored progress record on the plane (new write path for data that only matters while the page is open) and reading the last 500 events from the detail response (stale between polls).

## Where the runner can observe launches

- Every runtime reports through `sink.update(**fields)`; all sinks end in `SessionSink.update`, and `LeaseSession.sink()` creates a new sink per call, so the tracker belongs on the `LeaseSession`.
- `run_agent` is the only launch entry (six call sites, plus its own recursion for the publication-correction resume) and delegates Codex/Gemini to `run_external_agent`.
- Presence is partly there: Claude updates carry `usage_reported=True` when usage was reported; the result's cost is `total_cost_usd or 0.0`, which loses presence; external updates use `or 0` and no flag.
- **Decision**: a tracker on the lease session fed by the existing updates, plus three internal `_`-prefixed fields that are never emitted. **Rejected**: threading an accumulator through executors, routing and runtime (the 001 plan's five-file wiring), and adding public detail members, which would appear as raw JSON rows in the console log.

## Keeping the log clean

- Spec 002 hides `detail` events made only of recognized usage counters and keeps empty and unknown payloads visible.
- **Decision**: the snapshot rides a `detail` event that has another member, the plane removes it before storing the event, and the final snapshot rides a `usage_reported` event. Accepted snapshots therefore add no visible log row; a rejected one leaves a visible `service_info_rejected` code. **Rejected**: storing the snapshot inside events as well (bloats `job_events`, keeps rejected payloads) and a snapshot-only event (an empty visible row).

## Cost

- Claude's result reports `total_cost_usd`; Codex and Gemini report no cost.
- **Decision**: provider cost when reported; otherwise a code-owned, dated, exact-model rate table verified against official pricing at implementation time; otherwise unavailable. Estimates are computed on the runner and frozen in the snapshot. **Rejected**: prices written into this spec from memory, live price lookups, alias or prefix matching, plane-side pricing.

## Time format

- The job header uses `Time`, which shows only the age with the absolute time in a tooltip. The operator asked twice for a normal date with the age beside it.
- **Decision**: on the job detail every time is `date and time (age)` in the viewer's locale; ages follow the plane clock. Other pages keep `Time`. **Rejected**: changing `Time` globally (outside "this screen") and a fixed non-locale format.

## Out of scope by the operator's selection

Bug-finding diagnostics (per-attempt failure summary, failed gate, log filters) were offered and not selected. Jobs list columns, dashboards, budgets, alerts, billing and historical backfill are excluded.

Clarification scan: scope, entities, lifecycle, authorization, protocol compatibility, failure behaviour, formatting and completion signals are specified. Five implementation assumptions (plan.md A1–A5) each name their fallback; none changes a story's outcome.
