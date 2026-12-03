# Autop Readiness Checklist: Classify non-code CI failures and rerun them with backoff

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-08
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is each story independently testable and shippable as one PR in its repository (US1 atc, US2 atc, US3 runner) against the epic branch, with US4 a human task? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-023 appear in a Given/When/Then scenario? [Coverage, Spec §Requirements]
- [x] CHK004 — Does each of the twenty-five scenarios have a named test task (or, for US4, a manual-check task) tagged with its story (T005–T006; T015–T017; T024–T025; T028–T031)? [Coverage, Tasks]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks T001–T031]
- [x] CHK006 — Does each story have at most 12 tasks (8, 11, 8, 4) and pass the production-line budget (135, 166, 118, 0)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is the foundational work (the action kind, keys and sequence check) assigned to the P1 story US1, with US2 blocked by US1 and US3 blocked by US2? [Consistency, Tasks §Phase 2, §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (optional wire field and protocol number, action kind and payload, durable keys, escalation policy ids, statuses, notes, App permission, agent verdict file) and the absence of schema/config/label/board/console changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (fenced and reconciled mutation; settle inside the terminal transaction; a runner report never widens policy; bounded sequence; protocol bumped on both sides; core ci_fix semantics preserved; dated decisions with rejected alternatives)? [Consistency, Plan §Constitution Check, DECISIONS.md]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md, the contracts and its `[USn]` tasks without chat history? [Clarity, Contracts]

## Sizing and Feasibility

- [x] CHK011 — Do tasks.md and each issue body carry evidence-based per-file added+deleted production ranges with combined upper bounds 135 (US1), 166 (US2) and 118 (US3) ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Is the work split into an epic with bounded, non-overlapping sub-issues that preserve every scenario, the shared contracts and the explicit blockers (US1 → US2 → US3; atc#51, runner#25)? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are the required gates per repository and the unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

Epic in `autop-dev/atc` with `Integration branch: epic/020-ci-failure-rerun` (branch in atc and runner); US1 P1 atc issue; US2 P1 atc issue blocked by US1 and atc#51; US3 P2 runner issue blocked by US2 and runner#25; US4 P2 `human-task` in atc with no blocker.
