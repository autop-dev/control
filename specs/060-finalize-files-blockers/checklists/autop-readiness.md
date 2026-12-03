# Autop readiness checklist: Finalize files the defects it finds

**Purpose**: Pre-proposal requirements-quality review: one PR per story, <=300 changed production lines, FR/scenario/test coverage.
**Created**: 2026-11-05
**Feature**: [spec.md](../spec.md)

**Review Ownership**: Author acting as requirements reviewer. `[x]` means requirements quality was reviewed and satisfied; it does not mean implementation is complete. No product tests were run.

## Reviewed criteria

- [x] CHK001 — Zero `[NEEDS CLARIFICATION]` markers in spec.md. [Completeness, Spec §Clarifications]
- [x] CHK002 — Each story is independently testable and shippable as ONE pull request in ONE repository. [Coverage, Tasks §Dependencies: US1 atc, US2 atc, US3 atc, US4 runner]
- [x] CHK003 — Every FR-### appears in at least one Given/When/Then scenario. [Coverage, analysis.md §Coverage]
- [x] CHK004 — Every acceptance scenario has a named test task tagged with its `[USn]`. [Coverage, T106–T107, T204–T205, T306–T307, T406–T407]
- [x] CHK005 — Every task names exact file paths. [Clarity, Tasks]
- [x] CHK006 — Each story has at most 12 tasks and passes the sizing gate. [Scope, Tasks §Story size budgets: 8/6/8/8 tasks; upper bounds 227/224/204/217]
- [x] CHK007 — Foundational work (contract, validator, record shapes, protocol) is US1's; US2, US3 and US4 are Blocked-by US1. [Consistency]
- [x] CHK008 — plan.md names every contract change and consumer (wire field, worktree file, outbox kind and payloads, records, GitHub artefacts, protocol range). [Completeness, Plan §Contracts and consumers]
- [x] CHK009 — No constitution principle is contradicted; the finalize-contract change has a dated decision with its rejected alternative. [Consistency, Plan §Constitution Check, DECISIONS]
- [x] CHK010 — A fresh agent can implement each story from spec + plan + tasks + the declared contract. [Clarity, inputs.json]
- [x] CHK011 — Per-file estimates are evidence-based (named model modules and their sizes) with combined upper bounds <=300. [Scope]
- [x] CHK012 — Multi-story cross-repo work is one epic with an integration branch in both repositories and a release order. [Coverage, Plan §Rollout, DECISIONS]
- [x] CHK013 — Gates and observed runtime are recorded separately from size, with headroom (runner suite 8/26–30 min noted as budget). [Feasibility, Plan §Verification and runtime]
