# Autop readiness checklist: 082-review-dependency-wait

- [x] CHK001 — spec.md has zero `[NEEDS CLARIFICATION]` markers.
- [x] CHK002 — Each of US1–US6 is one PR in one repository (US1–US4 atc, US5–US6 runner) against `epic/082-review-dependency-wait`.
- [x] CHK003 — Every FR appears in a scenario (FR-001 S1.1–2; FR-002 S1.1, S1.6; FR-003 S1.1; FR-004 S1.3; FR-005 S1.4–5, S3.1; FR-006 S2.1–2, S2.4; FR-007 S2.1; FR-008 S2.3; FR-009 S3.1–2, S3.4; FR-010 S3.3; FR-011 S4.1–4; FR-012 S2.5; FR-013 S5.1; FR-014 S5.2; FR-015 S5.3; FR-016 S6.1; FR-017 S6.2); FR-018 is a review-time diff check.
- [x] CHK004 — Every scenario has a named test task (tasks.md coverage line).
- [x] CHK005 — Every task names its file paths.
- [x] CHK006 — Task counts 7/5/4/2/4/3 (≤ 12) and every code estimate passes the sizing gate.
- [x] CHK007 — No Foundational phase; helper dependencies are explicit blockers (US2 ← US1, US3 ← US2).
- [x] CHK008 — plan.md §Contracts names the finding tag, PR-body line, review marker, state keys, outbox action, status text, escalation policy id and shim refusal, with writers and readers.
- [x] CHK009 — Constitution checked (plan.md §Constitution Check); no wire change; core divergence recorded in DECISIONS.md.
- [x] CHK010 — spec.md + plan.md (line anchors at atc `8e99882`, runner `05884b7`) + tasks.md suffice without chat history.
- [x] CHK011 — Per-file estimates in tasks.md; largest story US1 143–212; limit 300.
- [x] CHK012 — Split into six bounded stories under an epic.
- [x] CHK013 — Gates and runtimes recorded separately in tasks.md; no gate skipped or timeout raised.
- [x] CHK014 — No human-task.
- [x] CHK015 — Bodies checked under their ceilings with machine lines before filing.
