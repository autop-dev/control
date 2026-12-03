# Cross-artifact analysis — 064 job log run telemetry

Checked 2026-11-10 across spec.md, plan.md, tasks.md and the constitution. No blocking findings.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 hide run-telemetry rows | S1.1, S1.2, S1.6 | T101, T102, T103, T104, T105 |
| FR-002 mixed counters + model/session hidden | S1.2 | T101, T103 |
| FR-003 everything else visible as today | S1.3, S1.4 | T101, T103 |
| FR-004 existing filter test re-targeted | S1.4 | T103 |
| FR-005 cursor/replay unchanged for hidden rows | S1.5 | T102, T104 |
| FR-006 send on change only; malformed sends nothing; `sink=None` sends nothing | S2.1–S2.4, S2.6 | T202, T203, T204, T205 |
| FR-007 full row, same derivation | S2.1, S2.3, S2.5 | T201, T203, T204, T205 |
| FR-008 nothing else in the loop changes; no protocol change | S2.1, S2.2 | T202, T206 |

Every scenario has a test task; every task maps to a story and names its files.

## Consistency checks

- Terminology: "run telemetry" (spec, plan, tasks, decisions) = usage counters + `model` + `session_id`; "telemetry row" (runner) = the seven-key dict. Used consistently.
- Numbers: S2.1 expects 3 updates for `CODEX_STREAM`; SC-002 states `2 + T` for T completed turns (T = 1 → 3). Consistent. S2.3 expects 2 updates for `GEMINI_STREAM` (`message` changes only `result`; `result` changes usage, model, duration, turns). Consistent with `external_event`.
- The operator's row in S1.1 / T103 / T104 is the same seven-key object with the same values.
- The existing test expectation `{num_turns: 4, model: 'opus'}` is visible today and hidden after US1: spec S1.4 and FR-004, plan §US1.3 and T103 all say so.
- Size budgets in tasks.md match the issue bodies (US1 ≤ 18, US2 ≤ 22).
- No `[NEEDS CLARIFICATION]`; the authoring defaults are mirrored in DECISIONS.md.

## Residual notes (non-blocking)

- US1 renames `isUsageTelemetry` → `isRunTelemetry`; a search for the old name must come back empty (T106). If the implementer keeps the old name to shrink the diff, the budget still holds; the rename is preferred for accuracy.
- The `job-detail` capture (T105) is inspected locally only (control C41/C80); no CI step is added.
