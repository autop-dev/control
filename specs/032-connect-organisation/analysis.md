# Cross-artifact analysis: 032-connect-organisation

Run 2026-10-10 over spec.md, plan.md, tasks.md and the constitution (v1.1.2). Non-destructive; every finding below was fixed in the artifacts before filing.

## Coverage

| Requirement | Scenario(s) | Task(s) |
|---|---|---|
| FR-001 | S1.1, S1.2 | T001, T004 |
| FR-002 | S1.3, S1.4 | T002, T003 |
| FR-003 | S2.1, S2.2 | T006, T010 |
| FR-004 | S2.3 | T005, T007, T011 |
| FR-005 | S2.4 | T005, T007, T011 |
| FR-006 | S2.3, S2.4, S2.7 | T005, T009 |
| FR-007 | S2.5 | T006, T010 |
| FR-008 | S2.6 | T008, T011 |
| FR-009 | S3.1–S3.3 | T016, T018 |
| FR-010 | S3.1 | T014, T016, T018 |
| FR-011 | S3.1 | T015, T016, T018 |
| FR-012 | S3.2, S3.6 | T013, T016, T018 |
| FR-013 | S3.4, S3.5 | T014, T016, T017, T018 |
| FR-014 | S3.5 | T014, T018 |
| FR-015 | S4.1, S4.4 | T021, T022, T025 |
| FR-016 | S4.2, S4.5 | T022, T024, T025 |
| FR-017 | S4.3 | T020, T023, T025 |
| FR-018 | S4.6 | T024, T026 |
| FR-019 | S5.1, S5.2 | T028, T030, T032, T033 |
| FR-020 | S5.3 | T030, T033 |
| FR-021 | S5.4 | T029, T031, T032, T033 |
| FR-022 | S5.5 | T034 |
| FR-023 | S6.1, S6.2 | T036, T037, T038, T039 |

Every scenario has a named test task: S1.* → T001–T004 (operator evidence recorded in DECISIONS); S2.1/S2.2/S2.5 → T010; S2.3/S2.4 → T011 (deliveries) and T009 (store); S2.6 → T011 (`test_sweep.py`); S2.7 → T009; S3.1–S3.6 → T018; S4.1–S4.5 → T025; S4.6 → T026; S5.1–S5.4 → T033; S5.5 → T034; S6.1 → T039 (read-through); S6.2 → T039 (CI check). Success criteria SC-001–SC-005 are outcome metrics, not buildable work; SC-003 is exercised by T011's delivery tests and the sweep test.

## Findings (all fixed)

| ID | Category | Severity | Location | Summary | Fix |
|---|---|---|---|---|---|
| I1 | Inconsistency | MEDIUM | plan.md §Size budget vs tasks.md §Story size budgets | plan listed rounded upper bounds (150/160/190/230) while tasks.md computed 146/126/178/189 | plan.md now carries the tasks.md numbers |
| I2 | Inconsistency | LOW | tasks.md §Story size budgets | task counts per story (9/9/9) did not match the task lists (8/7/8) | counts corrected |
| U1 | Underspecification | MEDIUM | tasks.md T022 | the Configure link reused the new-installation URL, which does not open an existing installation's repository access | Configure now links to `installationSettingsUrl`; Install keeps `install_urls[app]` |
| A1 | Ambiguity | LOW | spec.md Clarifications | "landing/console guides" in the prompt: the landing site has no onboarding guide (checked `landing/public/index.html`) | spec scopes the guide change to the console's organisation guide (S4.5) and the skill (US6) |

## Constitution alignment

No conflict. I (tenancy): every statement in `coverage.py` is scoped by `workspace_id` and the fan-out reads `workspace_orgs` (T005, T009 asserts it). II (credentials): the creation token is fresh, narrowed and dropped; T018 asserts no token in logs. III: transitions ride the delivery's transaction after the dedup claim (T007) or the sweep's own (T008). IV: no change to verification, dedup, CSRF or Origin paths; the new route is on the authenticated router. V: additive contract, no protocol change; D41's supersession is dated (F032-2). VI: fake GitHub and a disposable database only; the App permission change is a human-task (US1).

## Unmapped tasks

None. T012, T019, T027, T035 and T039 are each story's self-review and gate run; T017 and T032 are test support for their story's scenarios.

## Metrics

- Requirements: 23 FR, 5 SC (outcome metrics)
- Tasks: 39 (US1 4, US2 8, US3 7, US4 8, US5 8, US6 4); all under the 12-task ceiling
- Coverage: 23/23 FR with ≥ 1 task; 29/29 scenarios with a test task
- Ambiguity: 0 open markers; 1 low finding resolved (A1)
- Duplication: 0
- Critical: 0
