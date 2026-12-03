# Tasks: Job detail insight

**Input**: [spec.md](spec.md), [plan.md](plan.md), [contracts/job-insight.md](contracts/job-insight.md), [data-model.md](data-model.md).
**Prerequisites**: scope and the fresh start were confirmed by the operator on 2026-10-02. No product code is written by the authoring session.

Scenario references are `USn Sm` (story n, acceptance scenario m in spec.md). Write each story's tests first and see them fail before implementing.

## Story size budget

Added plus deleted nonblank production-code lines. Comments, docstrings, docs and all tests (including fixtures) are excluded but required.

| Story | Repo | Per-file estimate (low–high) | Upper bound | Tasks |
|---|---|---|---|---|
| US1 | atc | `db/migrations/0006_attempt_execution_end.sql` 1–2; `atc/store/jobs.py` 10–24; `atc/store/leases.py` 2–6; `atc/store/records.py` 0–3; `atc/store/timing.py` (new) 40–75; `atc/api/v1_runners.py` 10–22 | 132 | 9 |
| US2 | web | `src/lib/format.ts` 18–35; `src/components/ui.tsx` 8–18; `src/lib/usePlaneClock.ts` (new) 14–28; `src/api/types.ts` 14–24; `src/pages/JobDetail.tsx` 70–120; `src/App.css` 20–40 | 265 | 10 |
| US3 | web | `src/components/LogStream.tsx` 12–25; `src/lib/format.ts` 15–30; `src/components/JobProgress.tsx` (new) 55–95; `src/pages/JobDetail.tsx` 10–22; `src/App.css` 12–25 | 197 | 9 |
| US4 | atc | `db/migrations/0007_attempt_service_info.sql` 1; `atc/protocol.py` 2–4; `atc/store/service_info.py` (new) 130–200; `atc/store/leases.py` 12–26 | 231 | 10 |
| US5 | atc | `atc/store/service_info.py` 60–110; `atc/api/v1_runners.py` 6–16 | 126 | 7 |
| US6 | runner | `autop_runner/executor/service_info.py` (new) 95–150; `autop_runner/worker.py` 25–48; `autop_runner/executor/runtime.py` 12–26; `autop_runner/executor/telemetry.py` 4–10; `autop_runner/protocol.py` 2–4 | 238 | 11 |
| US7 | web | `src/api/types.ts` 22–36; `src/lib/format.ts` 14–28; `src/components/JobSpend.tsx` (new) 70–115; `src/pages/JobDetail.tsx` 4–10; `src/App.css` 15–30 | 219 | 9 |
| US8 | web | `src/components/AttemptSpend.tsx` (new) 70–120; `src/pages/JobDetail.tsx` 8–22; `src/App.css` 15–32 | 174 | 6 |
| US9 | runner | `autop_runner/executor/external.py` 25–55; `autop_runner/executor/service_info.py` 5–15; `autop_runner/executor/runtime.py` 0–8 | 78 | 6 |
| US10 | runner | `autop_runner/executor/pricing.py` (new) 45–90; `autop_runner/executor/service_info.py` 8–22 | 112 | 8 |

Evidence: file sizes and integration points read on 2026-10-02 (plan.md §Verified integration points). The abandoned plane implementation of spec 001 needed 473 lines for validation, persistence and views in one module; US4 and US5 split that module and drop total and consistency validation, which the plane now derives.

Gates and timing are separate from the budget (plan.md §Gates and timing): `atc` CI `python` job 5m23s on PR atc#4, local unknown; `runner` `pytest -q` 4m17s locally (904 passed, measured 2026-10-02 on `dcd51ab`); `web` Playwright about 11s locally, CI 2m26s. Reserve time for implementation, full gates, diff review and publication inside the configured job deadline. Never skip a gate or raise a timeout to fit a story. Run the story's own test files while developing and the full suite once before publication.

Every story ends at one verified pull request against `epic/004-job-detail-insight` in its repository (decision F010). Child merges do not deploy. Only the final epic-to-main release in each affected repository may deploy through main CI (D84/D90), after integrated validation.

---

## User Story 1 — Know when a job waited and ran (P2, atc)

**Goal**: the job detail response reports attempt execution intervals, queue wait, summed execution time, the plane clock and the active lease's heartbeat.
**Independent test**: `atc/tests/test_job_timing.py`, `test_store_jobs.py`, `test_api_console.py` against disposable PostgreSQL.

