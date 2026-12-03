# Autop Readiness Checklist: Render the job Outcome text as Markdown

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-07
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is US1 independently testable and shippable as one web PR? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-010 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does each of the seven scenarios have a named test task tagged US1? [Coverage, Tasks T006–T009]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T011]
- [x] CHK006 — Does US1 have at most 12 tasks and pass the production-line budget? [Scope, Tasks §Story size budget]
- [x] CHK007 — Is the absence of shared foundation and dependent stories explicit? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (new dependency, `outcome-text` wrapper element, no API/schema/protocol/CSP change) and its consumers? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (no HTML string assignment, untrusted text bounded, CSP and tests against the production build unchanged) and is the change to spec 002's literal rule a dated decision? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build the story from spec.md, plan.md and the tasks without chat history? [Clarity, Plan §Design, Tasks T001–T009]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and the issue body carry evidence-based per-file added+deleted production ranges with a combined upper bound 122 ≤ 300, excluding only blanks/comments/docs/tests and the generated lockfile? [Scope, Tasks §Story size budget]
- [x] CHK012 — Does the one-story scope fit the budget without hiding foundation work and preserve every scenario and test? [Coverage, Plan §Size Budget]
- [x] CHK013 — Are the required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

One P2 web issue, no epic, no blocker, no human-only step. A main merge deploys the console through the existing D90 CI exception; the PR must say so.
