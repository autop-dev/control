# Autop Readiness Checklist: Per-repository automerge configuration

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-07
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is US1 independently testable and shippable as one atc PR? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-009 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does each of the ten scenarios have a named test task tagged US1? [Coverage, Tasks T001–T004]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T010]
- [x] CHK006 — Does US1 have at most 12 tasks and pass the production-line budget? [Scope, Tasks §Story size budget]
- [x] CHK007 — Is the absence of shared foundation and dependent stories explicit? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (configuration keys, validation messages, internal keyword arguments) and the absence of schema/API/protocol/label/board changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (unchanged fencing, recording and mutation paths; validation cannot widen policy)? [Consistency, Plan §Constitution Check]
- [x] CHK010 — Can a fresh implementer build the story from spec.md, plan.md, contracts/config.md and the tasks without chat history? [Clarity, Contract]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue body carry evidence-based per-file added+deleted production ranges with a combined upper bound 133 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budget]
- [x] CHK012 — Does the one-story scope fit the budget without hiding foundation work and preserve every scenario and test? [Coverage, Plan §Size Budget]
- [x] CHK013 — Are the required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One P2 atc issue, no epic, no blocker, no human-only step.