- [ ] T101 [US1] Add failing `test_timing_single_attempt` and `test_timing_excludes_queue_and_retry_gap` in `atc/tests/test_job_timing.py` (new) for the pure timing functions with fixed datetimes, and `test_job_detail_timing_fields` in `atc/tests/test_api_console.py` asserting the exact `timing` and attempt fields of contract §1.1 and that existing fields are unchanged. Covers US1 S1, S2; FR-001, FR-002, FR-004.
- [ ] T102 [US1] Add failing `test_timing_unclaimed_and_active_capped_at_lease_expiry` in `atc/tests/test_job_timing.py`: null fields for a never-claimed job; an active attempt counted to `as_of` and capped at `lease.expires_at`; `running`, `heartbeat_at`, `lease_expires_at`. Covers US1 S3; FR-002, FR-003.
- [ ] T103 [US1] Add failing `test_execution_end_frozen_on_finish_complete_and_expiry` in `atc/tests/test_store_jobs.py` (finish through `LeaseStore.finish`, `JobStore.complete_attempt`, lease expiry using the lease's expiry time, then a later update of the same rows) and `test_0006_adds_nullable_execution_end` in `atc/tests/test_migrate.py` (column nullable, existing rows untouched). Covers US1 S4; FR-003.
- [ ] T104 [US1] Add failing `test_timing_legacy_attempt_removed_runner_and_foreign_job` in `atc/tests/test_api_console.py`: an ended attempt with NULL `execution_ended_at` reports `updated_at`; a missing runner gives null `runner_name`; a foreign workspace gets 404. Covers US1 S5; FR-003, FR-004.
- [ ] T105 [US1] Add `atc/db/migrations/0006_attempt_execution_end.sql`: `ALTER TABLE attempts ADD COLUMN execution_ended_at TIMESTAMPTZ;` with a header comment; no backfill, no rewrite of earlier migrations.
- [ ] T106 [US1] Set `execution_ended_at = COALESCE(execution_ended_at, …)` in the three ending statements: `_expire_lease` and `complete_attempt` in `atc/atc/store/jobs.py`, `finish` in `atc/atc/store/leases.py`; lease expiry uses `LEAST(<lease expires_at>, CURRENT_TIMESTAMP)` read before the lease row is deleted (plan A1). Keep each write in the transition's existing transaction.
- [ ] T107 [US1] Add `atc/atc/store/timing.py` with `attempt_timing(row, lease, now)` and `job_timing(job, attempts, lease, now)` implementing contract §1.1 (whole seconds, floored, never negative; legacy fallback to `updated_at` only for non-active states).
- [ ] T108 [US1] Join the runner name into `attempt_records_for_job` in `atc/atc/store/jobs.py` (`runners.workspace_id = attempts.workspace_id AND runners.id::text = attempts.runner_id`), expose `finished_at` on the job record in `atc/atc/store/records.py` and `atc/atc/store/jobs.py` if it is missing, and add `timing` and the attempt fields in `get_job` in `atc/atc/api/v1_runners.py` using one `now` and `JobStore.lease_record`.
- [ ] T109 [US1] Run the atc gates from `atc/AGENTS.md`; self-review the full diff of `atc/atc/store/timing.py`, `atc/atc/store/jobs.py`, `atc/atc/store/leases.py` and `atc/atc/api/v1_runners.py` for workspace scoping and transaction boundaries; publish one PR against `epic/004-job-detail-insight` stating that only the final epic-to-main release may deploy under D84/D90.

## User Story 2 — Read status and time at a glance (P2, web)

**Goal**: a Status panel and attempt times in date-and-age format, with wait and run durations that advance by the plane clock.
**Independent test**: `web/tests/job-insight.spec.ts` with `test.use({ locale: 'en-GB', timezoneId: 'UTC' })`, a fixed page clock and stubbed responses.

- [ ] T201 [US2] Add failing `status panel shows dates with ages, wait and run time` in `web/tests/job-insight.spec.ts` (new) with job fixtures carrying `timing` in `web/tests/support/mockApi.ts`; assert the four times in `2 Oct 2026, 12:01 (2h ago)` form, `Waited 30s`, `Ran 1m 5s`, runner and attempt count, and that no time on the page is an age alone. Covers US2 S1; FR-005, FR-006.
- [ ] T202 [US2] Add failing `unfinished durations follow the plane clock and the job refreshes while active` in `web/tests/job-insight.spec.ts`: page clock 7 minutes ahead of `as_of`; `Not started` with advancing wait; `Running 20s so far` advancing to 25s; at most one job request per 10 seconds while non-terminal and none after terminal (count requests in `web/tests/support/mockApi.ts`). Covers US2 S2; FR-006, FR-007.
- [ ] T203 [US2] Add failing `attempt times and older responses stay truthful` in `web/tests/job-insight.spec.ts`: attempts table start, end, duration and runner with a lost attempt labelled; a response without `timing` and attempt time fields shows `unavailable`, and state, outcome, log, actions, cancel and re-run still work. Covers US2 S3; FR-005, FR-007.
- [ ] T204 [US2] Add failing `status panel is labelled and fits mobile` in `web/tests/job-insight.spec.ts` at 1280×900 and 390×844 (no horizontal overflow, `dl` label association, `time[datetime]`), and give the `job-detail` capture in `web/tests/screenshots.spec.ts` a fixture with `timing`. Covers US2 S4; FR-008.
- [ ] T205 [US2] Add `dateTime(iso)` and `duration(seconds)` (two largest units: `45s`, `1m 5s`, `2h 3m`, `1d 4h`) to `web/src/lib/format.ts`; give `relativeTime` callers on this page an explicit `now`.
- [ ] T206 [US2] Add the `DateTime` component to `web/src/components/ui.tsx` (a `time` element: date and time, then the age in parentheses; `never`/`unavailable` handling by prop) and `web/src/lib/usePlaneClock.ts` (new) returning a per-second `now` derived from `as_of` and elapsed monotonic time. Leave `Time` and other pages unchanged.
- [ ] T207 [US2] Add optional `timing`, `runner_name`, `started_at`, `ended_at`, `execution_seconds` types to `web/src/api/types.ts`; missing fields must type-check as absent.
- [ ] T208 [US2] Add the Status panel to `web/src/pages/JobDetail.tsx` (state, priority, runner, attempt count, Created, Started, Finished, Updated, Waited, Ran/Running so far, Not started, unavailable), replace the header subtitle's age-only times, and poll with `useResource(…, 10_000)` only while the last loaded job is not terminal.
- [ ] T209 [US2] Add runner, start, end and duration columns to the attempts table in `web/src/pages/JobDetail.tsx` and the panel and table styles in `web/src/App.css` (no overflow at 390 px; reduced motion respected).
- [ ] T210 [US2] Run `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting` from `web/package.json`; capture `job-detail` at 1280×900 and 390×844 with `web/tests/screenshots.spec.ts`, inspect both, attach them inline to the PR; self-review the diff of `web/src/pages/JobDetail.tsx`; publish one PR against `epic/004-job-detail-insight`.

## User Story 3 — Follow what a running job is doing (P2, web)

**Goal**: a Progress panel for active jobs fed by the existing event stream.
**Independent test**: `web/tests/job-insight.spec.ts` with the stubbed stream in `web/tests/support/mockApi.ts`.

- [ ] T301 [US3] Add failing `progress shows the current step, turns, last activity and heartbeat` in `web/tests/job-insight.spec.ts` with a stream fixture in `web/tests/support/mockApi.ts` (`last_action`, usage counters with `num_turns`, a `log` line); a later `last_action` replaces the step without reload. Covers US3 S1; FR-009.
- [ ] T302 [US3] Add failing `progress survives replay, older attempts and hostile text` in `web/tests/job-insight.spec.ts`: reconnect replaying cursors, events of attempt 1 after attempt 2, HTML-looking and control-sequence text rendered literally; and assert the existing log tests' behaviours still hold in the same run (hidden counters, Follow, pause/resume, end refresh). Covers US3 S2; FR-009, FR-010.
- [ ] T303 [US3] Add failing `progress states waiting, stale heartbeat and paused` in `web/tests/job-insight.spec.ts`: no events yet; plane clock past `lease_expires_at`; paused log keeps last values and says updates are paused. Covers US3 S3; FR-010.
- [ ] T304 [US3] Add failing `progress appears only for active jobs and fits mobile` in `web/tests/job-insight.spec.ts`: absent for queued and terminal jobs and after the stream ends; labelled values; no overflow at 1280×900 and 390×844; add an active-job capture to `web/tests/screenshots.spec.ts`. Covers US3 S4; FR-010.
- [ ] T305 [US3] Add optional `onEvent` (every newly seen event, after cursor de-duplication and before the hidden-row filter) and `onStatus` props to `web/src/components/LogStream.tsx` without changing its rendering, buffer or cursor logic.
- [ ] T306 [US3] Add `foldProgress(state, event)` to `web/src/lib/format.ts`: for the highest attempt number seen keep the latest cleaned `last_action`, `num_turns` and `occurred_at`; ignore lower attempts.
- [ ] T307 [US3] Add `web/src/components/JobProgress.tsx` (new) and its styles in `web/src/App.css`: current step, turns, last activity and heartbeat as `DateTime` by the plane clock, the waiting, stale-heartbeat and paused states, text nodes only.
- [ ] T308 [US3] Render `JobProgress` in `web/src/pages/JobDetail.tsx` between Status and the log only while `timing.running`, wiring `LogStream`'s `onEvent` and `onStatus`.
- [ ] T309 [US3] Run the web gates from `web/package.json`; capture and inspect the active job at 1280×900 and 390×844 with `web/tests/screenshots.spec.ts` and attach both inline; self-review the diff of `web/src/components/LogStream.tsx` for unchanged log behaviour; publish one PR against `epic/004-job-detail-insight`.

## User Story 4 — Keep a runner's service information durably (P2, atc)

**Goal**: protocol 8 on the plane; validated snapshots stored on the attempt inside the fenced event transaction.
**Independent test**: `atc/tests/test_service_info_validate.py`, `test_service_info_store.py`, `test_runner_protocol.py` against disposable PostgreSQL.

- [ ] T401 [US4] Add failing `test_valid_snapshot_stored_with_event_and_replaced` and `test_snapshot_survives_event_truncation_and_pruning` in `atc/tests/test_service_info_store.py` (new): stored in the event's transaction, member removed from the stored event, later snapshot replaces, unchanged with more than 500 events and after `prune_event_details`. Covers US4 S1; FR-011, FR-012.
- [ ] T402 [US4] Add failing `test_duplicate_and_stale_batches_leave_snapshot` in `atc/tests/test_service_info_store.py`: an already stored sequence and a stale epoch change nothing. Covers US4 S2; FR-012.
- [ ] T403 [US4] Add failing parametrized `test_validate_rejects` in `atc/tests/test_service_info_validate.py` (new) for every rejection of contract §2 (unknown key, bool, negative, fractional, non-finite, pattern, length, duplicate id, 33 invocations, version, 32 KiB, inconsistent null rules) with its reason code, and `test_rejected_snapshot_is_isolated_and_not_persisted` in `atc/tests/test_service_info_store.py` with a secret canary in the payload asserted absent from the database and captured logs. Covers US4 S3; FR-013.
- [ ] T404 [US4] Add failing `test_member_dropped_on_other_kinds_and_below_protocol_8` in `atc/tests/test_service_info_store.py` and `test_protocol_range_includes_service_info_8` in `atc/tests/test_runner_protocol.py` (negotiation with runners at 1–7 unchanged). Covers US4 S4; FR-013, FR-014.
- [ ] T405 [US4] Add failing `test_foreign_workspace_cannot_write_snapshot` in `atc/tests/test_service_info_store.py`. Covers US4 S5; FR-013.
- [ ] T406 [US4] Add `atc/db/migrations/0007_attempt_service_info.sql` (`ALTER TABLE attempts ADD COLUMN service_info JSONB;`) and `test_0007_adds_nullable_service_info` in `atc/tests/test_migrate.py`.
- [ ] T407 [US4] Keep `PROTOCOL_MAX` at least 8 without lowering its current value and add `SERVICE_INFO = 8` with their comments in `atc/atc/protocol.py`.
- [ ] T408 [US4] Add `validate(value)` and `Invalid(reason)` in `atc/atc/store/service_info.py` (new) per contract §2: exact key sets, patterns, integer and number bounds rejecting booleans, null rules, 32 invocations, 32 KiB. No totals, no arithmetic checks.
- [ ] T409 [US4] Add `strip(event, protocol)` in `atc/atc/store/service_info.py` and call it for each newly stored event in `append_events` in `atc/atc/store/leases.py`: remove the member, add `service_info_rejected` on rejection, and after the loop write the last accepted snapshot once with `workspace_id` and attempt id in the same transaction. Read the attempt's negotiated protocol with the existing lease check.
- [ ] T410 [US4] Run the atc gates from `atc/AGENTS.md` including the secret-canary suite; self-review the diff of `atc/atc/store/service_info.py` and `atc/atc/store/leases.py` for fencing, tenancy and secret handling; publish one PR against `epic/004-job-detail-insight` noting that the runner half of the protocol bump is US6 on the same epic.

## User Story 5 — Serve one truthful spend summary (P2, atc)

**Goal**: `spend` and per-attempt `service_info` in the job detail response.
**Independent test**: `atc/tests/test_service_info_spend.py` and `test_api_console.py`.

- [ ] T501 [US5] Add failing `test_spend_final_single_attempt` in `atc/tests/test_service_info_spend.py` (new) and `test_job_detail_spend_fields` in `atc/tests/test_api_console.py` with the exact contract §1.2 values. Covers US5 S1; FR-015.
- [ ] T502 [US5] Add failing `test_spend_states` in `atc/tests/test_service_info_spend.py`: `partial` with total 20, `so_far`, `unavailable`, `not_started`. Covers US5 S2; FR-015, FR-016.
- [ ] T503 [US5] Add failing `test_spend_zero_null_and_completeness` in `atc/tests/test_service_info_spend.py`: explicit 0 kept, null not coerced, unreported category null, `complete` false for tokens and for cost when a value is missing, `sources` order. Covers US5 S3; FR-016.
- [ ] T504 [US5] Add failing `test_spend_survives_pruning_rerun_is_separate_and_foreign_is_404` in `atc/tests/test_api_console.py`. Covers US5 S4; FR-012, FR-015.
- [ ] T505 [US5] Add `job_spend(attempts, running)` to `atc/atc/store/service_info.py` implementing contract §1.2; sums over stored snapshots only, no event reads, no cost recomputation.
- [ ] T506 [US5] Add `service_info` per attempt and `spend` to `get_job` in `atc/atc/api/v1_runners.py` from the attempt rows it already loads.
- [ ] T507 [US5] Run the atc gates from `atc/AGENTS.md`; self-review the diff of `atc/atc/store/service_info.py` and `atc/atc/api/v1_runners.py`; publish one PR against `epic/004-job-detail-insight`.

## User Story 6 — Report runtime launches and Claude usage (P2, runner)

**Goal**: a per-attempt launch tracker on the lease session, fed by existing sink updates, emitting the snapshot only at protocol 8.
**Independent test**: `runner/tests/test_service_info.py`, `test_run_agent.py`, `test_worker.py` with the fake CLI and fake plane.

- [ ] T601 [US6] Add failing `test_claude_launch_final_snapshot` in `runner/tests/test_service_info.py` (new) for the tracker and in `runner/tests/test_run_agent.py` through `run_agent` with the fake CLI: the exact invocation of US6 S1. Covers US6 S1; FR-017, FR-018.
- [ ] T602 [US6] Add failing `test_cumulative_within_launch_and_resume_is_new_invocation` in `runner/tests/test_service_info.py` and a publication-correction resume case in `runner/tests/test_run_agent.py`: 10 then 14 gives 14; the resumed launch's 6 is a second invocation; repeated snapshots are identical. Covers US6 S2; FR-018.
- [ ] T603 [US6] Add failing `test_presence_zero_configured_and_reasoning_sources` in `runner/tests/test_service_info.py`: no usage → null; zero usage → 0; no cost → null `unavailable`; cost 0 → 0 `provider_reported`; no model → configured; no effort and no budget → `provider_default`; budget 16000 → `configured`. Covers US6 S3; FR-017.
- [ ] T604 [US6] Add failing `test_interrupted_launch_and_overflow_merge` in `runner/tests/test_service_info.py`: a new launch while one is open closes it as `interrupted`; a timeout end is `interrupted` with values kept; 34 launches give 32 entries, `truncated` true and exact summed totals. Covers US6 S4; FR-018.
- [ ] T605 [US6] Add failing `test_snapshot_gating_throttle_final_and_private_fields` in `runner/tests/test_worker.py` with `runner/tests/fakeplane.py`: at protocol 7 the events equal today's; at 8 the member rides only `detail` events with another member, at most one per 10 seconds (injected clock) plus one `final` on a `usage_reported` event; no `_`-prefixed member is ever emitted; the snapshot passes redaction and has only contract keys. Covers US6 S5; FR-014, FR-019.
- [ ] T606 [US6] Add `Tracker` in `runner/autop_runner/executor/service_info.py` (new): `observe(fields)`, `snapshot(final=False)`, `due(now)`; launch open/close, cumulative replace, never null over an observed value, per-runtime reported categories, overflow merge into entry 32.
- [ ] T607 [US6] In `runner/autop_runner/worker.py` give `LeaseSession` one tracker; make `SessionSink.update` feed it, drop `_`-prefixed fields, attach `service_info` when `session.job["protocol"] >= SERVICE_INFO` and due, and emit nothing when no public field remains; emit the final snapshot from `LeaseSession.finish` only at protocol 8 or higher.
- [ ] T608 [US6] In `runner/autop_runner/executor/runtime.py` make `run_agent` send `_invocation` (runtime, configured model, effort, thinking tokens) before the launch and `_invocation_end` (`finished` or `interrupted`) when it returns or raises, for every runtime, without changing prompts, argv, guards or outcomes.
- [ ] T609 [US6] In `runner/autop_runner/executor/telemetry.py` add `_model_reported=True` to the init update that carries the runtime's model, and `_cost_reported=True` to the result update when `total_cost_usd` is a real number (not a boolean, not absent).
- [ ] T610 [US6] Keep `PROTOCOL_MAX` at least 8 without lowering its current value and add `SERVICE_INFO = 8` with their comments in `runner/autop_runner/protocol.py`.
- [ ] T611 [US6] Run the runner gates from `runner/AGENTS.md`; self-review the diff of `runner/autop_runner/worker.py` and `runner/autop_runner/executor/service_info.py` for wire compatibility and secrets; publish one PR against `epic/004-job-detail-insight`. Do not touch the installed runner.

## User Story 7 — See what a job spent (P2, web)

**Goal**: a Spend panel with honest state, source and formatting.
**Independent test**: `web/tests/job-insight.spec.ts`.

- [ ] T701 [US7] Add failing `spend panel shows totals, breakdown, cost and model` in `web/tests/job-insight.spec.ts` with a `spend` fixture in `web/tests/support/mockApi.ts`. Covers US7 S1; FR-020, FR-021.
- [ ] T702 [US7] Add failing `spend states, zero, missing and extreme costs are distinct` in `web/tests/job-insight.spec.ts`: the four non-final states, an older response without `spend`, `0`, `< $0.0001`, `$1,234.50`; `so_far` updates on the periodic refresh. Covers US7 S2; FR-021.
- [ ] T703 [US7] Add failing `cost source wording is explicit` in `web/tests/job-insight.spec.ts`: rate-table sentence with `15 Sep 2026`, both sources named, and no use of invoice, bill or charge except in the denial. Covers US7 S3; FR-021.
- [ ] T704 [US7] Add failing `spend panel groups numbers, wraps names and fits mobile` in `web/tests/job-insight.spec.ts` at both viewports and extend the `job-detail` fixture used by `web/tests/screenshots.spec.ts` with `spend`. Covers US7 S4; FR-020.
- [ ] T705 [US7] Add optional `spend` and snapshot types (`ServiceInfo`, `Invocation`) to `web/src/api/types.ts` per contract §1.2 and §2.
- [ ] T706 [US7] Add `tokens(n)` and `usd(x)` to `web/src/lib/format.ts` (grouping; `< $0.0001`; four decimals below 1; two decimals with grouping from 1).
- [ ] T707 [US7] Add `web/src/components/JobSpend.tsx` (new) and its styles in `web/src/App.css`: state label, totals and breakdown with `unavailable` for null, cost with its source sentence and the approximate-not-an-invoice note, distinct models with reasoning settings.
- [ ] T708 [US7] Render `JobSpend` in `web/src/pages/JobDetail.tsx` after Status.
- [ ] T709 [US7] Run the web gates from `web/package.json`; capture, inspect and attach the 1280×900 and 390×844 screenshots from `web/tests/screenshots.spec.ts`; self-review the diff of `web/src/components/JobSpend.tsx`; publish one PR against `epic/004-job-detail-insight`.

## User Story 8 — See which launch spent what (P2, web)

**Goal**: a per-attempt list of runtime launches.
**Independent test**: `web/tests/job-insight.spec.ts`.

- [ ] T801 [US8] Add failing `each launch is listed separately in order` in `web/tests/job-insight.spec.ts` with a two-attempt, three-invocation fixture in `web/tests/support/mockApi.ts`. Covers US8 S1; FR-022.
- [ ] T802 [US8] Add failing `launch labels cover every source and state` in `web/tests/job-insight.spec.ts`: configured model, provider default, not applicable, `16,000 thinking tokens`, interrupted, running, not reported, merged-launches note. Covers US8 S2; FR-022.
- [ ] T803 [US8] Add failing `launch breakdown is accessible and fits mobile` in `web/tests/job-insight.spec.ts` at both viewports, asserting the existing attempts content remains, and add the fixture to the capture in `web/tests/screenshots.spec.ts`. Covers US8 S3; FR-022.
- [ ] T804 [US8] Add `web/src/components/AttemptSpend.tsx` (new): a captioned table per attempt with scoped headers that stacks at narrow width; labels for every source and state; text nodes only.
- [ ] T805 [US8] Render `AttemptSpend` with the attempts in `web/src/pages/JobDetail.tsx` and add its styles in `web/src/App.css`.
- [ ] T806 [US8] Run the web gates from `web/package.json`; capture, inspect and attach both screenshots from `web/tests/screenshots.spec.ts`; self-review the diff of `web/src/components/AttemptSpend.tsx`; publish one PR against `epic/004-job-detail-insight`.

## User Story 9 — Report Codex and Gemini usage (P2, runner)

**Goal**: non-overlapping, presence-aware usage for external runtimes.
**Independent test**: `runner/tests/test_external.py`, `test_routing.py`.

- [ ] T901 [US9] Add failing `test_codex_usage_is_non_overlapping` in `runner/tests/test_external.py` with a recorded JSONL fixture: input 600, cache read 400, output 50, cache write null, effort `configured`, cost unavailable. Covers US9 S1; FR-023.
- [ ] T902 [US9] Add failing `test_gemini_usage_model_and_presence` in `runner/tests/test_external.py`: model from stats as `actual`, input 200, cache read 100, output 40, reasoning `not_applicable`; no stats → null; explicit zeros kept. Covers US9 S2; FR-023.
- [ ] T903 [US9] Add failing `test_routed_chain_lists_every_launch` in `runner/tests/test_routing.py` (cheap Claude, full Claude, Codex fallback: three invocations in order) and `test_external_timeout_is_interrupted` in `runner/tests/test_external.py`. Covers US9 S3; FR-018, FR-023.
- [ ] T904 [US9] In `runner/autop_runner/executor/external.py` keep whether usage was reported; when it was, send `usage_reported=True`, `input_tokens = max(0, input − cached)`, `cache_read_tokens = cached`, `output_tokens`; when it was not, send no token fields (plan A4). Add `_model_reported=True` only to updates whose model came from the runtime's stream; the launch-time update keeps the configured model without it.
- [ ] T905 [US9] In `runner/autop_runner/executor/service_info.py` set the reasoning source for external runtimes (Codex: `configured` or `provider_default`; Gemini and others: `not_applicable`), adjusting the launch announcement in `runner/autop_runner/executor/runtime.py` only if a field is missing.
- [ ] T906 [US9] Run the runner gates from `runner/AGENTS.md`; self-review the diff of `runner/autop_runner/executor/external.py` for unchanged argv, guards and outcomes; publish one PR against `epic/004-job-detail-insight`.

## User Story 10 — Estimate cost when the provider does not report it (P2, runner)

**Goal**: a dated, sourced, exact-model rate table and frozen estimates.
**Independent test**: `runner/tests/test_pricing.py`, `test_service_info.py` with an injected fixture table.

- [ ] T1001 [US10] Add failing `test_estimate_charges_cached_once` in `runner/tests/test_pricing.py` (new): the 0.0018 USD fixture with source `rate_table` and its rate date. Covers US10 S1; FR-024.
- [ ] T1002 [US10] Add failing `test_provider_cost_wins_and_unknown_is_unavailable` in `runner/tests/test_service_info.py`: provider cost kept; unknown, alias or prefix model, missing input or output, and an unpriced non-zero category are unavailable. Covers US10 S2; FR-024.
- [ ] T1003 [US10] Add failing `test_ended_invocation_estimate_is_frozen` in `runner/tests/test_service_info.py`: after a launch ends, a later snapshot built with a different table keeps its cost and rate date. Covers US10 S3; FR-024.
- [ ] T1004 [US10] Add failing `test_shipped_rates_are_exact_dated_and_officially_sourced` in `runner/tests/test_pricing.py`: every entry has an exact model id, non-negative rates, an ISO date and an `https` URL on an allowlisted official provider domain; passes on an empty table. Covers US10 S4; FR-025.
- [ ] T1005 [US10] Add `runner/autop_runner/executor/pricing.py` (new): `Rate`, `RATES` and `estimate(model, tokens, rates=RATES)`; exact id match only.
- [ ] T1006 [US10] Fill `RATES` in `runner/autop_runner/executor/pricing.py` only with models whose rates were read from the provider's official pricing page during implementation, each with its URL and date; leave out anything unverified and list it in the PR body (plan A5).
- [ ] T1007 [US10] Call `estimate` from the tracker in `runner/autop_runner/executor/service_info.py` for an invocation with an `actual` model, non-null input and output and no provider cost; freeze the result when the launch ends; add `runner/docs/service-information.md` (new) listing supported models, sources, dates and the counting convention.
- [ ] T1008 [US10] Run the runner gates from `runner/AGENTS.md`; self-review the diff of `runner/autop_runner/executor/pricing.py`; publish one PR against `epic/004-job-detail-insight`.

---

## Dependencies and delivery

There is no shared Foundational phase; order comes from explicit blockers:

| Story | Blocked by | Why |
|---|---|---|
| US2 | US1 | reads `timing` and attempt times |
| US3 | US2 | uses `DateTime`, the plane clock and the Status layout in `JobDetail.tsx` |
| US4 | US1 | migration order `0006` → `0007`; both edit `leases.py` |
| US5 | US4 | reads stored snapshots; same module |
| US6 | US4 | the plane contract and reason codes exist first |
| US7 | US5, US2 | reads `spend`; shares format helpers and page layout |
| US8 | US7 | uses the snapshot types and sits beside the Spend panel |
| US9 | US6 | extends the tracker |
| US10 | US9 | prices the external usage |

One epic (`autop-dev/atc#2`), ten sub-issues, each in the repository it changes, each one PR against `epic/004-job-detail-insight`. Stories merge in blocker order; every intermediate combination of plane, runner and console is safe (plan.md §Ordering and rollout).

## Scenario and requirement coverage

| Scenario | Test task | Requirements |
|---|---|---|
| US1 S1 | T101 | FR-001, FR-002, FR-004 |
| US1 S2 | T101 | FR-002 |
| US1 S3 | T102 | FR-002, FR-003 |
| US1 S4 | T103 | FR-003 |
| US1 S5 | T104 | FR-003, FR-004 |
| US2 S1 | T201 | FR-005, FR-006 |
| US2 S2 | T202 | FR-006, FR-007 |
| US2 S3 | T203 | FR-005, FR-007 |
| US2 S4 | T204 | FR-008 |
| US3 S1 | T301 | FR-009 |
| US3 S2 | T302 | FR-009, FR-010 |
| US3 S3 | T303 | FR-010 |
| US3 S4 | T304 | FR-010 |
| US4 S1 | T401 | FR-011, FR-012 |
| US4 S2 | T402 | FR-012 |
| US4 S3 | T403 | FR-013 |
| US4 S4 | T404 | FR-013, FR-014 |
| US4 S5 | T405 | FR-013 |
| US5 S1 | T501 | FR-015 |
| US5 S2 | T502 | FR-015, FR-016 |
| US5 S3 | T503 | FR-016 |
| US5 S4 | T504 | FR-012, FR-015 |
| US6 S1 | T601 | FR-017, FR-018 |
| US6 S2 | T602 | FR-018 |
| US6 S3 | T603 | FR-017 |
| US6 S4 | T604 | FR-018 |
| US6 S5 | T605 | FR-014, FR-019 |
| US7 S1 | T701 | FR-020, FR-021 |
| US7 S2 | T702 | FR-021 |
| US7 S3 | T703 | FR-021 |
| US7 S4 | T704 | FR-020 |
| US8 S1 | T801 | FR-022 |
| US8 S2 | T802 | FR-022 |
| US8 S3 | T803 | FR-022 |
| US9 S1 | T901 | FR-023 |
| US9 S2 | T902 | FR-023 |
| US9 S3 | T903 | FR-018, FR-023 |
| US10 S1 | T1001 | FR-024 |
| US10 S2 | T1002 | FR-024 |
| US10 S3 | T1003 | FR-024 |
| US10 S4 | T1004 | FR-025 |

All 25 functional requirements appear in at least one scenario; all 41 scenarios have a named test task.
