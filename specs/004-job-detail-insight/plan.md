# Implementation Plan: Job detail insight

**Date**: 2026-10-02 | **Spec**: [spec.md](spec.md) | **Contract**: [contracts/job-insight.md](contracts/job-insight.md)

**Delivery**: one epic, `autop-dev/atc#2` (converted in place), with ten P2 story sub-issues. Each story changes one repository and ships as one pull request against `epic/004-job-detail-insight` in that repository. The epic records `Integration branch: epic/004-job-detail-insight` (decision F010, superseding F009).

## Summary

Make the console job detail answer four questions without the log or raw JSON: what state is the job in and when did things happen (stories 1–2), what is it doing now (story 3), what did it spend (stories 4–8), and the same for non-Claude runtimes and unpriced models (stories 9–10). The plane records attempt execution ends and a validated per-attempt service-information snapshot; the runner tracks runtime launches and sends the snapshot under protocol 8; the console renders Status, Progress and Spend panels and a per-launch breakdown.

This replaces spec 001, whose single story could not fit a job: its plane half alone was 525 production lines. Three simplifications keep every story under 300 lines:

1. Totals are derived on the plane from invocations. The snapshot carries no totals, so the plane validates shape and bounds only, never arithmetic.
2. Timing is a separate, protocol-free story. Progress reads the existing event stream in the browser and stores nothing.
3. The runner tracks launches in one place, the lease session, fed by the `update(**fields)` calls every runtime already makes; executors are not rewired.

## Technical Context

- **Languages**: Python 3.13 (`atc`, `runner`), TypeScript/React 19 with Vite (`web`).
- **Storage**: PostgreSQL 17. Two additive nullable columns on `attempts`. No new table.
- **Testing**: `atc` pytest with disposable PostgreSQL (`ATC_TEST_DATABASE_URL`); `runner` pytest with the fake CLI and fake plane; `web` Playwright against the production build with the stubbed API in `web/tests/support/mockApi.ts`.
- **Constraints**: workspace-scoped reads and writes; lease fencing unchanged; protocol range bumped on both sides; no credentials, prompts or transcripts in the snapshot; no plane model calls; no historical backfill.
- **Baseline**: `epic/004-job-detail-insight` in each repository, initialized from its current `main` during the 2026-10-03 repair. Previously merged US1/US2 are included in that baseline; new child work branches from the integration branch. `feat/issue-2` and draft PR atc#4 are not a starting point and are never merged.

## Constitution Check

Pass before and after design.

- **I Tenancy**: `attempts.service_info` and `execution_ended_at` live on a workspace-scoped table; every new statement carries `workspace_id`; foreign ids answer 404 (stories 1, 4, 5 test it).
- **II Credentials**: the snapshot is an allowlist of identity, counts and cost. The runner still never reads provider login state. Rejected payloads are not stored or logged.
- **III Durable state and fencing**: snapshots are written only inside the existing fenced `append_events` transaction; execution ends are written in the transition's own statement. No GitHub mutation is added.
- **IV Bounded execution**: runner reports cannot widen policy; the snapshot is bounded to 32 invocations and 32 KiB; no raw transcript leaves the runner.
- **V Versioned contracts**: `SERVICE_INFO = 8` in both repositories within this epic; keep `PROTOCOL_MIN = 1` and never lower the existing maximum. Release the plane consumer before installing the emitting runner, because existing protocol ranges already include 8 (decision F011, superseding F004).
- **VI Self-development**: tests use disposable databases and fakes; no job restarts its runner or edits the installed package. Child PRs merge into the epic branch and do not deploy. After whole-epic validation, separate epic-to-main PRs in each affected repository release through the existing main CI path (D84/D90). PRs never deploy.

## Contract changes and consumers

