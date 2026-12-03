# Cross-artifact analysis — 065 fallback-runtime claims

Checked 2026-11-10 across spec.md, plan.md, tasks.md, DECISIONS.md and the constitution, after the operator's scope decisions (configured fallbacks only; plane-side selection; no runner-side error patterns; console display only). No blocking findings.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 claim predicate incl. fallback order | S1.1, S1.4–S1.8, S1.11 | T103, T107 |
| FR-002 online capable runner; shared window | S1.2, S1.3 | T102, T103, T105, T107 |
| FR-003 `runner_runtimes` at claim | S1.1 | T104, T105, T107 |
| FR-004 plane protocol 27, `FALLBACK_CLAIM` | S1.4, S1.10 | T101, T107 |
| FR-005 queue text | S1.9 | T106, T108 |
| FR-006 `FlowRoute.runner_runtimes`; empty set changes nothing | S2.1, S2.3 | T201, T204 |
| FR-007 skip with `runtime_unavailable`, no note, no circuit | S2.1, S2.2, S2.4 | T202, T204, T205 |
| FR-008 everything else unchanged | S2.1, S2.7 | T202, T206 (+ existing suite) |
| FR-009 `unavailable_routes`; all-skipped outcome | S2.4, S2.5, S2.6 | T202, T205 |
| FR-010 runner protocol 27 | S2.8 | T203 (asserted via the round-trip test import in T204) |
| FR-011 Flows row chain | S3.1–S3.5 | T301, T302, T303, T304 |

Every scenario has a test task; every task maps to one story and names its files.

## Consistency checks

- Protocol 27 appears in FR-004, FR-010, Q5, plan §Contracts, T101, T203; 26 is attributed to spec 060 consistently.
- The online window formula `2 * runner_claim_wait_seconds + 15` is the one in `api/v1.py` `project_queue` today; FR-002 moves it into one helper used by both callers.
- Fallback order: FR-001 (ordinal rule), S1.6, plan §US1 step 3 SQL (`WITH ORDINALITY`, `g.gidx < f.idx`) and DECISIONS Q3 agree; the queue view (FR-005, plan step 6) deliberately shows "capable" without the order refinement and says so.
- Queue texts in FR-005, S1.9 and T108 are identical strings.
- `runtime_unavailable` attempt shape `{profile, runtime, model, tier, reason}` (+`backend`) matches today's `cooldown_open` skip record (routing.py :374-383).
- The all-skipped outcome text is identical in FR-009, S2.6 and T205.
- No built-in, no `builtin_fallback`, no reserved names, no error-pattern classifier remain anywhere in spec, plan or tasks (operator decisions recorded in DECISIONS.md).
- Size budgets in tasks.md match the issue bodies (US1 ≤ 86, US2 ≤ 30, US3 ≤ 14).
- No `[NEEDS CLARIFICATION]`; the seven assumptions are mirrored in DECISIONS.md.

## Residual notes (non-blocking)

- The SQL containment `c.inventory->'repo_ids' @> to_jsonb(j.repo_id)` assumes integer JSON members (`_capability` writes ints); T103/T109 confirm against the test database.
- Runtime, not model, is the matching unit (Q1); a runner that offers the runtime but whose CLI rejects the model fails the attempt as today — stated in spec §Non-goals.
- The claim's two correlated sub-queries run per candidate job row; runner counts per workspace are small. If a workspace ever has many queued jobs with fallbacks, an index on `runners (workspace_id, last_seen_at)` is the first lever; not needed now.
