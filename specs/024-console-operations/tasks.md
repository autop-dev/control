# Tasks: Console operational clarity

Input: spec.md, plan.md and constitution. Supporting research/data-model/quickstart are advisory; no additional bound files. All tasks are story-owned; no baseline test execution. Implement code and coverage, self-review/fix, then full gates and PR. One repo-local PR per story targets `epic/024-console-operations`.

## Story size budgets

Count added + deleted nonblank production lines; replacements count both sides. Include markup/styles; exclude comments/docs/tests. Estimates follow read-only inspected modules and deliberately avoid whole-file moves/reformatting. Remeasure actual diff after self-review; split if >300 or an uncertain upper bound.

| Story | Per-file low–high estimate | Total | Assumptions / excluded tests |
|---|---|---:|---|
| US1 | atc/atc/store/job_attribution.py 35–65; atc/atc/api/v1_runners.py 10–25 | 45–90 | New bounded read helper; no JobStore refactor. Exclude new test_job_attribution.py and test_api_console.py coverage. |
| US2 | atc/atc/store/sweeps.py 35–65; atc/atc/api/v1.py 30–55 | 65–120 | One bounded query and additive route; no migration. Exclude test_sweep_history.py and test_api_v1.py. |
| US3 | web/src/pages/Jobs.tsx 50–85; web/src/pages/ProjectDetail.tsx 4–10; web/src/api/types.ts 6–12; web/src/lib/format.ts 10–20; web/src/styles/jobs.css 30–58 | 100–185 | Extend shared table in place; maps from existing project reads. Exclude runners-jobs.spec.ts, console-design.spec.ts, support/mockApi.ts and screenshots.spec.ts. |
| US4 | web/src/api/types.ts 3–5; web/src/api/endpoints.ts 4–10; web/src/pages/Jobs.tsx 95–170; web/src/pages/ProjectDetail.tsx 25–35; web/src/styles/jobs.css 18–40 | 145–260 | Reuse US3 columns; bounded merge without extraction. History removal counts deletions; Sweep now untouched. Exclude sweep-history.spec.ts, projects.spec.ts, human-attention.spec.ts, console-design.spec.ts, support/mockApi.ts and screenshots.spec.ts. |
| US5 | web/src/pages/Overview.tsx 130–230; web/src/styles/overview.css 20–55 | 150–285 | Selective removal/reorder/conditional source handling; relocated panel counts both sides. Exclude human-attention.spec.ts, console-design.spec.ts, smoke.spec.ts, support/mockApi.ts, screenshots.spec.ts. |
| US6 | web/src/App.tsx 20–40; web/src/lib/sidebarPreference.ts 20–40; web/src/styles/shell.css 5–10 | 45–90 | One scalar key/failure-safe helper; web/AGENTS.md docs excluded. Exclude console-design.spec.ts, security.spec.ts, auth.spec.ts, runners-jobs.spec.ts, screenshots.spec.ts. |
| US7 | web/src/App.css 20–55 | 20–55 | Global native single-select CSS/local glyph, no component rewrite. Exclude console-design.spec.ts, security.spec.ts and screenshots.spec.ts. |

Gate/runtime budget is separate: plan.md full ATC or web gates per story, observed runtime unknown here (ATC docs report ~1.5min pytest, not measured). Allow code + coverage+review+full gates+publication inside existing job deadline; never increase timeout/skip gates. Each story has5 tasks below (≤12).

## Setup and Foundational phases

None. Existing repositories/tooling suffice. New read helpers belong to US1/US2 budgets; no shared foundational phase or blanket P1 blocker. All labels P2.

## US1 — Expose current and latest runner attribution on job lists

Goal: truthful workspace-scoped attribution, independently proven by API/store fixtures. Depends on none.

