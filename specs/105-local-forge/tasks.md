# Tasks: Local forge and solo profile

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic; integration branch `epic/105-local-forge` in
`autop-dev/atc`. One PR per story. No Foundational phase. Explicit
blockers: US2←US1; US3←US2; US4←US2; US5←US3, US4; US6←US5; US7←US6;
US8←US7; US9←US7; US10←US7; US11←US8, US9, US10. Tests are authored with
the change and run once the story and its self-review fixes are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, docs and tests. SQL migration lines count. Estimates against
atc `a86b129`; almost all lines are new code, so the ranges come from the
number of operations in plan.md (a read counterpart is 8–14 lines with its
SQL, a write 12–20, a git read 10–18) rather than from moved code. The
only limit is 300 per story. A story whose diff approaches it reports a
split in its PR (plan rule 8).

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/settings.py | 25–40 | profile field, parse, mixed-configuration refusal, `solo_user` |
| US1 | atc/services.py | 12–22 | profile branch; rejected test injections |
| US1 | atc/solo/__init__.py, client.py | 35–55 | six refusing methods, `ForgeUnsupported`, counters |
| US1 | atc/solo/apps.py | 30–50 | three identities, placeholder tokens |
| US1 | atc/solo/bootstrap.py, atc/app.py | 50–80 | five upserts; one lifespan call |
| | **US1 total** | **estimate 152–247 lines; limit 300** | |
| US2 | atc/github/dispatch.py | 18–28 | the decorator of plan §Dispatch |
| US2 | atc/solo/ops.py, client.py | 20–35 | registry, `call` |
| US2 | db/migrations/0027_local_forge.sql | 40–60 | three tables |
| US2 | atc/solo/repos.py | 40–65 | `register`: four inserts and validation |
| | **US2 total** | **estimate 118–188 lines; limit 300** | |
| US3 | atc/solo/issues.py | 120–180 | 13 operations of plan §Issues, shared row-to-payload helper, actor from token |
| US3 | db/migrations/0028_forge_comments.sql | 12–20 | one table |
| US3 | atc/github/issues.py, queries.py, pulls.py | 14–22 | decorator lines and import |
| | **US3 total** | **estimate 146–222 lines; limit 300** | |
| US4 | atc/solo/gitread.py | 55–85 | validation, allow-list, runner, error mapping |
| US4 | atc/solo/gitops.py | 80–125 | 7 operations; numstat and name-status parsing |
| US4 | atc/github/queries.py, refs.py, reads.py, pulls.py | 8–14 | decorator lines |
| | **US4 total** | **estimate 143–224 lines; limit 300** | |
| US5 | atc/solo/pulls.py | 130–195 | 11 operations of plan §Change requests |
| US5 | db/migrations/0029_forge_links_statuses.sql | 20–32 | two tables |
| US5 | atc/github/pulls.py, reads.py, issues.py | 11–18 | decorator lines |
| | **US5 total** | **estimate 161–245 lines; limit 300** | |
| US6 | atc/solo/reviews.py | 105–160 | 10 operations of plan §Reviews |
| US6 | db/migrations/0030_forge_reviews.sql | 12–20 | one table |
| US6 | atc/github/pulls.py, reads.py, threads.py | 10–16 | decorator lines |
| | **US6 total** | **estimate 127–196 lines; limit 300** | |
| US7 | atc/solo/events.py | 120–175 | `record`, seven payload builders, `drain` |
| US7 | db/migrations/0031_forge_events.sql | 12–20 | one table, one index |
| US7 | atc/solo/issues.py, pulls.py, reviews.py | 20–35 | `record` calls in the emitting operations |
| US7 | atc/app.py | 12–20 | the drain task under the solo profile |
| | **US7 total** | **estimate 164–250 lines; limit 300** | |
| US8 | atc/solo/heads.py | 50–80 | `observe` |
| US8 | atc/solo/client.py | 8–14 | `after_settle` |
| US8 | atc/api/runner_v1.py | 6–14 | the hook in the three settle handlers |
| | **US8 total** | **estimate 64–108 lines; limit 300** | |
| US9 | atc/app.py | 12–24 | router and loop gating |
| US9 | atc/scheduler.py | 8–18 | three skipped timers |
| US9 | atc/actions.py | 15–30 | the no-effect set and its settle |
| | **US9 total** | **estimate 35–72 lines; limit 300** | |
| US10 | atc/api/v1_solo.py | 100–150 | two routes, validation, response models |
| US10 | atc/solo/tasks.py | 50–80 | state read model, `approved_sha` |
| US10 | atc/app.py or atc/api/v1.py | 3–8 | conditional mount |
| | **US10 total** | **estimate 153–238 lines; limit 300** | |
| US11 | files of US1–US10 | 0–80 | defects the end-to-end test exposes; the test itself is excluded |
| | **US11 total** | **estimate 0–80 lines; limit 300** | |

