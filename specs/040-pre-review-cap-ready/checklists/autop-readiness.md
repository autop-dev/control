# Autop readiness checklist: Hand a draft to review at the pre-review round cap

Run on 2026-10-10 after plan.md, tasks.md and analysis.md, as `/speckit-checklist autop readiness: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers. [Completeness, Spec]
- [x] CHK002 — The one user story is independently testable and shippable as ONE pull request in `autop-dev/atc` against `main`. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001…FR-011 appears in at least one Given/When/Then scenario (analysis.md coverage table). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario S1–S10 and the unreadable-head edge case has a named test task tagged `[US1]` (T008, T009). [Coverage, Tasks]
- [x] CHK005 — Every task names the exact file path(s) it changes (T001–T009); T010 and T011 are review and gates. [Clarity, Tasks]
- [x] CHK006 — The story has 11 tasks ≤ 12 and passes the code sizing gate (upper bound 140 ≤ 300). [Scope, Tasks]
- [x] CHK007 — No Foundational phase (single story). [Consistency, Tasks]
- [x] CHK008 — plan.md §Contract Changes names every contract change and consumer: none beyond optional action-payload keys read by their own handlers and the changed job notes. [Completeness, Plan]
- [x] CHK009 — The constitution reflects the workspace invariants and hazards; the spec contradicts none (plan.md §Constitution Check: tenancy, credentials, fenced mutations, protocol, core semantics with the two narrowed decisions recorded). [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement the story from spec.md + plan.md + tasks.md alone: the gate branch, the new module's functions, the two handler edits and the reason are specified with their lines, payloads, notes and texts. [Clarity, Gap]
- [x] CHK011 — tasks.md §Story size budgets and the issue body carry per-file evidence-based ranges with a combined upper bound of 140 ≤ 300 lines, excluding blank lines, comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — No oversized or insufficiently bounded work remains; a single bounded story, no epic needed. [Coverage, Spec, Dependencies]
- [x] CHK013 — Required gates and observed runtime (atc CI 11–15 minutes per main run) are recorded in plan.md §Verification and Runtime and tasks T011; no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
