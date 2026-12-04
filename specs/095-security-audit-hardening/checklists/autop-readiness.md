# Autop readiness checklist: 095

- [x] CHK001 — spec.md has zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — Each story is one PR: US1–US3 in atc (into the integration branch), US4 in runner (into main).
- [x] CHK003 — FR-001→S2, FR-002→S3, FR-003→S4, FR-004→S5, FR-005→S6/S7, FR-006→S8/S9, FR-007→S10, FR-008→S11/S12, FR-009→S13, FR-010→S14, FR-011→S17 and T405 `test_runner_git_env_has_no_runner_credential`, FR-012→S15/S16, FR-013→S17, FR-014→S18, FR-015→S19, FR-016 (no contract change) → SC-007 full suites.
- [x] CHK004 — S1–S5 T104, S6–S9 T203, S10–S13 T303, S14–S19 T405.
- [x] CHK005 — Every task names its files.
- [x] CHK006 — Task counts 4/3/3/5; budgets below 300.
- [x] CHK007 — No Foundational phase; stories independent.
- [x] CHK008 — Contract changes: new env opt-in `AUTOP_ALLOW_SHARED_ACCOUNT` (runner, documented in README/INSTALL/compose); new file `requirements.lock` (atc CI and Dockerfile consumers). No API, schema, label or board change.
- [x] CHK009 — Constitution I–VI checked in plan.md; no contradiction.
- [x] CHK010 — plan.md names each module and entry point.
- [x] CHK011 — Upper bounds: US1 88, US2 24, US3 18 (+ generated lock, D2), US4 214.
- [x] CHK012 — Split into four bounded stories under one epic.
- [x] CHK013 — Gates and runtimes recorded in tasks.md (atc pytest runtime unknown locally).
- [x] CHK014 — No human tasks.
- [x] CHK015 — Bodies checked for size at filing.