- [ ] T001 [US1] Implement bounded workspace+selected-job read in atc/atc/store/job_attribution.py and additive list `runner` projection in atc/atc/api/v1_runners.py per plan.md §Contract Changes; live lease current, highest ordinal latest, none/unavailable distinct; no secret/detail reads.
- [ ] T002 [US1] Add named tests in atc/tests/test_job_attribution.py and atc/tests/test_api_console.py: `test_list_current_runner_safe_projection` (S1.1), `test_list_latest_none_and_missing_runner` (S1.2, including expired lease/retry), `test_attribution_workspace_and_bounded_batch` (S1.3), `test_existing_job_list_contract_unchanged` (S1.4).
- [ ] T003 [US1] Self-review/fix atc/atc/store/job_attribution.py, atc/atc/api/v1_runners.py and the two test files for workspace joins, live-lease clock, nulls, no secrets/N+1; measure actual production diff against 90 estimate/300 ceiling.
- [ ] T004 [US1] After complete coverage/review, run full ATC gates of plan.md against atc/atc/, atc/tests/, atc/deploy/compose.yml and deployment shell scripts with disposable PostgreSQL and progress output; record results/runtime in PR evidence.
- [ ] T005 [US1] Publish one atc PR covering atc/atc/store/job_attribution.py and atc/atc/api/v1_runners.py against epic/024-console-operations; verify native assigned issue association, describe additive API/CI release consequence, stop before merging.

## US2 — Expose bounded workspace sweep history

Goal: bounded all-project/project history read, independently testable without web. Depends on none.

- [ ] T006 [US2] Add atc/atc/store/sweeps.py bounded workspace history query and atc/atc/api/v1.py GET workspace sweeps route per plan.md §Contract Changes; preserve old project routes, project404 and limit422 validation.
- [ ] T007 [US2] Add named tests in atc/tests/test_sweep_history.py and atc/tests/test_api_v1.py: `test_workspace_sweeps_order_limit_and_identity` (S2.1), `test_workspace_sweeps_project_boundary` (S2.2), `test_sweeps_empty_running_and_error` (S2.3), `test_sweep_read_bounded_and_old_routes_unchanged` (S2.4; includes invalid limits422).
- [ ] T008 [US2] Self-review/fix atc/atc/store/sweeps.py, atc/atc/api/v1.py and the two test files for workspace/project scope, deterministic ties, query limit, safe report reuse; measure production diff against 120/300.
- [ ] T009 [US2] Run complete ATC gates from plan.md against atc/atc/, atc/tests/, atc/deploy/compose.yml and deployment shell scripts after fixes; disposable DB/progress output, record runtime/evidence.
- [ ] T010 [US2] Publish one atc PR covering atc/atc/store/sweeps.py and atc/atc/api/v1.py against epic/024-console-operations; verify native assigned issue association, note compatible rollout, stop before merging.

## US3 — Show project repository and runner context in job tables

Goal: shared readable job context on Jobs/ProjectDetail. Depends on US1 contract.

- [ ] T011 [US3] Extend web/src/api/types.ts optional runner attribution, web/src/pages/Jobs.tsx JobTable columns/project map, web/src/pages/ProjectDetail.tsx caller, web/src/lib/format.ts safe repository/target projection and web/src/styles/jobs.css responsive cells per plan.md; preserve job links/attention/order without detail fetches.
- [ ] T012 [US3] Add stub fixtures in web/tests/support/mockApi.ts and named tests in web/tests/runners-jobs.spec.ts / web/tests/console-design.spec.ts: `job_context_columns_and_links` (S3.1), `job_runner_and_project_fallbacks` (S3.2), `job_non_issue_targets_are_safe` (S3.3), `shared_job_context_mobile_keyboard_no_fanout` (S3.4). Update web/tests/screenshots.spec.ts for context captures.
- [ ] T013 [US3] Self-review/fix web/src/pages/Jobs.tsx, web/src/pages/ProjectDetail.tsx, web/src/api/types.ts, web/src/lib/format.ts, web/src/styles/jobs.css and named tests for truthful attribution, safe links/text, mobile/keyboard; measure production diff185/300.
- [ ] T014 [US3] Run full web gates from plan.md against web/src/, web/tests/ and hosting config after fixes; inspect Jobs/ProjectDetail1280×900 and390×844 captures, retain ignored proof/CI artifact and record runtime.
- [ ] T015 [US3] Publish one web PR for the T011 paths against epic/024-console-operations, verify native assigned issue association, describe US1 contract input and old-plane fallback; stop before merging.

