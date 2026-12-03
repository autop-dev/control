# Tasks: Foreground verification in runner jobs

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [quickstart.md](quickstart.md).
**Prerequisites**: Clarification complete; constitution passes; runner is the only implementation repository.

## Story size budgets

| Story | Repo/file | Estimated changed code lines | Evidence / assumptions |
|---|---|---:|---|
| US1 | `runner/autop_runner/tools/verification_guard.py` | 20–80 | Existing structured request parser and launcher recognition; add explicit background evaluation with static denial, no new shell sandbox. |
| US1 | `runner/autop_runner/executor/runtime_prep.py` | 8–30 | Extend existing shared instruction string only; no new hook wiring. Prompt string changes count as production code. |

US1 total **28–110** added + deleted production-code lines, upper bound 110 <=300; exclude blank lines, comments, docstrings, documentation and tests. Required excluded test work lives in `runner/tests/test_verification_commands.py` and `runner/tests/test_run_agent.py`; retain existing `runner/tests/test_phase_watchdog.py` preservation cases. No shared foundation or uncounted production file. No external blockers.

Required full runner gates: ruff format/check, pytest -v, bash -n and shellcheck on tracked hooks/scripts, skills manifest/frontmatter checks. Observed runtime unknown; allow implementation, gates, review and publication headroom within configured deadlines. No timeout increase, baseline runs, skipped gates or detached verification.

## Phase 1: User Story 1 — Complete verification within its runner job (P0)

**Goal**: Reject the observed explicit-detach request before launch and keep supported foreground verification/completion available.
**Independent test**: Fake hook input for the incident's wrapped pytest/background flag is denied; foreground equivalents remain admitted; fake launches receive the shared foreground/completion contract.

- [ ] T001 [US1] Extend `runner/autop_runner/tools/verification_guard.py` request evaluation to deny recognized verification with explicit `tool_input.run_in_background=true`, reusing existing command recognition, static actionable reason and malformed/unrelated behavior. (FR-001, FR-002, FR-004, FR-006)
- [ ] T002 [US1] Extend `runner/autop_runner/executor/runtime_prep.py` shared instruction with foreground/no background flag, supported bounded shell-tool timeouts, wrapper external result on completion, actual completion/exit status and prohibition of summary-text/output-file polling. (FR-003, FR-005)
- [ ] T003 [US1] Add `test_explicit_background_verification_is_denied_before_launch` in `runner/tests/test_verification_commands.py`, parameterized over the observed wrapped pytest command and existing recognized test families/launchers; assert the pre-execution deny shape and foreground-wrapper guidance. (Scenario 1; FR-001, FR-002)
- [ ] T004 [US1] Add `test_foreground_flags_preserve_supported_commands` in `runner/tests/test_verification_commands.py` for absent/false flags, environment assignments and supported launchers; retain existing denied shell-chain/pipeline/redirection/background-syntax cases. (Scenario 2; FR-001, FR-004)
- [ ] T005 [US1] Add `test_background_flag_preserves_unrelated_and_uncertain_input` in `runner/tests/test_verification_commands.py` for unrelated background commands, inert test text and malformed payloads, using existing fail-open fixtures. (Scenario 3; FR-004)
- [ ] T006 [US1] Add `test_tracked_and_review_runtime_prompts_require_foreground_completion` in `runner/tests/test_run_agent.py` using fake launches to assert foreground/no flag, bounded timeout, external completion and exit-status instructions, no summary-text polling, and the existing review verification hook without publication hooks. (Scenario 4; FR-003)
- [ ] T007 [US1] Retain or extend `test_test_output_updates_marker_before_completion_and_preserves_failure` in `runner/tests/test_verification_commands.py` to prove real progress before exit and a nonzero command status independent of summary-text spelling, without changing wrapper behavior. (Scenario 5; FR-005)
- [ ] T008 [US1] Add `test_background_denial_does_not_echo_command_canary` in `runner/tests/test_verification_commands.py` with a secret-like environment value and a true background flag; assert static actionable denial contains no canary or supplied command. (Scenario 6; FR-002, FR-006)
- [ ] T009 [US1] Add or retain explicit preservation assertions in `runner/tests/test_run_agent.py` and `runner/tests/test_phase_watchdog.py` for unchanged default deferred-completion denials and configured real-stall/job-deadline behavior, without fake heartbeat output. (Scenario 7; FR-005, FR-006)
- [ ] T010 [US1] Self-review the complete diff in `runner/autop_runner/tools/verification_guard.py`, `runner/autop_runner/executor/runtime_prep.py`, `runner/tests/test_verification_commands.py`, `runner/tests/test_run_agent.py` and any justified `runner/tests/test_phase_watchdog.py` test changes; finish fixes for recognition, fail-open behavior, secret exposure and scope/budget before gates.
- [ ] T011 [US1] Run runner's full required gates from `runner/AGENTS.md` after the preceding work is complete, using separate foreground progress-emitting commands through `autop-tool-output`; publish one verified runner PR and include proposed decision/proof in its body for the authorized follow-up to `control/specs/008-foreground-verification/DECISIONS.md`.

## Dependencies and delivery

One standalone issue in `autop-dev/runner`, P0, board Todo; one PR against its assigned current base. No epic/integration branch or cross-repo dependency. T001/T002 may be developed independently, and test coverage can be authored alongside them; do not execute tests between implementation steps. T010 follows complete implementation/coverage; T011 follows complete review fixes. Every task belongs to US1; do not file task-level issues or spawn competing agents.

No API/schema/protocol/config/label/board-field change or rollout coordination. Active-runner installation/restart, production retry, live scheduling, credentials, cleanup/cancellation redesign and watchdog attribution redesign remain outside this story.
