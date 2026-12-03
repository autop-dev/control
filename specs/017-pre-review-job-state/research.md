# Research: how a changes-requested pre-review becomes a failed job

Read-only findings on 2026-10-07 in `autop-dev/atc` and `autop-dev/runner` (workspace checkouts).

## Runner side (unchanged by this feature)

- `runner/autop_runner/executor/pre_review.py` `compute_pre_review` (381–537): after the reviewer verdict, `blockers = rubric.blocking_only(body)`; with no blockers the block is `{result: "verdict", verdict, body, blockers: false, note: "no blockers"}`; with blockers one repair runs and the block gains `fix: {ok, declined, pushed_sha, public_diagnostic, reason, terminal_message, turns}` and a note (`fix run completed` / `fix run declined blockers; rationale recorded`). A failed repair yields `result: "fix_failed"` or `"fix_retryable"`; a refused credential `"credential_invalid"`; a reviewer fault `"fail_open"`; a cancel `"cancelled"`.
- `make_pre_review_executor` (589–663): `state = "succeeded" if block["result"] == "verdict" else "failed"` (662). The runner therefore reports a `REQUEST_CHANGES` verdict, with or without a completed repair, as a succeeded run.

## Plane side

- `atc/atc/api/runner_v1.py` `_finish` (425–466): `verdicts.process` runs before `LeaseStore.finish`; the outcome it returns becomes the attempt state and the default job state.
- `atc/atc/verdicts.py` `process` (85–151): `wants_post` is true for every block except `cancelled`, `credential_invalid`, `fix_retryable`; `_Poster.pre_review` decides; **line 149–150 flips `outcome` to `failed` when the result has `fail_job=True`**.
- `atc/atc/verdicts.py` `_Poster.pre_review` (450–502): `result != "verdict"` or `verdict != "APPROVE"` or `blockers` or blocking lines in the body or a `fix` block → `Posted("withheld", "pre-review requires approval after repairs; still draft", fail_job=True)` (466–476). Head moved, closed/held PR and implementation holds are separate withheld results, also `fail_job=True`; an unbound block (`_bound`) is `fail_job=True`. Approval labels and marks ready (500–502).
- `atc/atc/store/leases.py` `finish` (503–526): `attempt_state == "succeeded"` → job `succeeded`, else `failed`; then `settle(...)` (the flow's settler) overrides the job state and note.
- `atc/atc/flows/outcomes_pr.py` `pre_review` (140–181): `published = posted.state == "posted"`; `review_runtime.settle` runs first; `fix_retryable` → `_pre_review_retry`; **not published with `fix.pushed_sha` → `_pre_review_retry` (158–159)**, which sets a `pending` status with `PRE_REVIEW_RETRY_NOTE` and returns `("failed", PRE_REVIEW_RETRY_NOTE)` (184–205), also for a *completed* pushed repair; **not published without a push → `failure` status and `("failed", note)` (160–166)**. Published → card move, obligatory reviewers, counter reset, `success` status, `succeeded` (167–181).
- `atc/atc/flows/retro.py` (34, 73–77): incidents are jobs in `failed`/`exhausted`/`reconciling`; a `pre_review` job with `PRE_REVIEW_RETRY_NOTE` is renamed `retrying`.
- `atc/atc/flows/gates.py` `_pre_review` (167–203) and `record_pre_review_head` (206–221): the per-head cap (`MAX_PRE_REVIEW_ATTEMPTS = 2`) reads the `retry_state` counter and its evidence head, never the job state. The claim charges the counter (`atc/atc/flows/outcomes.py` 258–269).
- `atc/atc/flows/review_runtime.py` `_parts` (69–79): health for `pre_review` is read from the block (`reviewer_healthy`, `result`), not the outcome.
- `atc/atc/flows/boardrules.py` `rule_pre_review_stranded_drafts` (411–451) and `atc/atc/flows/review.py` `build_pre_review_job` (310–390): the sweep re-dispatches a coder draft from PR rows alone; the per-head cap and the live timeout hand-off bound it. Nothing keys off a prior job's `failed` state.
- `atc/atc/store/jobs.py` (119–160): a terminal job with the same idempotency key is renamed `…:terminal:<id>` so the next sweep's job can be created; independent of the job state.

## Console and retrospective consumers

- `web/src/pages/Jobs.tsx` (10–15): "Needs attention" = `needs_human`, `failed`, `exhausted`; "Succeeded" = `succeeded`. `web/src/components/ui.tsx` (118–140) tones the badge. `web/src/pages/JobDetail.tsx` (65–95) shows the state badge, the attempt badges and the plane's note. No console change is needed.

## Tests to build on

- `atc/tests/test_verdicts.py` 471–570: the `pre` world, `pre_block(result, **over)`, `World.complete(job, outcome, action)`, `World.posts`, `World.attempt_outcome`; existing pre-review scenarios (approval publishes; reviewer failure, failed repair, repaired head, unknown head, cancel keep the draft).
- `atc/tests/test_pre_review_retry.py`: `_counter`, `_job_row`, `_create`, the `statuses` fixture (grants `statuses: write`), retry and cap scenarios, the retrospective `retrying` assertion.
- `atc/tests/test_review_runtime.py` 414–432: unhealthy runtime keeps the draft and ends `failed` with `UNHEALTHY_NOTE`.