## US4 — Show board sweeps chronologically in the Jobs list

Goal: bounded mixed list across projects; history only leaves Project. Depends on US2 and US3.

- [ ] T016 [US4] Add sweep entry type/wrapper in web/src/api/types.ts and web/src/api/endpoints.ts; extend web/src/pages/Jobs.tsx shared table/feed with bounded merge/filter/source states and web/src/styles/jobs.css; remove only history request/section from web/src/pages/ProjectDetail.tsx per plan.md.
- [ ] T017 [US4] Add fixtures in web/tests/support/mockApi.ts and named tests in web/tests/sweep-history.spec.ts: `mixed_history_default_order_and_cap` (S4.1), `sweep_rows_plane_timing_error_no_fake_links` (S4.2), `mixed_history_project_race_and_job_filters` (S4.3), `mixed_history_partial_failure_stale_retry_bounded_reads` (S4.4), `project_history_removed_sweep_now_preserved` (S4.5), `mixed_history_mobile_keyboard_safe_error` (S4.6). Update contradictory expectations in web/tests/projects.spec.ts, human-attention.spec.ts, console-design.spec.ts and captures in web/tests/screenshots.spec.ts.
- [ ] T018 [US4] Self-review/fix web/src/pages/Jobs.tsx, web/src/pages/ProjectDetail.tsx, web/src/api/types.ts, web/src/api/endpoints.ts, web/src/styles/jobs.css and named tests; check100 cap, ties, source races/stale truth, no N+1/fabricated context; measure 260/300.
- [ ] T019 [US4] Run full web gates from plan.md against web/src/, web/tests/ and hosting config after fixes; inspect mixed Jobs/Project1280×900 and390×844 captures and record runtime/CI proof.
- [ ] T020 [US4] Publish one web PR for T016 paths against epic/024-console-operations; verify native assigned issue association, identify US2/US3 inputs and retained Sweep now; stop before merging.

## US5 — Make Overview focus on operational problems

Goal: escalation-first problem hierarchy without healthy statistics. Depends on none.

- [ ] T021 [US5] Edit web/src/pages/Overview.tsx and web/src/styles/overview.css selectively for escalation/full-width→offline→paused order,10/5 caps, empty category omission, source independence, unfinished setup only, removal of Inventory/Recent jobs/fetch and positive copy per plan.md.
- [ ] T022 [US5] Add/update fixtures in web/tests/support/mockApi.ts and named tests in web/tests/human-attention.spec.ts / web/tests/console-design.spec.ts: `overview_problem_geometry_and_order` (S5.1), `overview_empty_and_no_positive_sections` (S5.2), `overview_problem_caps_literal_offline` (S5.3), `overview_source_failure_independence` (S5.4), `overview_unfinished_setup_and_responsive_links` (S5.5). Update web/tests/smoke.spec.ts and web/tests/screenshots.spec.ts only for superseded expectations/captures.
- [ ] T023 [US5] Self-review/fix web/src/pages/Overview.tsx, web/src/styles/overview.css and named tests for all-source truth, empty/error distinction, preserved links/setup and ordered accessibility; count removed/re-added panel code against 285/300.
- [ ] T024 [US5] Run full web gates from plan.md against web/src/, web/tests/ and hosting config after fixes; inspect populated/empty/error Overview1280×900 and390×844 captures, record runtime/CI proof.
- [ ] T025 [US5] Publish one web PR covering web/src/pages/Overview.tsx and web/src/styles/overview.css against epic/024-console-operations; verify native assigned issue association and no unrelated dashboard changes; stop before merging.

