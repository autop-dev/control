# Autop readiness checklist: A job blocked by Autop itself files a bug and waits instead of retrying

Generated 2026-11-25. Epic in `autop-dev/atc`; one direct runner story, three ATC stories.

- [x] CHK001 — spec.md contains zero `[NEEDS CLARIFICATION]` markers; operator choices recorded in DECISIONS.md D1–D2, design choice D3. [Completeness]
- [x] CHK002 — One PR per story, each in one repository, independently testable. [Coverage]
- [x] CHK003 — FR-001…FR-013 each appear in a scenario. [Coverage]
- [x] CHK004 — Every scenario maps to a named test task (tasks.md coverage line). [Coverage]
- [x] CHK005 — Every task names its files and edit sites. [Clarity]
- [x] CHK006 — Tasks per story ≤ 5 (≤ 12); upper bounds 127/112/110/80 (≤ 300). [Scope]
- [x] CHK007 — Blockers: US3 ← US2, US4 ← US3; runner US1 blocks none (direct repository) and is blocked by epic 079 (`autop-dev/atc#392`) for protocol 33. [Consistency]
- [x] CHK008 — Constitution: tenancy, secrets, fencing, protocol bump on both sides (plan.md). [Constitution]
- [x] CHK009 — No task needs a browser, signed-in session, screenshot or DevTools. [Headless]
- [x] CHK010 — Gates and runtime recorded; none skipped, no timeout raised. [Verification]
- [x] CHK011 — No `contracts/` or `inputs/` file bound; no `inputs.json`. [Inputs]
