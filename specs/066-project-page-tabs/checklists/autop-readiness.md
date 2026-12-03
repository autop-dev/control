# Autop readiness checklist — 066 project page tabs

Checked 2026-11-10 against spec.md, plan.md and tasks.md (the `autop-add-issue` readiness items).

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; the authoring defaults are labelled in §Clarifications and recorded in DECISIONS.md with rejected alternatives. [Completeness, Spec]
- [x] CHK002 — Each code story is one PR against `epic/066-project-page-tabs` in `autop-dev/web`: US1 (dialog, 5 files), US3 (tabs/routes/Jobs/heading, 6 files), US4 (facts/Danger/About, 6 files); US2 is a `human-task` merge with no PR. [Coverage, Spec §User Scenarios]
- [x] CHK003 — Every FR appears in at least one scenario (analysis.md §Coverage: FR-001 S3.1 … FR-017 S2.1/S2.2). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario has a named test task: S1.1–S1.6 → T106/T107; S2.1–S2.2 → T201–T204 (operator verification steps); S3.1–S3.2, S3.6 → T307; S3.3, S3.7 → T308; S3.4–S3.5 → T309; S4.1–S4.2, S4.4 → T405; S4.3, S4.5–S4.6 → T406. [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s), repository-prefixed. [Clarity, Tasks]
- [x] CHK006 — US1 has 8 tasks, US2 4, US3 10, US4 7 (≤ 12); code upper bounds 271, 0, 174, 226 (≤ 300). [Scope, Tasks]
- [x] CHK007 — No Foundational phase; the chain US1 → US2 → US3 → US4 is explicit (file overlap and the 063 dependency), stated in tasks.md §Dependencies and DECISIONS.md. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names the console route table and tab set changes and the `NativeDialog` body slot with their consumers, and states that no schema, API, config key, label, board field or protocol constant changes. [Completeness, Plan]
- [x] CHK009 — The constitution's invariants are checked in plan.md (tenancy, credentials, durable state, bounded execution incl. CSRF and route guards, versioned contracts with the 052/061 wording supersession recorded, self-development); the spec contradicts none. [Consistency, Constitution]
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md and its `[USn]` tasks: files and line ranges, the exact tab list and hrefs, route guards, button labels and texts, dialog structure, the moved JSX and the test re-targets are written out. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence are in tasks.md §Story size budgets and in each issue body's `## Size budget`; combined upper bounds 271 (US1), 174 (US3), 226 (US4), counting added + deleted production lines and excluding comments, docs and tests. [Scope, Tasks, Issue]
- [x] CHK012 — The oversized single change (≈ 650 lines) is an epic with three bounded code stories and one human sequencing task, preserving every acceptance scenario and test, with explicit blockers (DECISIONS.md). [Coverage, Spec, Dependencies]
- [x] CHK013 — Gates and runtime are recorded separately from the code estimate (tasks.md §Story size budgets: lint/typecheck/build ≈ 1 min each, Playwright several minutes locally, screenshots ≈ 1 min; CI runs no browser); no gate skipped, no timeout raised. [Feasibility, Plan, Issue]
