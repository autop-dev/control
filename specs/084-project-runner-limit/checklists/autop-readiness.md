# Autop readiness checklist: 084 project runner limit

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-11-22
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (US1 one atc PR to `main`; US2 one web PR to `main`; US2 hides itself on an older plane) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? (FR-001 S1.8; FR-002 S1.3; FR-003 S1.1/S1.2/S1.4; FR-004 S1.5; FR-005 S1.6; FR-006 S1.7; FR-007 S1.8–S1.11; FR-008 S1.12; FR-009 S1.8; FR-010 S1.8/S1.9; FR-011 S1.1 (claims run over the unchanged protocol); FR-012 S2.1–S2.3; FR-013 S2.4–S2.7; FR-014 S2.8) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? (S1.1–S1.7, S1.12 in T105; S1.8–S1.12 in T106; S2.1–S2.8 in T204) [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? (including `src/styles/projects.css` for the panel styles) [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate? (US1 7 tasks, 149–243 lines; US2 5 tasks, 85–160 lines) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? (no foundational phase; stories independent) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers) [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? (plan §Constitution Check, all pass) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? (plan gives the table, predicate, route, fields and copy with file:line seams) [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md, with a combined upper bound <=300? (US1 243, US2 160) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues? (≈400 lines combined → two stories under one epic) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime recorded separately, with headroom considered and no gate skipped or timeout increased? (tasks.md §Story size budget) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified by a concrete Human intervention section? (no human task; visual verification is a PR note) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified at filing with `wc -c`) [Scope, Issue]
