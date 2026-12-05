# Tasks: Read a cross-repository native parent under least-privilege tokens

**Input**: spec.md, plan.md, constitution.
**Delivery**: one standalone issue in `autop-dev/atc` (`autop-dev/atc#14`, already open); one PR targeting `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the atc repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `36a02f2`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/github/repo_auth.py | 10–20 | one function beside `token_for_repo` (:6); the mint API already takes `repository_ids` and `permissions` |
| US1 | atc/github/reads.py | 30–55 | `HiddenParent`, `parent_reference`, `named_parent`; `root_epic` (:152) gains a keyword, the bearer choice and the strict 404 branch; the replaced `bearer=` line counts both sides |
| US1 | atc/flows/epic_routing.py | 30–55 | `root_parent` (:89) keywords, bearer choice, 404 branch with reference parsing; `resolve` (:137) pass-through; `_parents` (:247) mint and pass |
| US1 | atc/flows/implement.py | 14–28 | `build_job` mint with its error mapping (:465-476), two call changes; `_refuse_held` (:360) signature, forward and `HiddenParent` mapping |
| US1 | atc/flows/comment_guard.py | 5–12 | `_parent_hold` (:148) mint and one keyword |

Total (estimate; limit 300): US1 89–170.

Excluded test work ≈ 330 lines (`tests/fake_plane.py`, `tests/fakegithub.py`, four test modules).

Gates and runtime: atc `ruff format --check` and `ruff check` (seconds); `.venv/bin/pytest -v` (runtime in a job without a database not recorded for this commit; the database-backed cases are skipped there and run in CI on three shards, runtime unknown); Compose config check (CI). One full local run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: spec.md A1–A5. Callers not listed in plan 1.5 pass no new keyword.

## Phase 1: User Story 1 — Cross-repository parent resolved, hidden parent refused (P1, atc)

**Goal**: a child in repo A is routed and held by its epic in repo B under repository-restricted tokens; a parent that cannot be read is a refusal.
**Independent test**: `.venv/bin/pytest -v tests/test_action_repo_scope.py tests/test_epic_routing.py` after implementation and self-review.

- [ ] T101 [US1] `atc/github/repo_auth.py`: add the relationship credential per plan 1.1. [FR-001, FR-006]
- [ ] T102 [US1] `atc/github/reads.py`: add `HiddenParent`, `parent_reference` and `named_parent` per plan 1.2; give `root_epic` the `relations` keyword and the strict confirmation of a 404 per plan 1.3, leaving non-strict behaviour unchanged. [FR-002, FR-004, FR-005, FR-007]
- [ ] T103 [US1] `atc/flows/epic_routing.py`: `root_parent` and `resolve` take `relations` and `issue`, confirm a 404 and refuse a hidden parent with the two texts of plan 1.4; `_parents` mints and passes the credential when the caller has `token_for_repo` per plan 1.5. [FR-002, FR-003, FR-004, FR-005, FR-006]
- [ ] T104 [US1] `atc/flows/implement.py`: `build_job` mints the credential, maps a failed mint, and passes it and the issue payload to `_refuse_held` and `resolve`; `_refuse_held` forwards them and maps `HiddenParent` to the `parent not readable` cause per plan 1.5. [FR-002, FR-005, FR-006]
- [ ] T105 [US1] `atc/flows/comment_guard.py`: `_parent_hold` mints and passes the credential per plan 1.5. [FR-002]
- [ ] T106 [US1] `tests/fake_plane.py`, `tests/fakegithub.py`: hide a parent the bearer cannot read, return `parent_issue_url` on an issue read, and record the bearer of each request per plan 1.6. [FR-008]
- [ ] T107 [US1] `tests/test_action_repo_scope.py` (no database): replace `test_epic_ancestry_reads_each_repository_with_its_own_token` with `test_cross_repository_parent_is_hidden_from_a_single_repository_token` (the fake answers 404; guards FR-008), `test_epic_ancestry_resolves_a_nested_cross_repository_root` (S2), `test_relationship_credential_is_project_scoped_read_only_and_parent_only` (S10), `test_caller_without_repository_tokens_mints_no_relationship_credential` (S12).
- [ ] T108 [US1] `tests/test_action_repo_scope.py` (no database): `test_hidden_parent_in_a_project_repository_is_refused` (S7), `test_hidden_parent_outside_the_project_is_refused` (S6 walk), `test_hidden_second_hop_does_not_shorten_the_chain` (S8), `test_issue_without_parent_reference_has_no_parent` (S9 walk), `test_malformed_parent_reference_is_refused` (edge case).
- [ ] T109 [US1] `tests/test_epic_routing.py` (database): `test_cross_repo_epic_resolves_under_enforced_repository_scope` (S1, SC-001), `test_cross_repo_child_pr_base_is_checked_under_enforced_scope` (S3), `test_hidden_parent_is_never_standalone_at_dispatch_or_merge` (S5, S6, SC-002: no job, `unchanged_pr` false, no merge or arming planned), `test_standalone_issue_routes_as_before_under_enforced_scope` (S9), `test_relationship_mint_failure_fails_closed` (S11), `test_every_mint_of_dispatch_and_merge_is_repository_scoped` (S10, SC-003).
- [ ] T110 [US1] `tests/test_human_task_epic.py`, `tests/test_comment_guard.py` (database): `test_human_task_epic_in_another_repository_refuses_the_build` (S4), `test_parent_hold_in_another_repository_refuses_the_comment_request` (S4), `test_hidden_parent_is_an_unverified_hold` (S5 message).
- [ ] T111 [US1] After implementation and self-review (the relationship token sent on `/parent` only; no mint without `repository_ids`; ids taken from the workspace-scoped project; no token in a packet, event or log line; non-strict `root_epic` unchanged; existing tests changed only in fixtures, SC-004), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. List the CI-only gates of `.github/autop-gates.toml` under `Gates not run locally` in the PR body.

## Dependencies and delivery

- Standalone; no epic, no integration branch, no blocker. PR into `main` of `autop-dev/atc`; the merge deploys the plane through the repository's CI.
- No human task. No wire-protocol change (FR-007).
- The check a person makes after release (spec.md §Verification by a person after release) is not a task.
