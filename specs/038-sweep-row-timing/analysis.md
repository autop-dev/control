# Analysis: cross-artifact consistency

Checked on 2026-10-10 after writing spec.md, plan.md and tasks.md (manual `/speckit-analyze` pass over the spec-kit templates). spec.md carries zero `[NEEDS CLARIFICATION]` markers; no intake question was needed, the inferences are stated in §Clarifications for veto.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1.1, S1.2, S1.3 | T003 (`toHaveCount(0)` on `/^Started/`; state-cell `toHaveText` for the three rows) |
| FR-002 | S1.2 | T003 (badge + error as the cell's only text; the kept link-count, class and label assertions) |
| FR-003 | S1.1, S1.3 | T003 (Updated `time[datetime]` equals `finished_at` / `started_at`) |
| FR-004 | S1.4 | T004 (existing captures in console-design.spec.ts; CI artifact) |
| FR-005 | S1.5 | T002 (selector removed), T003 (the two replaced expectations; the rest kept) |

Every FR appears in at least one Given/When/Then scenario; every scenario (S1.1–S1.5) has a named test task tagged `[US1]`; every task names its exact file paths.

## Consistency

- spec.md §Context, plan.md §Source Code and tasks.md T001–T003 name the same lines on web `main` (Jobs.tsx 97–106; jobs.css 74–87; sweep-history.spec.ts 70–96).
- plan.md §Design step 3 and tasks.md T003 list the same replacement assertions.
- The size budget (11–13 lines) matches the two production files named in plan.md; tests are excluded and still required.
- The spec 024 deviation (S4.2 "start plus finish or running status readable on the row") is recorded in DECISIONS.md and referenced from spec.md §Context and plan.md §Constitution Check.

## Findings

None requiring a change. One note for the implementer: the console-design suite's Jobs capture is the proof for S1.4; T004 says what to do if that test no longer reaches a sweep row.