**Gates and runtime**: `ruff format --check`, `ruff check`, `pytest -v`
(about 1.5 minutes on four workers with a database; under a minute
without, with the store tests skipped). PostgreSQL-backed tests and
coverage are CI-authoritative and run on the release PR; a job without
`ATC_TEST_DATABASE_URL` lists them under `Gates not run locally`.

## Phase 1: User Story 1 — the solo profile starts without GitHub (P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_profile.py tests/test_settings.py`.

- [ ] T101 [US1] `atc/settings.py`: `profile` and `solo_user`; refuse an unknown profile; under `solo`, raise `BoundaryViolation` naming each App, OAuth and webhook setting present. [FR-001, FR-002]
- [ ] T102 [US1] `atc/solo/client.py`: `LocalForge` and `ForgeUnsupported` per plan §Profile; count refused calls in `refused: list[str]`. [FR-003]
- [ ] T103 [US1] `atc/solo/apps.py`: `LocalApps` with per-App placeholder tokens and the attributes loop callers read. [FR-003, FR-011]
- [ ] T104 [US1] `atc/services.py`: build the local collaborators under `solo`; reject `github_transport` and `private_keys`. [FR-002]
- [ ] T105 [US1] `atc/solo/bootstrap.py` and the lifespan call in `atc/app.py`: idempotent `ensure`. [FR-011]
- [ ] T106 [US1] `tests/test_solo_profile.py` (new): `test_default_profile_is_cloud_and_builds_the_http_client` (S1), `test_solo_refuses_app_oauth_and_webhook_settings` (S2, one case per setting group, message names the variables and no value), `test_solo_services_use_local_forge_and_apps` (S3), `test_raw_request_is_refused_and_named` (S4, all six methods), `test_bootstrap_is_idempotent` (S5, database), `test_unknown_profile_is_a_setting_error`. [FR-001, FR-002, FR-003, FR-011]
- [ ] T107 [US1] Self-review against plan rules 1–2 (no cloud path changed; one switch), then atc gates. The PR states that a merge to `main` deploys code that runs only under `ATC_PROFILE=solo`. [FR-001]

## Phase 2: User Story 2 — marked functions answer from local records (P1)

**Independent test**: `.venv/bin/pytest -v tests/test_local_forge_ops.py tests/test_solo_repos.py`.

- [ ] T201 [US2] `atc/github/dispatch.py`: the `local` decorator of plan §Dispatch. [FR-004]
- [ ] T202 [US2] `atc/solo/ops.py`: `OPS` and `op(name)`; `LocalForge.call` in `atc/solo/client.py`. [FR-004]
- [ ] T203 [US2] `db/migrations/0027_local_forge.sql`: `forge_repos`, `forge_items`, `forge_labels`. [FR-005]
- [ ] T204 [US2] `atc/solo/repos.py`: `register` per plan §Dispatch; name limited to `[A-Za-z0-9_.-]{1,100}`, absolute `git_dir`. [FR-005, FR-011]
- [ ] T205 [US2] `tests/test_local_forge_ops.py` (new): `test_marked_set_equals_local_set` (S3), `test_cloud_client_request_is_unchanged` (S1, a sample decorated function through `fakegithub`), `test_local_client_reaches_the_counterpart_with_the_same_arguments` (S2, positional and keyword `client`), `test_unmarked_name_is_unsupported`. The story marks no production function; the tests decorate a test-local function and assert the empty tree state. [FR-004]
- [ ] T206 [US2] `tests/test_solo_repos.py` (new, database): `test_register_creates_a_covered_project_repository` (S4, asserts the rows the installation and project checks read), `test_register_refuses_bad_names_and_relative_paths`, `test_cloud_database_has_empty_forge_tables` (S5). [FR-005]
- [ ] T207 [US2] Self-review (`atc/github/` does not import `atc/solo/`; every statement filters by `repo_id`), then atc gates. [FR-004]

## Phase 3: User Story 3 — a local task is an issue (P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_issues.py tests/test_local_forge_ops.py`.

