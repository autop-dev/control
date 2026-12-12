# Tasks: Pre-review uses the provider's built-in code review

**Input**: spec.md, plan.md, constitution.
**Delivery**: epic, integration branch `epic/101-pre-review-builtin` in
`autop-dev/atc` and `autop-dev/runner`; one PR per story into it;
`Release order: runner → atc`. Tests are authored with the change and run
once the story and its self-review fixes are complete.

## Story size budget

Count added + deleted nonblank production lines; exclude comments,
docstrings, docs and tests. Prompt text in code counts. Estimates against
atc `16e2d22` and runner `16eb8b8`. The only limit is 300 per story.

| Story | Repo | File | Estimate | Evidence / assumptions |
|---|---|---|---:|---|
| US1 | atc | atc/projectconfig/schema.py | 10–20 | `PRE_REVIEW_EFFORTS`; exempt and validate `effort` for `flows.pre_review` in the per-layer check (:430-450) |
| US1 | atc | atc/projectconfig/resolve.py | 10–18 | `pre_review_effort(cfg)` beside `pre_review_route` (:477) |
| US1 | atc | atc/routing.py | 10–20 | pre-review branch (:67-72): effort on full and fallback wires, `cheap: None` |
| US1 | atc | atc/protocol.py, atc/flows/review.py | 5–9 | `PROTOCOL_MAX`, constant; `min_protocol` in `build_pre_review_job` |
| | | **US1 total** | **35–67** | |
| US2 | runner | autop_runner/protocol.py | 2–4 | `PROTOCOL_MAX = 37` |
| US2 | runner | executor/runtime.py | 8–15 | `--effort` and no thinking injection for a Claude run with effort (:406-445) |
| US2 | runner | executor/external.py | 3–6 | `max` → `xhigh` before `model_reasoning_effort` (:365) |
| US2 | runner | executor/settings.py | 4–8 | `AUTOP_PRE_REVIEW_BUILTIN` |
| US2 | runner | executor/pre_review.py | 40–75 | engine record, CLI version read, switch reason, wiring in `make_pre_review_executor` (:704-) |
| | | **US2 total** | **57–108** | |
| US3 | runner | executor/pre_review_builtin.py (new) | 125–205 | checkout + base fetch, turn 1, verdict-turn prompt (prompt text included), turn 2 + reformat retry, verdict/`skip_files`/coverage |
| US3 | runner | executor/pre_review.py | 15–30 | route full-tier Claude to the built-in; fallbacks to custom with reason |
| | | **US3 total** | **140–235** | |
| US4 | runner | executor/routing.py | 10–20 | optional `run_one(cfg)` hook in `run_flow_agent` |
| US4 | runner | executor/pre_review_builtin.py | 60–110 | per-tier engine selection, path C orchestration, `BUILT-IN REVIEW FINDINGS` anchor with truncation |
| US4 | runner | executor/external.py | 30–50 | `codex review --base` mode with read-only sandbox and effort |
| US4 | runner | executor/pre_review.py | 5–15 | pass the findings anchor into the chunk loop |
| | | **US4 total** | **105–195** | |

Excluded test work: US1 ≈ 80–140 lines; US2 ≈ 100–160; US3 ≈ 150–250 (fake
Claude CLI with `stream-json`); US4 ≈ 120–200 (fake Codex CLI).

Gates and runtime: atc `ruff format --check .`, `ruff check .` (seconds),
`.venv/bin/pytest -v` (database cases need `ATC_TEST_DATABASE_URL`, else CI
shards; runtime unknown). runner `ruff` (seconds), `.venv/bin/pytest -v`
(runtime unknown). One full run plus an affected re-run fit the job deadline;
no gate skipped, no timeout raised.

Assumptions: spec.md §Assumptions. `RunOutcome.session_id` and
`resume_session_args` already exist in the runner (plan US3 §3–4).

## Phase 1: User Story 1 — one pre-review effort every provider understands (P1, atc)

**Goal**: the plane validates and delivers a universal pre-review effort, no
cheap tier, protocol 37.
**Independent test**: `.venv/bin/pytest -v` on the projectconfig, routing and
pre-review builder tests.

