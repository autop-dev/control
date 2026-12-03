# Tasks: Hold escalation cause and re-run gate

Input: spec.md, plan.md and constitution. research.md, data-model.md, contracts/ and quickstart.md are advisory. All tasks are story-owned; no baseline test execution. Implement code and coverage, self-review/fix, then full gates and PR. One repo-local PR per story targets `epic/026-hold-escalation-rerun-gate` in `autop-dev/atc`.

## Story size budgets

Count added + deleted nonblank production lines; replacements count both sides. Exclude comments, docstrings, docs and tests. Estimates follow the read-only inspection in research.md; no whole-file moves or reformatting. Remeasure after self-review; split before publishing if a story exceeds 300 or its bound stops being credible.

| Story | Per-file low–high estimate | Total | Assumptions / excluded tests |
|---|---|---:|---|
| US1 | atc/atc/flows/outcomes_implement.py 25–45; atc/atc/flows/implement_holds.py 6–12; atc/atc/flows/implementation_hold.py 2–4 | 33–61 (upper bound 80) | Sentinel branch inside the existing `implementation_blocked` case, one bounded runner lookup, reason keyword extension, plane marker. No board-rule change. Exclude atc/tests/test_outcomes.py and atc/tests/test_sweep.py coverage. |
| US2 | atc/atc/flows/implement.py 25–45; atc/atc/github/reads.py 4–10 | 29–55 (upper bound 70) | One gate helper after the pull-request refusal, token hoist, no-parent vs unavailable distinction in `root_epic`. No console or intake code change. Exclude atc/tests/test_implement_jobs.py, atc/tests/test_api_console.py and atc/tests/test_intake.py coverage. |

Gate/runtime budget is separate: plan.md §Verification lists the full ATC gates; observed pytest runtime on a runner is unknown here (atc docs report about 1.5 min). Keep the configured job deadline; never raise the timeout or skip a gate. Each story has 5 tasks (≤12).

## Setup and Foundational phases

None. Both stories change disjoint existing modules; no shared helper, no blanket P1 blocker. Both labels P1.

## US1 — Escalate the real cause of an unverified hold ending

Goal: a runner- or plane-reported unverified-hold ending hands off on the issue with the runner and the recorded cause, once, before the card moves, so the sweep never posts the freeform text for it. Depends on none.

- [ ] T001 [US1] In atc/atc/flows/outcomes_implement.py, inside the `implementation_blocked` branch of `_settle`, detect `run.result == implementation_hold.UNKNOWN`, resolve the settled attempt's runner (highest ordinal of the job in `attempts`, name from `runners` in the same workspace, else the id), build the reason via `implement_holds.unverified_reason(issue, runner=…, cause=redact.redact_text(run.headline, max_len=500) or "the runner recorded no reason")`, honouring `run.hold_verification == "plane"`, and `plan.escalate("issue", implement_holds.UNVERIFIED_POLICY, reason)` before the existing `card-blocked` and status steps; keep every other `implementation_blocked` and `paused-on-question` behaviour byte-for-byte.
- [ ] T002 [P] [US1] Extend `unverified_reason` in atc/atc/flows/implement_holds.py with keyword-only `runner` and `cause` defaults (existing outbox caller unchanged) producing contracts/escalation-comment.md; in atc/atc/flows/implementation_hold.py `verify_report`, set `run["hold_verification"] = "plane"` on the rewritten report.
- [ ] T003 [US1] Add named tests: atc/tests/test_outcomes.py `test_unverified_hold_ending_escalates_with_runner_and_cause` (S1.1: order escalate → card → status, policy id, runner name, redacted cause, `needs_human`), `test_unverified_hold_escalation_is_posted_once` (S1.2: replayed report and pre-labelled issue → one comment, one label), `test_confirmed_hold_endings_keep_their_settlement` (S1.4: label hold, open dependency, paused-on-question → no escalation), `test_plane_rewritten_unverified_hold_names_the_plane_check` (S1.5, including a removed-runner id fallback); atc/tests/test_sweep.py `test_handed_off_blocked_card_is_not_escalated_as_freeform` (S1.3: the labelled card is skipped, a person-blocked unlabelled card still escalates).
- [ ] T004 [US1] Self-review/fix atc/atc/flows/outcomes_implement.py, atc/atc/flows/implement_holds.py, atc/atc/flows/implementation_hold.py and the two test files for workspace-scoped lookups, redaction, outbox ordering, dedup, no wire change; measure the production diff against the 61/80 budget.
- [ ] T005 [US1] Run the full ATC gates from plan.md §Verification (ruff format/check, disposable-PostgreSQL `pytest -v`, prod Compose config, shellcheck) separately with progress output after the fixes; then publish one atc PR covering the three production files against `epic/026-hold-escalation-rerun-gate`, verify the native issue association, record gate runtimes as evidence, stop before merging.

## US2 — Refuse to build an implement job for a held issue

Goal: every implement build path refuses a held issue with a reason the console shows (HTTP 422) and creates no job; unheld builds are unchanged. Depends on none.

- [ ] T006 [US2] In atc/atc/flows/implement.py `build_job`, after the pull-request refusal and only when `recover is None`: hoist the ATC token line above the gate; refuse with the contracts/console-rerun-refusal.md reasons for an unreadable issue, for `needs-human`, `human-task`, `blocked-on-question` (that order, via `issues.label_names`), for a root epic labelled `human-task` (via `reads.root_epic`), and for an unreadable parent chain; keep the idempotency key, packet, `min_protocol` and existing refusal order otherwise unchanged.
- [ ] T007 [P] [US2] In atc/atc/github/reads.py, make `root_epic` distinguish "no parent" (404 on `/parent`) from an unavailable or failed lookup for strict callers (a keyword flag or a sentinel return) while `intake.human_task_epic` keeps its fail-open result.
- [ ] T008 [US2] Add named tests: atc/tests/test_api_console.py `test_rerun_of_a_held_issue_is_refused_with_422_and_no_job` (S2.1: `needs-human`, reason text, job count unchanged); atc/tests/test_implement_jobs.py `test_build_job_refuses_each_hold_label_and_human_task_epic` (S2.2), `test_build_job_refuses_when_holds_are_unreadable` (S2.3: unreadable issue and unreadable parent), `test_build_job_unheld_issue_and_recovery_are_unchanged` (S2.4/S2.5: identical `JobRecord` key/packet/protocol, `recover` exempt, existing refusals' order); atc/tests/test_intake.py `test_p0_and_question_resume_note_a_builder_hold_refusal` (S2.4: the refusal is a note, not an error).
- [ ] T009 [US2] Self-review/fix atc/atc/flows/implement.py, atc/atc/github/reads.py and the three test files for fail-closed reads, no extra GitHub call for labels, unchanged packets, token scope; measure the production diff against the 55/70 budget.
- [ ] T010 [US2] Run the full ATC gates from plan.md §Verification separately with progress output after the fixes; then publish one atc PR covering atc/atc/flows/implement.py and atc/atc/github/reads.py against `epic/026-hold-escalation-rerun-gate`, verify the native issue association, record gate runtimes, stop before merging.

## Dependencies and parallelism

- US1 and US2 touch disjoint production files and can be implemented in parallel on the integration branch; neither blocks the other.
- Within a story, `[P]` marks the file work that can proceed alongside the main change; tests are written alongside and executed only in the final gate task.

## Implementation strategy

Either story alone is a complete, shippable fix. US1 first stops the misleading comment on the next incident; US2 stops the wasted runs. The epic release PR targets `main` after both story PRs merge into the integration branch.
