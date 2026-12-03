# Autop readiness checklist: Pre-review skips excluded files and reviews around an oversized one

Generated 2026-11-16. Epic in `autop-dev/atc`; US1 (atc) and US2 (runner), both direct.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; operator choices recorded in DECISIONS.md D1, D2. [Completeness]
- [x] CHK002 — One PR per story, each in one repository, independently testable. [Coverage]
- [x] CHK003 — FR-001…FR-010 each appear in a scenario (S1.1–S1.5, S2.1–S2.7). [Coverage]
- [x] CHK004 — Every scenario maps to a named test task (tasks.md coverage line). [Coverage]
- [x] CHK005 — Every task names its file and edit site. [Clarity]
- [x] CHK006 — US1 7 tasks, ≤ 60 lines; US2 7 tasks, ≤ 70 lines (≤ 12 tasks, ≤ 300 lines). [Scope]
- [x] CHK007 — No foundational phase; no blockers; both repositories direct (plan.md). [Consistency]
- [x] CHK008 — Constitution: tenancy, secrets, fencing unchanged; protocol bumped on both sides (plan.md). [Constitution]
- [x] CHK009 — No task needs a browser, signed-in session, screenshot or DevTools. [Headless]
- [x] CHK010 — Gates and runtime recorded; none skipped, no timeout raised. [Verification]
- [x] CHK011 — No `contracts/` or `inputs/` file bound; no `inputs.json`. [Inputs]
