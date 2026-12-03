# Tasks: Pre-review skips excluded files and reviews around an oversized one

**Delivery:** epic in `autop-dev/atc` with two stories: US1 in `autop-dev/atc`,
US2 in `autop-dev/runner`. Both repositories are direct (no integration
branch; story PRs target `main`). No Foundational phase; no blockers between
the stories. Tests are written with the change and run once the story and its
self-review are complete.

## Story size budget

Added + deleted nonblank production lines, excluding comments, docstrings,
docs and tests. Against atc `5a6f828`, runner `78e6326`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/review.py | 1–2 | one packet key in `build_pre_review_job` (:478) |
| US1 | atc/protocol.py | 2–3 | `PROTOCOL_MAX` (:77), `PRE_REVIEW_COVERAGE` |
| US1 | atc/flows/review_context.py | 15–35 | coverage comment bodies reusing `oversized_review_remediation` (:205) entries and partitioning; may refactor its header selection |
| US1 | atc/flows/outcomes_pr.py | 10–20 | read and validate the list, add comments, note suffix in the approval branch (:342-364) |
| US2 | autop_runner/executor/pre_review.py | 25–45 | `_pre_review_chunks` (:588) skip/oversized/annotate; return shape; `compute_pre_review` unpack + report field (:462, :527) |
| US2 | autop_runner/executor/review_diff.py | 8–15 | `stage` keyword and the pre-review block in `with_unreviewed_oversized_files` (:207) |
| US2 | autop_runner/executor/implement_pre_review.py | 3–8 | new return shape, keep refusal (:89) |
| US2 | autop_runner/protocol.py | 1–2 | `PROTOCOL_MAX` (:75) |

Upper bounds: US1 ≤ 60, US2 ≤ 70 changed code lines (limit 300 each).
Excluded test work ≈ 150 lines (atc) and ≈ 180 lines (runner).
Gates: ruff (seconds) both; atc pytest full suite (CPU-bound, sharded CI);
runner pytest ≈ 8 min Linux CI, 26–30 min Mac. Both fit the job deadline with
one re-run; no gate skipped.

## Phase 1: User Story 1 — The plane ships skip_files to pre-review and reports what it did not read (P1)

- [ ] T101 [US1] `atc/flows/review.py` `build_pre_review_job`: add `skip_files`. [FR-001]
- [ ] T102 [US1] `atc/protocol.py`: `PROTOCOL_MAX = 30`, history line, `PRE_REVIEW_COVERAGE = 30`; no `min_protocol` on pre-review packets. [FR-002]
- [ ] T103 [US1] `atc/flows/review_context.py`: `pre_review_coverage_comments(project_name, paths)` with the pre-review header, exact-path globs and the existing bounded partitioning. [FR-004]
- [ ] T104 [US1] `atc/flows/outcomes_pr.py` `pre_review`: on approval with a non-empty valid `unreviewed_oversized`, add the coverage comment(s) and the status-note count; ignore malformed values. [FR-003, FR-004]
- [ ] T105 [US1] `tests/test_review_jobs.py`: pre-review packet carries `skip_files` equal to the final review's (configured and empty). [S1.1]
- [ ] T106 [US1] `tests/test_pre_review_retry.py` (or the file holding pre-review outcome tests): approval with `unreviewed_oversized` → ready, success status naming the count, one coverage comment with path and glob; approval without it → today's plan exactly; non-approving outcome with it → today's plan, no comment; malformed list ignored. [S1.2, S1.3, S1.4]
- [ ] T107 [US1] `tests/test_runner_protocol.py`: negotiated max is 30 and a protocol-29 runner still claims a `pre_review` job. [S1.5]

## Phase 2: User Story 2 — The runner's pre-review honours skip_files and reviews around an oversized file (P1)

- [ ] T201 [US2] `autop_runner/executor/review_diff.py`: `stage` keyword on `with_unreviewed_oversized_files` with the pre-review block. [FR-007]
- [ ] T202 [US2] `autop_runner/executor/pre_review.py` `_pre_review_chunks`: apply `skip_files`, all-excluded refusal, `degrade_oversized=True`, reviewable-chunk filter, nothing-reviewable refusal naming paths, annotation, existing checks on annotated chunks; return the oversized tuple. [FR-005, FR-006, FR-007]
- [ ] T203 [US2] `autop_runner/executor/pre_review.py` `compute_pre_review`: carry `unreviewed_oversized` on verdict reports. [FR-008]
- [ ] T204 [US2] `autop_runner/executor/implement_pre_review.py`: new return shape; refuse when oversized paths remain. [FR-009]
- [ ] T205 [US2] `autop_runner/protocol.py`: `PROTOCOL_MAX = 30` with the history line. [FR-010]
- [ ] T206 [US2] `tests/test_pre_review.py`: skip glob drops the patch and adds the excluded block (S2.1); all excluded → `ALL_FILES_EXCLUDED`, no provider call (S2.2); one 220 KB patch plus small files → provider sees only small files, block names the path, report carries `unreviewed_oversized` (S2.3); only oversized → refusal naming it, no call (S2.4); annotated chunk over input cap and over budget → today's refusals (S2.5); no `skip_files`, no oversized → input and report unchanged (S2.6).
- [ ] T207 [US2] `tests/test_implement_pre_review.py`: oversized file still refused (S2.6); `tests/test_protocol.py`: max is 30 (S2.7).

Coverage: S1.1 → T105; S1.2–S1.4 → T106; S1.5 → T107; S2.1–S2.6 → T206, T207; S2.7 → T207.