- [ ] T301 [US3] `db/migrations/0028_forge_comments.sql`: `forge_comments(id BIGSERIAL PK, repo_id, number, author, body, created_at)`. [FR-005]
- [ ] T302 [US3] `atc/solo/issues.py`: read operations of plan §Issues (`issues.issue`, `queries.issue`, `queries.repository_id`, the comment listing leaf, `pulls.issue_comment`, `issues.blocked_by`, `issues.hold_issue`, `issues.hold_dependencies`). [FR-006]
- [ ] T303 [US3] `atc/solo/issues.py`: write operations (`create_issue`, `add_labels` for both modules, `remove_label`, `ensure_label`, `comment`, `post_comment`, `edit_body`, `close_issue`); numbers allocated under a row lock; text redacted (plan rule 7). [FR-005, FR-006]
- [ ] T304 [US3] `atc/github/issues.py`, `queries.py`, `pulls.py`: mark those functions with `@local`. [FR-004]
- [ ] T305 [US3] `tests/test_solo_issues.py` (new, database): `test_create_then_read_has_the_fields_callers_read` (S1), `test_labels_add_remove_and_absent_removal` (S2), `test_comments_post_list_and_find_comment` (S3, through the composite `issues.find_comment`), `test_hold_check_reads_verified_no_blockers` (S4, through `implementation_hold.check`), `test_pull_number_read_as_issue_carries_the_marker` (S5, inserts a pull row directly), `test_unknown_number_is_404` (S6), `test_numbers_are_sequential_under_concurrent_creates`. [FR-005, FR-006]
- [ ] T306 [US3] Self-review (plan rules 3–4, 6–7), then atc gates. [FR-006]

## Phase 4: User Story 4 — reads from the local git directory (P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_gitread.py tests/test_solo_gitops.py`.

- [ ] T401 [US4] `atc/solo/gitread.py`: `run` with the validation, subcommand allow-list, environment, timeout and error mapping of plan §Git reads. [FR-007]
- [ ] T402 [US4] `atc/solo/gitops.py`: `queries.repo_file`, `queries.repo_bytes`, `refs.branch_sha`, `refs.branch_status`, `reads.branch_head`. [FR-006, FR-007]
- [ ] T403 [US4] `atc/solo/gitops.py`: `pulls.compare`, `pulls.commit`. [FR-006, FR-007]
- [ ] T404 [US4] `atc/github/queries.py`, `refs.py`, `reads.py`, `pulls.py`: mark those functions. [FR-004]
- [ ] T405 [US4] `tests/test_solo_gitread.py` (new): `test_refuses_dash_dotdot_nul_newline_and_colon` (S4), `test_refuses_subcommands_outside_the_list`, `test_missing_directory_is_unavailable`, `test_runs_without_user_or_system_config`. [FR-007]
- [ ] T406 [US4] `tests/test_solo_gitops.py` (new, temporary repository): `test_file_text_bytes_and_over_cap` (S1), `test_branch_head_and_missing_branch` (S2), `test_compare_merge_base_counts_status_and_files` (S3, ahead, behind, diverged, identical), `test_commit_fields`; `tests/test_solo_profile.py`: `test_cloud_profile_never_starts_git` (S5, `subprocess` patched to fail during a cloud flow test). [FR-006, FR-007]
- [ ] T407 [US4] Self-review (no shell, no user input reaches argv unvalidated), then atc gates. [FR-007]

## Phase 5: User Story 5 — a local change request is a pull request (P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_pulls.py`.

- [ ] T501 [US5] `db/migrations/0029_forge_links_statuses.sql`: `forge_links`, `forge_statuses`. [FR-005]
- [ ] T502 [US5] `atc/solo/pulls.py`: `pulls.create_pull`, `pulls.pull`, `pulls.open_by_head`, `reads.pr_for_branch`, `pulls.set_base`, `pulls.mark_ready`. [FR-005, FR-006]
- [ ] T503 [US5] `atc/solo/pulls.py`: `pulls.changed_files`, `pulls.native_links`, `pulls.add_native_link`, `issues.set_status`, `issues.status_state`. [FR-005, FR-006]
- [ ] T504 [US5] `atc/github/pulls.py`, `reads.py`, `issues.py`: mark those functions. [FR-004]
- [ ] T505 [US5] `tests/test_solo_pulls.py` (new, database and temporary repository): `test_create_draft_then_read_has_the_fields_callers_read` (S1), `test_create_refuses_a_missing_branch`, `test_changed_files_from_merge_base` (S2, added, modified, deleted, renamed), `test_lookup_by_head_branch` (S3), `test_native_link_is_idempotent` (S4), `test_mark_ready_by_node_id` (S5), `test_status_latest_per_context` (S6), `test_pre_review_builder_accepts_a_local_draft` (S7, calls `review.build_pre_review_job`). [FR-005, FR-006]
- [ ] T506 [US5] Self-review, then atc gates. [FR-006]

