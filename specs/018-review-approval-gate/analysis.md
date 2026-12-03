# Analysis: cross-artifact consistency

Checked on 2026-10-07 after writing spec.md, plan.md, tasks.md, contracts/config.md and contracts/protocol.md.

## Coverage: requirement → scenario → test task

| FR | Scenarios | Test tasks |
|---|---|---|
| FR-001 | S1 | T007 |
| FR-002 | S1, S10 | T007 |
| FR-003 | S2 | T007 |
| FR-004 | S2 | T007 |
| FR-005 | S3 | T007 |
| FR-006 | S4, S5 | T008 |
| FR-007 | S6 | T009 |
| FR-008 | S7 | T009 |
| FR-009 | S8 | T009 |
| FR-010 | S8, US2-S5 | T009, T018 |
| FR-011 | S9, US2-S4 | T008, T016 |
| FR-012 | S10 | T007 |
| FR-013 | US2-S1 | T016 |
| FR-014 | US2-S2, US2-S3 | T017 |

Every scenario has a named test task tagged with its story; every FR appears in a scenario; the rubric helpers have their own tests (T003, T012).

## Findings and fixes

- The runner aggregates only `REQUEST_CHANGES` chunk bodies, so a plane-only gate would miss findings of approving chunks in multi-chunk reviews; the per-chunk downgrade (FR-014, T014) and the packet field (FR-009) close that, and the plane revalidation (FR-006) stays the authority.
- The contract said promotion heads "ignore the gate"; clarified that only the head text is unchanged and that per-chunk and plane checks still apply to parsed findings (spec edge case).
- The anchor was named two ways; the spec now says the round-2 anchor is the plane's prior-blockers block.
- The address_review builder obtains the config in its bot branch (T005); the plan no longer offers an alternative.
- Pre-review is deliberately outside the gate (FR-011) with scenarios on both sides, so a regression there is caught.

## Sizing recheck

| Story | Repo | Upper bound | Tasks |
|---|---|---:|---:|
| US1 | atc | 141 | 11 |
| US2 | runner | 88 | 9 |

Within 300 lines and 12 tasks each; US2 is blocked by US1 (wire contract). No unowned task phase.
