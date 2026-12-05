# Autop readiness checklist: 096 cross-repository parent read

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-12-05
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (one story, one atc PR to `main`) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? (FR-001 S10; FR-002 S1–S4; FR-003 S10; FR-004 S5, S7–S9; FR-005 S5–S8; FR-006 S11; FR-007 S9, S12; FR-008 preamble of the scenarios, S1) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? (S1, S3, S11 in T109; S2, S12 in T107; S4 in T110; S5 in T109, T110; S6 in T108, T109; S7, S8 in T108; S9 in T108, T109; S10 in T107, T109) [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate? (US1 11 tasks, 89–170 lines) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? (single story; no foundational phase) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers: none; two new refusal texts, optional keywords) [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? (plan §Constitution Check) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? (plan names every seam with its line at `36a02f2`) [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md, with a combined upper bound <=300? (US1 170) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues? (not oversized; standalone) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime recorded separately, with headroom considered and no gate skipped or timeout increased? (tasks.md §Story size budget; runtimes marked unknown) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified by a concrete Human intervention section? (no human task; the post-release check is in spec.md and is not a task) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified with `wc -c` on the prepared body) [Scope, Issue]
- [x] CHK016 — Does any task bind to a `contracts/` or `inputs/` file not declared in `inputs.json`? (none; the feature has no such file) [Completeness, Tasks]
