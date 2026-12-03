# Implementation Plan: Job log run telemetry

**Branch**: `064-job-log-run-telemetry` | **Date**: 2026-11-10 | **Spec**: [spec.md](spec.md)
**Delivery**: two independent plain issues — US1 in `autop-dev/web`, US2 in `autop-dev/runner`. No epic, no integration branch, no release order (see `DECISIONS.md`).

## Summary

The console shows a `detail` row as raw JSON whenever any key falls outside its usage-counter allowlist; the runner's Codex/Gemini loop sends a `{model, session_id, counters}` row after every stream line. US1 (web) widens the allowlist with `model` and `session_id` (string values) so a row made only of run telemetry is hidden like the counter rows, and re-targets the two existing filter tests. US2 (runner) makes the external stream loop send its telemetry row only when the row differs from the last one it sent; the row's shape is unchanged, so no wire message, protocol constant or plane code changes.

## Technical Context

- **web**: Vite + React + TypeScript, oxlint, `tsc -b`, Playwright over `tests/support/mockApi.ts` against the production build. Filter: `src/lib/format.ts` `USAGE_COUNTERS` and `isUsageTelemetry` (:181-207), `eventText` (:170-178); consumer `src/components/LogStream.tsx` (header comment :7-8, import :21, `if (isUsageTelemetry(event)) return` :94, `LogLine` :185-200). Tests: `tests/runners-jobs.spec.ts` "log hides only valid usage-counter detail rows" (:1046-1095) and "hidden telemetry advances cursor across reconnect replay and pause" (:1097-); fixtures `tests/support/mockApi.ts` `USAGE_COUNTERS` (:590), `addLongOutcomeJob` (:91-125); capture `tests/screenshots.spec.ts` `job-detail` (:786-793).
- **runner**: Python 3.13, ruff, pytest with the `claude_popen` fake (`tests/conftest.py`) and `ListSink` (`autop_runner/executor/telemetry.py` :44-61, `updates`, `lines`, `merged()`). Loop: `autop_runner/executor/external.py` `run_external_agent` — pre-stream `sink.update(model=model or "")` (:325), `state` (:412-423), `for line in proc.stdout` (:427-447) with `external_event(...)` then the unconditional `sink.update(...)` (:439-447); `external_event` (:133-213). Tests: `tests/test_external.py` (`CODEX_STREAM`, `GEMINI_STREAM`, `_external(...)`, `test_codex_uses_explicit_stdin_dash_and_preserves_telemetry`, `test_external_runs_record_their_first_stream_event`, `test_gemini_uses_fixed_sentinel_and_stdin`, `test_tracked_external_runs_watch_their_own_captured_output`).
- **atc** (read-only for this feature): `atc/store/leases.py` `events` stores every event; `store/circuits.open_from_detail` and `store/service_info.strip` are the only `detail` member readers; `api/v1_console.py` `_event` relays `kind`/`detail`. Nothing reads `model`, `session_id` or counters from events.
- Inspected revisions: web `59b7a39`, runner `59a4a4e`, atc `1c9b126`.

## Constitution Check

Pre-design and post-design: PASS.

- I Tenancy: no store or API path changes; the console filter runs on events the workspace-scoped stream already delivered.
- II Credentials: no new data crosses any boundary; the hidden rows and the de-duplicated rows carry the same redacted fields as today (`SessionSink` still redacts every event).
- III Durable state and fencing: untouched; events remain stored in PostgreSQL in sequence; fewer events change no lease or sequence semantics (the plane accepts any sequence the runner numbers).
- IV Bounded execution: no change to guards, holds or review coverage; log text stays text nodes (FR-003 keeps the XSS probe).
- V Versioned contracts: no wire-message change (same event kind, same keys, same value derivation); `protocol.py` in both repos is untouched and the plan says so (SC-004). Core semantics (the `jobs.update` telemetry shape) preserved; the emission cadence is a runner-local decision recorded in `DECISIONS.md`.
- VI Self-development: tests use the fakes and the mock API; the web main deploy and the runner's untagged-version release follow the D84/D90 exception.

## Design

### US1 — web

