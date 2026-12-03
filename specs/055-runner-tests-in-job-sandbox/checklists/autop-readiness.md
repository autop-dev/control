# Autop readiness checklist: The runner's own test suite passes inside an Autop job

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-10-20
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run beyond the reproduction recorded in research.md §3.

## Reviewed criteria

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec §Clarifications: four decisions recorded]
- [x] CHK002 — Is the story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Tasks §Dependencies and delivery: one PR to runner `main`]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then scenario? [Coverage, FR-001..004 → S1.1..S1.4; FR-005 is the boundary T006 checks; analysis.md §Coverage]
- [x] CHK004 — Does every acceptance scenario have a named test task tagged `[US1]`? [Coverage, Tasks T003 (S1.1, S1.2), T004 (S1.3), T005 (S1.4 is a documentation scenario verified by reading)]
- [x] CHK005 — Does every task name the exact file path(s) it changes? [Clarity, Tasks T001–T006]
- [x] CHK006 — Does the story have at most 12 tasks and pass the code sizing gate? [Scope, Tasks §Story size budgets: 6 tasks, 0 production lines, upper bound 10]
- [x] CHK007 — Foundational-phase tasks: none; the single story is self-contained. [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? [Completeness, Plan §Contracts and consumers: none]
- [x] CHK009 — Does the spec contradict no constitution principle? [Consistency, Plan §Constitution Check: PASS]
- [x] CHK010 — Can a fresh agent implement the story from spec.md + plan.md + tasks alone? [Clarity, Plan §Design and sequence steps 1–5, quickstart.md]
- [x] CHK011 — Are per-file code estimates evidence-based with a combined upper bound <=300? [Scope, Tasks §Story size budgets]
- [x] CHK012 — Oversized work split into an epic? Not applicable: one bounded story. [Coverage]
- [x] CHK013 — Are required gates and observed runtime recorded separately from size, with headroom and no gate skipped? [Feasibility, Plan §Verification and runtime; Tasks §Story size budgets]

## Notes

- The AGENTS.md change (FR-004) is documentation; its scenario is verified by reading, and the reviewer applies it to the PR body.
