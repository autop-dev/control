# Autop readiness checklist: Solo runner profile

**Created**: 2026-12-30 · **Feature**: [spec.md](../spec.md)

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — Every user story is independently testable and shippable as one pull request; none changes cloud behaviour, so the integration branches and `main` stay releasable after each (plan §Rollout).
- [x] CHK003 — Every FR appears in a scenario: FR-001 US1 S1, US6 S1, US7 S5, US8 S1, US10 S6, US11 S6, US12 S7; FR-002 US1 S2–S4; FR-003 US1 S5; FR-004 US2; FR-005 US3; FR-006 US4, US5; FR-007 US6 S2, S3, S5; FR-008 US6 S4, US7 S1–S3; FR-009 US8, US9, US10 S1–S3, US13 S3; FR-010 US10 S4–S5; FR-011 US11 S1–S3, US12 S1–S6; FR-012 US13 S4; FR-013 US1 S4, US6 (T101, T602).
- [x] CHK004 — Every scenario has a named test task (tasks.md §Coverage).
- [x] CHK005 — Every task names the file path(s) or module it changes.
- [x] CHK006 — Every story has at most 12 tasks (largest: US1, US6, US7 and US9 with 6) and passes the sizing gate.
- [x] CHK007 — No Foundational phase; blockers are explicit (tasks.md header).
- [x] CHK008 — plan.md §Wire fixes the protocol number, the two solo-only fields, the route and its six operations for both repositories.
- [x] CHK009 — Constitution Check passes; the solo narrowing is recorded in DECISIONS R1, R5 and R8.
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md (rules 1–7, §Wire, per-story sections) and its tasks; no chat history is needed.
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md; the largest estimate is 130–225 (US11), under 300.
- [x] CHK012 — The work is an epic of thirteen bounded stories ordered by blockers; both repositories are integration repositories, released atc first.
- [x] CHK013 — Gates recorded in tasks.md; atc runtime about 1.5 minutes with a database, runner runtime unknown; PostgreSQL-backed tests are CI-authoritative; the real-runner test runs only where a runner checkout is pinned. No gate skipped, no timeout raised.
- [x] CHK014 — No human task. No `[USn]` task needs a browser, a sign-in or a screenshot. The manual run in plan §Verification is not a story task.
- [x] CHK015 — No task binds to a `contracts/` or `inputs/` file; no `inputs.json` needed.
- [x] CHK016 — Issue bodies checked against their ceilings at filing.
