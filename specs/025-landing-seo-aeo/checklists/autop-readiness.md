# Autop Readiness Checklist: Make autop.dev discoverable by search and answer engines

**Purpose**: One PR per story, at most 300 changed production lines excluding comments/tests, complete FR/scenario/test coverage.
**Created**: 2026-10-09
**Feature**: [spec.md](../spec.md)
**Review Ownership**: Checked items mean reviewed requirements quality and filing readiness, not completed implementation.

## Completeness and Coverage

- [x] CHK001 — Does spec.md contain zero unresolved clarification markers? [Completeness, Spec §Clarifications: six recorded decisions]
- [x] CHK002 — Is every story independently testable and shippable as one PR (US1–US6 against `epic/025-landing-seo-aeo`; US7 operator-only)? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-001–FR-022 appear in a Given/When/Then scenario? [Coverage, analysis.md §Coverage]
- [x] CHK004 — Does every scenario have a named test task tagged with its story? [Coverage, Tasks T001–T005, T013–T014, T019–T020, T026–T027, T033–T034, T039–T040, T045–T046]
- [x] CHK005 — Does every task name exact target file paths? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks (12/6/7/7/6/6/2) and pass the production-line budget? [Scope, Tasks §Story size budgets]
- [x] CHK007 — Is US1 the foundation and are US2–US6 chained as dependents, with US7 blocked by US6 and the epic release? [Consistency, Tasks §Dependencies]
- [x] CHK008 — Does plan.md name every contract change (new public URLs, `firebase.json` header rules, landing `AGENTS.md` link policy) and the absence of schema/API/config/protocol/label/board changes? [Completeness, Plan §Contract Changes]
- [x] CHK009 — Is the spec consistent with the constitution (no credential, state, intake or protocol change; story PRs never deploy; D84 deploy only from the epic release; human task for console registration)? [Consistency, Plan §Constitution Check]
- [x] CHK010 — Can a fresh implementer build each story from spec.md, plan.md, contracts/content.md and its tasks without chat history? [Clarity, Contract declared in inputs.json]

## Sizing and Feasibility

- [x] CHK011 — Do tasks and issue bodies carry evidence-based per-file added+deleted production ranges with combined upper bounds 242/130/224/220/191/193 ≤ 300, excluding only blanks/comments/docs/tests/binaries? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Has the oversized work (two content pages in one story would reach ≈340 lines) been split into an epic with bounded, sequential stories that preserve every scenario and test? [Coverage, DECISIONS.md "One story per content page"]
- [x] CHK013 — Are the required gates and observed/unknown runtime recorded separately, with no gate skipped or timeout raised? [Feasibility, Plan §Verification and Runtime]

## Notes

Epic in `autop-dev/landing` with `Integration branch: epic/025-landing-seo-aeo`; six story sub-issues in `landing`, one `human-task` sub-issue in `landing`.
