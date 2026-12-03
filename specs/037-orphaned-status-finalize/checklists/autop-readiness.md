# Autop Readiness Checklist: Finalize orphaned Autop statuses and show merge hold reasons

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-10
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is every story independently testable and shippable as ONE pull request against `epic/037-orphaned-status-finalize` (US1, US2, US3 in atc; US4 in web)? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-019 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does every scenario have a named test task tagged with its story (T003–T005, T010, T016, T023)? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T025]
- [x] CHK006 — Does every story have at most 12 tasks (7/6/5/7) and pass the production-line budget (59/95/50/121)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the absence of a foundational phase explicit, with US4's dependency on US3 stated? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (the new console read, the claim event field, the status semantics; no protocol or schema change) and its consumers? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (workspace-scoped query; outbox-fenced mutation; no new agent run; text-only rendering) and is the C51 change a dated decision? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md and its `[USn]` tasks without chat history? [Clarity, Plan §Design, Tasks]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue bodies carry evidence-based per-file added+deleted production ranges with combined upper bounds 59, 95, 50 and 121 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Is the work split into an epic with four bounded stories, preserving every scenario and test, the shared API contract (US3 → US4) and the explicit blocker? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One epic in `autop-dev/atc` with four story sub-issues (atc P1, atc P1, atc P2, web P2), `Integration branch: epic/037-orphaned-status-finalize` in atc and web; US4 blocked by US3; no human-only step. Story PRs deploy nothing; the epic's releases to `main` deploy through the existing D84/D90 CI exception.
