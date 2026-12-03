# Autop readiness checklist: Direct release for single-story repositories in an epic

Generated 2026-11-13 after tasks.md and analysis.md. One epic in `autop-dev/atc` with six story sub-issues (US1–US4 atc, US5 runner, US6 skills); integration branch `epic/074-direct-single-story-repos` in all three repositories.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers. [Completeness, Spec]
- [x] CHK002 — Each story is one PR in one repository and independently testable (plan.md §Design US1–US6). [Coverage, Spec §User Scenarios]
- [x] CHK003 — FR-001…FR-017 each appear in at least one Given/When/Then scenario (analysis.md §Coverage). [Coverage, Spec §Requirements]
- [x] CHK004 — Every scenario (S1.1–S1.7, S2.1–S2.6, S3.1–S3.9, S4.1–S4.4, S5.1–S5.2, S6.1–S6.3) maps to a named test task tagged with its story (tasks.md coverage lines). [Coverage, Tasks]
- [x] CHK005 — Every task names its exact file path(s) and edit sites. [Clarity, Tasks]
- [x] CHK006 — Task counts 9 / 10 / 8 / 5 / 2 / 3 (≤ 12 each); upper bounds 102 / 196 / 102 / 32 / 20 / 0 changed code lines (≤ 300 each). [Scope, Tasks]
- [x] CHK007 — Foundational work is US1; blockers US2←US1, US3←US2, US4←US1, US5←US4, US6←US4 are acyclic and filed as native links plus `Blocked-by:` lines. [Consistency, Tasks]
- [x] CHK008 — plan.md §Contracts names every line, refusal, record, status and escalation with writers and readers. [Completeness, Plan]
- [x] CHK009 — Constitution invariants hold: tenancy through project repos and scoped counters; no credential movement; hold, table and order record in one transaction with the outbox; fail closed on unknown records and unreadable reads; no wire change (plan.md §Constitution Check). [Consistency, Constitution]
- [x] CHK010 — spec.md + plan.md + tasks.md give an implementer every edit site with line numbers, exact strings and named tests; no chat context needed. [Clarity, Gap]
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md §Story size budget, counting added + deleted production lines and excluding comments, docs and tests; the issue bodies carry the bounds. [Scope, Tasks, Issue]
- [x] CHK012 — The work is split into an epic with six bounded stories, preserving every scenario and test; no task needs a browser, signed-in session, screenshot or DevTools. [Scope, Headless]
- [x] CHK013 — Gates and observed runtimes are recorded per repository (research.md R10, tasks.md); none is skipped and no timeout is raised. [Verification]
- [x] CHK014 — No `contracts/` or `inputs/` file is bound by any task, so no `inputs.json` is needed. [Inputs]
