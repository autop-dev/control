# Autop readiness: Console shell, organisations and runner detail layout

**Purpose**: Review one-PR story feasibility, scope and acceptance coverage.
**Created**: 2026-10-20
**Feature**: [spec.md](../spec.md)
**Review ownership**: authoring requirements review by the operator's
`autop-add-issue` session. [x] means requirements quality accepted, never
implementation complete.

## Required readiness criteria

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec]
- [x] CHK002 — Is every user story independently testable and shippable as ONE pull request against the current codebase? [Coverage, Spec §User Scenarios]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then acceptance scenario? [Coverage, Spec §Requirements]
- [x] CHK004 — Does every acceptance scenario have a named test task in tasks.md tagged with its story (`[USn]`)? [Coverage, Tasks]
- [x] CHK005 — Does every task in tasks.md name the exact file path(s) it changes? [Clarity, Tasks]
- [x] CHK006 — Does every story have at most 12 tasks as well as passing the code sizing gate (split if either limit fails)? [Scope, Tasks]
- [x] CHK007 — Are Foundational-phase tasks assigned to the P1 story, with later stories marked as depending on it? [Consistency, Tasks] (no foundational phase; US3 depends on US2 explicitly)
- [x] CHK008 — Does plan.md name every contract change (schema, API, config key, label, board field) and its consumers? [Completeness, Plan] (none)
- [x] CHK009 — Does the constitution reflect this workspace's architecture invariants and code-review hazards, and does the spec contradict none of them? [Consistency, Constitution]
- [x] CHK010 — Can a fresh agent implement each story from spec.md + plan.md + its `[USn]` tasks alone, with no chat history? [Clarity, Gap]
- [x] CHK011 — Does every story have evidence-based per-file code estimate ranges in tasks.md and its issue body, with a combined upper bound <=300 added + deleted production-code lines across all repos, excluding blank lines, comments, docs and tests? [Scope, Tasks, Issue] (US1 174, US2 135, US3 88, US4 75)
- [x] CHK012 — Has oversized or insufficiently bounded work been split into an epic with individually bounded story sub-issues, preserving acceptance/test coverage, shared contracts and explicit blockers? [Coverage, Spec, Dependencies]
- [x] CHK013 — Are required gates and observed runtime (or unknown) recorded separately, with implementation/review/publication headroom considered and no gate skipped or timeout increased to fit oversized work? [Feasibility, Plan, Issue]

## Feature-specific completeness

- [x] CHK014 — Are the three picker forms (expanded, compact rail, drawer) and the unchanged switch behaviour explicit? [Spec FR-002..005; Tasks T001/T002/T006/T007]
- [x] CHK015 — Is the pinned panel bounded to desktop widths with the chat layout preserved? [Spec FR-001, edge cases; Tasks T003/T005]
- [x] CHK016 — Are nested-project loading, failure and empty states independent of the organisation list? [Spec FR-009; Tasks T010/T014]
- [x] CHK017 — Is the retired route's redirect, the surviving `/projects/*` routes and the current-page marking explicit? [Spec FR-013/014; Tasks T017/T020/T021]
- [x] CHK018 — Is the configured-projects match defined against the reported list with the policy row untouched? [Spec FR-016..019; Tasks T024..T027]