| Change | Introduced by | Consumers |
|---|---|---|
| `attempts.execution_ended_at TIMESTAMPTZ NULL` (migration `0006_attempt_execution_end.sql`) | US1 | `atc` timing view |
| Job detail: `timing`; attempt `runner_name`, `started_at`, `ended_at`, `execution_seconds` | US1 | `web` US2, US3 |
| `attempts.service_info JSONB NULL` (migration `0007_attempt_service_info.sql`) | US4 | `atc` spend view |
| Runner protocol 8, `detail.service_info`, constant `SERVICE_INFO = 8` | US4 (plane), US6 (runner) | `atc` `append_events`; `runner` lease session |
| Stored event member `service_info_rejected` | US4 | visible as an ordinary log row in `web`; no code depends on it |
| Job detail: `spend`; attempt `service_info` | US5 | `web` US7, US8 |
| Runner-internal sink fields `_invocation`, `_invocation_end`, `_cost_reported`, `_model_reported` | US6 | `runner` only; never on the wire |
| Rate table `runner/autop_runner/executor/pricing.py` | US10 | `runner` tracker |

No new endpoint, configuration key, label, board field or credential. Old consoles ignore the added fields; the new console treats a missing field as unavailable.

## Verified integration points

Read on 2026-10-02 in the sibling checkouts (`atc` `bedb798`, `runner` `dcd51ab`, `web` `360b190`).

**atc**
- `atc/api/v1_runners.py:get_job` builds the detail from `store.attempt_records_for_job` and `events[-500:]`; `_job` serializes the job. `JobStore.lease_record(job_id)` returns the lease row (`heartbeat_at`, `expires_at`).
- Attempts leave an active state in exactly three statements: `store/jobs.py:_expire_lease` (`state = 'lost'`), `store/jobs.py:complete_attempt`, and `store/leases.py:finish`. `_ACTIVE_ATTEMPT_STATES` is `active, leased, running, reconciling`.
- `store/leases.py:append_events` validates kinds, checks the current lease with `_current`, and inserts each newly expected event inside one transaction; `MAX_EVENTS_PER_BATCH` is 200.
- `store/jobs.py:prune_event_details` deletes old detail events of ended attempts; it does not touch `attempts`.
- `jobs.finished_at` exists (migration 0004). `runners` has `id UUID`, `workspace_id`, `name`; `attempts.runner_id` is `TEXT`.
- `protocol.py`: `PROTOCOL_MAX = 5`, feature constants beside it. The claim reply carries the negotiated `protocol` (`api/runner_v1.py`) and the attempt row stores it.

**runner**
- `worker.py`: `LeaseSession.sink()` returns a new `SessionSink` on every call, so per-attempt state must live on the `LeaseSession`. `SessionSink.update(**fields)` emits one `detail` event; `LeaseSession.emit` redacts and queues; `Worker.execute` calls `session.finish(outcome)`. The claim reply is `session.job`.
- `executor/runtime.py:run_agent` is the single launch entry for every runtime (six call sites); it delegates Codex/Gemini to `executor/external.py:run_external_agent` and calls itself once for the publication-correction resume.
- `executor/telemetry.py:track_event` sends `model` and `session_id` on init, cumulative `num_turns` and token totals with `usage_reported=True` on assistant messages, and `cost_usd` from `total_cost_usd or 0.0` on the result — the cost's presence is lost there.
- `executor/external.py` sends the configured `model` at launch, then `model`, `num_turns`, `input_tokens`, `output_tokens`, `cache_read_tokens` from `state["usage"]` with `or 0` and no `usage_reported`.
- Four classes implement `update(**fields)` and pass fields through unchanged (`SessionSink`, `ListSink`, and the wrappers in `implement.py` and `address_review.py`).
- `protocol.py`: `PROTOCOL_MAX = 5`.

**web**
- `src/pages/JobDetail.tsx` (233 lines): header subtitle with `<Time>` (age only), `Headline`, `LogStream`, `Attempts`, `Actions`. `useResource(fetcher, deps, intervalMs?)` already polls only while the tab is visible.
- `src/components/ui.tsx:Time` renders `relativeTime` with the absolute time as a tooltip; `src/lib/format.ts` has `relativeTime`, `absoluteTime`, `cleanLogText`, `isUsageTelemetry`.
- `src/components/LogStream.tsx:useJobStream` receives every event (including hidden usage counters), de-duplicates by cursor, and has `paused` status; events carry `attempt`, `kind`, `detail`, `occurred_at`.
- `src/api/types.ts`: `Job`, `Attempt`, `JobDetail`. Tests: `tests/runners-jobs.spec.ts`, fixtures in `tests/support/mockApi.ts`, captures in `tests/screenshots.spec.ts` (`job-detail`, `/jobs/j-long`).

