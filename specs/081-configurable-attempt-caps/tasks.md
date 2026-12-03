# Tasks: The per-head pre-review and review attempt caps become project limits

**Input**: spec.md, plan.md, research.md, data-model.md, constitution.
**Delivery**: one story, one plain issue and one PR in `autop-dev/atc` against `main`. No epic, no integration branch.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the atc repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimate against atc `8e99882`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/projectconfig/policy.py | 3 | three `LIMIT_DEFAULTS` entries; `limits()` already iterates the table (:360-381) |
| US1 | atc/projectconfig/starter.json | 4–5 | three keys in the active block (:296-300) 3; `_help.limits` (:333) replaced 1–2 |
| US1 | atc/flows/outcomes.py | 4–6 | two constants rewired (:50, :53; replaced lines count both sides) 4; `review_key` bot branch (:290) replaced 1–2 |
| US1 | atc/flows/gates.py | 3–6 | comparison (:371) and quoted reason (:382) replaced 2–4; import list (:41) 1–2 |
| US1 | atc/flows/comment_review.py | 2–4 | comparison (:206) replaced 1–2; import (:12) 1–2 |
| US1 | atc/flows/review_context.py | 2–3 | constant (:57) replaced 2; policy import 0–1 |
| US1 | atc/flows/review.py | 3–6 | cap read 1; comparison and message (:263-266) replaced 2–5 |
| US1 | atc/flows/comment_guard.py | 4–8 | two comparisons (:225, :305) replaced 4–6; import 0–2 |

Estimate 25–41 lines; limit 300.
Excluded test work ≈ 120 lines: `tests/test_projectconfig.py` ≈ 20; `tests/test_api_v1.py` ≈ 25; `tests/test_project_starter.py` ≈ 3; `tests/test_pre_review_retry.py` ≈ 25; `tests/test_comment_review.py` ≈ 15; `tests/test_gates.py` ≈ 15; `tests/test_review_jobs.py` and `tests/test_comment_guard.py` ≈ 20.
Gates and runtime: `ruff format --check`, `ruff check` (seconds); `pytest -v` full suite against a disposable PostgreSQL (≈1.5 min on four local xdist workers per spec 068's record, three CI shards of 5–6 min; rerun a named flake with `-n 0`); compose `config -q` (seconds). One full run plus one affected re-run fit the job deadline with headroom; no gate skipped, no timeout raised.

## Phase 1: Foundational (none)

A single story; no shared foundation.

## Phase 2: User Story 1 — A project sets its own pre-review and review attempt caps (P1, atc)

- [ ] T101 [US1] `atc/projectconfig/policy.py` and `atc/projectconfig/starter.json`: add `pre_review_attempts`, `review_attempts`, `reviewer_rounds` (each 2) to `LIMIT_DEFAULTS`; add the three keys to the starter's active `limits` block and the plan.md §Design 2 sentence to `_help.limits`. [FR-001, FR-002, FR-005, FR-007]
- [ ] T102 [US1] `atc/flows/outcomes.py`: `MAX_REVIEW_ATTEMPTS` and `MAX_PRE_REVIEW_ATTEMPTS` alias `policy.LIMIT_DEFAULTS["review_attempts"]` and `["pre_review_attempts"]`; `review_key` returns `projectconfig.limits_of(job.config)["review_attempts"]` as the bot cap (human branch unchanged). [FR-003, FR-006]
- [ ] T103 [US1] `atc/flows/gates.py` `_pre_review` and `atc/flows/comment_review.py` `_preserve_terminal_and_caps`: compare the `pre_review:` counter with `limits["pre_review_attempts"]` (the `limits` each already holds); the `pre-review-head-attempt-cap` reason quotes it; drop unused imports. [FR-003, FR-004]
- [ ] T104 [US1] `atc/flows/review_context.py`, `atc/flows/review.py`, `atc/flows/comment_guard.py`: `rc.MAX_REVIEW_ATTEMPTS` aliases `policy.LIMIT_DEFAULTS["reviewer_rounds"]`; `build_pr_review_job` compares with and quotes `config.limits["reviewer_rounds"]`; `_linked_review_target` and `validate` compare with `projectconfig.limits_of(<project>.config)["reviewer_rounds"]`. [FR-003, FR-004]
- [ ] T105 [US1] `tests/test_projectconfig.py`: `test_attempt_limits_default_and_validate` — `parse({})` yields 2 for the three keys with no problem; `0`, `true`, `"three"`, `51` and `null` for each key report `limits.<key> must be an integer 1-50; using 2`; `1` and `50` are accepted; the keys are not reported as unknown. [S1.1, S1.3; FR-001, FR-002, FR-006]
- [ ] T106 [US1] `tests/test_api_v1.py` and `tests/test_project_starter.py`: `test_project_attempt_limits_round_trip_and_payload` — PATCH with the S1.2 block stores it unchanged and the payload `limits` carries all six keys; `test_project_attempt_limits_problems_answer_422` — each S1.3 variant answers 422 naming the key; the starter test asserts the three keys and their `_help.limits` text. [S1.2, S1.3, S1.9; FR-002, FR-005, FR-007]
- [ ] T107 [US1] `tests/test_pre_review_retry.py`: `test_configured_pre_review_attempts_govern_the_head_cap` — with `limits.pre_review_attempts` 4 on an unchanged head, counter 3 creates the job and counter 4 stops `needs_human` with `pre-review-head-attempt-cap` quoting "after 4 attempts"; a moved head resets and proceeds; `test_changing_pre_review_attempts_never_touches_the_counter` — counter 2 stops at the default, proceeds at 3, stops at 1, counter stays 2. [S1.4, S1.8; FR-003, FR-004, FR-006]
- [ ] T108 [US1] `tests/test_comment_review.py`: `test_pre_review_request_uses_configured_attempts` — with `limits.pre_review_attempts` 4, an `@autop` pre-review request at attempts 3 on the recorded head is accepted and at 4 is refused "pre-review attempts exhausted on unchanged head". [S1.5; FR-003]
- [ ] T109 [US1] `tests/test_gates.py`: `test_configured_review_attempts_govern_the_bot_review_cap` — with `limits.review_attempts` 3, a bot `address_review` at `review:` counter 2 creates the job and at 3 stops `needs_human` with `review-response-retry-cap`; a human-sourced round still uses `review-human:` and cap 5. [S1.6; FR-003]
- [ ] T110 [US1] `tests/test_review_jobs.py` and `tests/test_comment_guard.py`: `test_configured_reviewer_rounds_govern_automatic_reviews` — with `limits.reviewer_rounds` 3, two Reviewer App reviews let an automatic `pr_review` build, three refuse it with "review rounds exhausted (3 of 3)", a forced re-review still builds; `test_mention_review_offer_uses_configured_reviewer_rounds` — the `review` action is offered at 2 reviews and not at 3, and the linked review target is refused at 3. [S1.7; FR-003, FR-004]

10 tasks. Scenario coverage: S1.1 → T105 (and the unchanged existing cap tests); S1.2 → T106; S1.3 → T105, T106; S1.4 → T107; S1.5 → T108; S1.6 → T109; S1.7 → T110; S1.8 → T107; S1.9 → T106. FR-008 (no wire, schema, route, review-packet or console change) is verified at review by the diff touching none of `atc/protocol.py`, `db/migrations/`, a route table, `review_limits`/`DEFAULT_LIMITS`, or the web repository.

## Phase 3: Polish

None beyond the gates in quickstart.md.
