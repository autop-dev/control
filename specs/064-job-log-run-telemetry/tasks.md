# Tasks: Job log run telemetry

**Input**: spec.md, plan.md, constitution.
**Delivery**: two independent plain issues — US1 in `autop-dev/web` (P2), US2 in `autop-dev/runner` (P3). No epic, no integration branch, no blockers between them. Each PR branches from and targets its repository's default branch.
Tests are authored with the change and run once the story and its self-review fixes are complete. Paths are prefixed by repository.

## Story size budgets

Count added + deleted nonblank production lines; exclude comments, docstrings, docs and tests. Estimates against web `59b7a39`, runner `59a4a4e`.

| Story | Repo/file | Estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | web/src/lib/format.ts | 6–14 | `isText` 1; two allowlist entries 2; `USAGE_COUNTERS` → `RUN_TELEMETRY` rename at declaration and two uses 3–6 (replacement counts both sides); `isUsageTelemetry` → `isRunTelemetry` signature 2; doc comment excluded |
| US1 | web/src/components/LogStream.tsx | 2–4 | import line and the `if` line replaced (both sides); header comment excluded |
| US2 | runner/autop_runner/executor/external.py | 10–22 | `_telemetry_row` helper 8–10 (moves the seven keyword lines out of the loop: ≈ 9 deleted, ≈ 10 added); `last_row` init 1; loop `row`/compare/update/assign 3–5; comment excluded |

Upper bounds: US1 ≤ 18, US2 ≤ 22. All ≤ 300.
Excluded test work: US1 ≈ 35–55 lines (`tests/runners-jobs.spec.ts`: one expectation moved, four hidden and six visible cases, one cursor-test row, one rename ≈ 25–40; `tests/support/mockApi.ts`: one fixture row ≈ 5–10) plus the inspected `job-detail` captures at 1280×900 and 390×844. US2 ≈ 40–70 lines (`tests/test_external.py`: the extended Codex and Gemini assertions ≈ 15–25; one change-only test with a six-line fixture ≈ 20–30; malformed-first-line and identical-turn cases ≈ 10–15).
Gates and runtime: web `npm run lint` + `npm run typecheck` ≈ 1 min, `npm test` (Playwright against the production build) several minutes locally, screenshots ≈ 1 min; runner `ruff format --check`, `ruff check`, `pytest -v` full suite ≈ 8 min on Linux CI and 26–30 min on a Mac (subprocess-wait-bound; a "Pytest gate timeout" is budget, not failure — see the workspace memory), `bash -n` + shellcheck on hooks (unchanged, seconds). One full run plus one affected re-run fits each job; no gate skipped, no timeout raised.

## Phase 1: US1 — The console hides run-telemetry detail rows (P1 in spec; label P2, web)

**Goal**: a `detail` row made only of usage counters, `model` and `session_id` (strings) is hidden; everything else renders as today; the two filter tests cover the new rule.
**Independent test**: S1.1–S1.6 over `tests/support/mockApi.ts`, plus the inspected `job-detail` captures.

