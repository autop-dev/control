# Feature Specification: The job log shows only readable rows — run telemetry (model, session, counters) is hidden, and the runner stops repeating it

**Feature Branch**: `064-job-log-run-telemetry` (spec identifier; authoring on control main)
**Created**: 2026-11-10 · **Planned**: 2026-11-10
**Status**: Ready for backlog. No operator decision is pending; the authoring defaults in §Clarifications are recorded in `DECISIONS.md` with their rejected alternatives and can be vetoed before filing.
**Input**: Operator report (2026-11-10, production job log in the console): "In job logs I frequently get the message `detail {"model":"gpt-6-astra","num_turns":0,"session_id":"01a1c42d-…","duration_ms":0,"input_tokens":0,"output_tokens":0,"cache_read_tokens":0}` right after every `log Bash …` line. I don't think it is meaningful, could you please leave only job important messages."

## Context

The console's job page (`web/src/pages/JobDetail.tsx`) streams the attempt's events (`web/src/components/LogStream.tsx`) and renders each as one row: timestamp, `#attempt.sequence`, the event `kind`, and `eventText(detail)` (`web/src/lib/format.ts`): the first of `line`/`message`/`headline`/`summary`/`reason` when present, otherwise the whole `detail` as JSON text. Since web `360b190` (#2) the stream drops a `detail` event when **every** key is one of the usage counters (`num_turns`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_creation_tokens`, `usage_reported`, `duration_ms`, `cost_usd`) with a valid value (`isUsageTelemetry`). A `detail` carrying any other key stays visible, and an existing test (`tests/runners-jobs.spec.ts` "log hides only valid usage-counter detail rows") asserts that `{num_turns: 4, model: 'opus'}` is shown as raw JSON.

The runner's `SessionSink.update(**fields)` (`runner/autop_runner/worker.py`) turns every executor telemetry update into one `detail` protocol event, numbered, redacted and shipped with the next heartbeat (or every 20 events). Three emitters put `model`/`session_id` into such rows:

- **Codex and Gemini stream loop** (`runner/autop_runner/executor/external.py`, the `for line in proc.stdout` loop): after **every** parsed stream line it calls `sink.update(model=…, session_id=…, num_turns=…, input_tokens=…, output_tokens=…, cache_read_tokens=…, duration_ms=…)` with the whole projected `state`, whether or not the line changed anything. `external_event` only changes those fields on `thread.started` (session id), `turn.completed` (turns, usage) and Gemini's `result` (usage, duration, model); every `item.started`/`item.updated`/`item.completed` line (each Bash command, each message) re-sends an identical row. Before the loop, `sink.update(model=model or "")` announces the model once. This is the operator's row: `model` and `session_id` are not usage counters, so the console shows it, once per stream line, with the counters still at zero until the first turn completes.
- **Claude stream** (`runner/autop_runner/executor/telemetry.py` `track_event`): the `system/init` event emits `{model, session_id}` once; `assistant` and `result` events emit counters only (already hidden).
- **Codex retro analyst** (`runner/autop_runner/executor/retro_codex.py`): `{model, session_id}` once after the thread starts; counters on `thread/tokenUsage/updated` and `{num_turns, duration_ms}` at the end (already hidden).

The plane stores every event as a `job_events` row (`atc/atc/store/leases.py` `events`, `detail_retained` for `log`/`progress`/`detail`) and serves them unchanged to the console (`atc/atc/api/v1_console.py` `_event`). The plane reads only two `detail` members for behaviour: `provider_exhausted` (`store/circuits.open_from_detail`) and `service_info` (`store/service_info.strip`); nothing on the plane reads `model`, `session_id` or the usage counters from events (verified by search at atc `1c9b126`). The route a run uses stays readable in the log regardless of this feature: `runner/autop_runner/executor/routing.py` `record(...)` emits, before every attempt, a `detail` row with `provider_attempts`, `model`, `model_tier`, `final_provider`, `last_action` ("implement via full"), which keeps unknown keys and therefore stays visible.

### What is wrong

1. **The console shows a row that says nothing to a reader.** `{model, session_id, counters}` as JSON is run telemetry, like the counter rows the console already hides; the operator cannot act on it and it doubles the log's length during a Codex run (one row per Bash line).
2. **The runner repeats it.** For a Codex run of N stream lines the runner sends N identical-or-nearly-identical `detail` events where two or three carry new information. Each is a `job_events` row on the e2-micro plane, part of a heartbeat payload, and an SSE message to every open console.

## Direction

- **Hide run telemetry in the console (US1, web).** Extend the existing rule: a `detail` event whose keys are all *run telemetry* — the eight usage counters as today, plus `model` and `session_id` when their values are strings — is received, advances the cursor and de-duplication, and is not shown. Any other key, a malformed value, an empty payload or another kind stays visible exactly as today. This alone removes the reported row (from Codex, Gemini, Claude and the retro analyst) whatever the runner version.
- **Emit only changes from the external stream loop (US2, runner).** The Codex/Gemini loop sends its telemetry row only when the row differs from the last one it sent; the row's keys and values are unchanged, so the plane and an older console see the same information with fewer events. No wire-message change, no protocol range bump.

The two stories are independent (US1 fixes the display for every runner version; US2 reduces volume for every console version) and ship as two plain issues, not an epic (see `DECISIONS.md`).

## Clarifications

### Authoring defaults (2026-11-10, recorded in DECISIONS.md; veto before filing if wrong)

- Q: Hide the model/session row, or render it readably ("model gpt-6-astra · session 01a1…")? → A: Hide it. The operator asked for "only job important messages"; the route row (`provider_attempts`, `model`, `model_tier`, `last_action`) still names the model once per attempt and stays visible, and the usage counters it accompanies are already hidden. Rejected: a readable rendering (one more row per attempt that repeats the route row; and the Codex loop would still show it once per stream line until US2 ships).
- Q: Which keys become run telemetry? → A: Exactly `model` and `session_id`, as strings (the empty string included: the runner announces `model=""` when no model is configured). Rejected: a key-prefix or "any string" rule (would hide `last_action`, `sha` and other status rows the operator reads); hiding every `detail` kind (loses `last_action`, `provider_attempts`, `setup_verification`, `review_ran`).
- Q: Runner: send only changed keys (sparse rows, like the Claude path) or the full row only when it changed? → A: The full row, only when it differs from the last row sent. The latest telemetry row stays self-contained (every counter present), as a consumer of stored events can assume today; only the repeats disappear. Rejected: sparse rows (a future consumer would have to merge rows to know the counters; more code in the loop for the same console result).
- Q: Does the pre-stream `sink.update(model=model or "")` stay? → A: Yes, unchanged: it is the "run starts with this model" marker that parallels Claude's `init` row and is sent before any stream line exists. It does not count as the loop's "last row".
- Q: Should other raw-JSON `detail` rows (`{"last_action": …}`, `{"review_ran": true}`, the route row) be rendered readably? → A: Not in this feature (a rendering change, not a noise fix); they remain visible as today. Recorded as a follow-up candidate.
- Q: Is a protocol range bump needed? → A: No. US2 changes how often an existing event is sent, not any message's shape; US1 is console-only. `runner/autop_runner/protocol.py` and `atc/atc/protocol.py` are untouched.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - The console hides run-telemetry detail rows (model, session id, usage counters) and shows every other row as today (Priority: P1, web)

As a console user reading a job's log, I want rows that carry only run telemetry — the model name, the session id and the usage counters — to be left out, so that the log shows what the job did (`log` activity lines, `progress`, status rows, the outcome) and not a repeated JSON row after every command.

**Why this priority**: it is the reported defect, and it fixes the display for every runner in the field, including runs already stored on the plane.

**Independent Test**: with the console's mock API (`tests/support/mockApi.ts`) a job whose events interleave the operator's exact row, `{model, session_id}` rows and counter rows between `log`/`progress` rows renders only the latter; a `detail` row with `model` plus any non-telemetry key, or with a non-string `model`, still renders as JSON; reconnect and pause/resume still advance the cursor past hidden rows.

**Acceptance Scenarios**:

1. **Given** a job whose stream contains the operator's row `{"model":"gpt-6-astra","num_turns":0,"session_id":"01a1c42d-07dd-7241-abd9-26fa032b6117","duration_ms":0,"input_tokens":0,"output_tokens":0,"cache_read_tokens":0}` as a `detail` event between a `log` row `Bash …pytest…` and a `progress` row, **When** the job page renders, **Then** the log shows the `log` and `progress` rows and no row for the telemetry event, and the row count equals the number of non-telemetry events. [FR-001]
2. **Given** `detail` events `{"model":"opus","session_id":"s9"}` (the Claude init row), `{"model":""}` (the external pre-stream row), `{"model":"gpt-6-astra","session_id":"t-1"}` (the retro analyst row) and `{"num_turns":4,"model":"opus"}`, **When** the job page renders, **Then** none of them is shown. [FR-001, FR-002]
3. **Given** `detail` events `{"model":7}`, `{"session_id":null}`, `{"model":"opus","message":"compacting context"}`, `{"session_id":"s9","last_action":"reviewing via claude"}`, `{"provider_attempts":[…],"model":"gpt-6-astra","model_tier":"full","last_action":"implement via full"}`, `{}` and a `progress` event `{"model":"opus"}`, **When** the job page renders, **Then** each is shown: the `message` one as `compacting context`, the others as their JSON text (or empty text for `{}`), with their `kind` label, exactly as today. [FR-003]
4. **Given** every case the existing test "log hides only valid usage-counter detail rows" lists — counters hidden, malformed counters visible, the `<b>`/`<img>` line rendered as text — **When** the test runs with `{num_turns: 4, model: 'opus'}` moved from the visible list to the hidden list, **Then** it passes and the log still renders no `img`/`b` element and `window.__pwned` stays undefined. [FR-003, FR-004]
5. **Given** a stream window that ends on a hidden telemetry row and a resumed stream that replays events the console has, and a paused stream whose newest events are hidden rows, **When** the console reconnects or resumes, **Then** the `after` cursor names the hidden row, no row renders twice and no hidden row renders (the existing "hidden telemetry advances cursor across reconnect replay and pause" test, extended with one `{model, session_id}` row, passes). [FR-005]
6. **Given** the `job-detail` capture of `tests/screenshots.spec.ts` (`addLongOutcomeJob`, with a `{model, session_id}` row added to its events) at 1280×900 and 390×844, **When** the captures are inspected locally, **Then** the log panel shows the `claimed`, `log` and `progress` rows only. [FR-001]

<a id="user-story-2"></a>
### User Story 2 - The runner's Codex/Gemini stream loop sends its telemetry row only when it changed (Priority: P2, runner)

As the operator of the plane and of runners, I want a Codex or Gemini run to send one telemetry `detail` event per change (session id learned, a turn completed, a result reported) instead of one per stream line, so that `job_events`, heartbeat payloads and console streams carry what changed and nothing twice.

**Why this priority**: an independent efficiency fix; the reported display problem is solved by US1 for every runner, so this one can follow at cleanup priority and needs no coordination.

**Independent Test**: with the runner's `claude_popen` fake and `ListSink`, the Codex fixture stream of four lines (`thread.started`, `item.started` command, `item.completed` agent message, `turn.completed`) yields exactly three telemetry updates (`{model: "m"}` before the stream, the row after `thread.started`, the row after `turn.completed`) and `sink.merged()` is unchanged; a stream with repeated `item.updated` lines yields no further update.

**Acceptance Scenarios**:

1. **Given** the existing `CODEX_STREAM` fixture run through `run_agent(..., provider="codex", sink=ListSink())`, **When** the run completes, **Then** `sink.updates` holds exactly `{"model": "m"}` followed by two telemetry rows: one with `session_id == "t-1"`, `num_turns == 0` and zero counters (after `thread.started`), and one with `num_turns == 1` and `input_tokens == 7` (after `turn.completed`); every telemetry row carries the seven keys `model`, `session_id`, `num_turns`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `duration_ms`; `sink.merged()["session_id"] == "t-1"`; `sink.lines` still contains `Bash pytest -q`; `outcome.result`, `outcome.turns` and `outcome.last_gate` are unchanged. [FR-006, FR-007, FR-008]
2. **Given** a Codex stream of `thread.started` followed by five `item.updated` `command_execution` lines with growing `aggregated_output` and one `item.completed`, **When** the run completes, **Then** exactly one telemetry row is sent after `thread.started` and none for the six command lines, while the shell-phase watchdog still receives each line's output (the existing watchdog behaviour is unchanged). [FR-006, FR-008]
3. **Given** the existing `GEMINI_STREAM` fixture (`message`, then `result` with `stats`), **When** the run completes, **Then** `sink.updates` holds `{"model": "m"}` and exactly one telemetry row, sent after `result`, with `input_tokens == 3`, `model == "g-2"` and `num_turns == 1`. [FR-006, FR-007]
4. **Given** a Codex stream whose first line is malformed JSON followed by `CODEX_STREAM`, **When** the run completes, **Then** the malformed line sends nothing, `outcome.first_event_type == "malformed"` and the telemetry rows are the same as in scenario 1. [FR-006]
5. **Given** two consecutive `turn.completed` lines with identical `usage`, **When** the run completes, **Then** two telemetry rows are sent (the turn count differs), each carrying the full key set. [FR-007]
6. **Given** `sink=None`, **When** the fixture runs, **Then** the loop emits nothing and the outcome is unchanged (the existing `sink=None` tests pass). [FR-006]

### Edge Cases

- A Codex run that never emits `thread.started` (spawn failure after the first line): the pre-stream `{model}` row is the only telemetry; the plane and console behave as today.
- A stream where only `duration_ms` changes (Gemini `result`): the row is sent once; `duration_ms` is part of the compared row.
- `model` is `None` on the external path: the pre-stream row sends `""` as today; the loop's row carries `state["model"]` (`None` until Gemini's `result` names one) exactly as today — the comparison is on the dict, so `None` versus `None` is "unchanged".
- The console receives a telemetry row with an extra key from a future runner (for example `{"model": "x", "session_id": "y", "backend": "z"}`): it is shown as JSON, by the "unknown key stays visible" rule.
- A `detail` row with `model` as a string and a counter with a malformed value (`{"model": "opus", "num_turns": -1}`): shown (a malformed value is never hidden).
- An old console against a new runner, or a new console against an old runner: both combinations behave correctly (US1 hides whatever arrives; US2 sends fewer identical rows that an old console already hid or showed as today).

