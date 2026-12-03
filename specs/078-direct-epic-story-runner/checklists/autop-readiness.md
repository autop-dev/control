# Autop readiness checklist: Runners implement direct epic stories instead of refusing them

Generated 2026-11-18. Epic in `autop-dev/atc`; US1 (atc) and US2 (runner), both integration repositories.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; design choices recorded in DECISIONS.md D1, D2. [Completeness]
- [x] CHK002 — One PR per story, each in one repository, independently testable. [Coverage]
- [x] CHK003 — FR-001…FR-006 each appear in a scenario (S1.1–S1.5, S2.1–S2.5). [Coverage]
- [x] CHK004 — Every scenario maps to a named test task (tasks.md coverage line). [Coverage]
- [x] CHK005 — Every task names its file and edit site. [Clarity]
- [x] CHK006 — US1 5 tasks, ≤ 10 lines; US2 4 tasks, ≤ 8 lines (≤ 12 tasks, ≤ 300 lines). [Scope]
- [x] CHK007 — No foundational phase; no blockers; both repositories integration with the epic branch (plan.md, D2). [Consistency]
- [x] CHK008 — Constitution: fencing kept, protocol bumped on both sides with a claim gate, tenancy and secrets unchanged (plan.md). [Constitution]
- [x] CHK009 — No task needs a browser, signed-in session, screenshot or DevTools. [Headless]
- [x] CHK010 — Gates and runtime recorded; none skipped, no timeout raised. [Verification]
- [x] CHK011 — No `contracts/` or `inputs/` file bound; no `inputs.json`. [Inputs]
