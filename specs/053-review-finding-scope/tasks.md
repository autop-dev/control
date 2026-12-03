# Tasks: Review finding scope

**Input**: spec.md, plan.md, constitution. No declared extra inputs.
**Integration branches**: `epic/053-review-finding-scope` in autop-dev/runner (US1, US2) and autop-dev/atc (US3); epic home autop-dev/atc; release order runner → atc.
Each story is one PR in one repository. Tests are authored with the implementation and run once the story and its self-review fixes are complete. Paths are relative to the repository root.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Ranges are reviewed estimates against runner `7639b2ec` and atc `354a4e60`, not measurements.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | runner/autop_runner/executor/rubric.py | 10–18 | Three sentences appended inside `rubric_for`'s returned string. |
| US1 | runner/autop_runner/executor/review.py | 4–8 | One sentence in `review_instructions`' scoped re-review clause. |
| US2 | runner/autop_runner/executor/size_budget.py (new) | 60–90 | Section/bound regex, numstat walk with path exclusions, comment-line subtraction from hunks, `over_budget`. |
| US2 | runner/autop_runner/executor/implement_pre_review.py | 20–35 | Prompt sentences; a measurement after each repair's gates in `gate`; an over-budget `Approval` reason and decline record. |
| US2 | runner/autop_runner/executor/address_review.py | 25–45 | Prompt sentences; measurement before push; the refused-push outcome with count, bound, findings and the decline declaration. |
| US3 | atc/atc/flows/gates.py | 15–25 | Store clipped `blocking` lines in the round evidence when a verdict with blockers is recorded. |
| US3 | atc/atc/flows/pre_review_cap.py | 10–20 | Read evidence first in `blocker_quote`; PR-review fallback kept. |
| US3 | atc/atc/flows/intake_pr.py | 20–35 | Last-round branch in `dispatch_review`: count including this review, plan the shared escalation, skip the job. |
| US3 | atc/atc/flows/intake_review.py | 15–30 | Extract the rounds-exhausted escalation into a helper both paths call; the mention/approval sentence. |

US1: upper bound <= 30; six tasks. US2: upper bound <= 170; nine tasks. US3: upper bound <= 110; nine tasks.
Excluded test work: runner `tests/test_rubric.py`, `tests/test_review_prompts.py`, `tests/test_size_budget.py`, `tests/test_implement_pre_review.py`, `tests/test_address_review.py`; atc `tests/test_pre_review_cap.py`, `tests/test_gates.py`, `tests/test_intake_pr_review.py`.

## Phase 1: US1 — Rubric scope rule (P1, runner)

**Goal**: BLOCKING findings cite what they enforce; unnamed requirements become `OUT-OF-SCOPE:` lines.
**Independent test**: render both instruction sets; assert the sentences; parse a verdict with an `OUT-OF-SCOPE:` mechanism line as no finding.

- [ ] T001 [US1] In runner/autop_runner/executor/rubric.py `rubric_for`, append after the BLOCKING definition: the citation rule (FR, SC, scenario, or a constitution principle with its sentence quoted), the out-of-scope rule for requirements and mechanisms the story does not name, and the added-mechanism rule (FR-001, FR-002).
- [ ] T002 [US1] In runner/autop_runner/executor/review.py `review_instructions`, extend the scoped re-review clause with the cited-decline rule: `DECLINE ACCEPTED` when the cited text supports the decline, else `NOT FIXED` with the contradicting sentence (FR-003).
- [ ] T003 [US1] Test `rubric_states_citation_out_of_scope_and_added_mechanism_rules` (S1.1, S1.2) in runner/tests/test_rubric.py: both gates' rubrics carry the three rules; `parse_findings` on a verdict whose only mechanism demand is an `OUT-OF-SCOPE:` line yields no finding.
- [ ] T004 [US1] Test `review_instructions_state_cited_decline_rule` (S1.3) in runner/tests/test_review_prompts.py (new, or the existing review prompt test module): the scoped re-review sentence is present at every gate and the default gate's head text otherwise matches the previous byte-for-byte string except the added sentences.
- [ ] T005 [US1] Self-review the diff of rubric.py and review.py: no change to the verdict contract line, the finding line shape or the `OUT-OF-SCOPE:` token the plane parses; record the end of byte-for-byte core parity in the PR body (DECISIONS.md already does).
- [ ] T006 [US1] Run the runner gates (ruff format/check, `pytest -v`, `bash -n`/shellcheck unchanged), then open one PR against epic/053-review-finding-scope in runner.

## Phase 2: US2 — Repair decline rule and size guard (P1, runner)

**Depends on**: nothing in code; sequenced after US1 so one rubric vocabulary ships first. Native blocker on US1.
**Goal**: a repair declines unnamed requirements and never pushes past the bound.
**Independent test**: fake-CLI repairs over and under the bound; the issue body with and without `## Size budget`.

