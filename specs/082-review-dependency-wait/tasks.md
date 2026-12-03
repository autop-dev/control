# Tasks: A review blocked only on another PR waits for it instead of spending rounds

**Input**: spec.md, plan.md, constitution.
**Delivery**: an epic in `autop-dev/atc`; one story issue and one PR per user story. US1–US4 in `autop-dev/atc`, US5–US6 in `autop-dev/runner`; every story PR targets `epic/082-review-dependency-wait` in its repository. Order: US1 → US4 → US2 → US3 → US5 → US6 (one sub-issue runs at a time).
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are relative to the story's repository.

## Story size budget

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against atc `8e99882` and runner `05884b7`.

| Story | File | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | atc/flows/rubric.py | 10–15 | `waits_on` over `parse_findings` output (:76-100) |
| US1 | atc/flows/review_context.py | 15–25 | marker constant/regex, `review_wait_marker`, `waits_on_line`, one more skip clause in `reviewer_review_count` (:620-638) |
| US1 | atc/verdicts.py | 25–40 | dependency read and body note beside the superseded branch (:490-505), job note on an ignored tag |
| US1 | atc/flows/review_wait.py (new) | 55–80 | `park`, `waiting_on`, `clear`; two evidence keys; status and comment_once planned actions |
| US1 | atc/flows/outcomes_pr.py | 10–15 | wait verdict → `park` instead of the failure status (:471-487) |
| US1 | atc/flows/intake_review.py | 20–25 | wait check in `_review_head` before the terminal gate (:202) |
| US1 | atc/flows/intake_pr.py | 8–12 | wait-marked Reviewer App review queues no `address_review` (:307) |
| US2 | atc/flows/epic_routing.py | 20–30 | `expected_base` extracted from `check_pr` (:290-320); both sides of the replaced lines counted |
| US2 | atc/github/pulls.py | 8–12 | `set_base` (PATCH pulls) |
| US2 | atc/actions.py | 15–25 | `_retarget` handler + `HANDLERS` entry (:1136) |
| US2 | atc/flows/review_wait.py | 40–65 | `resume`: waiters, merged/unmerged branches, retarget, job, escalate |
| US2 | atc/flows/intake_pr.py | 5–10 | `closed` branch calls `resume` (:754) |
| US3 | atc/flows/review_wait.py | 40–65 | `base_changed`: epic-child check, expected base, `open_by_head`, retarget/park/comment |
| US3 | atc/flows/intake_pr.py | 5–10 | `edited` with `changes.base` routed (:693-756) |
| US3 | atc/flows/review.py | 15–25 | non-forced epic-child base check in `build_pr_review_job` (:221-266) |
| US3 | atc/flows/intake_review.py | 20–30 | `epic-base` branch in `_review_refused` (:231): failure status + retarget |
| US4 | atc/flows/intake_review.py | 30–60 | record base/merge-base at refusal (:259); `terminal_review_decision` (:48) and its caller (:204-210) read current values |
| US5 | autop_runner/executor/review_task.py | 5–12 | rule text in `build_task` (:100-110) |
| US5 | autop_runner/executor/review.py | 5–10 | `[WAITS-ON #N]` rubric text (:92-94) |
| US5 | autop_runner/credentials/gh_wrapper.py | 25–48 | base-edit detection for `pr edit` and `api` PATCH; refusal in `main` (:147-196) when the job kind is address_review |
| US6 | autop_runner/executor/review.py | 8–20 | drop the `TOOL_OUTPUT_INSTRUCTION` prefix (:168), add the environment paragraph |
| US6 | autop_runner/tools/tool_output.py | 12–25 | `OSError` fallback around evidence mkdir/write (:96-106) |

