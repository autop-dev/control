# Tasks: Solo on GitHub as the user

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic; integration branch `epic/107-solo-github` in
`autop-dev/atc` and `autop-dev/runner`. One PR per story. No Foundational
phase. Blockers: US2←US1; US3←US2; US4←US3; US5←US4; US6←US4; US7←US1;
US8←US4, US7; US9←US7; US10←US9; US11←US5, US6, US8. The wire names of
plan §Wire let the two repositories proceed in parallel. Tests are
authored with the change and run once the story and its self-review fixes
are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, docs and tests. Estimates against atc `735b4d4` and runner
`0d9a59f`. The only limit is 300 per story; a story whose diff approaches
it reports a split in its PR (plan rule 9).

| Story | Repo · file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc · db/migrations/0033_forge_mirror.sql | 25–40 | two columns, two tables, checks |
| US1 | atc · solo/setup.py | 30–50 | option, parser, validation, conflict |
| US1 | atc · solo/repos.py, solo/pulls.py | 12–25 | store the record; `merged` from the row |
| US1 | atc · solo/tasks.py | 15–30 | `github` member |
| | **US1 total** | **estimate 82–145 lines; limit 300** | |
| US2 | atc · solo/github_user.py | 40–65 | `gh` call, errors, client factory |
| US2 | atc · solo/gitpush.py | 70–115 | validation, argv, environment, result mapping |
| | **US2 total** | **estimate 110–180 lines; limit 300** | |
| US3 | atc · solo/mirror.py | 95–150 | `request`, lock, `advance` for `requested`, approval comment |
| US3 | atc · solo/mirror_text.py | 20–35 | `outgoing`, `marker` |
| US3 | atc · solo/setup.py | 30–50 | `publish` subcommand |
| | **US3 total** | **estimate 145–235 lines; limit 300** | |
| US4 | atc · app.py | 18–30 | loop and its start under solo |
| US4 | atc · solo/mirror.py | 95–150 | `sweep`, state observation, divergence, re-push, problems |
| US4 | atc · solo/pulls.py, solo/issues.py | 25–45 | local close of a change with its event |
| | **US4 total** | **estimate 138–225 lines; limit 300** | |
| US5 | atc · solo/mirror.py | 45–80 | select, post, record, marker check |
| | **US5 total** | **estimate 45–80 lines; limit 300** | |
| US6 | atc · solo/mirror.py or solo/mirror_in.py | 110–175 | listing, filters, folding, import |
| US6 | atc · solo/mirror_text.py | 20–35 | feedback text, bounds |
| | **US6 total** | **estimate 130–210 lines; limit 300** | |
| US7 | atc · protocol.py | 4–8 | constant, maximum |
| US7 | atc · api/runner_v1.py, store/leases.py | 15–30 | `github_repo` in the solo offer and envelope |
| US7 | atc · flows/pr_jobs.py | 20–40 | `github_pr`, minimum protocol |
| | **US7 total** | **estimate 39–78 lines; limit 300** | |
| US8 | atc · solo/mirror.py | 50–85 | check read, store, event |
| US8 | atc · solo/reviews.py | 20–35 | two operations answer from the mirror |
| US8 | atc · solo/events.py, solo/tasks.py | 15–30 | `workflow_run` payload; `checks` in state |
| | **US8 total** | **estimate 85–150 lines; limit 300** | |
| US9 | runner · protocol.py | 4–8 | constant, maximum |
| US9 | runner · credentials/gh_wrapper.py | 70–115 | mode, allowlist, repository pin, exec |
| US9 | runner · credentials/env.py, broker.py | 30–50 | shim choice, mode answer |
| US9 | runner · executor/runtime.py, external.py | 15–30 | tool rules |
| | **US9 total** | **estimate 119–203 lines; limit 300** | |
| US10 | runner · executor/fixes.py | 60–110 | solo goal text and selection |
| US10 | runner · credentials/broker.py | 3–8 | kind joins the pin |
| US10 | runner · forge/solo.py | 0–50 | only if a call of the path lacks a solo answer |
| US10 | runner · `__init__.py` | 1–2 | version |
| | **US10 total** | **estimate 64–170 lines; limit 300** | |
| US11 | atc · files of US1–US8 | 0–80 | defects the test exposes; the test is excluded |
| | **US11 total** | **estimate 0–80 lines; limit 300** | |

