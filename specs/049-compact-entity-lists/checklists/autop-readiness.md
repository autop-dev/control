# Autop readiness: Compact entity lists

**Purpose**: Review one-PR story feasibility, scope and acceptance coverage.
**Created**: 2026-10-15
**Feature**: [spec.md](../spec.md)
**Review ownership**: authoring requirements review explicitly requested by the
person. [x] means requirements quality accepted, never implementation complete.

## Required readiness criteria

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

## Feature-specific completeness

- [x] CHK014 — Are separate-page navigation, direct links, refresh and return behavior explicit for both entities? [Spec FR-003; Plan design; Tasks T004/T011]
- [x] CHK015 — Are wrong/missing identifiers and mutation success/refusal outcomes specified without changing permission boundaries? [Spec FR-004/007; Tasks T004/T005/T012]
- [x] CHK016 — Are summary field assumptions, existing detail preservation and no API changes stated consistently? [Spec intake/FR-002/004; Plan design; contracts/navigation.md]
- [x] CHK017 — Are desktop/mobile sizes, wrapping, focus and screenshot artifact requirements explicit? [Spec SC-001/004; Tasks T007/T014 and gates]
- [x] CHK018 — Are task-bound extra files declared and raw-byte hashes provided? [Plan Project Structure; inputs.json]

## Notes

No foundational phase: CHK007 is satisfied by explicit independence. US1 and US2
are 8/7 tasks with 240/150 upper bounds. Gate runtimes are unknown for product
work; control results are reported in analysis.md. Spec-kit implementation may
read but must not change this checklist's review markers.
