# Analysis: cross-artifact consistency

Checked on 2026-10-10 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates). spec.md carries zero `[NEEDS CLARIFICATION]` markers; the two intake questions (priority, console scope) were answered by the user on 2026-10-10.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1.1 | T003 `test_claim_pending_lands_on_the_built_head_not_the_live_one` (+ address_review twin) |
| FR-002 | S1.1 | T003 (claim event `status_sha`) |
| FR-003 | S1.2 | T004 amended `test_a_fix_whose_head_moved_before_it_ran_is_superseded` |
| FR-004 | S1.3, S1.4, S1.7 | T004 amended cancelled test; T005 `test_a_report_without_a_run_resolves_the_pending`, `test_address_review_moved_head_run_resolves_the_revise_pending` |
| FR-005 | S1.5, S1.6, S1.7 | T005 `test_a_submitted_fix_resolves_the_built_heads_pending_too`, `test_no_published_fix_on_the_current_head_posts_once` |
| FR-006 | S1.8 | T004 (the two amended expectations; the rest of the suites unchanged) |
| FR-007 | S2.1, S2.2, S2.5, S2.7 | T010 `orphaned_ci_fix_pending_is_finalized_success_through_the_outbox`, `orphaned_revise_pending_is_finalized_failure`, `orphan_is_finalized_beside_a_real_pending_check`, `runner_60_shape_merges_after_finalization` |
| FR-008 | S2.1, S2.2, S2.6 | T010 (the two finalisation tests; `missing_statuses_permission_skips_the_action`) |
| FR-009 | S2.3, S2.4 | T010 `live_job_or_pending_status_action_blocks_finalization`, `live_rerun_sequence_owns_the_ci_fix_pending` |
| FR-010 | S2.1, S2.7 | T010 (snapshot reasons and decision string asserted in both) |
| FR-011 | S3.1, S3.4 | T016 `test_project_pulls_lists_the_projects_snapshots_newest_first` |
| FR-012 | S3.1, S3.2 | T016 `test_project_pulls_truncates_at_100` |
| FR-013 | S3.3 | T016 (console 404/401 route lists extended) |
| FR-014 | S4.1 | T023 `pulls_panel_rows_links_badges_and_reasons` |
| FR-015 | S4.1 | T023 `pulls_panel_rows_links_badges_and_reasons` |
| FR-016 | S4.2 | T023 `pulls_panel_renders_plane_text_as_text` |
| FR-017 | S4.3 | T023 `pulls_panel_empty_and_error_states` |
| FR-018 | S4.4 | T023 `pulls_panel_refreshes_every_ten_seconds_only` |
| FR-019 | S4.5 | T023 `pulls_panel_no_overflow_both_viewports`; T025 (inspection, CI artifact) |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1.1–S1.8, S2.1–S2.7, S3.1–S3.4, S4.1–S4.5) has a named test task tagged with its story; every task names its exact file paths.

## Consistency findings and fixes

- **C51 versus FR-003.** Control C51 says the superseded exit posts nothing. With FR-001 the pending is on the built head, so posting there cannot land a false failure on the new head; FR-003 posts `error` on the built head and DECISIONS.md records the change with the rejected alternatives. The job state, note and refund are unchanged, so `test_a_fix_whose_head_moved_before_it_ran_is_superseded` keeps every assertion except the statuses (T004).
- **`_ci_unfixed` posts on the current head without a sha (deliberate: "never on a commit only the runner saw").** FR-005 keeps it. The resolver in `settle` (T002) must not add a second failure on the built head when the built head *is* the current head; plan.md §Design US1 step 2 defines that an item with an empty sha counts as targeting the current head and the resolver compares the built head with `remote_head_after`/`remote_head_before`. S1.6 / `test_no_published_fix_on_the_current_head_posts_once` pins "exactly `["pending", "failure"]`".
- **The orphan finaliser could race a settle's own status.** A job turns terminal in the settle transaction; its status row runs later. Between the two the merge pass would see "pending, no live job". FR-009 adds the no-pending-`status`-action guard (`plane_actions` `kind='status'`, same PR, `payload->>'kind'`, state `pending`/`running`), tested by `live_job_or_pending_status_action_blocks_finalization`.
- **Spec 020's rerun statuses are pendings with no job.** FR-009 excludes a live rerun sequence on the head before planning, and the planned action carries `rerun_fence` so `ci_rerun.status_fence` is the second guard (S2.4). The finalised `success` description differs from spec 020's "CI green after a rerun" so the two are distinguishable in the status history.
- **The old sole-pending and `UNSTABLE` conditions.** Dropped (FR-007, S2.5): an orphan beside a real pending check is still an orphan; the merge still waits on the real check. The `test_epic_routing.py` fixture patches the renamed function (T009).
- **`pr_snapshots` has no `project_id`.** US3 joins `project_repos` on `(workspace_id, repo_id)` and filters `project_id`, so a repository shared by two projects of one workspace appears under each; a row of another workspace can never match (S3.1, T016, T017).
- **Decision vocabulary in the console.** The plane records `merge`, `wait`, `merge-failed` (and `disabled` is returned, not recorded); US4 styles those four badges and falls back to the plain badge for any other string (T021), so a new decision never breaks the panel.
- **Request budget.** The panel adds one read per ten seconds on the project page (FR-018); the Queue panel already polls at that cadence; S4.4 counts `/pulls` requests and asserts no other new path.

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 59 | 7 |
| US2 | 95 | 6 |
| US3 | 50 | 5 |
| US4 | 121 | 7 |

All within 300 lines and 12 tasks. No foundational phase; US4 blocked by US3; no other blocker.