Totals (estimate; limit 300 each): US1 143–212 · US2 88–142 · US3 80–130 · US4 30–60 · US5 35–70 · US6 20–45.
Assumptions: `review_wait.py` reuses `intake_review.state/set_state/clear` and `planned(...)`; the gh shim already learns the job kind from the broker answer (`gh_mode`); if it does not, US5 adds the kind to that answer (≤ 10 lines, runner-internal, not a plane wire message).
Excluded test work ≈ US1 180, US2 150, US3 120, US4 70, US5 70, US6 50 lines.
Gates and runtime: atc ruff format/check (seconds), `pytest -v` full suite with disposable PostgreSQL (≈1.5 min four local xdist workers; CI three shards 5–6 min; rerun a named flake with `-n 0`), compose `config -q`; runner ruff (seconds), `pytest -v` (≈8 min Linux CI; 26–30 min on a Mac). One full run plus an affected re-run fit the job deadline; no gate skipped, no timeout raised.

## Phase 1: Foundational (none)

US1 owns the wait state; later atc stories are blocked by the stories whose helpers they use (US2 by US1, US3 by US2). US4, US5 and US6 are independent.

## Phase 2: User Story 1 — A review blocked only on another PR parks the PR (P1, atc)

- [ ] T101 [US1] `atc/flows/rubric.py`: `waits_on(findings) -> int | None` per plan US1.1. [FR-001]
- [ ] T102 [US1] `atc/flows/review_context.py`: wait marker constant/regex and builder, `waits_on_line(body)`, `reviewer_review_count` skips marked reviews. [FR-002, FR-005]
- [ ] T103 [US1] `atc/verdicts.py`: on REQUEST_CHANGES with `waits_on` → read PR N; open, same repo, ≠ self → append note and marker; else job note "ignored WAITS-ON #N (<reason>)". [FR-001, FR-002, FR-004]
- [ ] T104 [US1] `atc/flows/review_wait.py` (new): `park`, `waiting_on`, `clear` (keys `prreview-wait:`, `prreview-waiters:`; pending status; `comment_once`). [FR-003]
- [ ] T105 [US1] `atc/flows/outcomes_pr.py`, `atc/flows/intake_review.py` and `atc/flows/intake_pr.py`: a posted wait verdict parks; `_review_head` parks/returns for a recorded wait or valid `Waits-on:` line with an open dependency; `forced_review` unchanged; a wait-marked Reviewer App review queues no `address_review`. [FR-003, FR-005]
- [ ] T106 [US1] `tests/test_verdicts.py`: `test_wait_verdict_is_marked_and_uncounted` (S1.1), `test_mixed_blocking_is_an_ordinary_round` (S1.2), `test_wait_on_closed_issue_or_self_is_ignored_with_note` (S1.3).
- [ ] T107 [US1] `tests/test_review_wait.py` (new): `test_waits_on_body_line_parks_without_review` for opened/ready/synchronize (S1.4), `test_forced_review_ignores_park` (S1.5), `test_round_two_wait_keeps_count_at_one` (S1.6), `test_park_never_adds_needs_human` and `test_wait_review_queues_no_address_review` (S1.1).

## Phase 3: User Story 4 — Terminal re-arm on effective-diff change (P2, atc)

- [ ] T401 [US4] `atc/flows/intake_review.py`: store head/base_ref/merge_base at the rounds-exhausted refusal; `terminal_review_decision` compares present fields; caller reads current base and merge-base once when a record exists. [FR-011]
- [ ] T402 [US4] `tests/test_review_terminal.py`: `test_new_merge_base_rearms_once` (S4.1, S4.2), `test_new_base_ref_rearms` (S4.1), `test_real_loop_stops_at_cap_with_todays_comment` (S4.3), `test_head_only_record_behaves_as_before` (S4.4).

## Phase 4: User Story 2 — Resume on dependency merge (P2, atc; blocked by US1)

