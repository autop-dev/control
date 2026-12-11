# Tasks: Unified `@autop` comments on pull requests go silent

**Input**: spec.md, plan.md, constitution.
**Delivery**: one standalone issue in `autop-dev/atc`, one PR into `main`.
Tests are authored with the change and run once the story and its self-review
fixes are complete. Paths are relative to `autop-dev/atc`.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings,
docs and tests. Estimates against atc `16e2d22`. The only limit is 300.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/comment_guard.py | 10–22 | one condition on the `_parent_hold` call (:291); source-read 404 wrapper (:258) and a `HiddenParent` clause plus the narrowed `except` (:377-382); replaced lines count both sides |
| US1 | atc/flows/comment_recovery.py | 14–28 | one constant; a database-clock age read and a `_stop` branch before the `UNKNOWN` raise in `advance` (:539) |

Total (estimate 24–50 lines; limit 300).

Excluded test work: `tests/fakegithub.py` permission split ≈ 15–25 lines;
guard, recovery and seam tests ≈ 150–220 lines.

Gates and runtime: `ruff format --check .`, `ruff check .` (seconds);
`.venv/bin/pytest -v` (local runtime not recorded; database cases skip without
`ATC_TEST_DATABASE_URL` and run in three CI shards, runtime unknown). One full
local run plus an affected re-run fit the job deadline; no gate skipped, no
timeout raised.

Assumptions: spec.md §Assumptions. `_stop` returns early for a terminal state
(comment_recovery.py:70-72), so the refusal cannot be planned twice.

## Phase 1: User Story 1 — `@autop` on a pull request gets work or an answer (P1)

**Goal**: unified requests on pull requests validate again; no unified request
stays silent past 30 minutes.
**Independent test**: `.venv/bin/pytest -v tests/test_comment_guard.py tests/test_comment_recovery.py tests/test_unified_comments_seam.py`.

- [ ] T101 [US1] `tests/fakegithub.py`: an issues-only minted token gets 403 `Resource not accessible by integration` on `GET /repos/{r}/issues/{n}` and `/issues/{n}/parent` when `n` is a pull request; tokens without a `permissions` body unchanged (plan §4). [FR-008]
- [ ] T102 [US1] `atc/flows/comment_guard.py`: run `_parent_hold` only for issue targets (plan §1). [FR-001, FR-002]
- [ ] T103 [US1] `atc/flows/comment_guard.py`: 404 from the source read → `source_unavailable` superseded; `HiddenParent` unchanged; every other `GitHubError` → `policy_unavailable` (plan §2). [FR-005, FR-002]
- [ ] T104 [US1] `atc/flows/comment_recovery.py`: `UNAVAILABLE_REFUSAL_AFTER`; in `advance`, an unavailable validation 30 minutes or more after `created_at` (database clock) calls `_stop(..., "policy_unavailable", False)` and returns refused; otherwise the existing deferral (plan §3). [FR-003, FR-004, FR-006]
- [ ] T105 [US1] `tests/test_comment_guard.py`: `test_pull_request_target_skips_native_parent_read` (S1: valid result, no `/parent` path recorded for the PR, under T101's split), `test_non_source_404_is_policy_unavailable` (S7), `test_deleted_source_is_superseded` (S6); existing parent-hold and hidden-parent tests unchanged (S2).
- [ ] T106 [US1] `tests/test_comment_recovery.py` (database): `test_unavailable_validation_defers_silently_within_bound` (S3), `test_unavailable_validation_refuses_once_after_bound` (S4: refused, one refusal reply planned, a second advance plans nothing), `test_validation_recovering_within_bound_proceeds` (S5).
- [ ] T107 [US1] `tests/test_unified_comments_seam.py` (database): `test_unified_review_on_pull_request_queues_review_under_permission_split` (S1 end to end: webhook `@autop review` on an eligible PR → queued `pr_review` for its head).
- [ ] T108 [US1] Self-review the full diff (workspace scoping unchanged, refusal planned in the `_stop` transaction, no new credential minted, spec 096 tests unmodified), then run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. List CI-only gates under `Gates not run locally` in the PR body and state that a merge to `main` deploys the plane.
