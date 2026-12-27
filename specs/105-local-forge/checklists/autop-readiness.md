# Autop readiness checklist: Local forge and solo profile

**Created**: 2026-12-27 · **Feature**: [spec.md](../spec.md)

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — Every user story is independently testable and shippable as one pull request; none changes cloud behaviour, so the integration branch and `main` stay releasable after each (plan §Rollout).
- [x] CHK003 — Every FR appears in a scenario: FR-001 US1 S1; FR-002 US1 S2, US4 S5, US7 S7; FR-003 US1 S3–S4, US11 S7; FR-004 US2 S1–S3; FR-005 US2 S4–S5, US3, US5, US6; FR-006 US3 S1, S6, US5 S1, US6 S1; FR-007 US4; FR-008 US7; FR-009 US8; FR-010 US9; FR-011 US1 S5, US2 S4; FR-012 US10; FR-013 US10 S3, US8 S3, US11 S6; FR-014 US11 (no wire change; T1105).
- [x] CHK004 — Every scenario has a named test task (tasks.md §Coverage).
- [x] CHK005 — Every task names the file path(s) it changes.
- [x] CHK006 — Every story has at most 12 tasks (largest: US1, US2 and US4 with 7) and passes the sizing gate.
- [x] CHK007 — No Foundational phase; blockers are explicit (tasks.md header).
- [x] CHK008 — plan.md §Contract changes lists the two settings, eight tables and two routes; no wire change.
- [x] CHK009 — Constitution Check passes all six principles, two with recorded decisions (L3, L5).
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md (rules 1–8, operation tables) and its tasks; no chat history is needed.
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md; the largest estimate is 164–250 (US7), under 300.
- [x] CHK012 — The work is an epic of eleven bounded stories ordered by blockers.
- [x] CHK013 — Gates and runtimes recorded in tasks.md (about 1.5 minutes with a database); PostgreSQL-backed tests are CI-authoritative; no gate skipped, no timeout raised.
- [x] CHK014 — No human task. No `[USn]` task needs a browser, a sign-in or a screenshot.
- [x] CHK015 — No task binds to a `contracts/` or `inputs/` file; no `inputs.json` needed.
- [x] CHK016 — Issue bodies checked against their ceilings at filing.
