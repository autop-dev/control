# Autop readiness checklist: Declared gates

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-10-23
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Zero `[NEEDS CLARIFICATION]` markers in spec.md. [Completeness, Spec §Clarifications]
- [x] CHK002 — Each story is independently testable and shippable as ONE pull request in ONE repository. [Coverage, Tasks §Dependencies: US1 atc, US2 runner, US3 atc, US4 runner, US5 skills]
- [x] CHK003 — Every FR-### appears in at least one Given/When/Then scenario. [Coverage, analysis.md §Coverage]
- [x] CHK004 — Every acceptance scenario has a named test task tagged with its `[USn]`. [Coverage, T104, T203, T305–T307, T406–T407, T503 (US5 is documentation, verified by reading and validation)]
- [x] CHK005 — Every task names exact file paths. [Clarity, Tasks]
- [x] CHK006 — Each story has at most 12 tasks and passes the sizing gate. [Scope, Tasks §Story size budgets: 5/4/8/8/3 tasks; upper bounds 85/75/225/260/0]
- [x] CHK007 — Foundational work is owned by a story: the parser contract is US3's (atc) and US4's (runner) first task. [Consistency]
- [x] CHK008 — plan.md names every contract change and consumer. [Completeness, Plan §Contracts and consumers]
- [x] CHK009 — No constitution principle is contradicted; the V core-semantics change has root decision C82. [Consistency, Plan §Constitution Check]
- [x] CHK010 — A fresh agent can implement each story from spec + plan + tasks + the declared contract. [Clarity, inputs.json]
- [x] CHK011 — Per-file estimates are evidence-based with combined upper bounds <=300. [Scope]
- [x] CHK012 — Multi-story cross-repo work is an epic with an integration branch and release order; independent single-story fixes are standalone. [Coverage, Plan §Rollout, DECISIONS]
- [x] CHK013 — Gates and observed runtime are recorded separately from size, with headroom. [Feasibility, Plan §Verification and runtime]
