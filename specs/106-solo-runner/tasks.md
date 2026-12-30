# Tasks: Solo runner profile

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic; integration branch `epic/106-solo-runner` in
`autop-dev/atc` and `autop-dev/runner`. One PR per story. No Foundational
phase. Blockers: US2←US1; US3←US2; US4←US1; US5←US4; US7←US6; US8←US6;
US9←US8; US10←US8; US11←US9, US10; US12←US9, US10; US13←US3, US5, US7,
US11, US12. The wire names of plan §Wire let the two repositories proceed
in parallel. Tests are authored with the change and run once the story and
its self-review fixes are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, docs and tests. Estimates against atc `3c30009` and runner
`cd8f9f7`. The only limit is 300 per story; a story whose diff approaches
it reports a split in its PR (plan rule 7).

| Story | Repo · file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc · protocol.py | 4–8 | constant, max |
| US1 | atc · api/runner_v1.py | 25–45 | `profile` in register; `git_dir` and identity refusal in `_packet` |
| US1 | atc · store/leases.py | 8–18 | solo offer floor |
| | **US1 total** | **estimate 37–71 lines; limit 300** | |
| US2 | atc · api/runner_forge.py, app.py | 45–70 | route, body model, error mapping, mount |
| US2 | atc · solo/runner_ops.py | 45–75 | four reads with validation |
| US2 | atc · solo/pulls.py | 12–22 | by-head query |
| | **US2 total** | **estimate 102–167 lines; limit 300** | |
| US3 | atc · solo/runner_ops.py | 60–100 | two writes, scope rules, 409 |
| US3 | atc · api/runner_forge.py | 20–35 | epoch check, kind check, audit |
| | **US3 total** | **estimate 80–135 lines; limit 300** | |
| US4 | atc · solo/setup.py | 120–180 | argument parsing, init, idempotency, token |
| US4 | atc · solo/repos.py | 25–40 | `register_control` |
| | **US4 total** | **estimate 145–220 lines; limit 300** | |
| US5 | atc · solo/setup.py | 35–60 | two subcommands |
| US5 | atc · solo/tasks.py, api/v1_solo.py | 20–40 | shared `create`; moved lines count twice |
| | **US5 total** | **estimate 55–100 lines; limit 300** | |
| US6 | runner · executor/settings.py | 10–18 | field and parse |
| US6 | runner · protocol.py | 4–8 | constant, max |
| US6 | runner · client.py, cli.py | 20–35 | profile comparison and stop |
| US6 | runner · gitenv.py | 15–28 | transport switch |
| US6 | runner · credentials/env.py | 8–16 | `AUTOP_FORGE_GIT_DIR`, scrub |
| | **US6 total** | **estimate 57–105 lines; limit 300** | |
| US7 | runner · executor/prepare.py | 20–35 | URL, marker |
| US7 | runner · config.py | 15–30 | name from marker |
| US7 | runner · executor/flowkit.py | 15–25 | origin check |
| US7 | runner · executor/review_checkout.py, forge/host.py | 25–45 | branch fetch |
| | **US7 total** | **estimate 75–135 lines; limit 300** | |
| US8 | runner · forge/dispatch.py | 20–32 | decorator, result type |
| US8 | runner · forge/calls.py | 20–24 | decorator lines and import |
| US8 | runner · forge/solo.py | 60–95 | registry, `plane`, three git answers, unavailable list |
| US8 | runner · credentials/broker.py | 25–45 | `forge` request, peer rule |
| US8 | runner · client.py | 10–18 | `forge` method |
| | **US8 total** | **estimate 135–214 lines; limit 300** | |
| US9 | runner · forge/solo.py | 140–215 | 14 operations of plan §US9, live-head helper |
| | **US9 total** | **estimate 140–215 lines; limit 300** | |
| US10 | runner · forge/solo.py | 25–40 | two writes |
| US10 | runner · credentials/gh_refuse.py, env.py | 25–45 | refusing shim, no helper |
| US10 | runner · executor/routing.py, settings.py | 10–20 | tool lists |
| US10 | runner · credentials/push_refs.py, executor brokers | 30–55 | path pin, four broker sites |
| | **US10 total** | **estimate 90–160 lines; limit 300** | |
| US11 | runner · executor/prompts.py, implement.py | 90–150 | solo contract text and selection |
| US11 | runner · executor/implement_publish.py, publication.py | 30–55 | description file |
| US11 | runner · executor/implement_recovery.py | 10–20 | resume prompt |
| | **US11 total** | **estimate 130–225 lines; limit 300** | |
| US12 | runner · executor/review_task.py, review_completion.py, pre_review_outcome.py | 70–120 | solo prompt text |
| US12 | runner · executor/address_review.py, pre_review.py | 35–60 | reply-file posting, embedded conversation |
| US12 | runner · executor/review.py, review_diff.py | 15–30 | reviewer wording |
| US12 | runner · `__init__.py` | 1–2 | version |
| | **US12 total** | **estimate 121–212 lines; limit 300** | |
| US13 | atc · files of US1–US5 | 0–80 | defects the test exposes; the test is excluded |
| | **US13 total** | **estimate 0–80 lines; limit 300** | |

