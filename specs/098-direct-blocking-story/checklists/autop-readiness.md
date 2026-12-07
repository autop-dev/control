# Autop readiness checklist: 098 direct blocking story

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-12-07
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (US1–US3 one atc PR each into the epic branch; US4 one runner PR; US5 one skills PR) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one acceptance scenario? (FR-001 US1 S1–S4; FR-002 S5, S6; FR-003 S4, S7; FR-004 S8; FR-005 S9; FR-006 US2 S1, S2; FR-007 S3–S5; FR-008 S6–S8; FR-009 S9; FR-010 US3 S1, S5; FR-011 S2; FR-012 S3, S4; FR-013 US4 S1–S3; FR-014 S4; FR-015 S5; FR-016 S6; FR-017 US5 S1–S3) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task tagged with its story? (US1: T105–T107; US2: T204–T206; US3: T304–T306; US4: T405, T406; US5: T502) [Coverage, Tasks]
- [x] CHK005 — Does every task name the exact file path(s) it changes? (one atc test module in T205 is located by a stated search) [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks and pass the sizing gate? (US1 8 tasks, 79–143; US2 7, 31–59; US3 7, 48–68; US4 7, 28–53; US5 2, 0) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story? (no Foundational phase; US3 blocked by US1 and US2) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers) [Completeness, Plan]
- [x] CHK009 — Does the spec contradict no constitution invariant? (plan §Constitution Check; protocol bumped in both repositories) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its tasks alone? (plan names every seam with its line at the read commits) [Clarity, Gap]
- [x] CHK011 — Does every story have per-file estimate ranges with a total under 300? (tasks.md §Story size budget) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized work been split? (five bounded stories under one epic) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are gates and runtime recorded separately, with no gate skipped or timeout raised? (tasks.md; runtimes marked unknown) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified? (none; the post-release check is in spec.md and is not a task) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified with `wc -c` on the prepared bodies) [Scope, Issue]
- [x] CHK016 — Does any task bind to a `contracts/` or `inputs/` file not declared in `inputs.json`? (none) [Completeness, Tasks]
- [x] CHK017 — No `[USn]` task needs a browser, a signed-in session, a screenshot or DevTools? (none) [Feasibility, Tasks]
