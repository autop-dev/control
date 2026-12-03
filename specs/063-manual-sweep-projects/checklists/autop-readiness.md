# Autop readiness checklist: Sweep now for manual-only projects

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-11-10
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Zero `[NEEDS CLARIFICATION]` markers in spec.md. [Completeness, Spec §Clarifications]
- [x] CHK002 — Each story is independently testable and shippable as ONE pull request in ONE repository. [Coverage, Tasks §Dependencies: US1 atc, US2 web]
- [x] CHK003 — Every FR-### appears in at least one Given/When/Then scenario. [Coverage, analysis.md §Coverage]
- [x] CHK004 — Every acceptance scenario has a named test task tagged with its `[USn]`. [Coverage, T106–T107, T204–T205]
- [x] CHK005 — Every task names exact file paths. [Clarity, Tasks]
- [x] CHK006 — Each story has at most 12 tasks and passes the sizing gate. [Scope, Tasks §Story size budgets: 8/6 tasks; upper bounds 64/53]
- [x] CHK007 — Foundational work (the payload field) is US1's; US2 is Blocked-by US1. [Consistency]
- [x] CHK008 — plan.md names every contract change and consumer (payload field, state key, starter value and creation default, log line, console texts; no protocol change). [Completeness, Plan §Contracts and consumers]
- [x] CHK009 — No constitution principle is contradicted; the creation-default and one-shot decisions are dated with rejected alternatives. [Consistency, Plan §Constitution Check, DECISIONS]
- [x] CHK010 — A fresh agent can implement each story from spec + plan + tasks alone. [Clarity]
- [x] CHK011 — Per-file estimates are evidence-based (named functions and their current sizes) with combined upper bounds <=300. [Scope]
- [x] CHK012 — Multi-story cross-repo work is one epic with an integration branch in both repositories and a release order. [Coverage, Plan §Rollout, DECISIONS]
- [x] CHK013 — Gates and observed runtime are recorded separately from size, with headroom (atc suite CPU-bound, web `npm test` local). [Feasibility, Plan §Verification and runtime]
