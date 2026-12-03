# Tasks: Pre-review convergence

**Input**: spec.md, plan.md, constitution.
**Delivery**: an epic in `autop-dev/atc`; one story issue and one PR per user story. US1 and US2 in `autop-dev/atc`, an integration repository: both PRs target `epic/089-pre-review-convergence` and one release PR targets `main`. US3 in `autop-dev/runner`, a direct repository (one story, blocks nothing elsewhere): its PR targets `main`.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `3c321ad` and runner `dd363e2`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/gates.py | 22–40 | two helpers beside `pre_review_rounds_key` (:218); read and pass at the cap branch (:356-368) |
| US1 | atc/flows/outcomes_pr.py | 4–10 | one call inside `if pushed:` of `_pre_review_retry` (:431-440) |
| US1 | atc/flows/pre_review_cap.py | 14–30 | `plan_handoff` keyword and payload key; `fenced` extracted from `blocker_quote`; `_clip` made importable |
| US1 | atc/actions.py | 5–12 | branch in `_comment` (:452-459) |
| US2 | atc/flows/review_context.py | 16–30 | `pre_review_scope_block` beside `prior_blockers_block` (:851) |
| US2 | atc/flows/review.py | 6–14 | read in the existing transaction of `build_pre_review_job` and one anchor append (:491-505) |
| US2 | atc/flows/rubric.py | 3–6 | one sentence in `RUBRIC` (:22-45); string lines count as code |
| US3 | autop_runner/executor/rubric.py | 3–10 | one sentence in `RUBRIC`, per gate variant if `rubric_for` needs it |
| US3 | autop_runner/executor/review.py | 5–8 | one sentence in `PRE_REVIEW_INSTRUCTIONS` (:101-112) |

Totals (estimate; limit 300 each): US1 45–92 · US2 25–50 · US3 8–18.

Excluded test work ≈ US1 170 lines (`tests/test_pre_review_retry.py`), US2 160 lines (`tests/test_review.py`, `tests/test_rubric.py`), US3 50 lines (`tests/test_rubric.py`, `tests/test_review.py`).

Gates and runtime: atc ruff format/check (seconds), `pytest -v` with disposable PostgreSQL (≈1.5 min locally with xdist; CI three shards 5–6 min), compose `config -q` (seconds), secret-canary suite (part of pytest). runner ruff format/check (seconds), `bash -n` and `shellcheck -S warning` on hooks (seconds), `pytest -v` (observed 6+ min inside a job container on 2026-11-29; full local runtime unknown). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: `counters.bump` keeps `evidence` and `counters.set_evidence` keeps `attempts` (read at `3c321ad`); the pre-review builder's tests are in `tests/test_review.py`; `rubric_for` in the runner derives from `RUBRIC` (not read line by line; T302 covers both shapes).

## Phase 1: Foundational

Storing the round's findings (T101–T102) is the foundation of US2 and belongs to US1. US2 is blocked by US1. US3 is independent.

## Phase 2: User Story 1 — Store the round's findings and quote them at the hand-off (P1, atc)

**Goal**: a counted round stores its redacted BLOCKING findings and reviewed head with the round counter; the cap hand-off comment quotes them.
**Independent test**: `.venv/bin/pytest -v tests/test_pre_review_retry.py` after implementation and self-review.