## Requirements *(mandatory)*

### Functional Requirements

**Console (US1)**

- **FR-001**: The job log MUST leave out a `detail` event whose payload is a non-empty object in which every key is a run-telemetry key with a valid value: the eight usage counters with today's validators, plus `model` and `session_id` whose value is a string (the empty string included). Such an event still advances the stream cursor and the de-duplication set and never occupies a row of the 5000-row buffer.
- **FR-002**: A payload mixing usage counters with `model`/`session_id` (the external stream row, `{num_turns, model}`) is run telemetry under FR-001 and MUST be hidden.
- **FR-003**: Every other event MUST render as today: a `detail` with any key outside the run-telemetry set (`last_action`, `message`, `provider_attempts`, `review_ran`, …), a non-string `model`/`session_id`, a malformed counter value, an empty object, a non-object payload, and every non-`detail` kind, with `eventText` and the `kind` label unchanged. Log text remains text nodes (FR-041 of the console): no markup is ever interpreted.
- **FR-004**: The existing console test for the filter MUST be updated so that `{num_turns: 4, model: 'opus'}` is asserted hidden and the FR-003 cases above are asserted visible; its XSS probe and counter cases are kept.
- **FR-005**: Reconnect replay and pause/resume MUST keep treating hidden rows as received (cursor advanced, no duplicate), as the existing test asserts, with a `{model, session_id}` row among the hidden ones.

