# Tasks: A single-story repository is direct even when its story blocks a sibling

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic in `autop-dev/atc`; US1–US3 in `autop-dev/atc` (PRs into `epic/098-direct-blocking-story`), US4 in `autop-dev/runner` and US5 in `autop-dev/skills` (direct: PR into `main`, held for the epic's release). `Release order: runner → atc → skills`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to each story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `46a3d14`, runner `2ab892f`, skills `c8197b7`. The only limit is 300 per story.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/release_ready.py (new) | 55–95 | four functions per plan 1.3, modelled on `epic_release_hold.sweep_holds` (27 lines) and `deploy_gate.direct_candidates` (40 lines) |
| US1 | atc/flows/boardrules.py | 10–20 | one constant; `open_blockers` (:346) and `rule_unblock` (:396) gain a keyword and a condition; replaced lines count both sides |
| US1 | atc/flows/boardsnap.py | 8–16 | `ref_details` (:231) third return value from labels it already fetches |
| US1 | atc/flows/sweep.py | 6–12 | unpack, two keywords, one call |
| US2 | atc/flows/implementation_hold.py | 16–30 | `_ready` helper and two three-way branches in `reason` (:40-63) |
| US2 | atc/protocol.py | 3–5 | maximum (both sides of the replacement) and one constant |
| US2 | atc/flows/implement.py | 12–24 | one guarded read and one `max(...)` in `build_job` (:557-580) |
| US3 | atc/flows/epic_routing.py | 34–44 | deletion of the sibling loop (:228-268) and orphaned imports |
| US3 | atc/flows/sweep.py | 8–12 | deletion of one branch of `_epic_base_explanation` (:634-642) |
| US3 | atc/flows/authoring_filing.py | 6–12 | `direct_repos` (:128-146) loses its `all(...)` |
| US4 | autop_runner/executor/implementation_hold.py | 16–30 | mirror of US2's hold change |
| US4 | autop_runner/protocol.py | 3–5 | as US2 |
| US4 | autop_runner/issues.py | 1–2 | one `LABELS` row |
| US4 | autop_runner/executor/authoring_prompt.py | 8–16 | prompt text is production code; one bullet replaced |
| US5 | skills/autop-add-issue/SKILL.md | 0 | Markdown documentation; about 20 changed prose lines, excluded |

Totals (estimate; limit 300): US1 79–143 · US2 31–59 · US3 48–68 · US4 28–53 · US5 0.

Excluded test work: US1 ≈ 220 lines, US2 ≈ 140, US3 ≈ 90 (mostly replaced tests), US4 ≈ 120, US5 none.

Gates and runtime: atc `ruff format --check .`, `ruff check .` (seconds), `.venv/bin/pytest -v` (runtime not recorded for this commit; database cases run in CI shards, runtime unknown), Compose config check (CI). runner: ruff, `bash -n` and `shellcheck -S warning` on hooks, `.venv/bin/pytest -v` (runtime unknown). skills: the repository's Python validation (seconds). One full local run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: spec.md A1–A4. `ref_details` has one caller (the sweep). `_unlabel` takes `payload["label"]` and `_label` takes `payload["labels"]` (atc/actions.py :343-380).

## Phase 1: User Story 1 — Label and sweep (P1, atc)

**Goal**: an approved direct story gets `release-ready`; the sweep stops treating it as an open blocker of stories.
**Independent test**: `.venv/bin/pytest -v tests/test_release_ready.py tests/test_boardrules.py tests/test_sweep.py`.

- [ ] T101 [US1] `atc/flows/boardrules.py`: `READY_LABEL`; `ready` keyword on `open_blockers` (stories only) and `rule_unblock` per plan 1.1. [FR-002, FR-003, FR-005]
- [ ] T102 [US1] `atc/flows/boardsnap.py`: `ref_details` returns the open-and-labelled refs per plan 1.2. [FR-002, FR-003]
- [ ] T103 [US1] `atc/flows/release_ready.py`: `candidates`, `approved`, `stale`, `sweep_labels` per plan 1.3. [FR-001, FR-003, FR-004]
- [ ] T104 [US1] `atc/flows/sweep.py`: wire `ready` and call `sweep_labels` per plan 1.4. [FR-001, FR-002, FR-004]
- [ ] T105 [US1] `tests/test_release_ready.py` (no database for the pure functions): `test_approved_direct_story_is_a_candidate_and_approved` (S1), `test_old_head_change_request_draft_epic_base_non_direct_or_human_task_is_not_labelled` (S2, parametrised), `test_labelled_story_is_not_a_candidate` (S3), `test_story_without_open_pr_is_stale_only_with_a_complete_pr_list` (S8).
- [ ] T106 [US1] `tests/test_boardrules.py`: `test_ready_blocker_does_not_block_todo` (S5), `test_ready_blocker_unblocks_blocked_card` (S6), `test_unlabelled_or_unknown_blocker_stays_open` (S7), `test_ready_blocker_of_an_epic_still_defers_finalize` (S9).
- [ ] T107 [US1] `tests/test_sweep.py` (database): `test_sweep_labels_approved_direct_story_once` (S1, S3: one `label` action, none on the second sweep with the label present), `test_sweep_skips_label_when_detail_unreadable` (S4), `test_sweep_picks_sibling_of_release_ready_blocker` (S5, S6, SC-002), `test_sweep_clears_label_without_open_pr` (S8), `test_deploy_gate_counts_ready_blocker_of_epic_as_open` (S9).
- [ ] T108 [US1] After implementation and self-review (label actions carry the project's workspace and repository ids; `states` is not altered; an epic card never receives `ready`; no detail read for labelled stories), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. List CI-only gates under `Gates not run locally` in the PR body.

## Phase 2: User Story 2 — Plane hold and protocol gate (P1, atc)

**Goal**: the plane's hold accepts a `release-ready` blocker; the dependent job requires protocol 35.
**Independent test**: `.venv/bin/pytest -v tests/test_implementation_hold.py tests/test_runner_protocol.py` plus the implement-build module.

- [ ] T201 [US2] `atc/flows/implementation_hold.py`: `_ready` and the three-way outcome in both loops of `reason` per plan 2.1. [FR-006, FR-007]
- [ ] T202 [US2] `atc/protocol.py`: maximum 35, history line, `READY_BLOCKER` per plan 2.2. [FR-009]
- [ ] T203 [US2] `atc/flows/implement.py`: gate a fresh implement build per plan 2.3. [FR-008]
- [ ] T204 [US2] `tests/test_implementation_hold.py`: `test_ready_native_dependency_is_not_a_hold` (S1), `test_ready_body_reference_is_not_a_hold` (S2), `test_unlabelled_open_dependency_still_holds` (S3), `test_open_dependency_with_unreadable_labels_is_unverified` (S4), `test_hold_label_on_the_worked_issue_precedes_a_ready_blocker` (S5).
- [ ] T205 [US2] The implement-build test module that asserts `min_protocol` (locate with `grep -l min_protocol tests/`): `test_ready_blocker_gates_the_job_to_protocol_35` (S6), `test_job_without_open_blockers_keeps_its_protocol` (S7), `test_unreadable_blockers_gate_the_job_to_protocol_35` (S8).
- [ ] T206 [US2] `tests/test_runner_protocol.py`: `test_protocol_maximum_is_35_and_minimum_unchanged` (S9), `test_claim_below_35_is_not_offered_a_ready_blocker_job` (S9, SC-004).
- [ ] T207 [US2] After implementation and self-review (no new packet field; closed dependencies never inspected for labels; no refusal added at build; recover and follow-up builders untouched), run the atc gates as in T108.

## Phase 3: User Story 3 — Routing and filing (P2, atc; blocked by US1 and US2)

**Goal**: a single story that blocks a sibling in another repository is direct at dispatch and in console filing.
**Independent test**: `.venv/bin/pytest -v tests/test_epic_direct_routing.py tests/test_authoring_filing.py tests/test_sweep.py`.

- [ ] T301 [US3] `atc/flows/epic_routing.py`: delete the sibling loop per plan 3.1. [FR-010, FR-011]
- [ ] T302 [US3] `atc/flows/sweep.py`: delete the explanation branch per plan 3.2. [FR-010]
- [ ] T303 [US3] `atc/flows/authoring_filing.py`: `direct_repos` without the blocker condition per plan 3.3. [FR-012]
- [ ] T304 [US3] `tests/test_epic_direct_routing.py`: replace the test of the removed refusal with `test_direct_story_that_blocks_a_sibling_routes_to_the_default_branch` (S1: asserts no sibling blocker read is made); keep `mirror`, `both lines`, `branch present` and `second story` tests unchanged and add `test_other_direct_refusals_are_unchanged` only if one of them is missing (S2).
- [ ] T305 [US3] `tests/test_authoring_filing.py`: `test_blocking_single_story_repositories_are_all_direct` (S3), `test_single_story_blocking_a_multi_story_repository_is_direct` (S4); replace the test of spec 074 US4 scenario 2.
- [ ] T306 [US3] `tests/test_sweep.py`: `test_removed_refusal_text_gets_the_generic_explanation` (S5).
- [ ] T307 [US3] After implementation and self-review (the second-story escalation and sub-issue read remain; merge guard untouched; no orphaned import), run the atc gates as in T108.

## Phase 4: User Story 4 — Runner (P2, runner)

**Goal**: the runner's hold accepts the label, speaks protocol 35, creates the label and teaches the rule.
**Independent test**: `.venv/bin/pytest -v tests/test_implementation_hold.py tests/test_authoring_prompt.py` plus the protocol and labels modules.

- [ ] T401 [US4] `autop_runner/executor/implementation_hold.py`: mirror plan 2.1 per plan 4.1. [FR-013]
- [ ] T402 [US4] `autop_runner/protocol.py`: maximum 35, history line, `READY_BLOCKER` per plan 4.2. [FR-014]
- [ ] T403 [US4] `autop_runner/issues.py`: the `release-ready` row in `LABELS` per plan 4.3. [FR-015]
- [ ] T404 [US4] `autop_runner/executor/authoring_prompt.py`: the Structure bullet per plan 4.4. [FR-016]
- [ ] T405 [US4] `tests/test_implementation_hold.py`: `test_ready_native_dependency_is_not_a_hold` (S1), `test_ready_same_repository_body_reference_is_not_a_hold` (S2), `test_unlabelled_or_unreadable_labels_dependency_still_withholds` (S3, parametrised).
- [ ] T406 [US4] `tests/test_protocol.py`, `tests/test_issues.py`, `tests/test_authoring_prompt.py`: `test_protocol_maximum_is_35_and_negotiates_34_with_an_older_plane` (S4), `test_labels_include_release_ready` (S5), `test_prompt_teaches_single_story_direct_and_release_ready` (S6: contains the rule, lacks "blocks no story").
- [ ] T407 [US4] After implementation and self-review (the two hold modules' policy comments agree; unreadable sibling-repository references still left to the plane; plan 4.6 on the version), run the runner gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` and `shellcheck -S warning` on changed scripts (none expected), `.venv/bin/pytest -v`.

## Phase 5: User Story 5 — Skill (P3, skills)

**Goal**: the skill states the same rule as the plane and the prompt.
**Independent test**: the repository's validation command and a search for "blocks no story" under `skills/`.

- [ ] T501 [US5] `skills/autop-add-issue/SKILL.md`: both rule statements and the `release-ready` bullet per plan 5.1. [FR-017]
- [ ] T502 [US5] Search `skills/` for "blocks no story" and fix every remaining occurrence (S3); read the changed `SKILL.md` in full; run the validation named in the repository's `AGENTS.md` with observable output (S3).

## Dependencies and delivery

- No Foundational phase. US3 is blocked by US1 and US2. US1, US2, US4, US5 are unblocked; ATC runs one sub-issue of an epic at a time.
- atc: integration repository, branch `epic/098-direct-blocking-story` cut from `main`. runner, skills: direct, PR into `main`, held for the release set.
- No human task. Wire protocol range rises to 35 in atc (US2) and runner (US4).
- The check a person makes after release (spec.md) is not a task.