- [ ] T101 [US1] `atc/flows/gates.py`: `record_pre_review_blockers` and `pre_review_prior_blockers` per plan 1.1, through `atc/store/counters.py` only. [FR-001, FR-002, FR-003, FR-009]
- [ ] T102 [US1] `atc/flows/outcomes_pr.py`: call `record_pre_review_blockers` after the round bump in `_pre_review_retry`. [FR-001, FR-003, FR-004]
- [ ] T103 [US1] `atc/flows/gates.py`, `atc/flows/pre_review_cap.py`: read the stored findings before the reset at the cap, pass them to `plan_handoff`, carry them as `stored_blockers` on the comment action; extract `fenced`. [FR-005]
- [ ] T104 [US1] `atc/actions.py`: `_comment` appends the fenced stored findings when present, else calls `blocker_quote`. [FR-005, FR-006]
- [ ] T105 [US1] `tests/test_pre_review_retry.py`: `test_pushed_repair_stores_blocking_lines_and_head` (S1.1), `test_handoff_comment_quotes_stored_findings` (S1.2, SC-002), `test_handoff_without_stored_findings_reads_reviews` (S1.3), `test_stored_findings_are_redacted` (S1.4, SC-004), `test_stored_findings_are_clipped_with_marker` (S1.5), `test_approval_and_handoff_clear_stored_findings` (S1.6), `test_no_blocking_or_no_push_keeps_stored_findings` (S1.7).
- [ ] T106 [US1] After implementation and self-review (workspace scope of each counter call, redaction before every write, evidence written in the outcome's transaction), run the atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`, `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`.

## Phase 3: User Story 2 — Scoped re-review anchor for later rounds (P2, atc)

**Goal**: a `pre_review` job built after a counted round carries one review-scope anchor with the previous findings and both heads.
**Independent test**: `.venv/bin/pytest -v tests/test_review.py tests/test_rubric.py` after implementation.
**Depends on**: US1 (T101, T102).

- [ ] T201 [US2] `atc/flows/review_context.py`: `pre_review_scope_block` per plan 2.1. [FR-007, FR-008]
- [ ] T202 [US2] `atc/flows/review.py`: read the stored findings in `build_pre_review_job`'s existing transaction and append the block to `anchors`. [FR-007, FR-008, FR-009, FR-010]
- [ ] T203 [US2] `atc/flows/rubric.py`: the FR-012 sentence in `RUBRIC`. [FR-011]
- [ ] T204 [US2] `tests/test_review.py`: `test_pre_review_packet_scopes_second_round` (S2.1), `test_pre_review_packet_unscoped_without_stored_findings` (S2.2), `test_pre_review_packet_unscoped_on_same_head` (S2.3), `test_pre_review_packet_ignores_malformed_evidence` (S2.4), `test_pre_review_scope_is_workspace_scoped` (S2.5), `test_three_rounds_each_carry_previous_findings` (SC-001), `test_pre_review_packet_keys_unchanged` (SC-003).
- [ ] T205 [US2] `tests/test_rubric.py`: `test_rubric_limits_own_test_robustness` (S2.6).
- [ ] T206 [US2] After implementation and self-review (no new packet key, block clipped, no secret in the packet), run the atc gates as in T106; the release PR's body says the `main` merge deploys the plane (D90).

## Phase 4: User Story 3 — Rubric and pre-review instructions (P3, runner)

**Goal**: the reviewer grades robustness of the PR's own tests against unnamed inputs as SHOULD at most, and knows how to read a REVIEW SCOPE section in pre-review.
**Independent test**: `.venv/bin/pytest -v tests/test_rubric.py tests/test_review.py` after implementation.
**Depends on**: none.

- [ ] T301 [US3] `autop_runner/executor/rubric.py`: the FR-012 sentence in `RUBRIC`, present for every approval gate. [FR-012, FR-014]
- [ ] T302 [US3] `autop_runner/executor/review.py`: the scoped re-review sentence in `PRE_REVIEW_INSTRUCTIONS` per plan 3.2. [FR-013, FR-014]
- [ ] T303 [US3] `tests/test_rubric.py`, `tests/test_review.py`: `test_rubric_limits_own_test_robustness_for_every_gate` (S3.1), `test_pre_review_instructions_describe_scoped_re_review` (S3.2), `test_pre_review_instructions_keep_full_review_without_scope` (S3.3), `test_rubric_keeps_verdict_contract_and_untested_scenario_blocking` (S3.4).
- [ ] T304 [US3] After implementation and self-review, run the runner gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `bash -n` and `shellcheck -S warning` on hooks and scripts, `.venv/bin/pytest -v`. Do not bump the runner version; releases are cut separately.

## Dependencies and delivery

- US1 → `autop-dev/atc`, PR into `epic/089-pre-review-convergence`. US2 → `autop-dev/atc`, same branch, blocked by US1. US3 → `autop-dev/runner`, PR into `main` (direct).
- The epic lives in `autop-dev/atc`; its body records `Integration branch: epic/089-pre-review-convergence`, `Integration repositories: autop-dev/atc` and `Direct repositories: autop-dev/runner`.
- No human task. No wire-protocol change (FR-010).