- [ ] T101 [US1] `atc/projectconfig/schema.py`: `PRE_REVIEW_EFFORTS`; for `flows.pre_review` exempt `effort` from "not used by runtime" and refuse values outside the five (plan US1 §1). [FR-001]
- [ ] T102 [US1] `atc/projectconfig/resolve.py`: `pre_review_effort(cfg)` reading the flow layer unscoped, default `high` (plan US1 §2). [FR-002]
- [ ] T103 [US1] `atc/routing.py`: pre-review route carries the effort on full and fallback tiers and `cheap: None` (plan US1 §3). [FR-002, FR-005]
- [ ] T104 [US1] `atc/protocol.py` 37 + `PRE_REVIEW_BUILTIN`; `atc/flows/review.py` `build_pre_review_job` sets `min_protocol` ≥ 37 (plan US1 §4–5). [FR-003]
- [ ] T105 [US1] Tests: `test_pre_review_effort_kept_for_claude_route` (S1, fallbacks included), `test_pre_review_effort_rejects_unknown_values` (S2: `ultra`, `extreme`, a number), `test_pre_review_effort_defaults_high` (S3), `test_implement_effort_still_dropped_for_claude` (S4), `test_pre_review_packet_requires_protocol_37` and protocol max 37 (S5), `test_pre_review_route_has_no_cheap_tier` (S6), `test_pr_review_route_unchanged` (S7).
- [ ] T106 [US1] Self-review (no unscoped store path, no other flow's route changes), then atc gates with observable output: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v`. The PR body states the protocol bump and that the epic releases runner before atc.

## Phase 2: User Story 2 — effort on every provider, switch, engine record (P2, runner)

**Goal**: the custom pre-review runs at the universal effort and every
pre-review outcome records its engine.
**Independent test**: `.venv/bin/pytest -v tests/test_pre_review.py tests/test_run_agent.py tests/test_external.py`.

- [ ] T201 [US2] `autop_runner/protocol.py`: `PROTOCOL_MAX = 37` with its comment (plan US2 §1). [FR-003]
- [ ] T202 [US2] `executor/runtime.py`: a Claude run with `effort` adds `--effort` and injects no `MAX_THINKING_TOKENS` (plan US2 §2). [FR-004]
- [ ] T203 [US2] `executor/external.py`: Codex `max` → `xhigh`; Gemini passes no effort (plan US2 §3). [FR-004]
- [ ] T204 [US2] `executor/settings.py` + `executor/pre_review.py`: `AUTOP_PRE_REVIEW_BUILTIN`, the `pre_review.engine` record with CLI version (plan US2 §4–5). [FR-006, FR-007]
- [ ] T205 [US2] Tests: `test_claude_pre_review_effort_max_argv` (S1), `test_codex_effort_max_clamped_to_xhigh` (S2), `test_gemini_effort_ignored_and_reported` (S3), `test_switch_off_reports_disabled_on_runner` (S4), `test_pre_review_outcome_has_engine_record` (S5), `test_pr_review_claude_argv_has_no_effort` (S6).
- [ ] T206 [US2] Self-review (no provider credential read; other flows' argv unchanged), then runner gates: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` via `autop-tool-output`. The PR body states the protocol bump.

## Phase 3: User Story 3 — Claude built-in `/code-review` with a verdict turn (P3, runner)

**Goal**: a Claude pre-review runs the built-in review and settles through
the unchanged verdict contract.
**Independent test**: `.venv/bin/pytest -v tests/test_pre_review_builtin.py`.

- [ ] T301 [US3] `executor/pre_review_builtin.py`: read-only head checkout via `head_checkout` plus base fetch; failure → custom with reason (plan US3 §1). [FR-008]
- [ ] T302 [US3] Turn 1: `/code-review <effort> --include-nits` against the PR base with `--effort`, review guards, environment paragraph via `--append-system-prompt`, turn cap `max(route, 40)`; never `--fix`, `--comment`, `ultra` (plan US3 §3). [FR-008, FR-012]
- [ ] T303 [US3] Turn 2: `builtin_verdict_prompt` and resume via `resume_session_args`; reformat retry resumes the same session (plan US3 §4). [FR-009]
- [ ] T304 [US3] Verdict: existing parser, `skip_files` dropped, coverage partial only on truncation, one invocation (plan US3 §5). [FR-009]
- [ ] T305 [US3] `executor/pre_review.py`: full-tier Claude with the switch on → built-in; otherwise, or on a turn-1 failure or missing session, custom with reason (plan US3 §2, §6). [FR-008, FR-011]
- [ ] T306 [US3] Tests (fake Claude CLI): `test_turn1_argv_and_guards` (S1, S7), `test_turn2_resumes_session_with_spec_scope_and_rubric` (S2), `test_reformat_retry_resumes_session` (S3), `test_scoped_round_reports_prior_findings` (S4), `test_checkout_failure_runs_custom` (S5), `test_truncated_turn2_context_is_partial` (S6).
- [ ] T307 [US3] Self-review (read-only guards, no write path, spec 089 scope unchanged, repair untouched), then runner gates as T206. The PR body names the verified `/code-review` target syntax.

## Phase 4: User Story 4 — two-run path and per-tier engine selection (P4, runner)

**Goal**: Codex and session-less Claude pre-reviews use the built-in findings
through the custom pre-review; fallbacks re-choose the engine.
**Independent test**: `.venv/bin/pytest -v tests/test_pre_review_builtin.py tests/test_external.py`.

- [ ] T401 [US4] `executor/routing.py`: optional `run_one(cfg)` hook in `run_flow_agent`, default unchanged; built-in reviewer uses it with per-tier engine selection (plan US4 §0). [FR-010, FR-011]
- [ ] T402 [US4] `executor/external.py`: `codex review --base` mode, read-only sandbox, clamped effort (plan US4 §1). [FR-010, FR-012]
- [ ] T403 [US4] `executor/pre_review_builtin.py` + `executor/pre_review.py`: two-run orchestration, `BUILT-IN REVIEW FINDINGS` in every chunk with truncation note; Claude without session hands off here (plan US4 §2–3). [FR-010]
- [ ] T404 [US4] Failure handling: run 1 failure → custom with reason; exhaustion → next tier, engine re-chosen (plan US4 §4). [FR-011]
- [ ] T405 [US4] Tests (fake Codex and Claude CLIs): `test_codex_two_run_argv_and_findings_anchor` (S1), `test_claude_without_session_takes_two_run` (S2), `test_run1_failure_runs_custom` (S3), `test_exhaustion_rechooses_engine_on_fallback` (S4), `test_findings_truncated_to_input_limit` (S5); existing `run_flow_agent` tests pass unmodified.
- [ ] T406 [US4] Self-review (fallback semantics unchanged for other flows, no write path), then runner gates as T206.
