# Autop readiness checklist: 099 filer assignee

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-12-09
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (US1 one atc PR; US2 one runner PR; US3 one web PR; US4 one skills PR; all direct into `main`) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one acceptance scenario? (FR-001 US1 S1, S2; FR-002 S3; FR-003 S2, S6; FR-004 S4, S5; FR-005 S7; FR-006 S8; FR-007 S9, S11; FR-008 S9, S10; FR-009 S12; FR-010 S13; FR-011 US1 S14, US2 S7; FR-012 US2 S1, S2; FR-013 S3; FR-014 S4–S6; FR-015 US3 S1; FR-016 US3 S2, S3; FR-017 US4 S1, S2) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task tagged with its story? (US1: T107–T110; US2: T205, T206; US3: T303; US4: T402) [Coverage, Tasks]
- [x] CHK005 — Does every task name the exact file path(s) it changes? (the web settings test file is located by a stated search with a stated default; the filing item view by the component named) [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks and pass the sizing gate? (US1 11 tasks, 122–200; US2 7, 40–67; US3 4, 17–32; US4 2, 0) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story? (no Foundational phase; US2 and US3 blocked by US1, US4 by US2) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts) [Completeness, Plan]
- [x] CHK009 — Does the spec contradict no constitution invariant? (plan §Constitution Check; protocol maximum raised in both repositories) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its tasks alone? (plan names every seam with its line at the read commits) [Clarity, Gap]
- [x] CHK011 — Does every story have per-file estimate ranges with a total under 300? (tasks.md §Story size budget) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized work been split? (four bounded stories under one epic, one per repository) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are gates and runtime recorded separately, with no gate skipped or timeout raised? (tasks.md; runtimes marked unknown where not measured) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified? (none; the post-release check is in spec.md and is not a task) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified with `wc -c` on the prepared bodies) [Scope, Issue]
- [x] CHK016 — Does any task bind to a `contracts/` or `inputs/` file not declared in `inputs.json`? (none; the contract delta is in plan.md) [Completeness, Tasks]
- [x] CHK017 — No `[USn]` task needs a browser, a signed-in session, a screenshot or DevTools? (web tests use mocked API responses; the visual check is a post-release person step) [Feasibility, Tasks]