SQL and prompt text lines are counted as production lines.

**Gates and runtime**: atc `ruff format --check`, `ruff check`,
`pytest -v` (about 1.5 minutes with a database), the Compose config check.
runner ruff, `bash -n`, `shellcheck -S warning`, `pytest -v` (runtime
unknown here; the previous epic's stories completed inside the job
deadline). PostgreSQL-backed atc tests are CI-authoritative; a job without
a test database lists them under `Gates not run locally`. No test talks
to the real GitHub.

## Phase 1: US1 — record the real repository (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_github_record.py tests/test_solo_setup.py`.

- [ ] T101 [US1] `db/migrations/0033_forge_mirror.sql` per plan §Data. [FR-002]
- [ ] T102 [US1] `atc/solo/setup.py` and `atc/solo/repos.py`: `init --github NAME=owner/name`, validation, storage, the conflict rule. [FR-002]
- [ ] T103 [US1] `atc/solo/pulls.py`: `merged` from the row. `atc/solo/tasks.py`: the `github` member. [FR-002]
- [ ] T104 [US1] `tests/test_solo_github_record.py` (new, database): `test_init_records_the_github_repository_and_is_idempotent` (S1), `test_init_without_the_option_changes_nothing` (S2), `test_bad_values_are_named_and_write_nothing` (S3), `test_changing_the_repository_of_an_open_mirror_is_a_conflict` (S4), `test_state_has_the_github_member` (S5). [FR-002]
- [ ] T105 [US1] Self-review (plan rules 1, 2), then atc gates. The PR states that the merge to `main` runs a migration on the cloud database that adds unused tables and two columns. [FR-001]

## Phase 2: US2 — act on GitHub as the person (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_github_access.py`.

- [ ] T201 [US2] `atc/solo/github_user.py`: `token`, `client`. [FR-003]
- [ ] T202 [US2] `atc/solo/gitpush.py`: `push` per plan §US2. [FR-004]
- [ ] T203 [US2] `tests/test_solo_github_access.py` (new; fake `gh` on a temporary PATH, bare repositories): `test_token_is_returned_and_appears_nowhere_else` (S1, canary in logs, exception text and child argv), `test_missing_or_logged_out_gh_is_one_plain_failure` (S2), `test_push_moves_exactly_the_commit` (S3), `test_default_branch_foreign_url_and_non_fast_forward_are_refused` (S4), `test_hooks_and_directory_configuration_do_not_apply` (S5), `test_cloud_services_build_is_unchanged` (S6). [FR-003, FR-004]
- [ ] T204 [US2] Self-review (plan rule 3; no stderr passed through), then atc gates. [FR-003]

## Phase 3: US3 — publish (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_publish.py`.

- [ ] T301 [US3] `atc/solo/mirror_text.py`: `outgoing`, `marker`. [FR-007]
- [ ] T302 [US3] `atc/solo/mirror.py`: `request`, the mirror lock, `advance` for a `requested` mirror, the approval comment. [FR-004, FR-005, FR-006, FR-008]
- [ ] T303 [US3] `atc/solo/setup.py`: `publish`. [FR-005]
- [ ] T304 [US3] `tests/test_solo_publish.py` (new, database, fake GitHub, bare remote): `test_publish_pushes_the_approved_head_and_opens_a_ready_pull_request` (S1), `test_unapproved_or_stale_approval_is_refused_and_pushes_nothing` (S2), `test_no_record_or_no_push_permission_is_refused_before_the_push` (S3), `test_second_publish_prints_the_same_url` (S4), `test_interrupted_publish_ends_with_one_pull_request` (S5), `test_local_numbers_and_closing_keywords_do_not_reach_github` (S6), `test_pushed_head_gets_one_approval_comment` (S7), `test_every_request_names_the_recorded_repository`. [FR-004–FR-008]
- [ ] T305 [US3] Self-review (plan rules 3, 5, 7), then atc gates. [FR-005]

## Phase 4: US4 — the loop (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_mirror_loop.py`.

