# Autop Readiness Checklist: Console UX audit and proposal

**Created**: 2026-10-16

**Feature**: [spec.md](../spec.md)

**Ownership**: Reviewer-owned requirements-quality checks. Generated unchecked, then approved by the parent-session reviewer after inspecting spec/plan/tasks and source evidence. Checked means authored contract quality, not completed product work.

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate (split if either limit fails)? [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan]
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md and its issue body, with a combined upper bound <=300 added + deleted production-code lines across all repos, excluding blank lines, comments, docs and tests? [Scope, Tasks, Issue]
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues, preserving acceptance/test coverage, shared contracts and explicit blockers? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime (or unknown) recorded separately, with implementation/review/publication headroom considered and no gate skipped or timeout increased to fit oversized work? [Feasibility, Plan, Issue]

## Applicability and evidence

- CHK007: N/A, satisfied when reviewed: no foundational production phase and only one story.
- CHK012: N/A, satisfied when reviewed: one bounded docs story, 0 production lines; no oversized implementation or epic.
- CHK004: The seven named document acceptance reviews are the scenario tests; T007 owns them. No new tests merely mirror prose.
- CHK008: No schema/API/protocol/config/label/board-field contract changes. Output and evidence contracts are inline in plan.md.
- CHK011: Four Markdown outputs each 0–0 production lines, copied into the issue brief; no lockfile exception used.
- CHK013: Existing web gates required; observed current runtime unknown, historical 6–9 min explicitly non-current; headroom and re-planning rule stated.
- Publication/issue creation remains pending operator approval and is separate from these requirements-quality checks.