## Phase 6: User Story 6 — reviews and conversation (P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_reviews.py`.

- [ ] T601 [US6] `db/migrations/0030_forge_reviews.sql`: `forge_reviews`. [FR-005]
- [ ] T602 [US6] `atc/solo/reviews.py`: `pulls.post_review`, `pulls.reviews`, `pulls.review`, `pulls.review_comments`, `pulls.review_comment`, `threads.review_thread_details`. [FR-005, FR-006]
- [ ] T603 [US6] `atc/solo/reviews.py`: `reads.has_write_access`, `reads.checks_state`, `pulls.failing_checks`, `reads.pushed_only_by`. [FR-006]
- [ ] T604 [US6] `atc/github/pulls.py`, `reads.py`, `threads.py`: mark those functions. [FR-004]
- [ ] T605 [US6] `tests/test_solo_reviews.py` (new, database): `test_post_then_read_review_fields` (S1), `test_round_count_and_latest_verdict_from_local_reviews` (S2, through `review` builder helpers and `reads.latest_reviewer_feedback`), `test_conversation_comment_by_id` (S3), `test_threads_are_an_empty_valid_set` (S4, through `threads.pr_conversation`), `test_write_access_only_for_the_operator` (S5), `test_checks_do_not_hold_a_review` (S6), `test_address_review_builder_reads_local_findings` (S7, calls `pr_jobs.build_address_review_job`). [FR-005, FR-006]
- [ ] T606 [US6] Self-review, then atc gates. [FR-006]

## Phase 7: User Story 7 — local events drive intake (P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_events.py`.

- [ ] T701 [US7] `db/migrations/0031_forge_events.sql`: `forge_events` and its undelivered index. [FR-005, FR-008]
- [ ] T702 [US7] `atc/solo/events.py`: `record` and the payload builders of plan §Events, with the keys the handlers read. [FR-008]
- [ ] T703 [US7] `atc/solo/issues.py`, `pulls.py`, `reviews.py`: call `record` in the emitting operations, in the operation's transaction. [FR-008]
- [ ] T704 [US7] `atc/solo/events.py`: `drain` (per-repository order, `SKIP LOCKED`, retry, delivery id `solo-<id>`); `atc/app.py`: the drain task under `solo`. [FR-008]
- [ ] T705 [US7] `tests/test_solo_events.py` (new, database): `test_operator_task_queues_one_implement` (S1), `test_ready_queues_one_pr_review_for_the_head` (S2), `test_requested_changes_queue_one_address_review` (S3), `test_event_shares_the_change_transaction` (S4), `test_redelivery_is_a_duplicate` (S5), `test_failed_event_blocks_its_repository_and_retries` (S6), `test_two_drains_deliver_once`, `test_bot_created_issue_queues_nothing`; `tests/test_solo_profile.py`: `test_cloud_never_touches_forge_events` (S7). [FR-008]
- [ ] T706 [US7] Self-review (no intake call inside a record transaction; no event without its change), then atc gates. [FR-008]

## Phase 8: User Story 8 — a moved head is noticed at settle (P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_heads.py`.

- [ ] T801 [US8] `atc/solo/heads.py`: `observe` per plan §Head observation. [FR-009]
- [ ] T802 [US8] `atc/solo/client.py`: `after_settle`; `atc/api/runner_v1.py`: the hook after the settle transaction of complete, fail and abandon. [FR-009]
- [ ] T803 [US8] `tests/test_solo_heads.py` (new, database and temporary repository): `test_moved_head_updates_record_ledger_and_events` (S1), `test_unmoved_head_records_nothing` (S2), `test_non_mutating_job_does_not_observe`, `test_cloud_settle_calls_are_unchanged` (S4, the existing settle tests pass and the HTTP client has no `after_settle`). S3 is asserted in US10's `test_approval_lapses_when_the_head_moves`. [FR-009]
- [ ] T804 [US8] Self-review (hook runs after commit; a failing observation does not fail the settle response, it is logged and retried at the next settle), then atc gates. [FR-009]

