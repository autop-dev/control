# Autop readiness checklist: A refused coder mention or human feedback answers on the PR

**Purpose**: Pre-filing requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-10-22
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec §Clarifications: five questions resolved from code]
- [x] CHK002 — Is the one story independently testable and shippable as ONE pull request against atc main? [Coverage, Spec §User Story 1; Tasks §Dependencies]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then scenario? [Coverage, Spec §Requirements; analysis.md §Coverage]
- [x] CHK004 — Does every acceptance scenario (eight) have a named test task tagged `[US1]`? [Coverage, Tasks T005–T008]
- [x] CHK005 — Does every task name the exact file path(s) it changes? [Clarity, Tasks T001–T009]
- [x] CHK006 — Does the story have at most 12 tasks and pass the code sizing gate? [Scope, Tasks §Story size budgets: 9 tasks, <= 80 lines]
- [x] CHK007 — Foundational phase: none; the single story owns every task. [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? [Completeness, Plan §Contracts and consumers: the comment token, the delivery note wording; no API/SQL/wire change]
- [x] CHK009 — Does the constitution reflect the invariants, and does the spec contradict none? [Consistency, Plan §Constitution Check; DECISIONS.md records the divergence from note-only refusals]
- [x] CHK010 — Can a fresh agent implement the story from spec.md + plan.md + tasks.md alone? [Clarity, Plan §Design names functions, constants, dedup/token shapes, wiring points and fixtures]
- [x] CHK011 — Per-file estimate ranges with a combined upper bound <= 300 in tasks.md and the issue body? [Scope, Tasks §Story size budgets: 44–72, bound 80]
- [x] CHK012 — Oversized or unbounded work split? [Coverage: none to split; one bounded story]
- [x] CHK013 — Required gates and observed runtime (or unknown) recorded separately, with headroom and no skipped gate or raised timeout? [Feasibility, Plan §Verification and runtime; Tasks §Required gates]
- [x] CHK014 — Is loop safety specified and tested (bots, the plane's own marker, the reply redelivered)? [Safety, Spec FR-005, S4, S7; Tasks T006, T007]
- [x] CHK015 — Is idempotency specified at both layers (outbox dedup key and comment token) and tested under redelivery? [Durability, Spec FR-003, S3; Tasks T006]
- [x] CHK016 — Is the reason text bounded and redacted, with a test using token and URL shapes? [Secrets, Spec FR-006, S6; Tasks T008]
- [x] CHK017 — Is the silent set enumerated with rationale and a default-to-reply rule? [Scope, Spec §Clarifications, Edge Cases; research.md table; DECISIONS.md]
- [x] CHK018 — Is the issue-side exclusion stated with its follow-up path? [Boundaries, Spec §Clarifications; Tasks §Dependencies and delivery]

## Notes

18/18 criteria satisfied. Implementation tasks intentionally remain unchecked.
