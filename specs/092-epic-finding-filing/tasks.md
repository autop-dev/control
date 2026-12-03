# Tasks: A finalize finding becomes a blocking bug or one visible stop

**Input**: spec.md, plan.md, constitution.
**Delivery**: one standalone issue in `autop-dev/atc`; one PR targeting `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the atc repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `301ebe2`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/epic_finding_task.py | 20–45 | two queries rewritten (:189-196, :430-447, replacement counts both sides); one branch and one reason text in `hand_off.planned` (:455-466) |
| US1 | atc/actions.py | 3–6 | one condition in the `_Skip` branch (:1348) |
| US1 | atc/flows/epic_findings.py | 45–85 | `unfiled`, `clear_unfiled`; early return in `settle` (:147); `cap_reason` and `comment_body` reworded (:238-264) |
| US1 | atc/flows/epic_release.py | 8–16 | guard before `sweep._job` (:186-188) |
| US1 | atc/flows/sweep.py | 8–16 | guard before the single-repository job (:889) |
| US1 | atc/flows/intake.py | 3–8 | one op in `resume_epic_finalize` (:533) |

Total (estimate; limit 300): US1 87–176.

Excluded test work ≈ 260 lines (`tests/test_epic_finding_task.py`, `tests/test_epic_findings.py`, the sweep and intake test modules that hold the finalize and label-removal cases).

Gates and runtime: atc ruff format/check (seconds); `.venv/bin/pytest -v` (1,285 passed, 2,983 skipped reported by a job on 2026-11-29 without a database; full runtime with a disposable PostgreSQL unknown, CI runs it in three shards); compose config check (seconds); secret-canary suite (part of pytest). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: `store.finish(..., then=...)` commits the hand-off with the outcome (used by `human_followup_task` at `actions.py:1351`); `sweep._job` is the only place a finalize job is built besides `epic_release.release`.

## Phase 1: User Story 1 — Filing, stop, wait, texts (P1, atc)

**Goal**: a finalize finding ends as a linked open bug or as one `needs-human` stop naming it; finalize does not repeat in between.
**Independent test**: `.venv/bin/pytest -v tests/test_epic_finding_task.py tests/test_epic_findings.py` after implementation and self-review.

- [ ] T101 [US1] `atc/epic_finding_task.py`: `_scope` resolves the epic repository as project repository or control repository per plan 1.1. [FR-001]
- [ ] T102 [US1] `atc/epic_finding_task.py`: `hand_off.planned` uses the same predicate and the two reason texts per plan 1.1 and 1.3. [FR-001, FR-003]
- [ ] T103 [US1] `atc/actions.py`: a `_Skip` of `epic_finding_task.ACTION` finishes `failed` with `then=gave_up` per plan 1.2. [FR-002]
- [ ] T104 [US1] `atc/flows/epic_findings.py`: add `unfiled` and `clear_unfiled` per plan 1.4 and 1.7. [FR-004, FR-007]
- [ ] T105 [US1] `atc/flows/epic_findings.py`: `settle` does not recount an already unfiled report per plan 1.5. [FR-005]
- [ ] T106 [US1] `atc/flows/epic_findings.py`: reword `comment_body` and `cap_reason` per plan 1.6. [FR-006]
- [ ] T107 [US1] `atc/flows/epic_release.py`, `atc/flows/sweep.py`: skip the finalize job with a note while a finding is unfiled or the record is unreadable per plan 1.4. [FR-004]
- [ ] T108 [US1] `atc/flows/intake.py`: `resume_epic_finalize` clears unfiled entries with the counter reset per plan 1.7. [FR-007]
- [ ] T109 [US1] `tests/test_epic_finding_task.py`: `test_a_control_repository_epic_gets_its_bug_filed_and_linked` (S1, SC-001), `test_an_epic_repository_outside_the_project_is_still_refused` (S2), `test_a_refused_filing_fails_with_one_epic_escalation` (S3, SC-002), `test_an_exhausted_filing_escalates_a_control_repository_epic` (S4), `test_the_not_filed_text_names_repo_and_title_without_evidence` (S3, FR-003).
- [ ] T110 [US1] `tests/test_epic_findings.py`: `test_a_repeat_of_unfiled_findings_is_not_counted_or_commented` (S7), `test_the_comment_says_filing_not_filed` (S8), `test_the_cap_text_lists_filed_and_unfiled_findings` (S8), `test_clear_unfiled_keeps_filed_entries` (S9).
- [ ] T111 [US1] Sweep and intake test modules (beside the existing finalize dispatch and `needs-human` removal cases): `test_release_builds_no_finalize_for_a_repo_with_an_unfiled_finding` (S5), `test_single_repo_finalize_waits_on_an_unfiled_finding` (S6), `test_an_unreadable_findings_record_builds_no_finalize` (edge), `test_removing_needs_human_clears_unfiled_findings_with_the_counter_reset` (S9), `test_a_filed_open_finding_defers_finalize_as_before` (S10).
- [ ] T112 [US1] After implementation and self-review (every query workspace- and project-scoped; failed outcome and escalation in one transaction under the claim; no GitHub write added; no evidence text in the escalation; packet, outcome and protocol constants unchanged), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## Dependencies and delivery

- Standalone; no epic, no integration branch, no blocker. PR into `main` of `autop-dev/atc`; the merge deploys the plane through the repository's CI.
- No human task. No wire-protocol change (FR-008).
- After the deploy, a person removing `needs-human` from an epic stuck in this state (for example `autop-dev/control#39`) clears its unfiled findings (FR-007).
