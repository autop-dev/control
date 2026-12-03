# Autop readiness checklist — 065 fallback-runtime claims

Checked 2026-11-10 against spec.md, plan.md and tasks.md (the `autop-add-issue` readiness items), after the operator's scope decisions.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; the operator decisions and the seven authoring assumptions are recorded in DECISIONS.md with rejected alternatives. [Completeness, Spec]
- [x] CHK002 — Each story is one PR against one repository's `epic/065-fallback-routes`: US1 touches seven atc files (store, api, routing, pending_queue, protocol); US2 touches `runner/autop_runner/executor/routing.py` and `protocol.py`; US3 touches `web/src/pages/ProjectDetail.tsx`. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR-001…FR-011 appears in at least one scenario (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario has a named test task tagged with its story: S1.x → T107/T108; S2.x → T204/T205 (S2.7 = the unchanged existing suite, asserted by T206); S3.x → T302/T303/T304. [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s). [Clarity, Tasks]
- [x] CHK006 — Task counts: US1 9, US2 6, US3 5 (≤ 12); code upper bounds 86, 30, 14 (≤ 300). [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the stories are independent and unblocked (tasks.md §Dependencies, plan.md §Rollout). [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names every contract change and its consumers: the `runner_runtimes` route key, protocol 27 / `FALLBACK_CLAIM`, the `runtime_unavailable` reason, the `online_window` helper; and states no schema, config key, event-kind or API-route change. [Completeness, Plan]
- [x] CHK009 — plan.md §Constitution Check covers tenancy (workspace-filtered sub-queries, S1.11), credentials, durable state and fencing (one claim statement, no new state), bounded execution (capability-derived `runner_runtimes`, FR-008), versioned contracts (both ranges to 27, core semantics preserved), self-development. [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md and its `[USn]` tasks: file paths with line anchors, the exact SQL, the exact texts, fixtures and assertions are written out. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence are in tasks.md §Story size budgets and in each issue body's `## Size budget`; upper bounds 86/30/14, counting added + deleted production lines and excluding comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — Three bounded stories under one epic with their own scenarios, tests and the shared contract; nothing oversized or unbounded. [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and observed runtime are recorded separately from the code estimate (tasks.md §Story size budgets); no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
