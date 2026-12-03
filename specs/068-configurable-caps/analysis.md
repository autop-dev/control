# Analysis: The retry and round caps become project configuration

Cross-artifact check of spec.md, plan.md, tasks.md, data-model.md and the constitution, 2026-11-10.

## Findings

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | The spec says "the three constants remain the defaults' single source" while the plan moves the defaults to `policy.LIMIT_DEFAULTS` (import direction forbids the reverse). | Spec §Assumptions and DECISIONS record the alias: one table, three aliases with the old names and values; every importer and test unchanged. Substance preserved. |
| A2 | MEDIUM | `cap_reason` writes `f"{round_number}th time"`; with `epic_finding_rounds` 1 or 2 the text would read "2th"/"3th". | T106 adds `_ordinal`; S1.4 asserts "3rd time"; T112 unit-tests the ordinals. |
| A3 | MEDIUM | Running the full `projectconfig.parse` in `gates.check` for every candidate pick would add route resolution per pick. | `limits_of` validates only the block (R2, T102); the strict save already refused invalid values. |
| A4 | MEDIUM | A stored config written before this release cannot carry `limits` (unknown top-level keys are refused), so there is no legacy-shape case; but a config saved by an older console round-trips the block. | Edge cases list both; no code. |
| A5 | LOW | `pre_review_cap.handoff_body` quotes the observed rounds, not the cap. | No change needed; research §1 records it so an implementer does not hunt for a cap to replace. |
| A6 | LOW | Problem texts must match between the validator, the spec's S1.3 and the API test. | data-model.md is the single wording; T108 and T109 assert the exact strings. |

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 block and defaults | S1.1, S1.2 | T101, T102, T108 |
| FR-002 validation and 422 | S1.3 | T101, T108, T109 |
| FR-003 every comparison uses the project's value | S1.4–S1.8 | T104, T105, T106, T110, T111, T112 |
| FR-004 quoted values | S1.4, S1.5 | T105, T106, T110, T112 |
| FR-005 payload | S1.2 | T107, T109 |
| FR-006 unchanged without the block | S1.1, S1.8 | T102, T104, T108, T110 |
| FR-007 starter and help | S1.9 | T103, T112 |
| FR-008 no wire/schema/route change | review constraint | diff review (tasks.md note) |

Every scenario has a named test task; every task names its file; 12 tasks; upper bound 92 lines. Constitution: PASS (plan.md §Constitution Check). No `[NEEDS CLARIFICATION]` remains.
