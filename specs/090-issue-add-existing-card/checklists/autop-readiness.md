# Autop readiness checklist: 090 issue add, existing card

**Purpose**: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-11-29
**Feature**: [spec.md](../spec.md) · [plan.md](../plan.md) · [tasks.md](../tasks.md)

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? (one story, one runner PR to `main`) [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? (FR-001 S1; FR-002 S1/S4; FR-003 S1–S3; FR-004 S1/S2; FR-005 S1–S3; FR-006 S5; FR-007 S6/S7) [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? (S1–S7 in T104) [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate? (US1 5 tasks, 30–60 lines) [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? (single story; no foundational phase) [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? (§Contracts and consumers: one note line; the skill reads only `created <url>` and the exit code) [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? (plan §Constitution Check; divergence from the core recorded in DECISIONS.md) [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? (plan gives the query, the helper signature, the note text and the call site) [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md, with a combined upper bound <=300? (US1 60) [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues? (not oversized; standalone) [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime recorded separately, with headroom considered and no gate skipped or timeout increased? (tasks.md §Story size budget; runner full-suite local runtime marked unknown) [Feasibility, Plan, Issue]
- [x] CHK014 — Is every human-task justified by a concrete Human intervention section? (no human task; no visual verification) [Feasibility, Issue]
- [x] CHK015 — Is every issue body under its ceiling with the machine lines present? (verified with `wc -c` before filing) [Scope, Issue]
- [x] CHK016 — Does any task bind to a `contracts/` or `inputs/` file not declared in `inputs.json`? (none; the feature has no such file) [Completeness, Tasks]