- [ ] T007 [US2] Create runner/autop_runner/executor/size_budget.py: `upper_bound(issue_body)` parsing the `## Size budget` section (to the next heading) for `upper bound <=N`, default 300; `production_lines(wt, base, env)` over `git diff --numstat base...HEAD` with the plan's path exclusions and comment-only line subtraction; `over_budget(...)` returning `(lines, bound)` or `None` (FR-005, FR-006).
- [ ] T008 [US2] In runner/autop_runner/executor/implement_pre_review.py: add the decline and budget sentences to `repair`'s prompt; in `gate`, after a repair's gates pass, measure against the implement flow's branch base and end the sequence with `Approval(reason=f"repair over size budget: {lines} > {bound}")` and a recorded decline of that round's findings when over (FR-004, FR-005).
- [ ] T009 [US2] In runner/autop_runner/executor/address_review.py `_run`: add the same prompt sentences; before the push, measure against the PR base; when over, skip the push, keep the worktree, and report the outcome with `note`, `lines`, `bound`, `findings` and the decline declaration the plane parses (FR-004, FR-005).
- [ ] T010 [US2] Tests `upper_bound_parses_skill_section_and_defaults_to_300` (S2.4) and `production_lines_counts_added_and_deleted_and_skips_tests_docs_and_comments` in runner/tests/test_size_budget.py (new) with a disposable local repository (FR-005, FR-006).
- [ ] T011 [US2] Tests `local_repair_over_budget_ends_without_pr_and_records_decline` (S2.2) and `local_repair_within_budget_proceeds` (S2.3) in runner/tests/test_implement_pre_review.py with the fake CLI growing the diff past and under a packet-stated bound; `repair_prompt_names_decline_and_budget_rules` (S2.1).
- [ ] T012 [US2] Tests `address_review_over_budget_skips_push_and_declines` (S2.2) and `address_review_within_budget_pushes` (S2.3) in runner/tests/test_address_review.py: no `git push` argv when over; outcome fields; the worktree keeps the commit.
- [ ] T013 [US2] Self-review: the guard reads only the packet's issue body and the worktree; no new environment variable; failures of `git diff` itself fail closed as "budget unknown" with the push allowed and a note (never a silent block of ordinary repairs); decline text names the findings by their location.
- [ ] T014 [US2] Run the runner gates, then open one PR against epic/053-review-finding-scope in runner.
- [ ] T015 [US2] Record in the PR body that the local gate's over-budget ending reaches the human through the existing pre-review attempt and round caps, and that `address_review`'s refusal reaches spec 045 arbitration through the decline declaration.

## Phase 3: US3 — Hand-off quotes and last-round escalation (P2, atc)

**Depends on**: none in code; blocked by US1 natively so the mention text matches the rubric's vocabulary.
**Goal**: the human sees the findings the loop ended on; no repair runs on feedback automation cannot review.
**Independent test**: harness scenarios for the capped draft and the last allowed review.

- [ ] T016 [US3] In atc/atc/flows/gates.py, when a pre-review verdict with blockers is recorded for the round, store `blocking` (redacted, clipped to `PRIOR_CONTEXT_MAX_BYTES`) in the round counter's evidence with the head (FR-007).
- [ ] T017 [US3] In atc/atc/flows/pre_review_cap.py `blocker_quote` (and its planner call), read the stored lines first; fall back to PR reviews; `NO_FINDINGS_LINE` only when both are empty (FR-007).
- [ ] T018 [US3] In atc/atc/flows/intake_review.py, extract the rounds-exhausted escalation (`escalate` + `status`, the terminal state) into a helper and add the mention/approval sentence to the policy text (FR-008, FR-009).
- [ ] T019 [US3] In atc/atc/flows/intake_pr.py `dispatch_review`, for reviewer-bot feedback: read the reviews, count non-approving ones including this review, and when the count is at least `MAX_REVIEW_ATTEMPTS` plan the shared escalation for the current head and no `address_review` job (FR-008).
- [ ] T020 [US3] Tests `round_cap_handoff_quotes_recorded_pre_review_blockers` (S3.1, S3.2) and `round_cap_handoff_says_no_findings_only_without_a_record` in atc/tests/test_pre_review_cap.py.
- [ ] T021 [US3] Tests `last_allowed_review_escalates_instead_of_repairing` (S3.3) and `escalation_names_forced_mention_and_approval` (S3.4) in atc/tests/test_intake_pr_review.py (the intake review suite): no `address_review` job, the `needs-human` escalation, status and comment on that head, idempotent on redelivery.
- [ ] T022 [US3] Test `forced_re_review_after_escalation_still_runs` in the same suite: a write-access `@autop-reviewer` mention on the escalated head builds a forced review (existing behaviour, asserted unchanged).
- [ ] T023 [US3] Self-review: every planned action keyed under the delivery's dedup; the terminal state set once per head; no change to `reviewer_review_count`'s approval exclusion (C29); evidence stored redacted. Then run the atc gates (ruff, `pytest -v` with disposable PostgreSQL, compose config, secret canary) and open one PR against epic/053-review-finding-scope in atc.
- [ ] T024 [US3] PR body: state that the plane's release changes behaviour only for reviews recorded after deploy and that no runner protocol change is involved.

## Required gates and runtime

| Repo | Gate | Command | Observed runtime |
|---|---|---|---|
| runner | Lint/format | `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .` | seconds |
| runner | Tests | `.venv/bin/pytest -v` | 19 min (Mac, 2026-10-20); 8 min Linux CI |
| runner | Shell | `bash -n` + `shellcheck -S warning` on tracked `*.sh` | seconds |
| atc | Lint/format | `.venv/bin/ruff format --check .`; `.venv/bin/ruff check .` | seconds |
| atc | Tests | `.venv/bin/pytest -v` (disposable PostgreSQL) | unknown here; CI sharded (spec 043) |
| atc | Other | compose `--profile prod config -q`; secret-canary suite | seconds |

Run each separately in the foreground after implementation and self-review; use `autop-tool-output` in runner jobs.

## Dependencies and delivery

One epic (home atc, integration branch `epic/053-review-finding-scope` in runner and atc, `Release order: runner → atc`). US2 and US3 carry a native blocker on US1. Each story is one PR in one repository; children target the integration branch; the release PRs target main. A runner version bump on main publishes under C40; the atc main merge deploys under D90; say so in the release PRs. No human task.