- [ ] T101 [US1] In web/src/lib/format.ts add `const isText = (value: unknown) => typeof value === 'string'`; rename `USAGE_COUNTERS` to `RUN_TELEMETRY` and add the entries `model: isText` and `session_id: isText`; rename `isUsageTelemetry` to `isRunTelemetry` (same signature, same body: non-empty object, every key allowlisted, every value valid) and rewrite its doc comment to name usage counters, model and session id (FR-001, FR-002, FR-003).
- [ ] T102 [US1] In web/src/components/LogStream.tsx import `isRunTelemetry` and use it at the `if (isUsageTelemetry(event)) return` line; update the header comment sentence about hidden telemetry (FR-001, FR-005).
- [ ] T103 [US1] Tests web/tests/runners-jobs.spec.ts: rename "log hides only valid usage-counter detail rows" to "log hides only valid run-telemetry detail rows"; move `{ num_turns: 4, model: 'opus' }` from `visible` to `hidden`; add to `hidden` the operator's row `{ model: 'gpt-6-astra', num_turns: 0, session_id: '01a1c42d-07dd-7241-abd9-26fa032b6117', duration_ms: 0, input_tokens: 0, output_tokens: 0, cache_read_tokens: 0 }`, `{ model: 'opus', session_id: 's9' }`, `{ model: '' }`, `{ session_id: 't-1' }`; add to `visible` `['detail', { model: 7 }, '{"model":7}']`, `['detail', { session_id: null }, '{"session_id":null}']`, `['detail', { model: 'opus', message: 'compacting context' }, 'compacting context']`, `['detail', { session_id: 's9', last_action: 'reviewing via claude' }, '{"session_id":"s9","last_action":"reviewing via claude"}']`, `['detail', { provider_attempts: [], model: 'gpt-6-astra', model_tier: 'full', last_action: 'implement via full' }, '{"provider_attempts":[],"model":"gpt-6-astra","model_tier":"full","last_action":"implement via full"}']`, `['progress', { model: 'opus' }, '{"model":"opus"}']`; keep every existing counter and XSS case (S1.1–S1.4; FR-001–FR-004).
- [ ] T104 [US1] Tests web/tests/runners-jobs.spec.ts "hidden telemetry advances cursor across reconnect replay and pause": add `mock.ev(1, 2, 'detail', { model: 'gpt-6-astra', session_id: 't-1' })` to the first window (renumbering the counters so the window still ends on a hidden row and `after` is asserted at the hidden row's cursor); web/tests/support/mockApi.ts `addLongOutcomeJob`: add one `detail` event `{ model: 'gpt-6-astra', session_id: '01a1c42d-07dd-7241-abd9-26fa032b6117', num_turns: 0, input_tokens: 0, output_tokens: 0, cache_read_tokens: 0, duration_ms: 0 }` after the `claimed` event, renumbering sequences (S1.5, S1.6; FR-005).
- [ ] T105 [US1] Screenshots: `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` for `job-detail` at 1280×900 and 390×844; inspect that the log panel shows `claimed`, `log` and `progress` rows only (S1.6); captures are ignored output, never committed.
- [ ] T106 [US1] Self-review (no key beyond `model`/`session_id` added; non-string values stay visible; `eventText` and `LogLine` untouched; text-node rendering kept; no other `isUsageTelemetry` reference remains), web gates (`npm run lint`, `npm run typecheck`, `npm test`), PR to `main`.

## Phase 2: US2 — The external stream loop sends its telemetry row only when it changed (P2 in spec; label P3, runner)

**Goal**: one telemetry `detail` per change from the Codex/Gemini loop; same row shape; nothing else in the loop changes.
**Independent test**: S2.1–S2.6 with `claude_popen` and `ListSink`.

- [ ] T201 [US2] In runner/autop_runner/executor/external.py add `_telemetry_row(state: dict) -> dict` returning `{"model": state["model"], "session_id": state["session_id"], "num_turns": state["turns"], "input_tokens": usage.get("input_tokens", 0) or 0, "output_tokens": usage.get("output_tokens", 0) or 0, "cache_read_tokens": usage.get("cached_input_tokens", 0) or 0, "duration_ms": state["duration_ms"]}` with `usage = state["usage"]` — the exact derivation the loop uses today (FR-007).
- [ ] T202 [US2] In runner/autop_runner/executor/external.py `run_external_agent`: before the `for line in proc.stdout` loop set `last_row: dict | None = None`; inside, after `external_event(...)`, replace the unconditional `sink.update(...)` with: when `sink is not None`, `row = _telemetry_row(state)`; `if row != last_row: sink.update(**row); last_row = row`. Leave the pre-stream `sink.update(model=model or "")`, `first_event_type`, the malformed-line `continue`, watchdogs, timers and the dump unchanged; add a why-comment citing spec 064 (FR-006, FR-008).
- [ ] T203 [US2] Tests runner/tests/test_external.py: extend `test_codex_uses_explicit_stdin_dash_and_preserves_telemetry` to assert `sink.updates[0] == {"model": "m"}`, `len(sink.updates) == 3`, both telemetry rows have exactly the keys `{"model", "session_id", "num_turns", "input_tokens", "output_tokens", "cache_read_tokens", "duration_ms"}`, `sink.updates[1]["session_id"] == "t-1"` with `num_turns == 0` and `input_tokens == 0`, `sink.updates[2]["num_turns"] == 1` and `["input_tokens"] == 7`; keep the existing `merged()`, `lines`, `outcome` assertions (S2.1).
- [ ] T204 [US2] Tests runner/tests/test_external.py `test_external_telemetry_is_sent_only_when_it_changes`: a Codex stream of `thread.started`, five `item.updated` `command_execution` lines (`id` `c1`, growing `aggregated_output`) and one `item.completed` for `c1`; assert `len(sink.updates) == 2` (pre-stream row and the `thread.started` row) and that `Bash …` activity lines were still recorded (S2.2); `test_external_identical_turns_each_send_a_row`: `thread.started` + two `turn.completed` with identical `usage` → three updates, the last two differing only in `num_turns` (S2.5).
- [ ] T205 [US2] Tests runner/tests/test_external.py: extend `test_gemini_uses_fixed_sentinel_and_stdin` with `sink=ListSink()` asserting `sink.updates == [{"model": "m"}, row]` where `row["input_tokens"] == 3`, `row["model"] == "g-2"`, `row["num_turns"] == 1` (S2.3); extend `test_external_runs_record_their_first_stream_event` with a `ListSink` on the malformed-first-line run asserting the same three updates as S2.1 (S2.4). Existing `sink=None` tests cover S2.6.
- [ ] T206 [US2] Self-review (row derivation identical to the removed inline call; `None` model compares as unchanged; no change to `external_event`, protocol constants or any other emitter; comment states why), runner gates (`ruff format --check`, `ruff check`, `pytest -v`, `bash -n` + shellcheck as listed), PR to `main`.

## Dependencies and delivery

- US1 and US2 are independent plain issues; neither blocks the other. No human task.
- The web release deploys on merge through its main CI deploy; the runner publishes when its declared version changes on `main` (C40) — the story does not bump the version; the next release carries it.
