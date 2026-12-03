# Autop readiness checklist: Spec pin resolves against the project's control repo by id

**Purpose**: Pre-filing requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-10-22
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Does spec.md contain zero `[NEEDS CLARIFICATION]` markers? [Completeness, Spec §Clarifications: five questions resolved from code]
- [x] CHK002 — Is the one story independently testable and shippable as ONE pull request against atc main? [Coverage, Spec §User Story 1; Tasks §Dependencies]
- [x] CHK003 — Does every FR-### appear in at least one Given/When/Then scenario? [Coverage, Spec §Requirements; analysis.md §Coverage]
- [x] CHK004 — Does every acceptance scenario (six) have a named test task tagged `[US1]`? [Coverage, Tasks T006–T007]
- [x] CHK005 — Does every task name the exact file path(s) it changes? [Clarity, Tasks T001–T009]
- [x] CHK006 — Does the story have at most 12 tasks and pass the code sizing gate? [Scope, Tasks §Story size budgets: 9 tasks, <= 100 lines]
- [x] CHK007 — Foundational phase: none; the single story owns every task. [Consistency, Tasks]
- [x] CHK008 — Does plan.md name every contract change and its consumers? [Completeness, Plan §Contracts and consumers: the `Spec:` grammar (CLI, chat, skills) and `ref_line`; no API/SQL/wire change]
- [x] CHK009 — Does the constitution reflect the invariants, and does the spec contradict none? [Consistency, Plan §Constitution Check; DECISIONS.md records the core-guard change]
- [x] CHK010 — Can a fresh agent implement the story from spec.md + plan.md + tasks.md alone? [Clarity, Plan §Design names functions, signatures, messages and fixtures]
- [x] CHK011 — Per-file estimate ranges with a combined upper bound <= 300 in tasks.md and the issue body? [Scope, Tasks §Story size budgets: 58–96, bound 100]
- [x] CHK012 — Oversized or unbounded work split? [Coverage: none to split; one bounded story]
- [x] CHK013 — Required gates and observed runtime (or unknown) recorded separately, with headroom and no skipped gate or raised timeout? [Feasibility, Plan §Verification and runtime; Tasks §Required gates]
- [x] CHK014 — Is the fail-closed behaviour of the new read specified for 404, another id, other refusals, malformed answers and outages? [Safety, Spec FR-005, Edge Cases; Plan §Design]
- [x] CHK015 — Is "nothing fetched from a body-supplied name" an explicit requirement with a test and a self-review step? [Security, Spec FR-003; Tasks T006, T008]
- [x] CHK016 — Is the divergence from the core's name-string guard recorded with rejected alternatives? [Semantics, DECISIONS.md]

## Notes

16/16 criteria satisfied. Implementation tasks intentionally remain unchecked.