## US6 — Remember sidebar collapse and remove Workspace heading

Goal: safe one-key browser appearance persistence; drawer unchanged. Depends on none.

- [ ] T026 [US6] Add failure-safe preference helper web/src/lib/sidebarPreference.ts, wire web/src/App.tsx read/toggle, remove eyebrow/obsolete web/src/styles/shell.css rules and narrowly amend web/AGENTS.md convention per plan.md; only true/false key, write after toggle, no identity/token data.
- [ ] T027 [US6] Add/update named tests in web/tests/console-design.spec.ts: `sidebar_heading_removed_navigation_preserved` (S6.1), `sidebar_preference_survives_reload_and_reopen` (S6.2), `sidebar_storage_invalid_and_throwing` (S6.3), `sidebar_mobile_ignores_desktop_preference` (S6.4); in web/tests/security.spec.ts add `sidebar_storage_allowlist_keeps_credentials_out` (S6.5), narrowly replacing blanket storage-source ban while retaining HTML/eval checks. Update web/tests/auth.spec.ts and runners-jobs.spec.ts credential assertions and web/tests/screenshots.spec.ts captures without weakening checks.
- [ ] T028 [US6] Self-review/fix web/src/App.tsx, web/src/lib/sidebarPreference.ts, web/src/styles/shell.css, web/AGENTS.md and named tests for only allowed scalar, thrown reads/writes, focus/drawer/reload behaviour; measure 90/300 production lines.
- [ ] T029 [US6] Run full web gates from plan.md against web/src/, web/tests/ and hosting config after fixes; inspect expanded/collapsed desktop1280×900 and drawer390×844 captures, record runtime/CI proof.
- [ ] T030 [US6] Publish one web PR covering T026 paths against epic/024-console-operations; verify native assigned issue association, explain narrow user-authorized supersession of spec015 persistence rule; stop before merging.

## US7 — Inset dropdown chevrons from the right edge

Goal: consistent native single-select inset with accessible fallback. Depends on none.

- [ ] T031 [US7] Update web/src/App.css native single-select arrow/right padding to0.6rem target (0.5–0.75 tolerance) using local CSS/vector as needed, preserving disabled/focus/forced-colour native fallback per plan.md; no custom menus/dependency/origin.
- [ ] T032 [US7] Add named tests in web/tests/console-design.spec.ts: `select_chevron_inset_and_text_clearance` (S7.1), `select_native_keyboard_disabled_long_values` (S7.2), `select_forced_colors_reduced_motion_and_focus` (S7.3); retain CSP checks in web/tests/security.spec.ts and capture Jobs/representative forms in web/tests/screenshots.spec.ts.
- [ ] T033 [US7] Self-review/fix web/src/App.css and named tests for all single-select controls, native semantics, text clearance, contrast, no network/CSP change; measure 55/300.
- [ ] T034 [US7] Run full web gates from plan.md against web/src/, web/tests/ and hosting config after fixes; inspect Jobs/representative form1280×900 and390×844 captures, record runtime/CI proof.
- [ ] T035 [US7] Publish one web PR covering web/src/App.css against epic/024-console-operations; verify native assigned issue association, explain chosen approximate inset; stop before merging.

## Dependencies and delivery

US1→US3; US2+US3→US4; US5/US6/US7 independent. Epic autop-dev/atc; native sub-issues/blockers and body Blocked-by lines. Integration branches in atc and web before filing. Release order atc→web; only final epic release PRs target main. No operator-only work or scheduler activation in scope.

## Parallel opportunities and incremental delivery

Separate US1/US2 read helpers may progress independently; US5/US6/US7 affect distinct surfaces, with shared test edits coordinated to avoid conflicts. Within a story, fixture/test authoring can proceed with code work once its contract is read. This is file-work ordering guidance, not a request to spawn agents. First usable increment isUS1 attribution contract, followed byUS3 context; remaining independent UI stories and US2→US4 history complete the epic. No unowned polish phase: every visual/security fix and gate belongs to its story.
