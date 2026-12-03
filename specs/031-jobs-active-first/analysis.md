# Analysis: cross-artifact consistency

Checked on 2026-10-10 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass). Re-checked after the user's 2026-10-10 answers (running first, then queued oldest first; same bounded sample; labelled group rows); spec.md carries zero `[NEEDS CLARIFICATION]` markers.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks (web/tests/jobs-active-first.spec.ts unless noted) |
|---|---|---|
| FR-001 | S1 | T004 `running_then_queued_fifo_then_finished_default_order` |
| FR-002 | S1 | T004 `running_then_queued_fifo_then_finished_default_order`; T005 (sweep-history, console-design amendments) |
| FR-003 | S2, S3 | T004 `active_partition_after_cap_no_extra_read`, `state_change_moves_entry_on_refresh_and_stale_truth` |
| FR-004 | S1, S4 | T004 `running_then_queued_fifo_then_finished_default_order`, `group_rows_only_with_both_groups_and_filters` |
| FR-005 | S5 | T004 `group_rows_are_headers_not_entries` |
| FR-006 | S4 | T004 `group_rows_only_with_both_groups_and_filters`; T005 (runners-jobs filter counts) |
| FR-007 | S2, S3, S5 | T004 (the three tests above); T005 (sweep-history source-state tests re-derived) |
| FR-008 | S6 | T004 `project_recent_jobs_keep_api_order`; T005 (project detail expectations kept) |
| FR-009 | S7 | T004 `grouped_list_mobile_desktop_no_overflow`; T005 (screenshot seeds); T007 (inspection) |
| FR-010 | S7 | T004 `grouped_list_mobile_desktop_no_overflow` |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1–S7) has a named test task tagged US1; every task names its exact file paths.

## Consistency findings and fixes

- Spec 024 FR-013 ("one deterministic, newest-first Jobs list of at most 100 entries") conflicts with FR-001/FR-004 for the Jobs page only. Resolved by narrowing: the same 100 entries in two groups, the in-flight group running-newest-first then queued-oldest-first and the finished group newest first; DECISIONS.md records the supersession with the rejected alternatives. Spec 024 FR-012 ("row order is unchanged") keeps applying to the project detail table (FR-008, S6) and no longer to the Jobs page; the pinned 024 files are not edited.
- Spec 024 FR-016 (one jobs read and one sweep read per refresh) is preserved by FR-003 (the user kept the bounded sample); S2 and S3 assert it.
- The group label `Queued or running` is the State filter's existing `active` label; plan.md §Design 1 derives `IN_FLIGHT` from `STATE_GROUPS.active.states` so the two cannot drift, and `phase()` splits that set into `queued` versus running (`leased`, `reconciling`). FR-002's two orders (running newest first, queued oldest first) are both deterministic with identifier ties; S1, S3 and T003's fixture (three queued jobs with distinct creation times, a running sweep timed between running jobs) exercise both halves and the sweep placement the spec states as an assumption for veto.
- The existing tests count `tbody tr` on `/jobs` and expect the API order; T005 lists each affected test by name and keeps the `/projects/p-alpha` expectations unchanged, which is what S6 requires. The `getByRole('row')` count in runners-jobs.spec.ts becomes 7 (header, two group rows, four jobs) only because the default stub has both in-flight (`j-live`, `j-queued`) and finished (`j-review`, `j-human`) jobs; T005 states this.
- Group rows are `th[scope=rowgroup]` inside their own `tbody` (plan.md §Design 3), which is the HTML way to head the rows that follow; S5 and T004 assert the scope, the colspan, the absence of links and the Tab sequence. No ARIA attribute is invented.
- The subtitle change (FR-010) is the only copy change; S7 asserts a stable phrase ("queued and running first") rather than the full sentence so a later wording tweak does not fail the test for the wrong reason.
- Size: the queued oldest-first sort and the hoisted `time`/`order` helpers add 5–10 lines to `Jobs.tsx` over the draft; the plan's upper bound still counts re-indentation of the existing entry map both sides (0–52), the one uncertain item; even at the top of that range the story is 140 ≤ 300 with 8 tasks ≤ 12.

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 140 | 8 |

Within 300 lines and 12 tasks. No unowned task phase; no foundation phase; no blocker.
