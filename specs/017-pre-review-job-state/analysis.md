# Analysis: cross-artifact consistency

Checked on 2026-10-07 after writing spec.md, plan.md, tasks.md and research.md.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1, S2, S3 | T001, T002 |
| FR-002 | S1, S8 | T001, T004 (existing approval test) |
| FR-003 | S1, S2, S3 | T001, T002 |
| FR-004 | S2, S3, S4, S8 | T002, T003, T004 |
| FR-005 | S1, S2, S3 | T001, T002 |
| FR-006 | S5, S6 | existing `test_pre_review_retry.py`, `test_verdicts.py`, `test_review_runtime.py` tests (named in research.md), re-run by T008 |
| FR-007 | S7 | T004 |
| FR-008 | S1 | T001 |
| FR-009 | S9 | T008 (full suite) |

Every scenario has a named test task tagged US1 (S5, S6, S8, S9 by existing named tests plus T004/T008); every FR appears in a scenario.

## Consistency findings and fixes

- The runner's `succeeded` outcome reaches the settler only if the poster does not flip it: T005 (drop `fail_job`) is a prerequisite of T006/T007's `outcome == "succeeded"` checks; the plan says so and the tasks are ordered.
- A `fix_failed` run with a partial `pushed_sha` must keep the retry note: the settler routes every push to `_pre_review_retry`, which now branches on `outcome`; spec edge case and T007 cover it.
- `PRE_REVIEW_RETRY_NOTE` stays the retro's `retrying` key; S5 asserts the incident through the existing test.
- The status description must equal the job note (FR-003/FR-005); T006/T007 use one string for both.
- S7 relies on the other withheld results keeping `fail_job=True`; T005 is explicit about leaving them.

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 36 | 8 |

Within 300 lines and 12 tasks. No unowned task phase.
