# Analysis: Direct release for single-story repositories in an epic

Run 2026-11-13 after tasks.md, across spec.md, plan.md, tasks.md, data-model.md and DECISIONS.md.

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 | S1.1 | T101, T105 |
| FR-002 | S1.1 | T102, T106 |
| FR-003 | S1.2 | T102, T106 |
| FR-004 | S1.3 | T102, T107 |
| FR-005 | S1.4 | T103, T108 |
| FR-006 | S1.5, S3.7 | T102, T104, T107, T308 |
| FR-007 | S1.6 | T102, T107 |
| FR-008 | S2.1, S2.2, S2.6 | T201–T203, T206, T207 |
| FR-009 | S2.3, S2.4 | T205, T208 |
| FR-010 | S2.5 | T203, T204, T209 |
| FR-011 | S3.1, S3.5, S3.6, S3.8, S3.9 | T301, T302, T304, T307, T308 |
| FR-012 | S3.2, S3.3, S3.4, S3.7 | T202, T210, T303, T305, T306, T308 |
| FR-013 | S3.5, S3.6 | T303, T307 (the `releases` count is existing code, research R5) |
| FR-014 | S1.7 | T109 |
| FR-015 | S4.1–S4.4 | T401–T405 |
| FR-016 | S5.1, S6.1–S6.3 | T501, T502, T601–T603 |
| FR-017 | S5.2 | T501, T502 |

Every FR has a scenario; every scenario has a named test task.

## Findings resolved during analysis

1. **Hold writer** (spec draft: publish/ready settles) disagreed with the code's gate pattern. Resolved to a sweep-projected record that the merge pass requires (DECISIONS.md corrections), spec US2 S1/S2/S6 and FR-008 updated.
2. **Webhook finalize** (spec draft: `maybe_finalize_epic` "emits epic_release") is a job-building path. Resolved to a builder refusal; S2.3 updated.
3. **Findings in a direct repository** (spec draft: new escalation `epic-finding-direct-repo`) duplicated the second-story escalation and dropped the gate. Resolved to existing filing plus US1's refusal; S3.7, FR-006 updated.
4. **Agent-written line** (spec draft: replaced) contradicted `_line`'s refuse-on-disagreement rule. Resolved to refusal; S4.4, FR-015 updated.
5. **Unused direct repository** (spec draft edge case reused `epic-release-branch-missing`, which never fires for direct members) → new escalation `epic-release-direct-unused`, S3.9.
6. **FR-012 transaction** (spec draft put deploy-blocker records in the publish transaction) → those come from the sweep's `gated` loop; FR-012 and S3.2 reworded.

## Consistency checks

- Exact strings in spec scenarios match data-model.md and tasks.md (refusals, wait reason, builder refusal, escalation reasons, status context).
- Blockers are acyclic: US1 → {US2, US4}; US2 → US3; US4 → {US5, US6}.
- Size: upper bounds 102 / 196 / 102 / 32 / 20 / 0, all ≤ 300; task counts 9 / 10 / 8 / 5 / 2 / 3, all ≤ 12.
- No task needs a browser, a signed-in session or a screenshot.
- No wire change: no task touches `atc/protocol.py`, runner `protocol.py`, migrations or routes.

## Residual risks (accepted)

- `sweep.py` is already 1017 lines; edits are limited to call sites (≤ 12 lines), with the hold loop in its own module.
- A direct PR whose story card is not on the board is invisible to `direct_candidates`. `consider` still holds it (fail closed), but no status is posted until the card is on the board. The issue is filed onto the board by `autop issue add` and the console.
