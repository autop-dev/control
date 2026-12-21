# Tasks: Forge seam

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic; integration branch `epic/103-forge-seam` in
`autop-dev/atc` (US1–US8) and `autop-dev/runner` (US9–US12). One PR per
story. No Foundational phase. Explicit blockers: US2←US1, US3←US2, US4←US3,
US5←US4, US6←US5, US7←US6, US8←US1; US10←US9, US11←US10, US12←US9. Tests
are authored with the change and run once the story and its self-review
fixes are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, docs and tests. A moved line counts twice (deleted and added).
GraphQL documents and argument lists in code count. Estimates against atc
`5889eec` and runner `3ab3101`. The only limit is 300 per story.

| Story | Repo | File | Estimate | Evidence / assumptions |
|---|---|---|---:|---|
| US1 | atc | atc/github/pulls.py | 34–45 | `_DETAIL` (24 nonblank lines) moves in; `detail_graph` |
| US1 | atc | atc/github/issues.py | 6–10 | `timeline` |
| US1 | atc | atc/flows/targetmerge.py | 36–50 | `_DETAIL` removed (24); sites :87 (6-line call) and :127 (5) become one-line calls |
| | | **US1 total** | **estimate 76–105 lines; limit 300** | |
| US2 | atc | atc/github/pulls.py | 36–55 | two mutation documents (14 nonblank lines) move in; `enable_auto_merge`, `disable_auto_merge`, `merge_squash` |
| US2 | atc | atc/flows/targetmerge.py | 70–95 | documents removed (14); five 6-line GraphQL calls and two 8-line PUT calls replaced |
| | | **US2 total** | **estimate 106–150 lines; limit 300** | |
| US3 | atc | atc/github/boardreads.py (new) | 70–115 | `_details_query` builder and `_OPEN_PRS` move in (size read at the job's base); three functions |
| US3 | atc | atc/github/issues.py | 0–12 | `blocked_by_items` unless `blocked_by` is the same request |
| US3 | atc | atc/flows/boardsnap.py | 70–115 | builder and document removed; five calls (3–6 lines each) replaced |
| US3 | atc | atc/flows/declared_gates.py, atc/flows/intake.py | 12–18 | one call each |
| | | **US3 total** | **estimate 152–260 lines; limit 300** | |
| US4 | atc | atc/github/reads.py, refs.py, pulls.py, issues.py | 40–72 | `repository`, `branch`, `pulls_page`, `check_runs`, `workflow_runs_of`, `list_path` |
| US4 | atc | atc/flows/epic_release.py | 40–55 | six 6–7-line calls |
| US4 | atc | atc/flows/read_repos.py | 14–20 | two 6-line calls |
| US4 | atc | atc/flows/main_ci.py | 20–28 | three calls (5–7 lines) |
| | | **US4 total** | **estimate 114–175 lines; limit 300** | |
| US5 | atc | atc/github/reads.py, queries.py | 16–30 | `issue_parent`, `public_bytes` |
| US5 | atc | atc/flows/epic_routing.py | 30–42 | four calls (3, 12, 6, 6 lines) |
| US5 | atc | atc/flows/epic.py | 20–28 | three calls (6, 6, 7 lines) |
| US5 | atc | atc/flows/setup_actions.py | 18–24 | two 8-line calls |
| | | **US5 total** | **estimate 84–124 lines; limit 300** | |
| US6 | atc | atc/github/reads.py, refs.py, issues.py | 24–60 | `rate_limit`, `remove_sub_issue`, hold reads, and up to three more when an existing function is not the same request |
| US6 | atc | atc/flows/sweep.py | 28–38 | four calls (3, 6, 8, 8 lines) |
| US6 | atc | atc/orphans.py | 20–28 | three calls (5, 5, 8 lines) |
| US6 | atc | atc/flows/implementation_hold.py | 15–20 | two calls (6, 7 lines) |
| | | **US6 total** | **estimate 87–146 lines; limit 300** | |
| US7 | atc | atc/github/issues.py | 14–34 | `list_params`, `issues_page`, `comments` if needed |
| US7 | atc | seven task and outbox files | 50–70 | seven 5–6-line listings |
| US7 | atc | atc/flows/audit_actions.py, reap.py, reconcile.py, issue_mention.py | 34–48 | four calls (7, 13, 5, 5 lines) |
| | | **US7 total** | **estimate 98–152 lines; limit 300** | |
| US8 | atc | atc/github/repo_auth.py | 12–22 | `installation_token`; two helpers call it |
| US8 | atc | 18 files, 24 sites | 120–215 | each site: 1–5 lines removed, 1–4 added |
| | | **US8 total** | **estimate 132–237 lines; limit 300** | |
| US9 | runner | autop_runner/forge/__init__.py, calls.py (new) | 75–110 | seven functions; argument lists are one element per line |
| US9 | runner | autop_runner/executor/review_diff.py | 50–62 | four calls (17, 15, 1, 10 lines) |
| US9 | runner | autop_runner/executor/review_worktree.py, review_completion.py | 36–52 | three calls (about 12–15 lines each) |
| | | **US9 total** | **estimate 161–224 lines; limit 300** | |
| US10 | runner | autop_runner/forge/calls.py | 60–90 | six functions |
| US10 | runner | implement_publish.py, implementation_hold.py, issue_mention.py, implement_recovery.py (executor) | 70–100 | six calls |
| | | **US10 total** | **estimate 130–190 lines; limit 300** | |
| US11 | runner | autop_runner/forge/calls.py | 80–120 | seven functions; `create_draft_pr` builds a variable-length list |
| US11 | runner | autop_runner/executor/publication.py | 75–100 | five calls (one is 19 lines) |
| US11 | runner | autop_runner/executor/remote_proof.py | 24–36 | two calls |
| | | **US11 total** | **estimate 179–256 lines; limit 300** | |
| US12 | runner | autop_runner/forge/host.py (new) | 16–30 | five names |
| US12 | runner | prepare.py, review_checkout.py, reap_inspect.py (executor); env.py, git_helper.py, push_refs.py (credentials); config.py | 30–60 | ten literal sites |
| | | **US12 total** | **estimate 46–90 lines; limit 300** | |

Excluded test work: about 60–150 lines per story (guard, direct tests of
new functions, patch-target edits).

Gates and runtime: atc `ruff format --check .`, `ruff check .` (seconds),
`.venv/bin/pytest -v` (database cases need `ATC_TEST_DATABASE_URL`; about
1.5 minutes on four workers per atc `AGENTS.md`). runner `ruff` (seconds),
`.venv/bin/pytest -v` (runtime unknown). One full run plus an affected
re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: spec.md §Assumptions; line numbers are hints valid at the base
commits above; plan.md "Rules that apply to every story" bind every task.

## Phase 1: User Story 1 — the boundary is guarded; PR detail and timeline through the package (P1, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_boundary.py tests/test_targetmerge.py`.

- [ ] T101 [US1] `atc/github/pulls.py`: move the `PullDetail` document from `atc/flows/targetmerge.py` unchanged; add `detail_graph(client, token, repo, number)` issuing the call of targetmerge.py:87 and returning its data. [FR-002, FR-003, FR-004]
- [ ] T102 [US1] `atc/github/issues.py`: add `timeline(client, token, repo, number)` issuing the paginated listing of targetmerge.py:127. [FR-002, FR-003]
- [ ] T103 [US1] `atc/flows/targetmerge.py` `detail`: call the two functions; keep the `try`/`except`, the shaping and the failed-timeline mark where they are. [FR-003, FR-006]
- [ ] T104 [US1] `tests/test_forge_boundary.py` (new): the scanner and `ALLOWANCE` of plan §Guard with `flows/targetmerge.py` at 7; `test_tree_matches_allowance` (S1, S4), `test_count_above_allowance_fails` and `test_file_without_allowance_fails` (S2), `test_count_below_allowance_fails` (S3), `test_permanent_entries_carry_reason` (S4), `test_aliased_and_multiline_calls_are_counted` (edge case). [FR-001]
- [ ] T105 [US1] `tests/test_github_pulls.py` or the existing pulls test module: `test_detail_graph_issues_pull_detail_query` and `test_timeline_lists_issue_timeline` against the fake GitHub, asserting document, variables, path, token and `what`; `tests/test_targetmerge.py`: existing detail cases unchanged, plus `test_detail_none_on_failed_or_malformed_answer` and `test_detail_marks_failed_timeline` if not already present (S5). [FR-003, FR-011]
- [ ] T106 [US1] Self-review against plan rules 1–8 (request identity, nothing else changed), then atc gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. The full suite passing with only import, patch-target and allowance edits is the test of S6; the PR lists every edited test file and why, and states the inventory counts found at its base. [FR-006, FR-010, FR-011]

## Phase 2: User Story 2 — arming, disarming and merging through the package (P2, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_targetmerge.py tests/test_forge_boundary.py`.

- [ ] T201 [US2] `atc/github/pulls.py`: move the two auto-merge documents unchanged; add `enable_auto_merge(client, token, node_id)`, `disable_auto_merge(client, token, node_id)` and `merge_squash(client, token, repo, number, sha)` issuing the requests of targetmerge.py:721, :240 and :305. [FR-002, FR-003, FR-004]
- [ ] T202 [US2] `atc/flows/targetmerge.py`: replace the seven sites (:240, :263, :286, :305, :693, :706, :721); exception handling and recorded decisions stay. If the two merge sites differ in body or `ok`, the function takes the differing value. [FR-003, FR-006]
- [ ] T203 [US2] `tests/test_forge_boundary.py`: remove the `flows/targetmerge.py` allowance (S3). [FR-001]
- [ ] T204 [US2] Tests: `test_enable_auto_merge_request`, `test_disable_auto_merge_request`, `test_merge_squash_request_carries_head_sha` (S1); `test_merge_refusal_reaches_same_handler` and `test_disarm_unavailable_propagates` (S2) in `tests/test_targetmerge.py` if not already covered; existing cases unchanged; retarget any `ctx.svc.github` request patch that guarded a moved call. [FR-003, FR-011]
- [ ] T205 [US2] Self-review (fenced head SHA and squash method unchanged; no extra request on failure), then atc gates. [FR-010]

## Phase 3: User Story 3 — board snapshot and dependency reads (P2, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_boardsnap.py tests/test_sweep.py tests/test_intake.py tests/test_forge_boundary.py` (use the modules that exist for these flows).

- [ ] T301 [US3] `atc/github/boardreads.py` (new): move the details-query builder and the open-pull-requests document unchanged; add `issue_details`, `open_pulls_page`, `blocker_states` per plan. [FR-002, FR-003, FR-004]
- [ ] T302 [US3] `atc/github/issues.py`: add `blocked_by_items(client, token, repo, number)` unless `blocked_by` already issues the same request and return (plan rule 3; say which in the PR). [FR-002, FR-003]
- [ ] T303 [US3] `atc/flows/boardsnap.py`: replace the five sites (:73, :114, :180, :211, :257); partial-failure handling stays. [FR-003]
- [ ] T304 [US3] `atc/flows/declared_gates.py` (:24) and `atc/flows/intake.py` (:647): call `issues.timeline` and the blocked-by function. [FR-003]
- [ ] T305 [US3] `tests/test_forge_boundary.py`: remove the three allowances (S3). [FR-001]
- [ ] T306 [US3] Tests: `test_issue_details_query_per_chunk`, `test_open_pulls_page_cursor`, `test_blocker_states_returns_data_and_failed`, `test_blocked_by_items_lists_dependencies` (S1); `test_snapshot_keeps_unknown_on_alias_failure` and `test_snapshot_keeps_unknown_on_listing_failure` (S2) if not already covered; existing cases unchanged. [FR-003, FR-011]
- [ ] T307 [US3] Self-review, then atc gates. [FR-010]

## Phase 4: User Story 4 — epic release, read-repos and main-CI reads (P3, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_epic_release.py tests/test_read_repos.py tests/test_main_ci.py tests/test_forge_boundary.py`.

- [ ] T401 [US4] `atc/github/reads.py` `repository`; `atc/github/refs.py` `branch`; `atc/github/pulls.py` `pulls_page`, `check_runs`, `workflow_runs_of`; `atc/github/issues.py` `list_path`, per plan; each takes `what` or `ok` where sites differ. [FR-002, FR-003]
- [ ] T402 [US4] `atc/flows/epic_release.py`: replace the six sites (:328, :355, :372, :387, :446, :467). [FR-003]
- [ ] T403 [US4] `atc/flows/read_repos.py` (:28, :39) and `atc/flows/main_ci.py` (:93, :126, :148): replace the five sites. [FR-003]
- [ ] T404 [US4] `tests/test_forge_boundary.py`: remove the three allowances (S3). [FR-001]
- [ ] T405 [US4] Tests: one request test per new function (`test_repository_request`, `test_branch_request`, `test_pulls_page_request`, `test_check_runs_request`, `test_workflow_runs_of_request`, `test_list_path_keeps_query_in_path`) (S1); `test_release_set_decision_on_missing_branch` and `test_main_ci_decision_when_github_unavailable` (S2) if not already covered; existing cases unchanged. [FR-003, FR-011]
- [ ] T406 [US4] Self-review, then atc gates. [FR-010]

## Phase 5: User Story 5 — epic routing, epic finalize and setup reads (P3, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_epic_routing.py tests/test_epic.py tests/test_setup_actions.py tests/test_forge_boundary.py`.

- [ ] T501 [US5] `atc/github/reads.py` `issue_parent`; `atc/github/queries.py` `public_bytes` wrapping the capped anonymous read and the contents URL. [FR-002, FR-003]
- [ ] T502 [US5] `atc/flows/epic_routing.py` (:59, :109, :249, :263) and `atc/flows/epic.py` (:116, :311, :320): replace the seven sites. [FR-003]
- [ ] T503 [US5] `atc/flows/setup_actions.py` (:125, :156): call `queries.public_bytes`; no use of `queries._contents_url` remains outside the package. [FR-003]
- [ ] T504 [US5] `tests/test_forge_boundary.py`: remove the three allowances; add `test_no_private_contents_url_outside_package` (S3). [FR-001]
- [ ] T505 [US5] Tests: `test_issue_parent_request`, `test_public_bytes_is_anonymous_and_capped` (S1); `test_routing_decision_on_missing_parent_or_branch` (S2) if not already covered; existing cases unchanged. [FR-003, FR-011]
- [ ] T506 [US5] Self-review, then atc gates. [FR-010]

## Phase 6: User Story 6 — sweep, orphan-task and implementation-hold calls (P3, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_sweep.py tests/test_orphans.py tests/test_implementation_hold.py tests/test_forge_boundary.py`.

- [ ] T601 [US6] `atc/github/reads.py` `rate_limit`; `atc/github/refs.py` `remove_sub_issue` (and a raw add only if `add_sub_issue` is not the same request); `atc/github/issues.py` `hold_issue`, `hold_dependencies` (and a blocked-by add only if `add_blocked_by` is not the same request). [FR-002, FR-003]
- [ ] T602 [US6] `atc/flows/sweep.py` (:189, :498, :516, :524): replace the four sites. [FR-003]
- [ ] T603 [US6] `atc/orphans.py` (:82, :145, :152) and `atc/flows/implementation_hold.py` (:94, :102): replace the five sites; path building stays in `implementation_hold.py`. [FR-003]
- [ ] T604 [US6] `tests/test_forge_boundary.py`: remove the three allowances (S3). [FR-001]
- [ ] T605 [US6] Tests: `test_rate_limit_request`, `test_remove_sub_issue_request`, `test_hold_reads_use_caller_path` (S1); `test_sub_issue_repair_failure_makes_no_further_request` and `test_blocked_by_refusal_reaches_same_handler` (S2) if not already covered; existing cases unchanged. [FR-003, FR-011]
- [ ] T606 [US6] Self-review (the three mutations keep their callers' epoch checks and transactions), then atc gates. [FR-010]

## Phase 7: User Story 7 — the remaining issue listings (P3, atc)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_boundary.py` and the test modules of the eleven callers.

- [ ] T701 [US7] `atc/github/issues.py`: `list_params`, `issues_page`, and `comments` only if `pulls.issue_comments` is not the same request. [FR-002, FR-003]
- [ ] T702 [US7] `atc/incident_task.py` (:63), `atc/authoring_actions.py` (:166), `atc/autop_blocker_task.py` (:69), `atc/epic_finding_task.py` (:213), `atc/human_followup_task.py` (:135), `atc/actions.py` (:1000, :1175): replace the seven listings. [FR-003]
- [ ] T703 [US7] `atc/flows/audit_actions.py` (:355), `atc/flows/reap.py` (:167), `atc/flows/reconcile.py` (:157), `atc/flows/issue_mention.py` (:565): replace the four reads. [FR-003]
- [ ] T704 [US7] `tests/test_forge_boundary.py`: `ALLOWANCE` holds only the two permanent entries; `test_allowance_is_only_permanent_entries` (S3). Migrate any raw call found in a file not listed in the spec. [FR-001, FR-002]
- [ ] T705 [US7] Tests: `test_list_params_keeps_params`, `test_issues_page_is_one_page` (S1); `test_marker_lookup_raises_on_failed_listing` (S2) if not already covered; existing cases unchanged. [FR-003, FR-011]
- [ ] T706 [US7] Self-review, then atc gates. [FR-010]

## Phase 8: User Story 8 — one place mints installation tokens (P2, atc)

**Independent test**: `.venv/bin/pytest -v` (the fake GitHub verifies every token's App, installation and scope).

- [ ] T801 [US8] `atc/github/repo_auth.py`: add `installation_token` per plan §Token seam; `relationship_token` and `token_for_repo` call it with unchanged arguments. [FR-005]
- [ ] T802 [US8] Replace the mint sites in `atc/actions.py` (3), `atc/verdicts.py` (2), `atc/api/runner_v1.py` (1), `atc/api/v1_board.py` (2), `atc/api/v1_console.py` (1). [FR-005, FR-006]
- [ ] T803 [US8] Replace the mint sites in `atc/flows/`: `audit_actions.py`, `audit.py`, `authoring_filing.py`, `ci_rerun.py`, `implement.py` (2), `implementation_hold.py`, `intake.py`, `reconcile.py`, `review.py`, `setup_actions.py`, `setup_facts.py` (2), `sweep.py`, `targetmerge.py`. [FR-005, FR-006]
- [ ] T804 [US8] `tests/test_forge_boundary.py`: add the token rule with no allowance; `test_no_installation_token_outside_package` (S3), `test_token_rule_flags_a_mint`. [FR-005]
- [ ] T805 [US8] Tests: `test_installation_token_passes_only_given_arguments` (cache key unchanged), `test_installation_token_unconfigured_app_raises_same` (S2), `test_runner_job_token_response_unchanged` and `test_read_only_job_kinds_keep_permissions` (S4) if not already covered; the full suite proves S1. [FR-005, FR-011]
- [ ] T806 [US8] Self-review (App identity, installation, repository scope, permissions and `fresh` identical at every site; no token in a log or exception), then atc gates. [FR-010]

## Phase 9: User Story 9 — forge module, guard, review reads (P1, runner)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_boundary.py tests/test_forge_calls.py tests/test_review.py tests/test_pre_review.py tests/test_arbitration.py tests/test_review_completion.py`.

- [ ] T901 [US9] `autop_runner/forge/__init__.py`, `autop_runner/forge/calls.py` (new): `pr_head_oid`, `pr_title_body`, `pr_diff`, `compare_diff`, `pr_base_ref`, `pr_head_and_comments`, `pr_review_comments` with the shape and `sh` resolution of plan §Forge package. [FR-007, FR-008]
- [ ] T902 [US9] `autop_runner/executor/review_diff.py` (:49, :544, :559, :563): call the forge functions; `pr_head_sha` and `build_context` keep name, signature, parsing and failure handling. [FR-008]
- [ ] T903 [US9] `autop_runner/executor/review_worktree.py` (:459, :581) and `autop_runner/executor/review_completion.py` (:141): same. [FR-008]
- [ ] T904 [US9] `tests/test_forge_boundary.py` (new): the scanner and `GH_ALLOWANCE` of plan §Guard without the three migrated files; `test_tree_matches_allowance` (S1, S5), `test_count_above_allowance_fails`, `test_file_without_allowance_fails`, `test_count_below_allowance_fails` (S1). [FR-007]
- [ ] T905 [US9] `tests/test_forge_calls.py` (new): one test per function asserting the exact argument list and that `env` and a passed `sh` are used (`test_pr_head_oid_argv` … `test_pr_review_comments_argv`), `test_default_sh_is_resolved_at_call_time` (S2); `test_callers_keep_results_on_gh_failure` covering empty head, explicit diff failure and unknown base (S3) if not already covered; existing tests unchanged apart from patch targets (S4). [FR-008, FR-011]
- [ ] T906 [US9] Self-review (argument order and environment identical; no token or URL in a log), then runner gates via `autop-tool-output`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. No version bump. The full suite passing with only import, patch-target and allowance edits is the test of S6; the PR lists every edited test file and why, and states the counts found at its base. [FR-010, FR-011]

## Phase 10: User Story 10 — issue reads (P2, runner)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_calls.py tests/test_implement.py tests/test_implement_recovery.py tests/test_issue_mention.py tests/test_forge_boundary.py`.

- [ ] T1001 [US10] `autop_runner/forge/calls.py`: `issue_labels`, `issue`, `issue_comments`, `api_get`, `issue_comments_page100`, `pr_heads_for_branch`. [FR-007, FR-008]
- [ ] T1002 [US10] `autop_runner/executor/implement_publish.py` (:50, :76, :80), `implementation_hold.py` (:122), `issue_mention.py` (:128), `implement_recovery.py` (:93): call the forge functions; path building and fail-closed handling stay. [FR-008]
- [ ] T1003 [US10] `tests/test_forge_boundary.py`: remove the four allowances (S3). [FR-007]
- [ ] T1004 [US10] `tests/test_forge_calls.py`: one argv test per new function (S1); `test_hold_check_fails_closed_on_gh_failure` (S2) if not already covered; existing tests unchanged apart from patch targets. [FR-008, FR-011]
- [ ] T1005 [US10] Self-review, then runner gates via `autop-tool-output`. No version bump. [FR-010]

## Phase 11: User Story 11 — publication and its proof (P2, runner)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_calls.py tests/test_publication.py tests/test_implement.py tests/test_forge_boundary.py`.

- [ ] T1101 [US11] `autop_runner/forge/calls.py`: `open_pr_number_for_head`, `pull`, `create_draft_pr`, `issue_title`, `comment_pr`, `branch_ref`, `pull_get`. [FR-007, FR-008]
- [ ] T1102 [US11] `autop_runner/executor/publication.py` (:377, :444, :571, :637, :666): call the forge functions passing `sh=sh`; retries, backoff and classification stay. [FR-008]
- [ ] T1103 [US11] `autop_runner/executor/remote_proof.py` (:196, :301): same. [FR-008]
- [ ] T1104 [US11] `tests/test_forge_boundary.py`: `GH_ALLOWANCE` is empty; `test_gh_allowance_is_empty` (S3). Migrate any `gh` list found in a file not listed in the spec. [FR-007]
- [ ] T1105 [US11] `tests/test_forge_calls.py`: one argv test per new function, including `test_create_draft_pr_argv_with_and_without_labels` (S1); `test_publication_classifies_transient_and_final_failures_unchanged` (S2) if not already covered; existing argv assertions in `tests/test_publication.py` unchanged. [FR-008, FR-011]
- [ ] T1106 [US11] Self-review (the two writes issue the same arguments once; attempt counts unchanged), then runner gates via `autop-tool-output`. No version bump. [FR-010]

## Phase 12: User Story 12 — github.com conventions have one owner (P3, runner)

**Independent test**: `.venv/bin/pytest -v tests/test_forge_boundary.py tests/test_prepare.py tests/test_credentials.py tests/test_config.py` (use the modules that exist).

- [ ] T1201 [US12] `autop_runner/forge/host.py` (new): `WEB_BASE`, `ORIGIN_RE`, `CREDENTIAL_HOST`, `CREDENTIAL_URL`, `REPO_PREFIXES`, `push_url`, `pull_head_ref` with today's values; no import from the runner. [FR-009]
- [ ] T1202 [US12] `autop_runner/executor/prepare.py` (:44), `autop_runner/config.py` (:36–39): bind `GITHUB` and `_ORIGIN_RE` to the host names. [FR-009]
- [ ] T1203 [US12] `autop_runner/credentials/env.py` (:160–161), `git_helper.py` (:38, :56), `push_refs.py` (:226): use the host names. [FR-009]
- [ ] T1204 [US12] `autop_runner/executor/review_checkout.py` (:151, :161), `reap_inspect.py` (:186): use `pull_head_ref`. [FR-009]
- [ ] T1205 [US12] `tests/test_forge_boundary.py`: the literal rule and `LITERAL_EXCEPTIONS` of plan §Guard; `test_no_forge_literals_outside_host` (S2), `test_literal_rule_flags_code_and_skips_docstrings`. [FR-009]
- [ ] T1206 [US12] Tests: `test_host_values_are_todays` (each name equals the literal it replaced), `test_injected_clone_base_still_overrides` (S1) if not already covered; existing tests unchanged. [FR-009, FR-011]
- [ ] T1207 [US12] Self-review (the credential helper still answers only for the same host and protocol; the push pin still compares the same URL), then runner gates via `autop-tool-output`. No version bump. [FR-010]

## Coverage

| Scenario | Test task | | Scenario | Test task |
|---|---|---|---|---|
| US1 S1–S4 | T104 | | US7 S1–S2 | T705 |
| US1 S5 | T105 | | US7 S3 | T704 |
| US1 S6 | T106 and the gate task of US2–US8 (T205, T307, T406, T506, T606, T706, T806): the full suite is the test | | US9 S6 | T906 and T1005, T1106, T1207 |
| US2 S1–S2 | T204 | | US8 S1–S2, S4 | T805 |
| US2 S3 | T203 | | US8 S3 | T804 |
| US3 S1–S2 | T306 | | US9 S1, S5 | T904 |
| US3 S3 | T305 | | US9 S2–S4 | T905 |
| US4 S1–S2 | T405 | | US10 S1–S2 | T1004 |
| US4 S3 | T404 | | US10 S3 | T1003 |
| US5 S1–S2 | T505 | | US11 S1–S2 | T1105 |
| US5 S3 | T504 | | US11 S3 | T1104 |
| US6 S1–S2 | T605 | | US12 S1 | T1206 |
| US6 S3 | T604 | | US12 S2 | T1205 |
