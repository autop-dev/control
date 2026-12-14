# Tasks: Final PR review catches production hazards outside the spec and the diff

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic; integration branch `epic/102-review-blast-radius` in
`autop-dev/atc` (US2, US3); `autop-dev/runner` is a direct repository (US1
targets `main`). One PR per story. No Foundational phase: the three stories
are independent. Tests are authored with the change and run once the story
and its self-review fixes are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, docs and tests. Prompt and notice text in code counts. Estimates
against atc `0413f68` and runner `1b60cb1`. The only limit is 300 per story.

| Story | Repo | File | Estimate | Evidence / assumptions |
|---|---|---|---:|---|
| US1 | runner | autop_runner/executor/review_blast.py (new) | 45–75 | `INSTRUCTIONS` (about 28 source lines of string), `SCOPED`, two constants, `record_lines`, `with_record` |
| US1 | runner | autop_runner/executor/review.py | 8–20 | two insertions in `review_instructions` (:77); record call in `compute_verdict` aggregation (:636-650) |
| | | **US1 total** | **estimate 53–95 lines; limit 300** | |
| US2 | atc | atc/flows/spec_defect.py (new) | 30–50 | marker, notice, `blocking_defects`, `held`, `reason` |
| US2 | atc | atc/verdicts.py | 30–55 | hold branch before the restricted-path block (:470); shared humans lookup; `Posted.spec_defect_hold` |
| US2 | atc | atc/flows/pr_jobs.py | 6–15 | refusal in `build_address_review_job` (:225), one review read if absent |
| US2 | atc | atc/flows/intake_pr.py | 4–8 | note and return before `w.job` in the `review_id` branch (:360) |
| | | **US2 total** | **estimate 70–128 lines; limit 300** | |
| US3 | atc | atc/flows/review_range.py (new) | 40–65 | `FULL_SCOPE_LINE`, `MAX_DELTA_LINES`, `last_full_review_commit`, `requires_full` |
| US3 | atc | atc/flows/review.py | 12–25 | three guards in the `incremental` block (:331-345) |
| US3 | atc | atc/flows/review_context.py | 2–4 | `review_scope_body` uses the shared constant (:216) |
| | | **US3 total** | **estimate 54–94 lines; limit 300** | |

Excluded test work: US1 ≈ 120–200 lines; US2 ≈ 150–250 (fake GitHub);
US3 ≈ 120–200.

Gates and runtime: atc `ruff format --check .`, `ruff check .` (seconds),
`.venv/bin/pytest -v` (database cases need `ATC_TEST_DATABASE_URL`, else CI
shards; about 1.5 minutes on four workers per atc `AGENTS.md`). runner
`ruff` (seconds), `.venv/bin/pytest -v` (runtime unknown). One full run plus
an affected re-run fit the job deadline; no gate skipped, no timeout raised.

Assumptions: spec.md §Assumptions; the files named above still hold the
named functions at the job's base commit (line numbers are hints).

## Phase 1: User Story 1 — the final review looks beyond the spec and the diff (P1, runner)

**Goal**: the final feature review's instructions carry the blast-radius
pass, spec-defect grading and Notes-as-claims, and every published final
review has a blast-radius record.
**Independent test**: `.venv/bin/pytest -v tests/test_review_blast.py tests/test_review.py tests/test_rubric.py`.

- [ ] T101 [US1] `autop_runner/executor/review_blast.py` (new): `RECORD_PREFIX`, `NOT_RECORDED`, `INSTRUCTIONS` and `SCOPED` with the exact text of plan US1 §1; `record_lines`, `with_record`. [FR-001, FR-002, FR-003, FR-004, FR-005]
- [ ] T102 [US1] `autop_runner/executor/review.py` `review_instructions`: insert `INSTRUCTIONS` and `SCOPED` at the two places of plan US1 §2; leave `PRE_REVIEW_INSTRUCTIONS`, `RELEASE_REVIEW_INSTRUCTIONS` and `executor/rubric.py` unedited. [FR-001, FR-005, FR-006]
- [ ] T103 [US1] `autop_runner/executor/review.py` `compute_verdict`: for `kind == "feature"` apply `with_record` to a single result and, for several chunks, pass every chunk's record lines as `extra` (plan US1 §3); verdict unchanged. [FR-004]
- [ ] T104 [US1] Tests in `tests/test_review_blast.py` (new) and `tests/test_review.py`: `test_feature_instructions_require_blast_radius_pass` (S1), `test_feature_instructions_ask_lockout_access_existing_data` (S2), `test_feature_instructions_grade_spec_defect_blocking` (S3, including the NOT FIXED citation rule and the DECLINE ACCEPTED condition), `test_feature_instructions_treat_notes_as_claims` (S4), `test_feature_instructions_require_blast_radius_record` (S5), `test_scoped_rereview_keeps_range_and_adds_blast_scope` (S6), `test_instructions_limit_pass_without_checkout` (S7), `test_pre_review_and_promotion_instructions_unchanged` (S8: compare with the literal text at the base commit, and assert the built-in pre-review verdict prompt lacks `BLAST-RADIUS`), `test_missing_record_appends_not_recorded_line` and `test_existing_record_left_unchanged` and `test_promotion_body_never_changed` (S9), `test_multi_chunk_keeps_every_chunk_record` (S11).
- [ ] T105 [US1] Test in `tests/test_rubric.py`: `test_spec_defect_citation_parses_as_finding` (S10: severity kept, `has_gated` true for BLOCKING, `mark_resolved` leaves a NOT FIXED line outstanding).
- [ ] T106 [US1] Self-review (no credential or token text in the prompt; pre-review, promotion and rubric text byte-identical; record helper never alters a verdict), then runner gates with observable output via `autop-tool-output`: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. The PR body states that the final-review prompt diverges from the core (DECISIONS.md) and that no protocol or version change is included.

