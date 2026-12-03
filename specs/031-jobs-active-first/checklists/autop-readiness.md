# Autop Readiness Checklist: Show queued and running work above finished entries in the Jobs list

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-10
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is US1 independently testable and shippable as one web PR against `main`? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-010 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does each of the seven scenarios have a named test task tagged US1? [Coverage, Tasks T004–T005]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T008]
- [x] CHK006 — Does US1 have at most 12 tasks and pass the production-line budget? [Scope, Tasks §Story size budget]
- [x] CHK007 — Is the absence of shared foundation and dependent stories explicit? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (none to API/schema/protocol/CSP; the DOM gains group rows and per-group row groups; spec 024 FR-013 narrowed) and its consumers? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (no new request, storage, origin or HTML string; tests against the production build) and is the narrowing of spec 024 FR-013 a dated decision? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build the story from spec.md, plan.md and the tasks without chat history? [Clarity, Plan §Design, Tasks T001–T005]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue body carry evidence-based per-file added+deleted production ranges with a combined upper bound 140 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budget]
- [x] CHK012 — Does the one-story scope fit the budget without hiding foundation work and preserve every scenario and test, including the amended spec 024 tests? [Coverage, Plan §Size Budget]
- [x] CHK013 — Are the required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One standalone web issue (web#65, labelled P1 by the operator on 2026-10-10), no parent epic, no `Integration branch:` line, no blocker, no human-only step. The PR targets `main` and deploys the console through the existing D90 CI exception when merged.