## Phase 9: User Story 9 — only loops and actions with a local meaning (P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_runtime.py`.

- [ ] T901 [US9] `atc/app.py`: under `solo`, no webhook-recovery task and no webhook or OAuth router. [FR-010]
- [ ] T902 [US9] `atc/scheduler.py`: under `solo`, skip the sweep, retros and the runner-release poll. [FR-010]
- [ ] T903 [US9] `atc/actions.py`: `SOLO_NO_EFFECT` and its settle before the executor. [FR-010]
- [ ] T904 [US9] `tests/test_solo_runtime.py` (new): `test_solo_tick_runs_only_local_timers` (S1), `test_webhook_and_sign_in_routes_are_404` (S2), `test_no_effect_kinds_complete_and_group_continues` (S3, one action per kind), `test_label_link_ready_comment_status_escalate_run_locally` (S4, database), `test_cloud_tick_and_outbox_unchanged` (S5, the existing scheduler and actions tests pass). [FR-010]
- [ ] T905 [US9] Self-review (no skipped kind carries loop state: check each against plan §Loops and the analysis in spec Background), then atc gates. [FR-010]

## Phase 10: User Story 10 — create a task and read its state (P3)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_tasks_api.py`.

- [ ] T1001 [US10] `atc/solo/tasks.py`: the state read model and `approved_sha`. [FR-012, FR-013]
- [ ] T1002 [US10] `atc/api/v1_solo.py`: the two routes of plan §Task API with validation and the existing scope, session, CSRF and Origin dependencies. [FR-012]
- [ ] T1003 [US10] `atc/app.py` or `atc/api/v1.py`: mount under `solo` only. [FR-012]
- [ ] T1004 [US10] `tests/test_solo_tasks_api.py` (new, database): `test_create_task_stores_labels_author_and_returns_number` (S1), `test_state_has_task_change_reviews_and_approved_sha` (S2), `test_approved_only_for_reviewer_approval_of_the_current_head` (S3: human approval, stale SHA, later requested changes), `test_approval_lapses_when_the_head_moves` (US8 S3), `test_routes_are_404_in_cloud` (S4), `test_foreign_workspace_and_foreign_repo_are_404` (S5), `test_mutation_needs_csrf_and_origin`, `test_title_and_body_limits`. [FR-012, FR-013]
- [ ] T1005 [US10] Self-review against the atc code-review focus (workspace scoping, CSRF, no secret in responses), then atc gates. [FR-012]

## Phase 11: User Story 11 — the whole loop from task to approval (P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_loop.py`.

- [ ] T1101 [US11] `tests/solo_world.py` (new): a solo app on the disposable database, a temporary bare repository with a default branch and a pinned spec commit, a registered project, repository and runner, and helpers `claim`, `report`, `settle_plane` (`actions.run_due` then `events.drain` until idle). [FR-003]
- [ ] T1102 [US11] `tests/test_solo_loop.py` (new): `test_task_to_approval` walking S1–S6 with the report shapes of the existing flow tests, and asserting S7 (`LocalForge.refused == []`). [FR-003, FR-013, FR-014]
- [ ] T1103 [US11] `tests/test_solo_loop.py`: `test_pre_review_repair_requeues_pre_review` and `test_review_round_cap_stops_the_loop_with_needs_human` (the loop's two other exits, with the labels read back from local records). [FR-006]
- [ ] T1104 [US11] Fix the defects these tests expose in US1–US10 code, within the story's budget; a defect that needs more is reported in the PR as a follow-up story, not patched around in the test. [FR-006]
- [ ] T1105 [US11] Self-review, then atc gates. The PR records the list of package functions the loop reached and confirms each is marked. [FR-004, FR-014]

## Coverage

| Scenario | Test task | | Scenario | Test task |
|---|---|---|---|---|
| US1 S1–S5 | T106 | | US7 S1–S7 | T705 |
| US2 S1–S3 | T205 | | US8 S1–S2, S4 | T803 |
| US2 S4–S5 | T206 | | US8 S3 | T1004 |
| US3 S1–S6 | T305 | | US9 S1–S5 | T904 |
| US4 S1–S3, S5 | T406 | | US10 S1–S5 | T1004 |
| US4 S4 | T405 | | US11 S1–S7 | T1102 |
| US5 S1–S7 | T505 | | Edge cases | T106, T305, T405, T705, T1103 |
| US6 S1–S7 | T605 | | FR-014 | T1102, T1105 |
