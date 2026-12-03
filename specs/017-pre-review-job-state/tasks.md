# Tasks: Pre-review job state reports the run, not the gate

**Input**: spec.md, plan.md, research.md and the constitution.
**Prerequisites**: zero unresolved clarifications; atc-only scope confirmed; no shared foundation.

## Story size budget

| Repo/file | Added + deleted production code (low–high) | Evidence / assumptions |
|---|---:|---|
| atc/atc/verdicts.py | 1–4 | Drop `fail_job=True` from the withheld `REQUEST_CHANGES`/repair result (466–476). |
| atc/atc/flows/outcomes_pr.py | 12–30 | Three note constants; outcome-aware notes and returns in `pre_review` and `_pre_review_retry`. |
| atc/atc/flows/retro.py | 0–2 | Comment refresh only. |
| **Combined US1** | **13–36** | Upper bound 36 ≤ 300; 8 tasks ≤ 12. |

Excluded required tests: all named tests below plus the existing pre-review, retry, runtime-health and retrospective tests. Gates and runtime are recorded in plan.md (runtime unknown). Do not run baseline tests, skip database coverage, raise timeouts or use live services.

## Phase 1: User Story 1 — A changes-requested pre-review ends as a succeeded job that still holds the draft (P2)

**Goal**: A `pre_review` job whose runner reported a `verdict` result ends `succeeded` with a note that says why the draft is held; the gate, statuses, counters and every failure path are unchanged.
**Independent test**: Complete `pre_review` jobs in the `pre` world with `REQUEST_CHANGES` blocks (no blockers; pushed repair; declined repair), assert states, notes, statuses, draft, labels, `review_posts` and the counter; then replay the existing failure, retry, cap and approval scenarios.

- [ ] T001 [US1] Extend atc/tests/test_pre_review_retry.py with `test_a_changes_requested_verdict_without_blockers_succeeds_and_keeps_the_draft` (S1: `pre_block(verdict="REQUEST_CHANGES")` completed with `complete`; assert `job_state == "succeeded"`, `_job_row` note `outcomes_pr.PRE_REVIEW_CHANGES_NOTE`, `pre.attempt_outcome`/attempt state `succeeded`, draft `True`, labels `[]`, no comments, `pre.posts(...)["state"] == "withheld"`, the `pre_review` status on `SHA` is `failure` with that note via the `statuses` fixture, `_counter` attempts `1`).
- [ ] T002 [US1] Extend atc/tests/test_pre_review_retry.py with `test_a_pushed_repair_succeeds_and_awaits_a_fresh_review` (S2: `verdict="REQUEST_CHANGES"`, `blockers=True`, `fix={"ok": True, "declined": False, "pushed_sha": MOVED}`, PR head moved to `MOVED`; assert `succeeded`, note `PRE_REVIEW_REPAIRED_NOTE`, `pending` status on `SHA` with that note, counter attempts `1` and evidence head `MOVED`, draft `True`, no reviewer or card writes) and `test_a_declined_repair_succeeds_and_keeps_the_draft` (S3: `fix={"ok": True, "declined": True, "pushed_sha": ""}`; assert `succeeded`, note `PRE_REVIEW_DECLINED_NOTE`, `failure` status, counter not reset, draft `True`).
- [ ] T003 [US1] Extend atc/tests/test_pre_review_retry.py with `test_succeeded_changes_requested_runs_spend_the_head_allowance` (S4: two completes as in S1 on the unchanged head, then `_create` → state `needs_human`, note `gates.PRE_REVIEW_HEAD_CAP_NOTE`).
- [ ] T004 [US1] In atc/tests/test_verdicts.py add `job_state == "failed"` assertions to `test_an_unknown_head_cannot_publish` and `test_a_hold_added_during_pre_review_withholds_publication_and_its_marker` (S7), and assert `pre.attempt_outcome` state/`job_state == "succeeded"` remains in `test_legacy_pre_review_approval_publishes_without_a_comment` (S8); leave the failure-path tests (S5, S6) unchanged.
- [ ] T005 [US1] In atc/atc/verdicts.py `_Poster.pre_review`, remove `fail_job=True` from the withheld result for a non-approving verdict, blockers, blocking lines or a repair (466–476); keep every other withheld result's `fail_job=True` and the approval path unchanged.
- [ ] T006 [US1] In atc/atc/flows/outcomes_pr.py add `PRE_REVIEW_CHANGES_NOTE`, `PRE_REVIEW_DECLINED_NOTE`, `PRE_REVIEW_REPAIRED_NOTE`; in `pre_review` select the note from the block (`fix.declined` → declined; `result == "verdict"` without `fix` → changes; else the existing note), keep the `failure` status, and return `("succeeded" if outcome == "succeeded" else "failed", note)` for the unpublished no-push branch while leaving the unhealthy and published branches unchanged.
- [ ] T007 [US1] In atc/atc/flows/outcomes_pr.py give `_pre_review_retry` an `outcome` parameter and pass it from both call sites; keep the evidence-head update; when `outcome == "succeeded"` set the `pending` status with `PRE_REVIEW_REPAIRED_NOTE` and return `("succeeded", PRE_REVIEW_REPAIRED_NOTE)`, otherwise keep `PRE_REVIEW_RETRY_NOTE` and `("failed", PRE_REVIEW_RETRY_NOTE)`; update its docstring, the `test_pre_review_retry.py` module docstring and the comment in atc/atc/flows/retro.py 74–76 so the D80 precedent is described as runner-failed retries only.
- [ ] T008 [US1] Self-review the complete diff for an unchanged publication gate (no ready, label, card or reviewer write on any withheld verdict), unchanged counter reset rules, unchanged runner-failed paths and retro `retrying` incident, no secret or packet change; remeasure added + deleted production lines against the 36 estimate and the 300 ceiling; then, after implementation, coverage and self-review fixes are complete, run the full atc gates with progress output (`autop-tool-output` in a runner job): ruff format/check, pytest -v with disposable PostgreSQL including canaries, Compose prod config, deploy shellcheck; publish evidence on the PR.

## Dependencies and delivery

All tasks belong to US1. T001–T004 are file work that may be authored alongside T005–T007; T008 follows complete implementation and coverage and runs the gates last. No shared foundation, blocker, epic branch or cross-repo rollout. One issue, one atc PR against `main`. Implementation belongs to Autop, not the intake session.
