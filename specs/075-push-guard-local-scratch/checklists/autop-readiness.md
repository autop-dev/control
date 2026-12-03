# Autop readiness checklist: An authoring job can push to its own scratch repositories

Generated 2026-11-13. One standalone issue in `autop-dev/runner`.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; the boundary choice is recorded in DECISIONS.md D1. [Completeness]
- [x] CHK002 — One story, one PR in one repository, independently testable. [Coverage]
- [x] CHK003 — FR-001…FR-005 each appear in a scenario (S1.1–S1.6). [Coverage]
- [x] CHK004 — Every scenario maps to a named test task (tasks.md coverage line). [Coverage]
- [x] CHK005 — Every task names its file and edit site. [Clarity]
- [x] CHK006 — 7 tasks (≤ 12); upper bound 68 changed code lines (≤ 300). [Scope]
- [x] CHK007 — No foundational phase; no blockers. [Consistency]
- [x] CHK008 — Constitution: no credential movement, fail closed, no wire change (plan.md). [Constitution]
- [x] CHK009 — No task needs a browser, signed-in session, screenshot or DevTools. [Headless]
- [x] CHK010 — Gates and runtime recorded; none skipped, no timeout raised. [Verification]
- [x] CHK011 — No `contracts/` or `inputs/` file bound; no `inputs.json`. [Inputs]
