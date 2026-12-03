# Autop readiness checklist: 089 pre-review convergence

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-11-29
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (US1 and US2 one atc PR each into the integration branch; US3 one runner PR to `main`; an older runner renders the new anchor, a newer runner without it behaves as today) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? (FR-001 S1.1; FR-002 S1.4/S1.5; FR-003 S1.7; FR-004 S1.6; FR-005 S1.2; FR-006 S1.3; FR-007 S2.1; FR-008 S2.2–S2.4; FR-009 S2.5; FR-010 S2.2 with SC-003; FR-011 S2.6; FR-012 S3.1; FR-013 S3.2/S3.3; FR-014 S3.4) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? (S1.1–S1.7 in T105; S2.1–S2.5 in T204; S2.6 in T205; S3.1–S3.4 in T303) [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate? (US1 6 tasks, 45–92 lines; US2 6 tasks, 25–50 lines; US3 4 tasks, 8–18 lines) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? (storage T101–T102 in US1; US2 depends on US1; US3 independent and in another repository) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers) [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? (plan §Constitution Check, all pass; divergence from the core recorded in DECISIONS.md) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? (plan gives helper names, call sites, the block's text and the two sentences) [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md, with a combined upper bound <=300? (US1 92, US2 50, US3 18) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues? (three stories under one epic; split by repository and by the storage dependency, not by size) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime recorded separately, with headroom considered and no gate skipped or timeout increased? (tasks.md §Story size budget; runner full-suite local runtime marked unknown) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified by a concrete Human intervention section? (no human task; no visual verification) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified with `wc -c` before filing) [Scope, Issue]
- [x] CHK016 — Does any task bind to a `contracts/` or `inputs/` file not declared in `inputs.json`? (none; the feature has no such file) [Completeness, Tasks]
