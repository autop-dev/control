# Autop Readiness Checklist: Drop the Started/finished text from board sweep rows

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-10
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is the story independently testable and shippable as ONE pull request against web `main`? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-005 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does every scenario have a named test task tagged with its story (T003, T004)? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T006]
- [x] CHK006 — Does the story have at most 12 tasks (6) and pass the production-line budget (13)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the absence of a foundational phase explicit? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md state that there is no contract change? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (read-only page; text-only rendering; no new query) and is the spec 024 deviation a dated decision? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build the story from spec.md, plan.md and its `[US1]` tasks without chat history? [Clarity, Plan §Design, Tasks]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue body carry evidence-based per-file added+deleted production ranges with a combined upper bound 13 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Is no split needed (one bounded story; no shared contract; no blockers)? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One plain issue in `autop-dev/web`, P2, no epic, no integration branch, no human-only step. The PR targets `main` and deploys through the existing D84/D90 CI exception once merged.