1. `src/lib/format.ts`: add `const isText = (value: unknown) => typeof value === 'string'`; rename `USAGE_COUNTERS` to `RUN_TELEMETRY` and add `model: isText`, `session_id: isText`; rename `isUsageTelemetry` to `isRunTelemetry` with the same signature and the doc comment rewritten ("a `detail` event that is nothing but valid run telemetry — usage counters, the model name, the session id — says nothing an operator can read…"). Body logic unchanged: non-empty object, every key allowlisted, every value valid.
2. `src/components/LogStream.tsx`: import and call `isRunTelemetry`; header comment sentence updated ("Run telemetry — usage counters, model, session id — advances the cursor…").
3. Tests `tests/runners-jobs.spec.ts`: in the filter test move `{ num_turns: 4, model: 'opus' }` to `hidden`; add to `hidden` the operator's row verbatim, `{ model: 'opus', session_id: 's9' }`, `{ model: '' }`, `{ session_id: 't-1' }`; add to `visible` `['detail', { model: 7 }, '{"model":7}']`, `['detail', { session_id: null }, '{"session_id":null}']`, `['detail', { model: 'opus', message: 'compacting context' }, 'compacting context']`, `['detail', { session_id: 's9', last_action: 'reviewing via claude' }, '{"session_id":"s9","last_action":"reviewing via claude"}']`, `['detail', { provider_attempts: [], model: 'gpt-6-astra', model_tier: 'full', last_action: 'implement via full' }, …]`, `['progress', { model: 'opus' }, '{"model":"opus"}']`; rename the test to "log hides only valid run-telemetry detail rows". In the cursor test add one `{ model: 'gpt-6-astra', session_id: 't-1' }` hidden row to the first window. `tests/support/mockApi.ts` `addLongOutcomeJob`: insert `mock.ev(2, 1, 'detail', { model: 'gpt-6-astra', session_id: '01a1c42d-07dd-7241-abd9-26fa032b6117', ...zero counters })` and renumber (or append at the end); the `job-detail` capture then shows it hidden.
4. Verification: `npm run lint`, `npm run typecheck`, `npm test`; `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts` for `job-detail` at both viewports, inspected locally (never committed).

### US2 — runner

1. `autop_runner/executor/external.py`: add a module-level helper `def _telemetry_row(state: dict) -> dict` returning the seven-key dict exactly as the loop builds it today (`usage.get("input_tokens", 0) or 0`, …). In `run_external_agent` before the loop: `last_row: dict | None = None`. In the loop replace the unconditional `sink.update(...)` with `row = _telemetry_row(state)`; `if row != last_row: sink.update(**row); last_row = row` (only when `sink is not None`). Comment: why (one `detail` event per stream line was a `job_events` row and an SSE message that repeated the previous one; the console hides these rows, the plane stores them — spec 064).
2. Everything else untouched: `external_event`, the pre-stream `sink.update(model=model or "")`, `first_event_type`, watchdogs, timers, dump, `RunOutcome`.
3. Tests `tests/test_external.py`: extend `test_codex_uses_explicit_stdin_dash_and_preserves_telemetry` to assert `sink.updates == [{"model": "m"}, row1, row2]` with the key set and values of S2.1; add `test_external_telemetry_is_sent_only_when_it_changes` (S2.2: `thread.started` + five `item.updated` command lines with growing `aggregated_output` + `item.completed`; exactly two updates in total: the pre-stream row and one telemetry row); extend `test_gemini_uses_fixed_sentinel_and_stdin` with a `ListSink` asserting S2.3; add S2.4 (malformed first line, same rows) and S2.5 (two identical `turn.completed` → two rows) as parametrized cases or small tests. Existing `sink=None` tests cover S2.6.
4. Verification: `.venv/bin/ruff format --check .`, `.venv/bin/ruff check .`, `.venv/bin/pytest -v` (full suite; `bash -n`/shellcheck gates run as listed in `runner/AGENTS.md` although no shell file changes).

## Contracts and consumers

- **Console display rule** (US1): a `detail` event is hidden when every key is in {the eight usage counters, `model`, `session_id`} with a valid value. Consumer: `LogStream`. Not a wire contract; the plane and runner are unaffected.
- **External telemetry emission** (US2): the Codex/Gemini loop sends its seven-key row on change only; keys, kind and value derivation unchanged. Consumers: the plane (stores; unchanged), the console (hides the row after US1, shows it as today before). No protocol constant changes.
- No schema, API, config key, label or board field changes.

## Project Structure

Control: spec.md, plan.md, tasks.md, analysis.md, DECISIONS.md, checklists/. No `contracts/` or `inputs.json`.

| Story | Repo | Files |
|---|---|---|
| US1 | web | `src/lib/format.ts`, `src/components/LogStream.tsx`; tests `tests/runners-jobs.spec.ts`, `tests/support/mockApi.ts` |
| US2 | runner | `autop_runner/executor/external.py`; tests `tests/test_external.py` |

## Complexity Tracking

None. Both changes are local to one function each and add no abstraction beyond a seven-line helper.
