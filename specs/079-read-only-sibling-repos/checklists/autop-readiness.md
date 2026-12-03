# Autop readiness checklist: Operator-declared read-only sibling repositories

Generated 2026-11-19. Epic in `autop-dev/atc`; US1, US2 (atc) and US3–US5 (runner) integration; US6 (web) direct.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; operator answers recorded in D2, D3. [Completeness]
- [x] CHK002 — One PR per story, each in one repository, independently testable against fakes. [Coverage]
- [x] CHK003 — FR-001…FR-023 each appear in a scenario (S1.1–S6.1). [Coverage]
- [x] CHK004 — Every scenario maps to a named test task (tasks.md coverage line). [Coverage]
- [x] CHK005 — Every task names its files. [Clarity]
- [x] CHK006 — Tasks per story: 8, 4, 7, 7, 3, 2 (≤ 12); upper bounds 170, 55, 110, 200, 60, 3 (≤ 300). [Scope]
- [x] CHK007 — No Foundational phase; explicit blockers US2←US1, US4←US3, US5←US4. [Consistency]
- [x] CHK008 — plan.md names the packet key, token body field, protocol 32, broker line and config key with consumers. [Completeness]
- [x] CHK009 — Constitution check in plan.md: credentials, tenancy, fencing, protocol, core semantics (D1 supersedes R031/C24 narrowly). [Consistency]
- [x] CHK010 — Each story is implementable from spec, plan and its tasks. [Clarity]
- [x] CHK011 — Per-file estimate ranges with upper bounds in tasks.md. [Scope]
- [x] CHK012 — ~600 lines total split into six bounded stories. [Coverage]
- [x] CHK013 — Gates and runtime recorded in plan.md; none skipped. [Feasibility]
- [x] CHK014 — No human tasks. [Feasibility]
- [x] CHK015 — Bodies checked for byte ceilings before filing. [Scope]
