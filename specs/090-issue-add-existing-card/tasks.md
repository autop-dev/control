# Tasks: `autop issue add` completes when the card already exists

**Input**: spec.md, plan.md, constitution.
**Delivery**: one standalone issue in `autop-dev/runner`; one PR targeting `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the runner repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against runner `c5c7e92`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | autop_runner/issues.py | 30–60 | phrase constant; `_existing_card` (query string lines count as code, ≈12); the catch around the `item-add` step in `add` (:350-365); the conditional `Status` step and note (:366-370) |

Total (estimate; limit 300): US1 30–60.

Excluded test work ≈ 110 lines (`tests/test_issues.py`: `FakeGh` extension and seven tests).

Gates and runtime: runner ruff format/check (seconds), `bash -n` and `shellcheck -S warning` on hooks (seconds), `.venv/bin/pytest -v` (observed 6+ min inside a job container on 2026-11-29; full local runtime unknown). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: `Gh.call` puts the last stderr line of a failed `gh` call into the `IssueError` message (read at `c5c7e92`, :140-147), so the phrase is visible to `add`; `gh api graphql` accepts `-f`/`-F` variables as used elsewhere by `gh`.

## Phase 1: User Story 1 — Resolve the existing card and continue (P1, runner)

**Goal**: an existing-card answer no longer stops `add`; the card keeps its status when it has one; the links are written.
**Independent test**: `.venv/bin/pytest -v tests/test_issues.py` after implementation and self-review.

- [ ] T101 [US1] `autop_runner/issues.py`: phrase constant and `_existing_card(gh, ref, project_id)` per plan 1.2. [FR-001, FR-002]
- [ ] T102 [US1] `autop_runner/issues.py`: in `add`, catch the existing-card answer of the `item-add` step, resolve the card or raise today's error, per plan 1.1–1.2. [FR-001, FR-006, FR-007]
- [ ] T103 [US1] `autop_runner/issues.py`: conditional `Status` step, note and board line per plan 1.3. [FR-003, FR-004, FR-005]
- [ ] T104 [US1] `tests/test_issues.py`: `test_existing_card_without_status_is_set_todo_and_linked` (S1, SC-001), `test_existing_todo_card_is_not_edited_for_status` (S2), `test_existing_card_in_progress_keeps_its_status_with_a_note` (S3), `test_existing_card_is_chosen_by_project_id` (S4), `test_existing_card_not_found_or_unreadable_names_the_filed_issue` (S5), `test_other_item_add_failure_makes_no_lookup` (S6), `test_successful_item_add_argv_is_unchanged` (S7, SC-002).
- [ ] T105 [US1] After implementation and self-review (no write in the lookup, no status reset, nothing printed beyond a status name), run the runner gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` and `shellcheck -S warning` on hooks and scripts, `.venv/bin/pytest -v`. Do not bump the runner version; releases are cut separately.

## Dependencies and delivery

- Standalone; no epic, no integration branch, no blocker. PR into `main` of `autop-dev/runner`.
- No human task. No wire-protocol change.
