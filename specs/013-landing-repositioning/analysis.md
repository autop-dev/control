# Analysis: cross-artifact consistency

Checked on 2026-10-07 after writing spec.md, plan.md, tasks.md and contracts/content.md.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1.1 | T001 |
| FR-002 | S1.2, S4.4, S5.2 | T001, T025, T033 |
| FR-003 | S1.3, S3.3, S4.4 | T001, T018, T025, T026 |
| FR-004 | SC-001 | T003 |
| FR-005 | S1.4, S2.4 | T002, T010 |
| FR-006 | S2.2, S2.3 | T011 |
| FR-007 | S2.1, S2.3, S2.4 | T010, T011 |
| FR-008 | S3.1, S3.4 | T017, T018 |
| FR-009 | S3.2 | T017 |
| FR-010 | S1.1, S4.1 | T001, T025 |
| FR-011 | S4.2 | T025 |
| FR-012 | S4.3, S4.4 | T025 |
| FR-013 | S5.1, S5.2, S5.4 | T033 |
| FR-014 | S1.2, S1.5, S2.2, S2.3, S3.4, S4.3, S5.3 | T001, T011, T018, T025, T033 |
| FR-015 | all | T009, T016, T023, T031, T038 |
| FR-016 | S6.1, S6.2 | T040, T041 (operator verification) |

Every scenario has a test task tagged with its story; every FR appears in at least one scenario.

## Consistency findings and fixes

- The closing strip's "How to install" link to `/install` is added in US4 while the page itself arrives in US5. On the epic branch this is a dead link for one story; acceptable because nothing deploys from the epic branch, and T033's clean-URL test closes it. Recorded in tasks T028/T035.
- The 700-word and six-disclaimer budget (T003) is asserted from US1 onward; the page only reaches its final word count in US4. US1–US3 states are already below 700 words because US1 removes more text than US2–US3 add; T030 rechecks on the complete page.
- The loop SVG belongs to the hero (US1 markup) but is added in US2 to keep US1 within budget; T004 leaves a placeholder comment.
- Contract wording for other categories uses "typically", "usually", "varies"; no vendor names anywhere (FR-005, T002, T010).
- Story 6 is a human task with zero code and no blocker; its completion is a precondition the epic's release PR states explicitly (T039, plan §Design 1).

## Sizing recheck

| Story | Upper bound | Tasks |
|---|---:|---:|
| US1 | 260 | 9 |
| US2 | 210 | 7 |
| US3 | 270 | 8 |
| US4 | 140 | 8 |
| US5 | 180 | 7 |
| US6 | 0 | 2 |

All within 300 lines and 12 tasks. No unowned task phase.