- [ ] T201 [US2] `atc/flows/epic_routing.py`: extract `expected_base`; `check_pr` uses it unchanged. [FR-007]
- [ ] T202 [US2] `atc/github/pulls.py` `set_base`; `atc/actions.py` `retarget` handler (skip closed / already on base). [FR-007, FR-012]
- [ ] T203 [US2] `atc/flows/review_wait.py` `resume` and `atc/flows/intake_pr.py` `closed` routing. [FR-006, FR-007, FR-008]
- [ ] T204 [US2] `tests/test_epic_routing.py`: `test_expected_base_matches_check_pr` for integration, direct and parentless PRs.
- [ ] T205 [US2] `tests/test_review_wait.py`: `test_incident_replay_resumes_after_dependency_merge` (round 1 → split → wait verdict → stacked base → #81 merged → retarget planned to the integration branch → one `pr_review` → count unchanged; SC-001, S2.1), `test_unstacked_waiter_is_only_reviewed` (S2.2), `test_dependency_closed_unmerged_escalates` (S2.3), `test_closed_waiter_is_skipped` (S2.4), `test_no_merge_action_is_ever_planned` (S2.5).

## Phase 5: User Story 3 — Base guard before review (P2, atc; blocked by US2)

- [ ] T301 [US3] `atc/flows/review_wait.py` `base_changed` and `atc/flows/intake_pr.py` `edited` routing. [FR-009]
- [ ] T302 [US3] `atc/flows/review.py` epic-base refusal; `atc/flows/intake_review.py` `epic-base` ending. [FR-010]
- [ ] T303 [US3] `tests/test_review_wait.py`: `test_base_moved_to_open_pr_head_is_retargeted_and_parked` (S3.1), `test_base_moved_elsewhere_is_retargeted_with_comment` (S3.2), `test_base_change_ignored_for_non_children_and_release` (S3.4).
- [ ] T304 [US3] `tests/test_review_jobs.py`: `test_wrong_story_base_refused_before_review_without_round` (S3.3).

## Phase 6: User Story 5 — Coder declares, reviewer tags, shim guards (P2, runner)

- [ ] T501 [US5] `autop_runner/executor/review_task.py` rule text; `autop_runner/executor/review.py` tag definition. [FR-013, FR-015]
- [ ] T502 [US5] `autop_runner/credentials/gh_wrapper.py`: refuse base edits in address_review jobs. [FR-014]
- [ ] T503 [US5] `tests/test_review.py`: `test_address_review_task_forbids_base_change_and_names_waits_on` (S5.1), `test_review_prompt_defines_waits_on_tag` (S5.3).
- [ ] T504 [US5] `tests/test_credentials.py`: `test_shim_refuses_pr_edit_base_in_address_review`, `test_shim_refuses_api_patch_base`, `test_shim_allows_other_pr_edit_flags` (S5.2).

## Phase 7: User Story 6 — Reviewer environment (P3, runner)

- [ ] T601 [US6] `autop_runner/executor/review.py`: no MUST-wrapper prefix; environment paragraph. [FR-016]
- [ ] T602 [US6] `autop_runner/tools/tool_output.py`: `OSError` fallback. [FR-017]
- [ ] T603 [US6] `tests/test_review.py`: `test_review_prompt_describes_environment_without_wrapper_mandate` (S6.1); `tests/test_tool_progress.py`: `test_unwritable_evidence_dir_still_prints_and_keeps_status` (S6.2).

Task counts: US1 7, US2 5, US3 4, US4 2, US5 4, US6 3 (each ≤ 12). Scenario coverage: S1.1 → T106/T107; S1.2–S1.3 → T106; S1.4–S1.6 → T107; S2.1–S2.5 → T205; S3.1, S3.2, S3.4 → T303; S3.3 → T304; S4.1–S4.4 → T402; S5.1, S5.3 → T503; S5.2 → T504; S6.1–S6.2 → T603. FR-018 (no wire, schema, route change) is a review-time diff check: no change to `atc/protocol.py`, `autop_runner/protocol.py`, `db/migrations/` or a route table.

## Phase 8: Polish

None beyond the gates.
