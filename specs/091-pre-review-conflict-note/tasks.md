# Tasks: The pre-review repair resolves a base conflict

**Input**: spec.md, plan.md, constitution.
**Delivery**: one standalone issue in `autop-dev/runner`; one PR targeting `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the runner repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against runner `c5c7e92`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/executor/pre_review.py | 4–12 | one import name (:59); one expression in the repair prompt (:244-255); one in the continuation prompt (:153-161) |

Total (estimate; limit 300): US1 4–12.

Excluded test work ≈ 70 lines (`tests/test_pre_review.py`: five tests).

Gates and runtime: runner ruff format/check (seconds), `bash -n` and `shellcheck -S warning` on hooks (seconds), `.venv/bin/pytest -v` (observed 6+ min inside a job container on 2026-11-29; full local runtime unknown). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: `fix_continuation` receives the freshened worktree object (its `wt` parameter, read at `c5c7e92`); `conflict_note` needs no change.

## Phase 1: User Story 1 — Conflict note in the pre-review repair prompts (P1, runner)

**Goal**: in the conflict state the repair agent is told to merge the PR's real base and resolve the conflicts first; otherwise nothing changes.
**Independent test**: `.venv/bin/pytest -v tests/test_pre_review.py` after implementation and self-review.

- [ ] T101 [US1] `autop_runner/executor/pre_review.py`: import `conflict_note`; add it to the repair prompt in `pre_review_fix` per plan 1.1. [FR-001, FR-003, FR-004]
- [ ] T102 [US1] `autop_runner/executor/pre_review.py`: add it to the continuation prompt in `fix_continuation` per plan 1.2. [FR-002, FR-003]
- [ ] T103 [US1] `tests/test_pre_review.py`: `test_a_conflicting_base_is_named_in_the_repair_prompt` (S1, SC-001), `test_the_repair_prompt_is_unchanged_without_a_conflict` (S2), `test_the_continuation_prompt_carries_the_conflict_note` (S3), `test_the_conflict_note_names_the_recorded_base` (S4), `test_a_pushed_repair_in_the_conflict_state_is_classified_as_today` (S5).
- [ ] T104 [US1] After implementation and self-review (prompt unchanged outside the conflict state, no rebase or force-push wording, no change to classification or publication checks), run the runner gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` and `shellcheck -S warning` on hooks and scripts, `.venv/bin/pytest -v`. Do not bump the runner version; releases are cut separately.

## Dependencies and delivery

- Standalone; no epic, no integration branch, no blocker. PR into `main` of `autop-dev/runner`.
- No human task. No wire-protocol change (FR-005).
