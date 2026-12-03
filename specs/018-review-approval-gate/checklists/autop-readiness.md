# Autop Readiness Checklist: Review approval gate per repository

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-07
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is each story independently testable and shippable as one PR in its repository (US1 atc, US2 runner) against the epic branch? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-014 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does each of the fifteen scenarios have a named test task tagged with its story (T003, T007–T009; T012, T016–T018)? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T020]
- [x] CHK006 — Does each story have at most 12 tasks (11 and 9) and pass the production-line budget (141 and 88)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the foundational wire contract assigned to the P1 story (T006) and US2 explicitly blocked by US1? [Consistency, Tasks §Phase 2, §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (configuration key and message, packet field, `min_protocol`, protocol 13, internal keyword arguments) and the absence of schema/API/label/board/console changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (fencing, recording and mutation paths unchanged; a runner report never widens policy; protocol bumped on both sides; default prompts byte-identical; dated decisions with rejected alternatives)? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md, the contracts and its `[USn]` tasks without chat history? [Clarity, Contracts]

## Sizing and Feasibility

- [x] CHK011 — Do tasks.md and each issue body carry evidence-based per-file added+deleted production ranges with combined upper bounds 141 (US1) and 88 (US2) ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Is the work split into an epic with two bounded, non-overlapping story sub-issues that preserve every scenario, the shared wire contract and the explicit US1 → US2 blocker? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are the required gates per repository and the unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

Epic in `autop-dev/atc` with `Integration branch: epic/018-review-approval-gate` (branch in atc and runner); US1 P1 atc issue, US2 P2 runner issue blocked by US1; no human-only step.
