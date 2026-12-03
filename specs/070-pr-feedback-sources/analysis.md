# Analysis: Configurable PR feedback sources

Cross-artifact check of spec.md, plan.md, tasks.md, data-model.md, research.md and the constitution, 2026-11-10.

## Findings

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A1 | HIGH | The chat design assumed the Coder already answers each human thread, so `reply_threads` looked like a one-line knob; the runner's completion contract is one marked reply or a push. | `reply_threads` removed from the spec; Out of Scope and DECISIONS record it as a follow-up with the runner implications. |
| A2 | HIGH | The first draft built the digest from the GraphQL thread listing filtered by the review's author; Copilot's inline comments carry the display login `Copilot`, not the App login, so the filter would find nothing. | Spec, plan and data-model switched to the review's own comments listing (`pulls.review_comments`, research R2); no author matching anywhere. |
| A3 | MEDIUM | A new `source` value could be read as a wire change. | research R1: the runner compares `source` only with `"mention"`; the plane with `"bot"`/`"mention"`; no key added. FR-009 names the constraint; the review diff check in tasks.md verifies it. |
| A4 | MEDIUM | Both stories edit `dispatch_review`; a race would conflict on the integration branch. | US2 is blocked by US1 (native blocked-by and `Blocked-by:` line); US2 branches after US1 merges into the epic branch. |
| A5 | MEDIUM | Counting rounds at delivery would count a refused build (no comments, hold) and exhaust the cap without a run. | The tuple is written in the job's `after` callback (same transaction as the insert); data-model.md states the rule; T211 asserts the count after two built jobs. |
| A6 | MEDIUM | `repo_keyed` rejects `*`, which `bots` must accept. | `*` is handled before the per-key `repo_keyed` call (plan US1 step 1); T106 asserts both key kinds and the union in `feedback_bots_for`. |
| A7 | LOW | Problem texts must match between the validator, S1.3 and the API test. | data-model.md is the single wording; T106 and T107 assert the exact strings. |
| A8 | LOW | The digest budget must leave room for the review body. | Plan US2 step 3: `max_bytes = max(MENTION_CONTEXT_MAX_BYTES - body bytes, 2_000)`; the body is never dropped (data-model.md). |
| A9 | LOW | Listing Autop's own Apps could be read as a way to change their rules. | Edge case and starter help say it has no effect; the Coder and Reviewer checks run before the allowlist (plan US2 step 4 places the flag after the Coder self-check and excludes the Reviewer). |

## Coverage

| Requirement | Scenarios | Tasks |
|---|---|---|
| FR-001 object and defaults | S1.1, S1.2 | T101, T102, T106 |
| FR-002 validation and 422 | S1.3 | T101, T106, T107 |
| FR-003 `humans` governs the implicit route | S1.4, S1.5 | T104, T108 |
| FR-004 mentions and re-arm untouched | S1.5, S1.6 | T104, T108 |
| FR-005 external review admission and digest | S2.1, S2.2, S2.3, S2.4, S2.8 | T201, T202, T203, T204, T207, T208, T209, T210 |
| FR-006 payload | S1.2 | T105, T107 |
| FR-007 starter and help | S1.7 | T103, T109 |
| FR-008 unchanged without the object; holds first | S1.1, S2.3, S2.5 | T102, T104, T106, T109, T204, T209, T210 |
| FR-009 existing packet, consumed review, no wire change | S2.1, S2.7 | T203, T208, T209, T211; review diff check |
| FR-010 per-head round cap and escalation | S2.6 | T205, T211 |

Every scenario has a named test task; every task names its file; 9 + 11 tasks; upper bounds 99 and 160 lines. Constitution: PASS (plan.md §Constitution Check). No `[NEEDS CLARIFICATION]` remains.
