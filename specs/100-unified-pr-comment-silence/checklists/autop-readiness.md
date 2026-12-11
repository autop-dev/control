# Autop readiness checklist: 100 unified PR comment silence

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-12-11
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (US1: one atc PR into `main`) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one acceptance scenario? (FR-001 S1; FR-002 S2; FR-003 S4; FR-004 S3, S5; FR-005 S6, S7; FR-006 S4; FR-007 S2 and the unchanged role-handle suite; FR-008 S1) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task tagged with its story? (S1 T105, T107; S2 T105; S3–S5 T106; S6, S7 T105) [Coverage, Tasks]
- [x] CHK005 — Does every task name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks and pass the sizing gate? (US1 8 tasks, 24–50) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story? (no Foundational phase) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (no wire, schema or reply-text contract changes; plan §Constitution Check) [Completeness, Plan]
- [x] CHK009 — Does the spec contradict no constitution invariant? (plan §Constitution Check) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its tasks alone? (plan names every seam with its line at `16e2d22`) [Clarity, Gap]
- [x] CHK011 — Does every story have per-file estimate ranges with a total under 300? (tasks.md §Story size budget) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized work been split? (not oversized: one story) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are gates and runtime recorded separately, with no gate skipped or timeout raised? (tasks.md; runtimes marked unknown) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified? (none) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified with `wc -c` on the prepared body) [Scope, Issue]
- [x] CHK016 — Does any task bind to a `contracts/` or `inputs/` file not declared in `inputs.json`? (none) [Completeness, Tasks]
- [x] CHK017 — No `[USn]` task needs a browser, a signed-in session, a screenshot or DevTools? (none) [Feasibility, Tasks]
