# Analysis: 033 board provisioning (2026-10-10)

Cross-artifact check of spec.md, plan.md and tasks.md against the constitution (v1.1.2).

## Coverage: requirements → scenarios → tasks

| FR | Scenarios | Tasks |
|---|---|---|
| FR-001–FR-003 | S1.1–S1.5 | T001–T004 |
| FR-004–FR-006 | S2.1 | T005, T007, T009 |
| FR-007 | S2.2, S2.5, S4.7 | T006, T007, T009, T019–T021 |
| FR-008 | S2.3 | T007, T009 |
| FR-009 | S2.4, S4.6 | T007, T009, T020, T021 |
| FR-010–FR-012 | S3.1–S3.4 | T012–T015 |
| FR-013 | S3.5, S5.6 | T016, T029 |
| FR-014–FR-015 | S4.1, S4.2, S4.5 | T019, T021 |
| FR-016–FR-017 | S4.3–S4.5 | T005, T020, T021 |
| FR-018–FR-019 | S5.1–S5.5 | T025–T028 |
| FR-020–FR-023 | S6.1–S6.7 | T032–T034 |
| FR-022 (dedup) | S6.6, S6.7, S7.7 | T034, T041 |
| FR-024–FR-027 | S7.1–S7.6 | T037–T042 |
| FR-028 | S8.1–S8.3 | T045–T048 |

Every FR has at least one scenario; every scenario has a named test task (T004 record for US1; T009, T015, T021, T028, T034, T041–T042, T048).

## Consistency findings and fixes

1. **Story numbering vs. spec anchors** — the spec's `user-story-N` anchors match the tasks' `[USn]` tags and the plan's §US sections (1 spike … 8 skills). OK.
2. **`from` lists** — spec FR-020/FR-021, plan §US6 and T032 agree: Done from the four non-Done columns; Todo from Done only. OK.
3. **Membership read** — spec FR-026, research §2, data-model and T037/T038 agree on `Issue.projectItems` with the stored `board_node_id`; `_Context` gains the column read (T038). OK.
4. **Ordering of the P0 add** — FR-027 / S7.5 / T039 agree: one `w.act` list with the add first. Verified that `outbox.plan` keeps a group's rows in list order (`store/actions.plan` inserts in sequence; `run_due` runs a group's rows one after another). OK.
5. **Size budgets** — upper bounds 0 / 232 / 114 / 82 / 118 / 26 / 116 / 0 ≤ 300; task counts 4 / 7 / 7 / 6 / 7 / 5 / 8 / 4 ≤ 12. US2 is the largest (GraphQL strings count); if `boardadmin.py` grows past 160 lines in implementation, move `health`/`plan_repair` into `boardhealth.py` within the same PR — no story split is needed below 300.
6. **Terminology** — "board health", "repair", "add-to-board action (`board_add`)", "required field set" are used consistently across the four documents. The spec's "add-to-board action" is the plan's `board_add` kind (named once in the spec's Key Entities). OK.
7. **Constitution** — I: routes workspace-scoped, 404 tests in T009/T021; II: no key leaves the operator (US1 human-task), tokens never in responses (T010 review item); III: outbox + dedup for webhook writes, audit rows for console writes; IV: handlers run after `webhooks.receive` verification and `intake.handle` dedup; V: divergence recorded (F033-2, F033-3), no protocol change; VI: fakes and disposable database only. No violation.
8. **Skills repository dispatchability** — assumption recorded in spec §Assumptions; if `autop-dev/skills` is not a project repository, US8 is done interactively by the operator (D16). Flagged in the filing report.

No unresolved inconsistency remains.