- [ ] T401 [US4] `atc/app.py`: `_run_solo_mirror` under solo only. `atc/solo/mirror.py`: `sweep` with one error boundary per mirror. [FR-009]
- [ ] T402 [US4] `advance` for an `open` mirror: merged and closed, with the local close and its event. [FR-009]
- [ ] T403 [US4] `advance`: divergence, and the push of a newly approved head with its approval comment. [FR-004, FR-009]
- [ ] T404 [US4] Problem vocabulary and retry on the next pass. [FR-009]
- [ ] T405 [US4] `tests/test_solo_mirror_loop.py` (new, database, fake GitHub): `test_merge_closes_the_change_and_the_task` (S1, and `forge.refused` stays empty), `test_close_without_merge_keeps_the_task_open` (S2), `test_newly_approved_head_is_pushed_with_one_comment` (S3), `test_unapproved_head_is_not_pushed` (S4), `test_foreign_head_sets_diverged_and_stops_pushing` (S5), `test_outage_and_missing_login_record_a_problem_and_retry` (S6), `test_command_and_loop_do_not_act_twice` (S7), `test_cloud_app_has_no_mirror_loop` (S8). [FR-009]
- [ ] T406 [US4] Self-review (lock order against `heads.observe` and `events.record`; no network call inside a database transaction that holds row locks), then atc gates. [FR-009]

## Phase 5: US5 — replies out (atc, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_mirror_replies.py`.

- [ ] T501 [US5] `atc/solo/mirror.py`: post unsent coder comments with the marker, then record. [FR-008]
- [ ] T502 [US5] `tests/test_solo_mirror_replies.py` (new): `test_coder_comment_is_posted_once` (S1), `test_crash_after_posting_does_not_duplicate` (S2), `test_reviewer_plane_and_imported_comments_stay_local` (S3), `test_reply_names_local_numbers_as_local_tasks` (S4). [FR-007, FR-008]
- [ ] T503 [US5] Self-review, then atc gates. [FR-008]

## Phase 6: US6 — feedback in (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_mirror_feedback.py`.

- [ ] T601 [US6] Listing of comments, reviews and inline comments; the filters of plan §US6; recording of seen ids. [FR-010]
- [ ] T602 [US6] `mirror_text`: the feedback text with folded inline comments, bounded. [FR-010]
- [ ] T603 [US6] Import through the local comment operation as the solo user. [FR-010]
- [ ] T604 [US6] `tests/test_solo_mirror_feedback.py` (new): `test_comment_becomes_local_feedback_and_queues_a_revision` (S1, through the real intake), `test_review_with_inline_comments_is_one_local_comment` (S2), `test_nothing_is_imported_twice` (S3), `test_own_bot_and_no_write_access_are_skipped` (S4), `test_empty_approval_is_skipped` (S5), `test_feedback_is_bounded_and_redacted` (S6). [FR-010]
- [ ] T605 [US6] Self-review (plan rule 6; logins and ids validated), then atc gates. [FR-010]

## Phase 7: US7 — the wire (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_github_wire.py tests/test_protocol.py`.

- [ ] T701 [US7] `atc/protocol.py`: maximum 40, `SOLO_GITHUB`, version comment. [FR-015]
- [ ] T702 [US7] Envelope `repo.github_repo` under solo. [FR-012]
- [ ] T703 [US7] `atc/flows/pr_jobs.py`: `github_pr`; minimum protocol of a solo `ci_fix`. [FR-012]
- [ ] T704 [US7] `tests/test_solo_github_wire.py` (new, database): `test_cloud_register_and_claim_are_unchanged` (S1), `test_solo_claim_names_the_github_repository_when_recorded` (S2), `test_mirrored_revision_and_repair_packets_name_the_pull_request` (S3), `test_runner_below_40_is_not_offered_a_solo_ci_fix` (S4). [FR-001, FR-012, FR-015]
- [ ] T705 [US7] Self-review, then atc gates. The PR states that the merge to `main` raises the cloud plane's protocol maximum. [FR-001]

## Phase 8: US8 — checks (atc, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_mirror_checks.py`.