New files named below are implementation targets, not existing modules.

## Story design

### US1 — attempt timing (atc)

Add migration `0006_attempt_execution_end.sql` (one catalog-only `ALTER TABLE`, no backfill). Set `execution_ended_at = COALESCE(execution_ended_at, …)` in the three ending statements; for lease expiry read the lease's `expires_at` before the row is deleted and use `LEAST(expires_at, CURRENT_TIMESTAMP)`. Add `atc/atc/store/timing.py` with pure functions `attempt_timing(row, lease, now)` and `job_timing(job, attempts, lease, now)` implementing contract section 1.1; `get_job` calls them with one `now`. Join the runner name in `attempt_records_for_job` on `runners.workspace_id = attempts.workspace_id AND runners.id::text = attempts.runner_id`. `JobRecord` gains `finished_at` if it lacks it.

### US2 — Status panel (web)

`format.ts`: `dateTime(iso)` using `Intl.DateTimeFormat(undefined, {dateStyle: 'medium', timeStyle: 'short'})` and `duration(seconds)` showing the two largest units (`45s`, `1m 5s`, `2h 3m`, `1d 4h`). `ui.tsx`: `DateTime` renders `<time dateTime>` with `dateTime(iso)` then `(relativeTime)`; it takes `now` so ages follow the plane clock. New `src/lib/usePlaneClock.ts`: given `as_of`, returns a `now` that ticks each second as `as_of + (performance.now() − receivedAt)`. `JobDetail.tsx`: a `Status` panel (`dl`) and attempt columns; the header subtitle loses its age-only times; `useResource` gets `10_000` while the last loaded job is not terminal. Missing `timing` or attempt fields render `unavailable`. Other pages keep `Time` unchanged.

### US3 — Progress panel (web)

`LogStream` gains an optional `onEvent(event)` prop called for every newly seen event (after cursor de-duplication, before the hidden-row filter) and an `onStatus(status)` prop. `format.ts`: `foldProgress(state, event)` keeps, for the highest `attempt` number seen, the latest `last_action`, `num_turns` and `occurred_at`; an event of a lower attempt is ignored; since replays are already de-duplicated by cursor, state never moves back. New `src/components/JobProgress.tsx` renders the panel for a job with `timing.running`, using the plane clock from US2 for ages and for the stale-heartbeat warning (`now > lease_expires_at`).

### US4 — store service information (atc)

`protocol.py`: `PROTOCOL_MAX >= 8`, `SERVICE_INFO = 8`. Migration `0007_attempt_service_info.sql`. New `atc/atc/store/service_info.py`: `validate(value) -> dict` raising `Invalid(reason)` per contract section 2, and `strip(event, protocol) -> (event, snapshot | None)` that removes the member and decides `kind`/`protocol`/validation rejection. `append_events` calls `strip` for each newly stored event and issues one `UPDATE attempts SET service_info = … WHERE workspace_id = … AND id = …` after the loop when a snapshot was accepted. The attempt's negotiated protocol is read in `_current` or with the attempt row.

### US5 — spend summary (atc)

In `store/service_info.py`: `job_spend(attempts, running) -> dict` implementing contract section 1.2 with integer sums and one float sum. `get_job` adds `service_info` per attempt and `spend`, using the attempt rows it already loads; no event read.

### US6 — runner tracker and Claude (runner)

New `runner/autop_runner/executor/service_info.py`: `Tracker` with `observe(fields)`, `snapshot(final=False)` and `due(now)`; per-runtime reported categories (`claude`: four; others: no `cache_creation`). `worker.py`: `LeaseSession` owns one `Tracker`; `SessionSink.update` passes fields to it, drops `_`-prefixed fields, attaches `service_info` when `session.job["protocol"] >= SERVICE_INFO` and the tracker is due, and emits nothing when no public field remains; at protocol 8 or higher `LeaseSession.finish` first emits `detail` with `usage_reported` and the final snapshot; below 8 it emits nothing new. `runtime.py`: `run_agent` announces `_invocation` before launching and `_invocation_end` when the launch returns or raises (`finished` when the process ended by itself, `interrupted` when the runner stopped it). `telemetry.py`: the init update adds `_model_reported=True`, and the result update adds `_cost_reported=True` when `total_cost_usd` is a real number. `protocol.py`: `PROTOCOL_MAX >= 8`, `SERVICE_INFO = 8`.

