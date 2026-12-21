# Autop readiness checklist: Forge seam

**Created**: 2026-12-21 · **Feature**: [spec.md](../spec.md)

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — Every user story is independently testable and shippable as one pull request: each moves a named set of call sites and leaves `main` releasable (plan §Rollout).
- [x] CHK003 — Every FR appears in a scenario: FR-001 US1 S1–S4; FR-002 US1 S5 and US2–US7; FR-003 US1 S5 … US7 S2; FR-004 US1 S5, US2 S1, US3 S1; FR-005 US8 S1–S4; FR-006 US8 S1, US1 S6; FR-007 US9 S1, S5, US10 S3, US11 S3; FR-008 US9 S2–S4, US10, US11; FR-009 US12; FR-010 and FR-011 US1 S6, US9 S6.
- [x] CHK004 — Every scenario has a named test task (tasks.md §Coverage). US1 S6 and US9 S6 are proven by the full existing suite in each story's gate task.
- [x] CHK005 — Every task names the file path(s) it changes.
- [x] CHK006 — Every story has at most 12 tasks (largest: US12 with 7) and passes the sizing gate.
- [x] CHK007 — No Foundational phase; blockers are explicit (tasks.md header) and US1 and US9 carry the guards later stories extend.
- [x] CHK008 — plan.md §Contract changes: none (no schema, API, wire, config, label, board field); new public functions and their only consumers are listed in the call-site maps.
- [x] CHK009 — Constitution reflects the workspace invariants; plan §Constitution Check passes all six principles.
- [x] CHK010 — A fresh agent can implement each story from spec.md, plan.md (rules 1–8, call-site maps) and its tasks; no chat history is needed.
- [x] CHK011 — Per-file estimate ranges with evidence in tasks.md; the largest upper bound is 260 (US3), under 300.
- [x] CHK012 — The work is an epic of twelve bounded stories; shared functions are ordered by blockers.
- [x] CHK013 — Gates and runtimes recorded in tasks.md (atc about 1.5 minutes; runner unknown); no gate skipped, no timeout raised.
- [x] CHK014 — No human task.
- [x] CHK015 — Issue bodies checked against their ceilings at filing.
