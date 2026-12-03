# Implementation Plan: Pre-review job state reports the run, not the gate

**Branch**: `017-pre-review-job-state` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/017-pre-review-job-state/spec.md` and the findings in `research.md`.

## Summary

Stop flagging a withheld `REQUEST_CHANGES` pre-review as a job failure in the verdict poster, and make the pre-review settler return the runner's run outcome as the job state while keeping the gate: the draft stays held, the commit status stays `failure`/`pending`, the per-head counter is never reset by an unpublished verdict, and every runner-reported failure keeps today's handling. Two atc files; no schema, protocol, runner or console change.

## Technical Context

**Language/Version**: Python 3.13.
**Primary Dependencies**: Existing FastAPI/psycopg stack; no new dependency.
**Storage**: None; the existing `jobs`, `attempts`, `review_posts` and `retry_state` rows.
**Testing**: pytest with the `pre` world from `tests/test_verdicts.py`, the helpers in `tests/test_pre_review_retry.py`, fake GitHub and disposable PostgreSQL.
**Target Platform**: ATC service.
**Project Type**: Control-plane service.
**Constraints**: One atc PR; upper bound 36 changed production lines; at most 12 tasks; no change to mutation, epoch, publication or recording paths.
**Scale/Scope**: One `Posted` result in the poster, two functions in the pre-review settler.

## Constitution Check

PASS before and after design. The publication gate (approval of the current head before ready), attempt caps, holds and publication verification are untouched (constitution IV); GitHub mutations, epoch fencing and the single settle transaction are untouched (III); no credential, tenancy or protocol surface changes (I, II, V). The job-state mapping differs from the ported core's `retrying`/`failed` naming for this stage; the dated decision and the rejected alternatives are in `DECISIONS.md` (V).

## Verified Source and Integration Points

- `atc/atc/verdicts.py` `_Poster.pre_review` 450–502: the withheld result at 466–476 (`"pre-review requires approval after repairs; still draft"`, `fail_job=True`) is the only `Posted` this feature changes. The results for an unbound block (459–463), a moved head (477–481), a closed/held PR (482–487) and an implementation hold (496–498) keep `fail_job=True` (FR-007). `process` 149–150 keeps flipping `succeeded` → `failed` for any `fail_job` result.
- `atc/atc/flows/outcomes_pr.py` `pre_review` 140–181 and `_pre_review_retry` 184–205, with `PRE_REVIEW_RETRY_NOTE` 137 (imported by `atc/atc/flows/retro.py` 27).
- `atc/atc/store/leases.py` 503–526: the attempt state is the outcome `verdicts.process` returns; the settler's returned state wins for the job row.
- `atc/atc/flows/retro.py` 34, 73–77: incident selection by state; unchanged code, changed effect (a succeeded changes-requested run is no incident).
- `atc/atc/flows/gates.py` 167–221 and `atc/atc/flows/outcomes.py` 258–269: per-head charge, cap and evidence head; unchanged.
- Tests: `atc/tests/test_verdicts.py` 471–570 (`pre`, `pre_block`, `World`), `atc/tests/test_pre_review_retry.py` (`_counter`, `_job_row`, `_create`, `statuses`), `atc/tests/test_review_runtime.py` 414–432.

## Design

1. **Poster.** In `_Poster.pre_review`, the withheld result for a non-approving verdict, blockers, blocking lines or a repair (466–476) drops `fail_job` (defaults to `False`). A runner-reported `failed` run with a non-`verdict` result is already `failed` at the protocol route, so dropping the flag only affects `result: "verdict"` runs that the runner reported as `succeeded`. Every other withheld result keeps `fail_job=True`.
2. **Settler notes.** Add three module constants to `outcomes_pr.py`: `PRE_REVIEW_CHANGES_NOTE = "pre-review requested changes; still draft"`, `PRE_REVIEW_DECLINED_NOTE = "pre-review repair declined; still draft"`, `PRE_REVIEW_REPAIRED_NOTE = "pre-review repair pushed; awaiting a fresh review of the new head"`; `PRE_REVIEW_RETRY_NOTE` stays for runner-failed retries.
3. **Settler branches.** In `pre_review`, when the post is not published: a `fix.pushed_sha` still routes to `_pre_review_retry`, which now takes `outcome` and (a) keeps today's `pending` status + `PRE_REVIEW_RETRY_NOTE` + `("failed", …)` when `outcome != "succeeded"` (`fix_retryable`, partial push of a `fix_failed`), or (b) sets the `pending` status with `PRE_REVIEW_REPAIRED_NOTE` and returns `("succeeded", PRE_REVIEW_REPAIRED_NOTE)` when the runner reported `succeeded`; the evidence head is set in both cases and the counter is never reset. Without a push: the unhealthy branch is unchanged (`pending`, `UNHEALTHY_NOTE`, `failed`); otherwise the note becomes `PRE_REVIEW_DECLINED_NOTE` when `fix.declined` is true, `PRE_REVIEW_CHANGES_NOTE` when the block's result is `verdict` with no `fix`, and the existing posted/detail note for every other case; the status is `failure` with that note; the state is `"succeeded" if outcome == "succeeded" else "failed"`. The published branch (card, reviewers, counter reset, `success`, `succeeded`) is unchanged.
4. **Retro.** No code change; the comment at `retro.py` 74–76 may be refreshed to say that only runner-failed retries carry the retry note.
5. **Docstrings.** Update the `_pre_review_retry` docstring and the `test_pre_review_retry.py` module docstring (both excluded from the budget) so the D80 precedent is described as applying to runner-failed retries only.

## Contract Changes and Compatibility

No wire, schema, API, label, board-field or console change. Internal: `_pre_review_retry` gains an `outcome` parameter; three new note constants; one `Posted` loses `fail_job`. The `review_posts` row for a withheld verdict is unchanged (`withheld`, the poster's note). Observable effects: job state `succeeded` and the attempt state `succeeded` for changes-requested runs; new job notes; retro incident lists shrink accordingly. Backwards compatible in atc alone; an older runner is unaffected (it already reports `succeeded`).

## Size Budget

Added + deleted production code; comments, blank lines, docstrings and tests excluded.

| Repo/file | Low–high | Evidence / assumptions |
|---|---:|---|
| atc/atc/verdicts.py | 1–4 | Remove `fail_job=True` from the one `Posted` at 466–476 (reflow of the call). |
| atc/atc/flows/outcomes_pr.py | 12–30 | Three note constants (~3); note selection and outcome-aware return in `pre_review` (~6–14); `outcome` parameter, status note and return in `_pre_review_retry` (~4–10); call-site updates (~2–3). |
| atc/atc/flows/retro.py | 0–2 | Comment refresh only; no logic. |
| **Combined US1** | **13–36** | Upper bound 36 ≤ 300; no other production file. |

Excluded required tests: scenario tests in `atc/tests/test_pre_review_retry.py` (S1–S4) and assertion additions in `atc/tests/test_verdicts.py` (S7 and the existing approval test); existing retry, failure, runtime-health and retrospective tests (S5, S6, S8, S9).

## Verification and Runtime

Gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` with disposable PostgreSQL (including canaries), `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`, `shellcheck -S warning deploy/*.sh deploy/backup/*.sh`. Observed runtime: unknown for the current suite; control C20 recorded 1,180 tests in 486 s as prior proof only. Allow implementation, review and publication headroom within the job deadline; no gate skipped, no timeout raised.

## Project Structure

Documentation: `spec.md`, `plan.md`, `tasks.md`, `research.md`, `quickstart.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production: `atc/atc/verdicts.py`, `atc/atc/flows/outcomes_pr.py` (and a comment in `atc/atc/flows/retro.py`).
Tests: `atc/tests/test_pre_review_retry.py`, `atc/tests/test_verdicts.py`.