### US7 — Spend panel (web)

Types for `spend` and the snapshot. `format.ts`: `tokens(n)` (grouped) and `usd(x)` (`< $0.0001` below that; four decimals below 1; two decimals with grouping from 1). New `src/components/JobSpend.tsx`: a `dl` with state label, totals, breakdown, cost with source sentence, and the distinct models with reasoning settings gathered from attempts' invocations.

### US8 — launch breakdown (web)

New `src/components/AttemptSpend.tsx`: for each attempt, a captioned table (stacked rows at narrow width) of its invocations. `JobDetail.tsx` renders it under the existing attempts table row content.

### US9 — Codex and Gemini usage (runner)

`external.py`: keep whether usage was reported; send `usage_reported=True` and non-overlapping `input_tokens = max(0, input − cached)` with `cache_read_tokens = cached` when it was; send nothing for tokens when it was not; add `_model_reported=True` only to updates whose model came from the runtime's stream (the launch-time update carries the configured model). Reasoning: Codex effort `configured` or `provider_default`; Gemini `not_applicable`. Tests cover the routed chain through `routing.run_flow_agent`.

### US10 — rate-table estimates (runner)

New `runner/autop_runner/executor/pricing.py`: `RATES: dict[str, Rate]` (exact model id → per-million input, cached input, output USD, `rate_date`, `source`) and `estimate(model, tokens, rates=RATES) -> (usd, rate_date) | None`. The tracker calls it at snapshot time for an invocation with an `actual` model, non-null input and output, and no provider cost. `runner/docs/service-information.md` documents models, sources, dates and the counting convention.

## Assumptions to verify during implementation

