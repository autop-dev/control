# Autop Readiness Checklist: Reposition the landing page for solo developers

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-07
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is every story independently testable and shippable as one PR (US1–US5 against the epic branch; US6 operator-only)? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-016 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does every scenario have a named test task tagged with its story? [Coverage, Tasks T001–T003, T010–T011, T017–T018, T025–T026, T033, T040–T041]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks and pass the production-line budget? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is US1 the foundation and are US2–US5 chained as dependents, with US6 independent? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (new `/install` URL, test-server clean URLs, `AGENTS.md` link policy) and the absence of schema/API/config/protocol/label/board changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (no credential, state, intake or protocol change; D84 deploy only from the epic release PR; human task for production config)? [Consistency, Plan §Constitution Check]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md, contracts/content.md and its tasks without chat history? [Clarity, Contract]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and issue bodies carry evidence-based per-file added+deleted production ranges with combined upper bounds 260/210/270/140/180 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Has the oversized rewrite been split into an epic with bounded, sequential stories that preserve every scenario and test? [Coverage, DECISIONS.md "Five landing stories on an epic"]
- [x] CHK013 — Are the required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

Epic in `autop-dev/landing` with `Integration branch: epic/013-landing-repositioning`; five story sub-issues in `landing`, one `human-task` sub-issue in `atc`.