## Phase 2: User Story 2 — a spec-defect finding waits for a person (P2, atc)

**Goal**: a final review with an outstanding BLOCKING spec-defect finding is
posted with a hold notice, asks the human reviewers once, and starts no
automatic repair.
**Independent test**: `.venv/bin/pytest -v tests/test_spec_defect.py tests/test_verdicts.py tests/test_pr_jobs.py tests/test_review_feedback.py`.

- [ ] T201 [US2] `atc/flows/spec_defect.py` (new): `MARKER`, `NOTICE`, `blocking_defects`, `held`, `reason` with the exact text of plan US2 §1. [FR-007, FR-012]
- [ ] T202 [US2] `atc/verdicts.py`: the hold branch of plan US2 §2: prefix before the restricted-path prefix, shared humans lookup, reviewer request with `spec_defect.reason`, warning-and-continue on refusal or no humans, `Posted.spec_defect_hold`. [FR-007]
- [ ] T203 [US2] `atc/flows/pr_jobs.py` `build_address_review_job`: refuse a job built from a Reviewer review whose body carries the marker (plan US2 §3). [FR-007, FR-008]
- [ ] T204 [US2] `atc/flows/intake_pr.py`: note and return for a Reviewer review carrying the marker, before `w.job`, without marking it handled (plan US2 §4). [FR-007, FR-008]
- [ ] T205 [US2] Tests in `tests/test_spec_defect.py` (new): `test_blocking_defects_counts_only_blocking_spec_defect_findings` (S5: SHOULD, NIT, `- Resolved:` lines and fenced lines do not count), `test_reason_key_and_text`.
- [ ] T206 [US2] Tests in `tests/test_verdicts.py`: `test_spec_defect_verdict_posts_notice_and_requests_humans` (S1), `test_ordinary_blocking_verdict_has_no_hold` (S3), `test_mixed_findings_hold_whole_review` (S4), `test_approve_with_citation_has_no_hold` (S5), `test_spec_defect_settled_twice_requests_once` (S6), `test_spec_defect_hold_under_should_gate` (S7), `test_spec_defect_without_humans_or_refused_request_still_posts` (S8), `test_policy_marker_stays_first_with_spec_defect_notice` (edge case), `test_spec_defect_hold_on_epic_base_pr` (edge case).
- [ ] T207 [US2] Tests in `tests/test_pr_jobs.py` and `tests/test_review_feedback.py`: `test_repair_from_held_reviewer_review_is_refused` (S9, builder), `test_reviewer_review_with_hold_marker_starts_no_job` (S1, webhook), `test_reviewer_review_without_marker_starts_repair` (S3), `test_person_comment_during_hold_starts_repair` and `test_person_review_during_hold_starts_repair` (S2).
- [ ] T208 [US2] Self-review (notice and reason carry no secret, path or untrusted text; reviewer request stays on the settle path's existing checks; `GitHubUnavailable` still propagates; the plane reads verdict text only), then atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. The PR targets `epic/102-review-blast-radius`.

## Phase 3: User Story 3 — a re-review after a substantial change covers the whole PR (P3, atc)

**Goal**: a commit-range re-review is sent only while the change since the
last full-diff review is at most 100 lines and touches no restricted path.
**Independent test**: `.venv/bin/pytest -v tests/test_review_range.py tests/test_review_jobs.py`.

- [ ] T301 [US3] `atc/flows/review_range.py` (new): `FULL_SCOPE_LINE`, `MAX_DELTA_LINES`, `last_full_review_commit`, `requires_full` (plan US3 §1); `atc/flows/review_context.py` `review_scope_body` returns `FULL_SCOPE_LINE`. [FR-009, FR-010, FR-012]
- [ ] T302 [US3] `atc/flows/review.py`: the three guards of plan US3 §2 in the `incremental` block; reuse the existing compare when the last full-diff review is the previous verdict; pre-review builder untouched. [FR-009, FR-010, FR-011]
- [ ] T303 [US3] Tests in `tests/test_review_range.py` (new): `test_last_full_review_commit_picks_newest_full_scope_with_continuity`, `test_last_full_review_commit_empty_without_continuity_or_full_review` (S5), `test_requires_full_over_100_lines` and `test_not_required_at_100_lines` (S1, S2), `test_requires_full_on_restricted_path` (S3), `test_skip_files_excluded_from_line_count` (S2), `test_requires_full_on_truncated_behind_or_malformed_compare` (S5).
- [ ] T304 [US3] Tests in `tests/test_review_jobs.py`: `test_small_delta_since_full_review_keeps_commit_range` (S1), `test_large_delta_since_full_review_sends_full_diff` (S2), `test_restricted_path_since_full_review_sends_full_diff` (S3), `test_delta_is_counted_from_last_full_review_across_range_reviews` (S4), `test_no_provable_full_review_sends_full_diff` (S5), `test_full_rereview_keeps_prior_findings_anchor` (S6), `test_forced_rereview_stays_full` (S7), `test_packet_shape_and_protocol_unchanged` (S8: the packet has the same keys as before, `incremental` is `None` or `{start, files}`, and `PROTOCOL_MIN`/`PROTOCOL_MAX` equal their values at the base commit).
- [ ] T305 [US3] Self-review (no repository content read, only compare metadata; one extra compare at most per re-review; workspace-scoped reads unchanged), then atc gates as T208. The PR targets `epic/102-review-blast-radius`.