- **A1**: `LEAST(lease.expires_at, CURRENT_TIMESTAMP)` is available in `_expire_lease` before the lease row is deleted. If the lease row is already gone on some path, use `CURRENT_TIMESTAMP`.
- **A2**: `session.job["protocol"]` holds the negotiated version on the runner (the plane's claim reply includes it). If absent, treat as below 8.
- **A3**: A provider's usage in a launch's final result covers that launch only, as `track_event` already assumes. If a recorded fixture shows session-cumulative totals on resume, subtract the session's previous final values and record the finding in the PR body.
- **A4**: Codex `input_tokens` includes `cached_input_tokens`, and Gemini `stats.input_tokens` includes `stats.cached`. If an existing fixture in `runner/tests/test_external.py` contradicts this for a provider, keep that provider's input unchanged and record it in the PR body.
- **A5**: US10's implementer can read the providers' official pricing pages. If a page cannot be retrieved, that model is left out of `RATES` (possibly leaving it empty), tests use the injected fixture table, and the PR body lists the unverified models. No price is written from memory.

## Size budgets

Added plus deleted nonblank production-code lines; comments, docstrings, docs and tests excluded. Ranges come from the inspected files above.

| Story | Repo | Files (low–high) | Upper bound |
|---|---|---|---|
| US1 | atc | `db/migrations/0006_attempt_execution_end.sql` 1–2; `atc/store/jobs.py` 10–24; `atc/store/leases.py` 2–6; `atc/store/records.py` 0–3; `atc/store/timing.py` (new) 40–75; `atc/api/v1_runners.py` 10–22 | 132 |
| US2 | web | `src/lib/format.ts` 18–35; `src/components/ui.tsx` 8–18; `src/lib/usePlaneClock.ts` (new) 14–28; `src/api/types.ts` 14–24; `src/pages/JobDetail.tsx` 70–120; `src/App.css` 20–40 | 265 |
| US3 | web | `src/components/LogStream.tsx` 12–25; `src/lib/format.ts` 15–30; `src/components/JobProgress.tsx` (new) 55–95; `src/pages/JobDetail.tsx` 10–22; `src/App.css` 12–25 | 197 |
| US4 | atc | `db/migrations/0007_attempt_service_info.sql` 1; `atc/protocol.py` 2–4; `atc/store/service_info.py` (new) 130–200; `atc/store/leases.py` 12–26 | 231 |
| US5 | atc | `atc/store/service_info.py` 60–110; `atc/api/v1_runners.py` 6–16 | 126 |
| US6 | runner | `autop_runner/executor/service_info.py` (new) 95–150; `autop_runner/worker.py` 25–48; `autop_runner/executor/runtime.py` 12–26; `autop_runner/executor/telemetry.py` 4–10; `autop_runner/protocol.py` 2–4 | 238 |
| US7 | web | `src/api/types.ts` 22–36; `src/lib/format.ts` 14–28; `src/components/JobSpend.tsx` (new) 70–115; `src/pages/JobDetail.tsx` 4–10; `src/App.css` 15–30 | 219 |
| US8 | web | `src/components/AttemptSpend.tsx` (new) 70–120; `src/pages/JobDetail.tsx` 8–22; `src/App.css` 15–32 | 174 |
| US9 | runner | `autop_runner/executor/external.py` 25–55; `autop_runner/executor/service_info.py` 5–15; `autop_runner/executor/runtime.py` 0–8 | 78 |
| US10 | runner | `autop_runner/executor/pricing.py` (new) 45–90; `autop_runner/executor/service_info.py` 8–22 | 112 |

Every upper bound is at most 300 and every story has at most 12 tasks. The largest uncertainty is US2's `JobDetail.tsx`; if its Status panel and attempt columns together approach the bound, the attempt columns keep their place and the header subtitle change is the first thing to simplify, not a gate.

## Gates and timing

| Repo | Required gates | Observed runtime |
|---|---|---|
| atc | `ruff format --check .`, `ruff check .`, `pytest -q` with `ATC_TEST_DATABASE_URL`, Compose `config -q`, secret-canary suite | CI `python` job 5m23s on PR atc#4 (2026-10-01); local runtime unknown. The earlier job ran its implementation for 55 minutes and timed out in the pytest gate. |
| runner | `ruff format --check .`, `ruff check .`, `pytest -q`, `bash -n` and `shellcheck -S warning` on hooks | `pytest -q` 4m17s locally (904 passed, measured 2026-10-02 on `dcd51ab`); lint and shell checks unknown. |
| web | `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`, screenshots at 1280×900 and 390×844 | Playwright about 11s locally (60 pass / 31 skip), Hosting about 11s; CI 2m26s (spec 003 baseline). |

These are observations, not guarantees. Each story reserves time for implementation, the full gates, diff review and publication inside the configured job deadline; no gate is skipped and no timeout is raised to fit a story. Run the story's own test file first, the full suite once before publication.

## Ordering and rollout

```
US1 ─┬─ US2 ── US3
     └─ US4 ─┬─ US5 ── US7 ── US8        (US7 also needs US2)
             └─ US6 ── US9 ── US10
```

Blockers: US2←US1; US3←US2; US4←US1; US5←US4; US6←US4; US7←US5, US2; US8←US7; US9←US6; US10←US9. Autop runs one sub-issue of an epic at a time; the blockers fix the order where files or migrations collide (`0006` before `0007`; `leases.py`; `JobDetail.tsx`; `service_info.py`).

Stories merge into `epic/004-job-detail-insight` in their own repository in blocker order. Validate the complete epic across atc, runner and web before opening an epic-to-main release PR in each repository. The current finalizer only handles the epic issue's own repository; missing cross-repo automation requires an explicit authorized finalization, never child PRs to main. Every intermediate state is safe: a new plane with an old runner shows unavailable spend; a new runner with an old plane negotiates 5 and sends nothing new; a new console with an old plane shows unavailable. `atc` and `web` main CI deploys follow D84/D90. The installed runner is upgraded by the operator, never by a job.

## Design artifacts

[research.md](research.md) — evidence and rejected alternatives; [data-model.md](data-model.md) — stored and derived fields; [contracts/job-insight.md](contracts/job-insight.md) — API, protocol and sink contracts; [quickstart.md](quickstart.md) — validation commands; [DECISIONS.md](DECISIONS.md) — feature decisions; [tasks.md](tasks.md) — all work, by story.