**Runner (US2)**

- **FR-006**: In `run_external_agent`'s stream loop, the telemetry row (`model`, `session_id`, `num_turns`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `duration_ms` from `state`) MUST be sent through `sink.update` only when it differs from the row most recently sent by that loop in this run; the first row of a run is always sent. A malformed line sends nothing, as today. With `sink=None` nothing is sent.
- **FR-007**: The row's keys and value derivation MUST be unchanged (the full row, never a subset), so a stored latest telemetry row is self-contained exactly as today, and `ListSink.merged()` yields the same result for every existing fixture.
- **FR-008**: Everything else in the loop MUST be unchanged: `external_event` (state projection, `sink.activity` lines, gate and shell-phase watchdogs), `first_event_type`, the pre-stream `sink.update(model=model or "")`, stderr/stdin threads, timers and the run dump. No protocol constant changes in either repository.

### Key Entities

- **Run-telemetry row**: a `detail` event whose keys are all in {`num_turns`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_creation_tokens`, `usage_reported`, `duration_ms`, `cost_usd`, `model`, `session_id`} with valid values. Hidden by the console; stored by the plane as today.
- **External telemetry row**: the seven-key dict the Codex/Gemini loop derives from `state`; sent on change only.

## Success Criteria *(mandatory)*

- **SC-001**: Replaying the operator's job in the console (a Codex implement run): no row whose text is a JSON object containing `"model"` and `"session_id"` appears between `log` rows; every `log`, `progress`, `claimed` and outcome row that appeared before still appears, in the same order.
- **SC-002**: For the four-line Codex fixture the runner sends 3 telemetry updates instead of 5; for a Codex run of N stream lines with T completed turns it sends `2 + T` instead of `1 + N`.
- **SC-003**: Every existing console test passes with only the two filter tests edited (one expectation moved, hidden/visible cases added); every existing runner test passes unmodified except new assertions added to `tests/test_external.py`.
- **SC-004**: No change to `runner/autop_runner/protocol.py`, `atc/atc/protocol.py`, any atc file, or the event payload shape; an old console and a new runner (and the reverse) interoperate.

## Assumptions

- The console is the only reader of `model`/`session_id`/counter members of `detail` events (atc stores and relays them; `atc-diag` reads stored rows, which US1 does not touch). The runner's own `RunOutcome` and the route row carry the model to the attempt outcome and the log independently of these rows.
- The e2-micro plane benefits measurably from fewer `job_events` rows on long Codex runs; no quantitative target is set beyond SC-002.
- `web/tests/support/mockApi.ts` `mock.ev(attempt, sequence, kind, detail)` and `addLongOutcomeJob` are the fixtures the new cases extend; `tests/screenshots.spec.ts` `job-detail` already captures that job.

## Non-goals

- Rendering `last_action`, `review_ran`, `provider_attempts`, `setup_verification` or other status `detail` rows as prose (follow-up candidate; they remain visible JSON as today).
- Changing `log` activity rows (the `Bash …` line is the job's activity and stays), `progress` rows or the outcome panel.
- Changing the Claude or retro-analyst emitters (each sends `{model, session_id}` once already), the plane's storage or the console API.
- A job-level summary of model and tokens on the job page (spec 004's `spend` is the plane's summary of service information; not this feature).
- Any protocol range bump or `atc` change.
