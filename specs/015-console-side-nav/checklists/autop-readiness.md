# Autop Readiness Checklist: Console side navigation with icons, collapse and a phone drawer

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-07 (revised the same day)
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications]
- [x] CHK002 — Is every story independently testable and shippable as one PR against `epic/015-console-side-nav` in `autop-dev/web`? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-013 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does every scenario S1.1–S1.8 and S2.1–S2.6 have a named test task tagged with its story? [Coverage, Tasks T001–T006, T010–T014, T018]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks (10 and 8) and pass the production-line budget (upper bounds 240 and 155)? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is US1 the foundation and is US2 marked as depending on it (blocked-by)? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (markup ids/classes consumed by tests and styles, the new `NavIcons` module) and the absence of schema/API/config/protocol/label/board/dependency changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (no credential, state, intake or protocol change; no browser storage; D90 deploy only from the epic release PR; decisions in this feature's DECISIONS.md)? [Consistency, Plan §Constitution Check]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md, research.md and its tasks without chat history? [Clarity, Plan §Design, Tasks T007–T008, T015–T017]

## Sizing and Feasibility

- [x] CHK011 — Do tasks.md and the issue bodies carry evidence-based per-file added+deleted production ranges (US1: App.tsx 90–130, App.css 6–18, shell.css 55–90; US2: App.tsx 30–45, NavIcons.tsx 30–50, shell.css 36–55, App.css 0–4) with combined upper bounds 240 and 155 ≤ 300, excluding only blanks/comments/docs/tests? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Has the oversized combined work (240–390) been split into an epic with two bounded, sequential stories that preserve every scenario and test, with the integration branch and the blocker recorded? [Coverage, DECISIONS.md "An epic with two sequential web stories"]
- [x] CHK013 — Are the required gates and unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

Epic in `autop-dev/web` with `Integration branch: epic/015-console-side-nav`; two story sub-issues in `web`, both P2 on the board (P1 in the spec denotes foundation rank only, as in spec 006), the second blocked by the first.
