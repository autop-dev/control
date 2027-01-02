# Autop readiness checklist: Solo on GitHub as the user

**Created**: 2027-01-02 · **Feature**: [spec.md](../spec.md)

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — Every user story is independently testable and shippable as one pull request; none changes cloud behaviour, so the integration branches and `main` stay releasable after each (plan §Rollout).
- [x] CHK003 — Every FR appears in a scenario: FR-001 US2 S6, US4 S8, US7 S1, US9 S4, US10 S5; FR-002 US1; FR-003 US2 S1–S2, US11 S4; FR-004 US2 S3–S5, US3 S1–S2, US4 S3–S5; FR-005 US3 S1–S2; FR-006 US3 S1, S4, S5; FR-007 US3 S6, US5 S4; FR-008 US3 S7, US4 S3, US5 S1–S3; FR-009 US4; FR-010 US6; FR-011 US8; FR-012 US7 S2–S4; FR-013 US9 S1–S3; FR-014 US10 S1–S3; FR-015 US7 S1, S4, US9 S5.
- [x] CHK004 — Every scenario has a named test task (tasks.md §Coverage).
- [x] CHK005 — Every task names the file path(s) or module it changes.
- [x] CHK006 — Every story has at most 12 tasks (largest: US4 and US9 with 6) and passes the sizing gate.
- [x] CHK007 — No Foundational phase; blockers are explicit (tasks.md header).
- [x] CHK008 — plan.md §Wire fixes the protocol number, the envelope field, the packet field and the offer floor for both repositories; §Data fixes the tables.
- [x] CHK009 — Constitution Check passes; the solo narrowings are recorded in DECISIONS G2, G3 and G13.
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md (rules 1–9, §Wire, §Data, per-story sections) and its tasks; no chat history is needed.
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md; the largest estimate is 145–235 (US3), under 300.
- [x] CHK012 — The work is an epic of eleven bounded stories ordered by blockers; both repositories are integration repositories, released atc first.
- [x] CHK013 — Gates recorded in tasks.md; atc runtime about 1.5 minutes with a database, runner runtime unknown; PostgreSQL-backed tests are CI-authoritative. No gate skipped, no timeout raised. No test reaches the real GitHub.
- [x] CHK014 — No human task. No `[USn]` task needs a browser, a sign-in, a real `gh` login or a screenshot. The manual run in plan §Verification is not a story task.
- [x] CHK015 — No task binds to a `contracts/` or `inputs/` file; no `inputs.json` needed.
- [x] CHK016 — Issue bodies checked against their ceilings at filing.