Prompt text lines are counted as production lines.

**Gates and runtime**: atc `ruff format --check`, `ruff check`,
`pytest -v` (about 1.5 minutes with a database). runner ruff, `bash -n`,
`shellcheck -S warning`, `pytest -v` (runtime unknown here; the previous
epic's stories completed inside the job deadline). PostgreSQL-backed atc
tests are CI-authoritative; a job without a test database lists them under
`Gates not run locally`.

## Phase 1: US1 — the plane tells the runner what it is (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_runner_wire.py tests/test_protocol.py`.

- [ ] T101 [US1] `atc/protocol.py`: `PROTOCOL_MAX = 39`, `SOLO_RUNNER`, version comment. [FR-013]
- [ ] T102 [US1] `atc/api/runner_v1.py`: `profile` in the register reply and `repo.git_dir` in the envelope, under solo only. [FR-002]
- [ ] T103 [US1] `atc/store/leases.py`: solo offer floor at `SOLO_RUNNER`. [FR-002]
- [ ] T104 [US1] Envelope: no job for a solo project without a configured identity, with the recorded reason. [FR-003]
- [ ] T105 [US1] `tests/test_solo_runner_wire.py` (new, database): `test_cloud_register_and_claim_are_unchanged` (S1, key sets and values against the pre-change fixture), `test_solo_register_names_the_profile` (S2), `test_solo_claim_names_the_git_dir_also_for_prepare_repo` (S3), `test_older_runner_is_offered_nothing` (S4), `test_project_without_identity_gets_no_job_and_never_the_bot` (S5). [FR-001, FR-002, FR-003]
- [ ] T106 [US1] Self-review (plan rules 1–3), then atc gates. The PR states that the merge to `main` raises the cloud plane's protocol maximum. [FR-001]

## Phase 2: US2 — forge reads (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_runner_forge.py`.

- [ ] T201 [US2] `atc/api/runner_forge.py`: the route of plan §Wire with lease binding and error mapping; mounted under solo only. [FR-004]
- [ ] T202 [US2] `atc/solo/runner_ops.py`: `issue`, `issue_comments`, `pull`, `pulls_by_head`; the by-head query in `atc/solo/pulls.py`. [FR-004]
- [ ] T203 [US2] `tests/test_solo_runner_forge.py` (new, database): `test_reads_return_the_package_fields` (S1, one case per operation), `test_unknown_number_is_404` (S2), `test_stale_attempt_epoch_and_foreign_job_are_refused` (S3), `test_unknown_op_and_bad_args_are_422` (S4), `test_route_is_404_in_cloud` (S5), `test_reads_are_scoped_to_the_job_repository`. [FR-004]
- [ ] T204 [US2] Self-review (workspace and repository scoping; no path or credential in an error), then atc gates. [FR-004]

## Phase 3: US3 — forge writes (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_runner_forge.py`.

- [ ] T301 [US3] `atc/solo/runner_ops.py`: `open_pull` with the branch from the packet, draft, labels, and the 409 answer. [FR-005]
- [ ] T302 [US3] `atc/solo/runner_ops.py`: `comment` with the scope rule. [FR-005]
- [ ] T303 [US3] `atc/api/runner_forge.py`: kind and current-epoch checks before any write; one audit event per write. [FR-005]
- [ ] T304 [US3] `tests/test_solo_runner_forge.py`: `test_implement_opens_a_draft_for_its_branch` (S1), `test_second_open_is_409_with_the_number` (S2), `test_comment_on_own_task_and_change_request` (S3), `test_other_branch_and_foreign_number_are_refused` (S4), `test_non_mutating_kind_and_stale_epoch_cannot_write` (S5), `test_opened_change_request_emits_the_opened_event`. [FR-005]
- [ ] T305 [US3] Self-review against the atc code-review focus (epoch before mutation, audit in the transaction), then atc gates. [FR-005]

## Phase 4: US4 — setup command (atc, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_setup.py`.

- [ ] T401 [US4] `atc/solo/repos.py`: `register_control`. [FR-006]
- [ ] T402 [US4] `atc/solo/setup.py`: `init` per plan §US4 (profile refusal, bootstrap, project, repositories, identity, flows), idempotent. [FR-006]
- [ ] T403 [US4] `atc/solo/setup.py`: `--runner` creates the runner and prints the enrolment token. [FR-006]
- [ ] T404 [US4] `tests/test_solo_setup.py` (new, database and temporary repositories): `test_init_creates_project_repositories_and_identity` (S1), `test_init_twice_changes_nothing` (S2), `test_printed_token_registers_a_runner` (S3), `test_cloud_profile_is_refused` (S4), `test_bad_arguments_are_named` (S5), `test_token_is_not_logged`; `tests/solo_world.py` uses `register_control` instead of raw SQL. [FR-006]
- [ ] T405 [US4] Self-review (no secret but the one token on stdout; validation before any write), then atc gates. [FR-006]

## Phase 5: US5 — task and state subcommands (atc, P3)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_setup.py tests/test_solo_tasks_api.py`.

- [ ] T501 [US5] `atc/solo/tasks.py`: `create`, shared by the route and the command. [FR-006]
- [ ] T502 [US5] `atc/solo/setup.py`: `task` and `state`. [FR-006]
- [ ] T503 [US5] `tests/test_solo_setup.py`: `test_task_is_stored_like_the_route_stores_it` (S1), `test_state_prints_the_state_document` (S2), `test_unknown_repository_or_number_exits_nonzero` (S3); the existing task route tests pass unchanged. [FR-006]
- [ ] T504 [US5] Self-review, then atc gates. [FR-006]

## Phase 6: US6 — runner profile setting (runner, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_profile.py tests/test_gitenv.py`.

- [ ] T601 [US6] Settings: `profile` from `AUTOP_PROFILE`. [FR-007]
- [ ] T602 [US6] `autop_runner/protocol.py`: 39 and `SOLO_RUNNER`. [FR-013]
- [ ] T603 [US6] Registration: compare profiles, stop on mismatch. [FR-007]
- [ ] T604 [US6] `gitenv.py`: transport switch under solo. `credentials/env.py`: `AUTOP_FORGE_GIT_DIR`, scrubbed for the agent. [FR-008]
- [ ] T605 [US6] `tests/test_solo_profile.py` (new): `test_default_is_cloud_and_git_env_is_unchanged` (S1), `test_solo_runner_stops_on_a_cloud_plane` (S2), `test_cloud_runner_stops_on_a_solo_plane` (S3), `test_solo_git_env_allows_file_and_no_network` (S4, a real `ls-remote` of a bare path succeeds and an `https` URL is refused before any connection), `test_unknown_profile_is_a_start_error` (S5), `test_agent_env_has_no_forge_git_dir`; `tests/fakeplane.py` gains a `profile` knob. [FR-007, FR-008]
- [ ] T606 [US6] Self-review (plan rule 3; no job-environment value selects the profile), then runner gates. [FR-001]

## Phase 7: US7 — clone and checkout (runner, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_clone.py`.

- [ ] T701 [US7] `executor/prepare.py`: clone from `repo.git_dir`, write the `autop.repo` marker. [FR-008]
- [ ] T702 [US7] `config.py`: repository name from the marker under solo. [FR-008]
- [ ] T703 [US7] `executor/flowkit.py`: origin check before any agent. [FR-008]
- [ ] T704 [US7] Review checkout fetches the branch under solo, through one `forge/` function. [FR-009]
- [ ] T705 [US7] `tests/test_solo_clone.py` (new, temporary bare repository): `test_prepare_clones_the_named_directory_and_marks_it` (S1), `test_marked_clone_is_reported_ready` (S2), `test_foreign_origin_fails_before_the_agent` (S3), `test_review_checkout_is_the_branch_at_the_head_sha` (S4), `test_moved_branch_is_a_moved_head`, `test_cloud_prepare_and_checkout_are_unchanged` (S5); the forge boundary guard still passes. [FR-008, FR-009]
- [ ] T706 [US7] Self-review, then runner gates. [FR-001]

## Phase 8: US8 — dispatch and guard (runner, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_solo_ops.py tests/test_forge_calls.py`.

- [ ] T801 [US8] `forge/dispatch.py` and the decorator lines in `forge/calls.py`. [FR-009]
- [ ] T802 [US8] `forge/solo.py`: registry, `UNAVAILABLE`, `compare_diff`, `branch_ref`, `pr_review_comments`. [FR-009]
- [ ] T803 [US8] `credentials/broker.py`: `forge` request for the runner process only; `client.py`: `forge`. `forge/solo.py`: `plane` with the 404 and 503 mapping. [FR-009]
- [ ] T804 [US8] `tests/test_forge_solo_ops.py` (new): `test_every_call_is_local_or_named_unavailable` (S4), `test_cloud_argv_is_unchanged` (S1, the existing `test_forge_calls.py` passes untouched), `test_compare_diff_and_branch_ref_from_the_git_dir` (S2), `test_missing_branch_reads_as_404`, `test_review_comments_are_an_empty_page_set` (S3, through `thread_reply_snapshot`), `test_unavailable_call_fails_and_starts_no_process` (S5), `test_broker_refuses_forge_to_an_agent_tree` (S6), `test_plane_404_and_outage_are_distinguishable`. [FR-009]
- [ ] T805 [US8] Self-review (no `gh` argv reachable under solo; the broker peer rule), then runner gates. [FR-009]

## Phase 9: US9 — record reads (runner, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_solo_reads.py`.

- [ ] T901 [US9] `forge/solo.py`: the live-head helper; `pr_head_oid`, `pull`, `pull_get`, `pr_base_ref`, `pr_title_body`. [FR-009]
- [ ] T902 [US9] `forge/solo.py`: `pr_diff`, `pr_head_and_comments`. [FR-009]
- [ ] T903 [US9] `forge/solo.py`: `issue`, `issue_title`, `issue_labels`, `issue_comments`, `api_get`. [FR-009]
- [ ] T904 [US9] `forge/solo.py`: `pr_heads_for_branch`, `open_pr_number_for_head`. [FR-009]
- [ ] T905 [US9] `tests/test_forge_solo_reads.py` (new, fake plane and temporary repository): `test_head_is_live_right_after_a_push` (S1, through `review_diff.pr_head_sha`), `test_context_builds_from_title_body_and_diff` (S2, through `review_diff.build_context`), `test_base_and_reply_snapshot_parse` (S2, through `review_worktree.pr_base` and `coder_reply_snapshot`), `test_issue_reads_parse_and_hold_check_is_clear` (S3, through `implement_publish` helpers and `implementation_hold.check`), `test_branch_lookups_match_the_records` (S4, through `publication.pr_for_branch` and `implement_recovery.branch_pr_heads`), `test_404_is_terminal_and_outage_transient` (S5, through `remote_proof.resolve_pr_head`). [FR-009]
- [ ] T906 [US9] Self-review (each stdout shape checked against its call site), then runner gates. [FR-009]

## Phase 10: US10 — writes and the agent's fences (runner, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_solo_writes.py tests/test_solo_agent_fences.py`.

- [ ] T1001 [US10] `forge/solo.py`: `create_draft_pr`, `comment_pr`. [FR-009]
- [ ] T1002 [US10] `credentials/gh_refuse.py` and its installation by `job_env` under solo; no credential helper. Tool lists without `gh`. [FR-010]
- [ ] T1003 [US10] Push pin on the git directory for the four kinds under solo. [FR-010]
- [ ] T1004 [US10] `tests/test_forge_solo_writes.py` (new): `test_open_returns_a_number_the_caller_parses` (S1, through `publication.create_draft_pr`), `test_existing_change_request_takes_the_already_exists_path` (S2), `test_comment_is_posted` (S3). `tests/test_solo_agent_fences.py` (new): `test_gh_is_refused_whatever_the_arguments_and_real_gh_never_runs` (S4), `test_push_elsewhere_or_other_ref_is_refused` (S5, another path, an `https` URL, another branch), `test_task_branch_push_to_the_git_dir_succeeds`, `test_cloud_shims_are_unchanged` (S6). [FR-009, FR-010]
- [ ] T1005 [US10] Self-review (the operator's `gh` and network remotes are unreachable from the agent's shims), then runner gates. [FR-010]

## Phase 11: US11 — implement (runner, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_implement.py`.

- [ ] T1101 [US11] Solo implement contract and its selection; resume prompt. [FR-011]
- [ ] T1102 [US11] Change request from `.autop/pr.md`, with the fallback title and body. [FR-011]
- [ ] T1103 [US11] `pre_pr_review_guard` not armed under solo. [FR-011]
- [ ] T1104 [US11] `tests/test_solo_implement.py` (new, real worker, scripted agent, fake plane, bare repository): `test_prompt_has_the_task_and_no_gh` (S1), `test_pushed_work_becomes_one_draft_from_the_description_file` (S2), `test_missing_file_uses_the_standard_title_and_body` (S3), `test_no_push_is_the_publication_failure` (S4), `test_rerun_recognises_the_open_change_request` (S5), `test_cloud_prompt_is_byte_identical` (S6, golden), `test_commits_carry_the_identity_and_no_trailer`. [FR-011, FR-012]
- [ ] T1105 [US11] Self-review (every removed passage has a solo replacement or a DECISIONS entry), then runner gates. [FR-011]

## Phase 12: US12 — repair, revision, reviewer prompts (runner, P2)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_pr_flows.py`.

- [ ] T1201 [US12] Solo prompt variants for revision and repair, with the embedded conversation. [FR-011]
- [ ] T1202 [US12] Reply-file posting before the completion snapshot in `address_review` and the `pre_review` repair. [FR-011]
- [ ] T1203 [US12] Reviewer prompt wording under solo. Runner version bump. [FR-011]
- [ ] T1204 [US12] `tests/test_solo_pr_flows.py` (new): `test_revision_prompt_has_findings_and_conversation_and_no_gh` (S1), `test_pushed_fix_reports_pushed` (S2), `test_no_change_reply_file_is_posted_and_accepted` (S3), `test_repair_decline_file_reports_declined` (S4), `test_malformed_reply_file_posts_nothing` (S5), `test_reviewer_prompts_have_no_gh` (S6), `test_cloud_prompts_are_byte_identical` (S7, golden), `test_review_job_reports_a_verdict_from_local_reads`. [FR-011]
- [ ] T1205 [US12] Self-review, then runner gates. The PR states that the release publishes a runner version. [FR-001]

## Phase 13: US13 — the real runner reaches an approval (atc, P1)

**Independent test**: `.venv/bin/pytest -v tests/test_solo_seam.py`.

- [ ] T1301 [US13] `tests/test_solo_seam.py` (new): fixtures per plan §US13 (solo app over HTTP, `setup init`, the pinned runner's worker and executors, scripted agents, recording `gh`). [FR-001]
- [ ] T1302 [US13] `test_runner_prepares_its_clone_from_the_local_directory` (S1), `test_task_reaches_an_approved_sha_with_the_real_runner` (S2–S4), skip rule (S5). [FR-009, FR-012]
- [ ] T1303 [US13] Fix defects the test exposes in US1–US5 code within the budget; report runner defects in the PR as a runner follow-up. [FR-004]
- [ ] T1304 [US13] Self-review, then atc gates. The PR records which runner commit the test ran against. [FR-013]

## Coverage

| Scenario | Test task | | Scenario | Test task |
|---|---|---|---|---|
| US1 S1–S5 | T105 | | US8 S1–S6 | T804 |
| US2 S1–S5 | T203 | | US9 S1–S5 | T905 |
| US3 S1–S5 | T304 | | US10 S1–S6 | T1004 |
| US4 S1–S5 | T404 | | US11 S1–S6 | T1104 |
| US5 S1–S3 | T503 | | US12 S1–S7 | T1204 |
| US6 S1–S5 | T605 | | US13 S1–S5 | T1302 |
| US7 S1–S5 | T705 | | FR-012 | T1104, T1302 |
