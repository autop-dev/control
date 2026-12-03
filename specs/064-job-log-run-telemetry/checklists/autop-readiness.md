# Autop readiness checklist — 064 job log run telemetry

Checked 2026-11-10 against spec.md, plan.md and tasks.md (the `autop-add-issue` readiness items).

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; the authoring defaults are labelled and recorded in DECISIONS.md. [Completeness, Spec]
- [x] CHK002 — Each story is one PR against one repository's current `main`: US1 touches `web/src/lib/format.ts` and `LogStream.tsx`; US2 touches `runner/autop_runner/executor/external.py`. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR appears in at least one scenario: FR-001 (S1.1, S1.2, S1.6), FR-002 (S1.2), FR-003 (S1.3, S1.4), FR-004 (S1.4), FR-005 (S1.5), FR-006 (S2.1–S2.4, S2.6), FR-007 (S2.1, S2.3, S2.5), FR-008 (S2.1, S2.2). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario has a named test task: S1.1–S1.4 → T103; S1.5, S1.6 → T104 (+ T105 capture); S2.1 → T203; S2.2, S2.5 → T204; S2.3, S2.4 → T205; S2.6 → existing `sink=None` tests named in T205. [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s). [Clarity, Tasks]
- [x] CHK006 — US1 has 6 tasks, US2 has 6 tasks (≤ 12); code upper bounds 18 and 22 (≤ 300). [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the stories are independent and neither is blocked by the other (stated in tasks.md §Dependencies). [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names the console display rule and the runner emission change and their consumers, and states that no schema, API, config key, label, board field or protocol constant changes. [Completeness, Plan]
- [x] CHK009 — The constitution's invariants are checked in plan.md (tenancy, credentials, durable state, bounded execution, versioned contracts, self-development); the spec contradicts none (no wire change, text-node rendering kept, events still stored). [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md and its `[USn]` tasks: file paths, line ranges, the exact allowlist entries, the exact row derivation, the fixture rows and assertions are written out. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence are in tasks.md §Story size budgets and in each issue body's `## Size budget`; combined upper bounds 18 (US1) and 22 (US2), counting added + deleted production lines and excluding comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — Nothing is oversized; two bounded plain issues with no shared contract need no epic (DECISIONS.md records the choice). [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and observed runtime are recorded separately from the code estimate (tasks.md §Story size budgets; web ≈ minutes, runner suite ≈ 8 min CI / 26–30 min Mac); no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
