# Autop Readiness Checklist: Pre-review job state reports the run, not the gate

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-07
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is US1 independently testable and shippable as one atc PR? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-009 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does each of the nine scenarios have a named test task tagged US1 (new tests T001–T004; existing named tests re-run by T008)? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T008]
- [x] CHK006 — Does US1 have at most 12 tasks and pass the production-line budget? [Scope, Tasks §Story size budget]
- [x] CHK007 — Is the absence of shared foundation and dependent stories explicit? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (internal parameter, note constants, one `Posted` flag) and the absence of schema/API/protocol/label/board/console changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (unchanged gate, caps, fencing, mutation and recording paths) and is the semantic divergence from the ported mapping recorded with its rejected alternatives? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build the story from spec.md, plan.md, research.md and the tasks without chat history? [Clarity]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue body carry evidence-based per-file added+deleted production ranges with a combined upper bound 36 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budget]
- [x] CHK012 — Does the one-story scope fit the budget without hiding foundation work and preserve every scenario and test? [Coverage, Plan §Size Budget]
- [x] CHK013 — Are the required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One P2 atc issue, no epic, no blocker, no human-only step.
