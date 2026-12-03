# Tasks: Only an epic drives the deploy gate of its release PRs

**Input**: spec.md, plan.md, constitution.
**Delivery**: one standalone issue in `autop-dev/atc`; one PR targeting `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the atc repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `301ebe2`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/deploy_gate.py | 6–12 | one guard rewritten in each of `candidates` (:214), `release_candidates` (:241), `direct_candidates` (:267); a replacement counts both sides |
| US1 | atc/flows/sweep.py | 12–28 | grouping and union in `_deploy_gates` (:904-940); the loop header and the `open_refs` call are replaced |

Total (estimate; limit 300): US1 18–40.

Excluded test work ≈ 180 lines (`tests/test_deploy_gate.py`).

Gates and runtime: atc ruff format/check (seconds); `.venv/bin/pytest -v` (1,285 passed, 2,983 skipped reported by a job on 2026-11-29 without a database; full runtime with a disposable PostgreSQL unknown, CI runs it in three shards); compose config check (seconds); secret-canary suite (part of pytest). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: `card["labels"]` holds the labels for cards of every status; `_findings_gates` needs no non-epic tuple.

## Phase 1: User Story 1 — Epic-only claimants, one reconcile per PR (P1, atc)

**Goal**: a release PR's gate follows its epic's blockers and nothing else.
**Independent test**: `.venv/bin/pytest -v tests/test_deploy_gate.py` after implementation and self-review.

- [ ] T101 [US1] `atc/flows/deploy_gate.py`: `candidates`, `release_candidates` and `direct_candidates` skip cards without `rules.EPIC_LABEL` per plan 1.1. [FR-001]
- [ ] T102 [US1] `atc/flows/sweep.py`: `_deploy_gates` groups by `(repository, PR)`, unions the claimants' open blockers, keeps the gate when any is unknown, and reconciles once per plan 1.2. [FR-002, FR-003]
- [ ] T103 [US1] `tests/test_deploy_gate.py` (pure): `test_a_non_epic_card_with_the_branch_line_claims_no_pr` (S3), `test_release_candidates_come_from_epics_only` (S1), `test_direct_candidates_come_from_epics_only` (S4).
- [ ] T104 [US1] `tests/test_deploy_gate.py` (database): `test_an_open_sub_issue_in_a_sibling_repo_does_not_clear_a_control_epics_gate` (S1, SC-001, SC-002: record pending, zero status and comment actions planned), `test_an_open_sub_issue_does_not_clear_the_gate_in_the_epics_own_repo` (S2), `test_a_cleared_gate_still_clears_once_when_the_last_blocker_closes` (S7).
- [ ] T105 [US1] `tests/test_deploy_gate.py` (database): `test_two_epics_on_one_branch_gate_with_the_union_in_either_order` (S5), `test_an_unreadable_claimant_keeps_the_gate` (S6), `test_a_false_success_on_an_open_pr_returns_to_pending` (S8, FR-004), `test_automerge_waits_while_a_sub_issue_is_open` (S9).
- [ ] T106 [US1] After implementation and self-review (no query without workspace and project; record and actions in one transaction per PR; no GitHub write added; `on_head`, the settle path, `targetmerge`, packet and protocol constants unchanged; every existing test of the module unchanged, SC-003), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## Dependencies and delivery

- Standalone; no epic, no integration branch, no blocker. PR into `main` of `autop-dev/atc`; the merge deploys the plane through the repository's CI.
- No human task. No wire-protocol change (FR-005).
- Until the deploy, any open non-`human-task` card whose body names an epic's integration branch clears the gate of that epic's open release PRs on the next sweep.