- [ ] T801 [US8] `advance`: read and store the check state of the pushed head; evidence and the `workflow_run` event once per head. [FR-011]
- [ ] T802 [US8] `atc/solo/reviews.py`: `checks_state` and `failing_checks` answer from the mirror for its SHA. `state` shows `checks`. [FR-011]
- [ ] T803 [US8] `tests/test_solo_mirror_checks.py` (new): `test_failing_check_queues_one_ci_fix_with_evidence` (S1, through the real intake and `build_ci_fix_job`), `test_same_failure_is_reported_once_per_head` (S2), `test_pending_and_green_queue_nothing` (S3), `test_newer_local_head_reads_empty` (S4), `test_repository_without_a_mirror_answers_as_before` (S5). [FR-011]
- [ ] T804 [US8] Self-review, then atc gates. [FR-011]

## Phase 9: US9 — read-only `gh` (runner, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_gh_read.py tests/test_solo_agent_fences.py`.

- [ ] T901 [US9] `autop_runner/protocol.py`: maximum 40, `SOLO_GITHUB`. [FR-015]
- [ ] T902 [US9] `credentials/env.py` and `credentials/broker.py`: shim choice and the `solo-read` answer. [FR-013]
- [ ] T903 [US9] `credentials/gh_wrapper.py`: the `solo-read` mode. [FR-013]
- [ ] T904 [US9] `executor/runtime.py`, `executor/external.py`: tool rules. [FR-013]
- [ ] T905 [US9] `tests/test_solo_gh_read.py` (new, recording `gh`): `test_read_commands_run_the_real_gh_pinned_and_without_a_token` (S1), `test_mutations_other_repositories_and_account_wide_reads_are_refused` (S2, one case per refused class), `test_mode_holds_when_the_environment_is_changed`, `test_job_without_a_github_repository_refuses_gh` (S3), `test_cloud_shims_are_unchanged` (S4), `test_runner_works_against_protocol_39_and_cloud` (S5). [FR-001, FR-013]
- [ ] T906 [US9] Self-review (the allowlist is closed; no path lets a flag select another repository or host), then runner gates. [FR-013]

## Phase 10: US10 — solo `ci_fix` (runner, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_ci_fix.py`.

- [ ] T1001 [US10] `credentials/broker.py`: `ci_fix` in the pinned kinds. [FR-014]
- [ ] T1002 [US10] `executor/fixes.py`: the solo goal text and its selection. [FR-014]
- [ ] T1003 [US10] Any missing solo answer on the `ci_fix` path in `forge/solo.py`. Runner version bump. [FR-014]
- [ ] T1004 [US10] `tests/test_solo_ci_fix.py` (new, real worker, scripted agent, fake plane, bare repository): `test_prompt_has_the_checks_and_reads_but_no_github_write` (S1), `test_pushed_fix_reports_pushed` (S2), `test_other_ref_or_network_push_is_refused` (S3), `test_non_code_verdict_is_reported` (S4), `test_cloud_prompt_is_byte_identical` (S5, golden), `test_no_gh_process_is_started_by_runner_code`. [FR-001, FR-014]
- [ ] T1005 [US10] Self-review, then runner gates. The PR states that the release publishes a runner version. [FR-001]

## Phase 11: US11 — approval to merge (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_github_seam.py`.

- [ ] T1101 [US11] `tests/test_solo_github_seam.py` (new): fixtures per plan §US11 (stateful fake GitHub, bare remote, fake `gh`). [FR-001]
- [ ] T1102 [US11] `test_feedback_round_ends_with_the_second_head_on_the_remote` (S1), `test_check_failure_round_ends_with_the_third_head_on_the_remote` (S2), `test_merge_closes_the_task` (S3), `test_requests_name_one_repository_force_nothing_and_keep_the_token_in_the_header` (S4). [FR-003, FR-004, FR-009–FR-011]
- [ ] T1103 [US11] Fix defects the test exposes in US1–US8 code within the budget. [FR-009]
- [ ] T1104 [US11] Self-review, then atc gates. [FR-001]

## Coverage

| Scenario | Test task | | Scenario | Test task |
|---|---|---|---|---|
| US1 S1–S5 | T104 | | US7 S1–S4 | T704 |
| US2 S1–S6 | T203 | | US8 S1–S5 | T803 |
| US3 S1–S7 | T304 | | US9 S1–S5 | T905 |
| US4 S1–S8 | T405 | | US10 S1–S5 | T1004 |
| US5 S1–S4 | T502 | | US11 S1–S4 | T1102 |
| US6 S1–S6 | T604 | | FR-015 | T704, T905 |
