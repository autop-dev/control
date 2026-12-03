# Autop Readiness Checklist: Hold escalation cause and re-run gate

**Purpose**: Autop readiness — one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task
**Created**: 2026-10-09
**Feature**: [spec.md](../spec.md)

**Review Ownership**: reviewer-owned requirements-quality artifact; `[x]` means the criterion is satisfied for requirements quality, not that implementation is done.

## Spec

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers. [Completeness, Spec]
- [x] CHK002 — Each of the two stories is independently testable and shippable as ONE atc pull request against the integration branch (disjoint files, no shared helper). [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001..FR-009 appears in at least one Given/When/Then scenario (each FR cites its S-ids). [Coverage, Spec §Requirements]

## Tasks

- [x] CHK004 — Every acceptance scenario S1.1–S1.5 and S2.1–S2.5 has a named test task tagged with its story (T003, T008). [Coverage, Tasks]
- [x] CHK005 — Every task names the exact atc file path(s) it changes. [Clarity, Tasks]
- [x] CHK006 — Each story has 5 tasks (≤12) and passes the sizing gate (US1 upper bound 80, US2 upper bound 70). [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the stories are independent and no blocker is invented. [Consistency, Tasks]

## Plan and constitution

- [x] CHK008 — plan.md names every contract change (settlement group ordering, `hold_verification` detail field, builder refusal reasons, HTTP 422 mapping) and its consumers (outbox, console, sweep, intake). [Completeness, Plan]
- [x] CHK009 — The constitution reflects the workspace's invariants and the spec contradicts none (workspace scope, redaction, fenced outbox, holds preserved, no protocol change). [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement each story from spec.md + plan.md + its `[USn]` tasks alone; contracts/ give the exact texts. [Clarity, Gap]
- [x] CHK011 — Per-file evidence-based estimates exist in tasks.md and will be copied to each issue body; combined upper bounds 80 and 70 (≤300), tests excluded but required. [Scope, Tasks, Issue]
- [x] CHK012 — No oversized or unbounded work remains; the two bugs are two bounded stories under one epic with explicit (empty) dependencies. [Coverage, Spec, Dependencies]
- [x] CHK013 — Required ATC gates and their observed runtime (unknown here; atc docs report about 1.5 min pytest) are recorded separately from code size; no gate skipped or timeout raised. [Feasibility, Plan, Issue]

## Notes

- Reviewed 2026-10-09 in the authoring session after `/speckit-analyze` (three LOW/MEDIUM remediations applied).
