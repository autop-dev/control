# Autop readiness checklist: Review arbitration

Run on 2026-10-11 after plan.md, tasks.md and analysis.md, as `/speckit-checklist autop readiness: one PR per story, at most 300 changed code lines per story excluding comments and tests, every FR has a scenario, every scenario has a test task`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers. [Completeness, Spec]
- [x] CHK002 — Every user story is independently testable and shippable as ONE pull request against the current codebase: US1 (atc), US2 (runner), US3 (atc), US4 (web), each from and into `epic/045-review-arbitration` in its repository. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001…FR-018 appears in at least one Given/When/Then scenario (analysis.md coverage table). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario S1.1–S1.9, S2.1–S2.7, S3.1–S3.10, S4.1 has a named test task tagged with its story (US1 T009–T010, US2 T005–T007, US3 T010–T011, US4 T002). [Coverage, Tasks]
- [x] CHK005 — Every task names the exact repository-prefixed file path(s) it changes; the self-review and gate tasks name the commands. [Clarity, Tasks]
- [x] CHK006 — Every story has at most 12 tasks (US1 10, US2 8, US3 11, US4 3) and passes the code sizing gate (upper bounds 223, 193, 249, 1). [Scope, Tasks]
- [x] CHK007 — Foundational work is assigned to the P1 story US1; US2 and US3 are marked as depending on it (blocked-by); US4 is independent. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contract Changes names every contract change (protocol 22 and the new kind's packet and outcome, the `enqueue` payload, the evidence key, `review_posts` kinds, policy ids, job notes, the optional `arbitration_head` packet field, the longer existing text fields, the console option) and its consumers; no schema migration, configuration key, label or board field. [Completeness, Plan]
- [x] CHK009 — The constitution (v1.1.2) reflects the workspace invariants and hazards, and the spec contradicts none: plan.md §Constitution Check covers tenancy, credentials, fenced posting and state, bounded execution, the two-sided protocol bump with release order, and the recorded semantic changes (F045-1, F045-2, F045-5). [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement each story from spec.md + plan.md + its `[USn]` tasks alone: modules, functions, signatures, payloads, notes, texts, line anchors and test names are specified. [Clarity, Gap]
- [x] CHK011 — tasks.md §Story size budgets and every issue body carry evidence-based per-file ranges with combined upper bounds of 223 (US1), 193 (US2), 249 (US3) and 1 (US4) added + deleted production-code lines, excluding blank lines, comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — Oversized work is split into an epic with four bounded story sub-issues preserving acceptance and test coverage, the shared contract (plan.md §Contract Changes) and explicit blockers (US2, US3 ← US1). [Coverage, Spec, Dependencies]
- [x] CHK013 — Required gates and observed runtime (atc CI 8–20 minutes per `main` run; runner CI about 7 minutes; web unknown) are recorded in plan.md §Verification and Runtime and in each story's gate task; no gate is skipped and no timeout raised; implementation, review and publication headroom considered. [Feasibility, Plan, Issue]
