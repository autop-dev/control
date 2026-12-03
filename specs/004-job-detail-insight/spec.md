# Feature Specification: Job detail insight — status, time, spend and live progress

**Feature Branch**: `004-job-detail-insight` (feature identifier; authoring stays on main)

**Created**: 2026-10-02

**Status**: Clarified and ready for implementation

**Input**: User description: "Issue autop-dev/atc#2 essentially should be an epic. Rework it. Goal: make this screen useful for developers, to make it easier to track status, find bugs, estimate spends, time and see ongoing progress." Issue comment by the operator, 2026-10-02: "The Update field should contain date and '2h ago' type of comment aside."

**Supersedes**: `specs/001-job-service-information` (one 12-task story; its plane half alone reached 525 production lines on `feat/issue-2` and timed out). The accepted behaviour of 001 is carried into stories 4–10 here.

## Clarifications

### Session 2026-10-02

- Q: Which outcomes does the epic cover for the job detail screen? → A: Spend; live progress; status and time "in normal format, not only 'n ago'". The offered bug-finding diagnostics outcome (per-attempt failure summary, log filters) was not selected and is out of scope.
- Q: What happens to the stalled work on `feat/issue-2` (draft PR atc#4)? → A: Start fresh. Stories do not port from or continue that branch.

### Session 2026-10-03

- Operator correction: all epic subissue PRs branch from and merge into `epic/004-job-detail-insight` in their implementation repository. Only the completed epic is released to `main`; decision F009 is superseded by F010.

## User Scenarios & Testing *(mandatory)*

All ten stories are P2 features on one surface: the Autop console job detail page (`/jobs/{id}`) and the API response behind it. "Plane clock" means the time the control plane reports in the response (`timing.as_of`). Times in examples are UTC on 2026-10-02.

### User Story 1 - Know when a job waited and ran (Priority: P2)

As a developer reading a job through the console API, I get when each attempt started and stopped executing, how long the job waited for a runner, and how long it actually executed, so that time on the screen is a fact from the plane and not a guess from "created" and "updated".

**Why this priority**: Every later status, progress and duration display reads these fields. It is plane-only and changes no runner contract.

**Independent Test**: Drive jobs through claim, finish, loss and retry against a disposable PostgreSQL with a controlled clock; assert the job detail response. Ships as one `autop-dev/atc` pull request.

**Acceptance Scenarios**:

1. **Given** a job created at 12:00:00, claimed at 12:00:30 by the runner named `mac-mini`, and finished `succeeded` at 12:01:35, **When** its detail is requested at 12:10:00, **Then** the attempt carries `started_at` 12:00:30, `ended_at` 12:01:35, `execution_seconds` 65 and `runner_name` `mac-mini`; the job carries `timing` with `as_of` 12:10:00, `queued_seconds` 30, `first_started_at` 12:00:30, `ended_at` 12:01:35, `execution_seconds` 65, `running` false and null `heartbeat_at`/`lease_expires_at`; every existing response field is unchanged. [FR-001, FR-002, FR-004]
2. **Given** a job whose first attempt executed 40 seconds and was lost, which then waited 5 minutes re-queued, and whose second attempt executed 25 seconds, **When** its detail is requested, **Then** `timing.execution_seconds` is 65 and `timing.queued_seconds` covers only creation to the first claim. [FR-002]
3. **Given** a never-claimed job, and a job with an active attempt whose last heartbeat was 12:05:00 and whose lease expires at 12:06:00, **When** each detail is requested at 12:05:20 and again at 12:07:00 before the expiry sweep has run, **Then** the unclaimed job has null `first_started_at`, `execution_seconds` and `ended_at` and a `queued_seconds` that grows with `as_of`; the active job has `running` true, a null attempt `ended_at`, the `heartbeat_at` and `lease_expires_at` values, and an execution time that counts to `as_of` at 12:05:20 but stops at the 12:06:00 lease expiry when requested at 12:07:00. [FR-002, FR-003]
4. **Given** attempts that end by runner finish, by `complete_attempt`, and by lease expiry, each followed by a later reconciliation or other update of the same rows, **When** the details are requested, **Then** each attempt's `ended_at` was set once at its ending transition — for the lost attempt at the lease's expiry time, not the later sweep time — and no later update moves it. [FR-003]
5. **Given** an attempt that ended before this feature was deployed, a runner that has since been removed, and a job in another workspace, **When** details are requested, **Then** the old attempt's `ended_at` is its recorded last transition time with no rewrite of existing rows, the removed runner's `runner_name` is null, and the foreign job answers 404. [FR-003, FR-004]

---

### User Story 2 - Read status and time at a glance (Priority: P2)

As a developer opening a job, I see one Status panel with the state, when the job was created, started, finished and last updated as real dates and times with the age beside them, how long it waited and how long it ran, and the same times per attempt.

**Why this priority**: This is the operator's direct request: the screen shows only "2h ago" today, and no duration at all.

**Independent Test**: Playwright against the production build with stubbed job responses, a pinned locale (`en-GB`), time zone (UTC) and clock. Ships as one `autop-dev/web` pull request.

**Acceptance Scenarios**:

1. **Given** a succeeded job created at 12:00:00, started at 12:00:30, finished at 12:01:35 and updated at 12:01:36, viewed at 14:01:35, **When** its detail opens, **Then** a Status panel shows the state, the priority, the runner name and attempt count, and Created, Started, Finished and Updated each as a full date and time followed by its age, for example `2 Oct 2026, 12:01 (2h ago)`, plus `Waited 30s` and `Ran 1m 5s`; no time on the page is shown as an age alone. [FR-005, FR-006]
2. **Given** a queued job that no runner has claimed, and an active job whose response says `running` with `as_of` 12:05:20 and an attempt started at 12:05:00, viewed in a browser whose own clock is 7 minutes fast, **When** the pages stay open for 5 seconds without a reload, **Then** the queued job shows `Not started` and a waiting time that advances; the active job shows `Running 25s so far` (from 20s, by the plane clock, unaffected by the browser clock), and the page re-requests the job at most every 10 seconds while it is not terminal and the tab is visible, and stops once it is terminal. [FR-006, FR-007]
3. **Given** a job with one lost and one succeeded attempt, and a response from an older plane without `timing` or attempt time fields, **When** the details open, **Then** the attempts table shows each attempt's runner, start, end and duration in the same date-and-age format with the lost attempt marked as lost; and the older response shows `unavailable` for the missing values, never zero, `never` or an invented duration, while state, outcome, log, actions, cancel and re-run keep working. [FR-005, FR-007]
4. **Given** the Status panel and attempts table at 1280×900 and 390×844, **When** they render, **Then** the page has no horizontal overflow, every value has a programmatically associated label, and every time is a `time` element with a machine-readable `datetime`. [FR-008]

---

### User Story 3 - Follow what a running job is doing (Priority: P2)

As a developer watching an active job, I see its current step, turn count, when it last reported anything and whether its runner is still heartbeating, updating as events arrive.

**Why this priority**: Ongoing progress is one of the three selected outcomes; today the only signal is the raw log scrolling.

**Independent Test**: Playwright with the stubbed event stream and job response. Ships as one `autop-dev/web` pull request. Needs no runner or plane change beyond story 1.

**Acceptance Scenarios**:

1. **Given** an active job whose stream delivers a `detail` event with `last_action` `implementing #12`, then a usage `detail` event with `num_turns` 7, then a `log` line at 12:05:08, **When** the detail is open, **Then** a Progress panel shows the current step `implementing #12`, `7 turns`, the last activity time as date-and-age, and the runner's last heartbeat; a later `last_action` replaces the step without a reload. [FR-009]
2. **Given** a stream that reconnects and replays earlier cursors, hidden usage-counter events, events from an earlier attempt of the same job, and a `last_action` containing HTML-looking text and terminal control sequences, **When** the panel updates, **Then** it reflects only the newest attempt, a replay never moves it back to an older step, the step renders as literal cleaned text, and the log keeps its existing behaviour: hidden counter rows, the 5000-row limit, Follow, pause and resume, and the end-of-stream refresh. [FR-009, FR-010]
3. **Given** an active job with no events yet, an active job whose plane clock has passed `lease_expires_at`, and a paused log, **When** each is viewed, **Then** the panel says it is waiting for the runner's first report; warns that the runner has not heartbeated since the shown time; and keeps the last received values while stating that live updates are paused. [FR-010]
4. **Given** a queued job and a terminal job, **When** each is viewed, and when an active job's stream ends, **Then** no Progress panel is shown, at 1280×900 and 390×844 the panel never causes horizontal overflow, and its values have programmatically associated labels. [FR-010]

---

### User Story 4 - Keep a runner's service information durably (Priority: P2)

As the control plane, I accept a runner's cumulative service-information snapshot for an attempt under protocol 8, validate it against a strict allowlist and store it on the attempt, so spend data survives log truncation, pruning and restarts.

**Why this priority**: Spend display needs a durable, validated record; events are truncated to 500 in responses and pruned by retention.

**Independent Test**: Runner-protocol and store tests against disposable PostgreSQL, posting event batches as a fake runner. Ships as one `autop-dev/atc` pull request.

**Acceptance Scenarios**:

1. **Given** an attempt negotiated at protocol 8 whose current lease sends a `detail` event carrying a valid `service_info` snapshot beside usage counters, **When** the batch is accepted, **Then** the snapshot is stored on the attempt in the same transaction as the event, the stored event keeps its other members without the snapshot, a later valid snapshot replaces the earlier one, and the stored snapshot is unchanged after a restart, after the attempt has more than 500 events, and after event pruning. [FR-011, FR-012]
2. **Given** a batch whose sequences are already stored, and a batch from a stale lease epoch, **When** each is delivered, **Then** the duplicate changes nothing and the stale batch is rejected as today, leaving the stored snapshot untouched. [FR-012]
3. **Given** snapshots with an unknown key, a boolean, negative, fractional or non-finite number, an ill-formed or over-long string, a duplicate invocation id, more than 32 invocations, a wrong version, more than 32 KiB, or a secret-shaped arbitrary payload, **When** each is delivered in an otherwise valid batch, **Then** the batch still succeeds, the event is stored without the snapshot and with a bounded `service_info_rejected` reason code, the previously stored snapshot is unchanged, and nothing from the rejected payload is persisted or logged. [FR-013]
4. **Given** a `service_info` member on a non-`detail` event, and on an attempt negotiated at protocol 7, **When** delivered, **Then** it is dropped with reason `kind` or `protocol` and never stored; the plane offers protocol range 1–8 or wider and runners at 1–7 behave exactly as before. [FR-013, FR-014]
5. **Given** two workspaces, **When** a runner of one posts events naming an attempt of the other, **Then** the request is rejected as today and no snapshot is written; every statement that reads or writes the snapshot carries the workspace. [FR-013]

---

### User Story 5 - Serve one truthful spend summary (Priority: P2)

As a developer reading a job through the console API, I get each attempt's stored service information and one job-level spend summary with token totals, approximate cost and an honest completeness state.

**Why this priority**: The console must not re-derive totals from partial event windows; one plane rule keeps every client consistent.

**Independent Test**: Console API tests against disposable PostgreSQL with stored snapshots. Ships as one `autop-dev/atc` pull request.

**Acceptance Scenarios**:

1. **Given** a succeeded job whose only attempt stored a final snapshot with one invocation (input 100, output 20, cache counters not reported, cost 0.0123 `provider_reported`), **When** its detail is requested, **Then** the attempt carries that snapshot as `service_info`, and `spend` has `state` `final`, tokens input 100, output 20, null cache counters, total 120, `complete` true, and cost `usd` 0.0123, `complete` true, `sources` [`provider_reported`]. [FR-015]
2. **Given** a job whose first attempt was lost with a non-final snapshot of 14 tokens and whose second attempt succeeded with a final snapshot of 6 tokens; the same job while its second attempt is still active; a claimed terminal job with no snapshot; and a never-claimed job, **When** each detail is requested, **Then** the states are `partial` with total 20, `so_far`, `unavailable` and `not_started`; a known subtotal is never presented as complete. [FR-015, FR-016]
3. **Given** invocations where one reports output 0 and another reports no output count, and where one has a cost and another has none, **When** summed, **Then** an explicit 0 stays 0, a missing value stays null and is never coerced to 0, a category reported by no invocation is null, and tokens and cost are each marked not complete when any contributing value is missing. [FR-016]
4. **Given** a terminal job with more than 500 events whose events have been pruned, a re-run of that job, and a job in another workspace, **When** details are requested, **Then** the first returns the same `spend` as before pruning, the re-run has its own separate totals, and the foreign job answers 404. [FR-012, FR-015]

---

### User Story 6 - Report runtime launches and Claude usage (Priority: P2)

As a runner at protocol 8, I track every runtime launch in an attempt — its runtime, model, reasoning settings, turns, tokens and provider-reported cost — and send the cumulative snapshot to the plane without changing what older planes receive.

**Why this priority**: The plane can only store what the runner reports; Claude is the runtime that reports cost itself.

**Independent Test**: Runner unit tests with the fake CLI and fake plane. Ships as one `autop-dev/runner` pull request.

**Acceptance Scenarios**:

1. **Given** a Claude launch configured with effort `high` whose stream reports model `claude-fable-5-1`, cumulative usage, and a final result with input 100, output 20 and `total_cost_usd` 0.0123, **When** the attempt finishes at negotiated protocol 8, **Then** the last snapshot sent has `final` true and one invocation with runtime `claude`, that model as `actual`, effort `high` as `configured`, tokens 100 and 20, cost 0.0123 `provider_reported` and state `finished`. [FR-017, FR-018]
2. **Given** one launch whose usage updates report 10 and then 14 tokens, followed in the same attempt by a second launch reporting 6 (a publication-correction resume of the same session), **When** snapshots are built and re-sent, **Then** the first invocation holds 14, the second holds 6 as a separate invocation, and building or sending a snapshot twice changes nothing. [FR-018]
3. **Given** launches where the stream reports no usage, an explicit zero usage, a result without a cost, no model, no configured effort, and a configured thinking budget of 16000, **When** snapshots are built, **Then** unreported tokens and cost are null (`unavailable`), explicit zeros stay 0, the configured model is labelled `configured`, an unset effort with no thinking budget is `provider_default`, and the thinking budget is reported as configured. [FR-017]
4. **Given** a launch stopped by timeout, watchdog, cancel or a lost lease, and an attempt with more than 32 launches, **When** snapshots are built, **Then** the stopped launch is `interrupted` and keeps its last observed values, and the snapshot holds 32 entries whose last one merges the usage of every later launch with `truncated` true, so attempt totals stay exact. [FR-018]
5. **Given** the same attempt run at negotiated protocol 7 and at protocol 8, **When** events are compared, **Then** at 7 no event carries `service_info` and the event stream is identical to today's; at 8 the snapshot rides only `detail` events that also carry another member, at most once every 10 seconds plus one final snapshot; internal sink fields never appear in any event; the snapshot contains only the allowlisted fields and passes the existing redaction. [FR-014, FR-019]

---

### User Story 7 - See what a job spent (Priority: P2)

As a developer opening a job, I see a Spend panel with total tokens and their breakdown, the approximate cost with its source, and the models and reasoning effort used.

**Why this priority**: Estimating spend is one of the three selected outcomes and the original request of issue #2.

**Independent Test**: Playwright with stubbed job responses. Ships as one `autop-dev/web` pull request.

**Acceptance Scenarios**:

1. **Given** a job whose `spend` is `final` with input 100, output 20, unreported cache counters, total 120 and cost 0.0123 `provider_reported`, and one invocation of model `claude-fable-5-1` at effort `high`, **When** its detail opens, **Then** a Spend panel shows `120` total tokens, input `100`, output `20`, cache read and cache write as `unavailable`, `≈ $0.0123` labelled as reported by the provider and as approximate, not an invoice, and the model with its effort. [FR-020, FR-021]
2. **Given** jobs whose spend state is `so_far`, `partial`, `unavailable` and `not_started`, a response from an older plane without `spend`, an explicit zero token count, and costs of 0.00004 and 1234.5, **When** each is viewed, **Then** the panel says so far and updates on the page's periodic refresh; says partial because some usage was not reported; says the runner did not report usage; says not started; shows unavailable; shows `0`; shows `< $0.0001`, never `$0.00`; and shows `$1,234.50`. [FR-021]
3. **Given** a cost whose sources are `rate_table` with rate date 2026-09-15, and a cost with both sources, **When** viewed, **Then** the panel says it is estimated from published rates of 15 Sep 2026, names both sources for the mixed case, and never uses the words invoice, bill or charge except to deny them. [FR-021]
4. **Given** three long model names and a total of 1234567 tokens at 1280×900 and 390×844, **When** rendered, **Then** numbers are grouped (`1,234,567`), names wrap, the page has no horizontal overflow, and every value has a programmatically associated label. [FR-020]

---

### User Story 8 - See which launch spent what (Priority: P2)

As a developer comparing attempts, I see every runtime launch of every attempt with its own model, reasoning settings, turns, tokens, cost and state.

**Why this priority**: A fallback or retry changes model and cost; a single job total hides which launch was expensive.

**Independent Test**: Playwright with stubbed job responses. Ships as one `autop-dev/web` pull request.

**Acceptance Scenarios**:

1. **Given** a job whose first attempt has two invocations (a cheap model, then a fallback on another runtime with effort `high`) and whose second attempt has one, **When** its detail opens, **Then** each attempt lists its invocations in launch order with runtime, model, reasoning setting, turns, tokens per category, cost with source, and state; two models are never merged into one row. [FR-022]
2. **Given** a model labelled `configured`, reasoning sources `provider_default`, `not_applicable` and a thinking budget of 16000, an `interrupted` and a `running` invocation, an attempt without a snapshot, and a `truncated` snapshot, **When** viewed, **Then** each is labelled as such: configured model, provider default, not applicable, `16,000 thinking tokens`, interrupted, running, not reported by the runner, and a note that later launches were merged into the last row. [FR-022]
3. **Given** the breakdown at 1280×900 and 390×844, **When** rendered, **Then** it has a caption and header cells scoped to their columns or an equivalent labelled list, long model names wrap, the page has no horizontal overflow, and the existing attempts table content (state, runner build, raw outcome) remains. [FR-022]

---

### User Story 9 - Report Codex and Gemini usage (Priority: P2)

As a runner, I report token usage of Codex and Gemini launches in the same non-overlapping categories as Claude, and every launch of a routed fallback chain stays identifiable.

**Why this priority**: Routes fall back across providers; without this their launches show identity but no usage.

**Independent Test**: Runner unit tests with recorded Codex and Gemini JSONL fixtures and the routing fakes. Ships as one `autop-dev/runner` pull request.

**Acceptance Scenarios**:

1. **Given** a Codex launch at effort `high` whose final usage reports input 1000 of which 400 cached, and output 50, **When** the snapshot is built, **Then** its invocation has input 600, cache read 400, output 50, cache write null, effort `high` as `configured`, and cost unavailable. [FR-023]
2. **Given** a Gemini launch whose result reports the model in its stats, input 300 of which 100 cached, and output 40; a Gemini launch with no stats; and one with explicit zeros, **When** snapshots are built, **Then** the first has that model as `actual`, input 200, cache read 100, output 40 and reasoning `not_applicable`; the second has null tokens; the third keeps its zeros. [FR-023]
3. **Given** a route that runs a cheap Claude tier, escalates to the full tier, and after provider exhaustion falls back to Codex, **When** the attempt finishes, **Then** the final snapshot lists three invocations in launch order, each with its own runtime, model, reasoning setting and usage, and an external launch stopped by timeout is `interrupted` with its last observed usage. [FR-018, FR-023]

---

### User Story 10 - Estimate cost when the provider does not report it (Priority: P2)

As a runner, when a launch reports complete usage but no cost, I estimate an approximate USD cost from a dated, documented rate for that exact model, and otherwise leave the cost unavailable.

**Why this priority**: Codex and Gemini report no cost; an estimate is useful only when its basis is explicit. It is last because every earlier story is useful without it.

**Independent Test**: Runner unit tests with an injected fixture rate table. Ships as one `autop-dev/runner` pull request.

**Acceptance Scenarios**:

1. **Given** an invocation of a model whose table rate is 2.00 USD per million input tokens, 0.50 per million cached input tokens and 8.00 per million output tokens, dated 2026-09-15, with input 600, cache read 400, output 50 and no provider cost, **When** the snapshot is built, **Then** its cost is 0.0018 USD with source `rate_table` and rate date 2026-09-15; cached tokens are charged once, at the cached rate. [FR-024]
2. **Given** an invocation with a provider-reported cost; a model that is not in the table or matches only as an alias or prefix; a model in the table with a missing input or output count; and a usage category the model's rate does not price, **When** snapshots are built, **Then** the provider cost wins and the table is not consulted; the other three have cost unavailable; no price is ever guessed. [FR-024]
3. **Given** an invocation whose launch ended with an estimated cost, **When** a later snapshot of the same attempt is built with a different rate table, **Then** that invocation's cost and rate date are unchanged; the plane stores and sums what it received and never recomputes a cost. [FR-024]
4. **Given** the shipped rate table, **When** its entries are checked, **Then** each names an exact model id, non-negative rates per million tokens, an ISO rate date and an `https` source URL on that provider's official domain, and the runner documentation lists the supported models, sources, dates and the counting convention. [FR-025]

### Edge Cases

- A job cancelled while queued has no attempts: timing shows no start, spend is `not_started`, and no Progress panel appears.
- A lost attempt's real stop time is unknown; its end is the lease expiry and the console labels the attempt lost.
- The browser clock may be wrong: every "so far" and "ago" on the job detail is computed from the plane clock offset taken at the last response.
- Cache counters differ by provider: Claude reports cache read and cache write; Codex and Gemini report cached input only, so their cache write is null, not zero.
- A resumed session is a new launch and a new invocation; its usage is that launch's own (assumption A3 in plan.md).
- A snapshot is replaced as a whole; the runner never forgets an observed value, so a later snapshot cannot turn a known count into null.
- A rejected snapshot leaves a visible reason code in the log; an accepted one leaves no extra log row.
- Existing jobs and attempts are not backfilled; their spend is `unavailable` and their old events are not reinterpreted.
- Very small positive costs never round to zero; long model names and many invocations stay readable at 390 px.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The job detail response MUST give each attempt its execution start (the claim time), its execution end, its whole-second execution duration and its runner's name.
- **FR-002**: The job detail response MUST give the plane clock, the queue wait from creation to first claim, the first start, the job's end when terminal, and the execution time as the sum of attempt execution intervals, excluding queue time and gaps between attempts. An active attempt counts to the plane clock, never past its lease expiry.
- **FR-003**: An attempt's execution end MUST be recorded once, in the same transaction as the transition that ends it, and never moved by later updates. A lost attempt ends at its lease expiry. Attempts that ended before this feature use their last recorded transition time; existing rows are not rewritten. An active attempt exposes its lease heartbeat and expiry times.
- **FR-004**: All new response fields MUST be additive and workspace-scoped: existing fields keep their meaning, foreign jobs answer 404, and a removed runner yields a null name.
- **FR-005**: Every time on the job detail page MUST be shown as a full date and time in the viewer's locale followed by its age, never as an age alone, and MUST be exposed as a machine-readable time element.
- **FR-006**: The job detail MUST show a Status panel with state, priority, runner, attempt count, created, started, finished and updated times, queue wait and execution time, and MUST show start, end, duration and runner per attempt.
- **FR-007**: Durations of unfinished work MUST advance without a reload using the plane clock, labelled as so far; the page MUST refresh the job at most every 10 seconds while the job is not terminal and the tab is visible. Unclaimed work shows not started; values missing from the response show unavailable, never zero.
- **FR-008**: New job detail panels MUST have programmatically associated labels and cause no horizontal overflow at 1280×900 and 390×844.
- **FR-009**: While a job is active the job detail MUST show a Progress panel with the newest attempt's current step, turn count, last activity time and last runner heartbeat, updated from the existing event stream without a reload.
- **FR-010**: The Progress panel MUST be correct under stream replay, reconnect and pause, state when no report has arrived or the lease has expired without a heartbeat, render runner text as literal cleaned text, appear only for active jobs, and leave all existing log behaviour unchanged.
- **FR-011**: The plane MUST store the latest accepted service-information snapshot on its attempt, independent of job events, so it survives response truncation, event pruning and restarts.
- **FR-012**: A snapshot MUST be stored only from a newly accepted event of the attempt's current lease, in the same transaction as that event; duplicates and stale leases change nothing; a later accepted snapshot replaces the earlier one.
- **FR-013**: The plane MUST accept only snapshots matching the bounded allowlist of the contract, MUST isolate a rejected snapshot (the batch succeeds, the previous snapshot stays, a bounded reason code is recorded, nothing from the payload is persisted or logged), MUST remove the snapshot from stored events, and MUST scope every read and write by workspace.
- **FR-014**: The snapshot MUST be a protocol-8 feature: the plane's and the runner's ranges include 1–8 without lowering an already higher maximum, the runner sends it only when the attempt negotiated 8 or higher, the plane stores it only for such attempts, and versions 1–7 behave exactly as before.
- **FR-015**: The job detail response MUST carry each attempt's stored snapshot and a job spend summary whose token categories, total and cost are sums over this job's attempts only, derived on the plane.
- **FR-016**: The spend summary MUST distinguish not started, so far, final, partial and unavailable; MUST keep explicit zero distinct from missing; and MUST mark tokens and cost as not complete whenever a contributing value or snapshot is missing.
- **FR-017**: The runner MUST record for every runtime launch its runtime, model (actual when reported, otherwise configured and labelled so), reasoning effort or thinking budget with its source, turns, token counts and provider-reported cost, treating unreported values as unavailable rather than zero.
- **FR-018**: Within one launch usage reports are cumulative and replace earlier values; each launch, including a resumed session or a fallback, is its own invocation; a launch the runner stops is interrupted and keeps its observed values; more than 32 launches merge into the last entry without losing usage.
- **FR-019**: The runner MUST attach the snapshot only to `detail` events that carry another member, at most once every 10 seconds plus once when the attempt ends, MUST never put internal sink fields on the wire, and MUST include only allowlisted non-secret fields.
- **FR-020**: The job detail MUST show a Spend panel with total tokens, the per-category breakdown, the approximate USD cost and the models with their reasoning settings, with grouped numbers and readable long names.
- **FR-021**: The Spend panel MUST label the spend state, the cost source and rate date, state that cost is approximate and not an invoice, show unreported values as unavailable and explicit zero as zero, and never display a positive cost as zero.
- **FR-022**: The job detail MUST list each attempt's invocations separately in launch order with runtime, model and its source, reasoning setting and its source, turns, tokens, cost with source and state, and MUST label missing and truncated snapshots.
- **FR-023**: The runner MUST report Codex and Gemini usage in non-overlapping categories (cached input removed from input), their reasoning setting or its non-applicability, and each launch of a routed chain as its own invocation.
- **FR-024**: When a launch reports complete usage and no cost, the runner MUST estimate USD cost from the rate of the exactly matching model, charging cached tokens once, recording source and rate date; a provider-reported cost wins; any other case is unavailable; stored costs are never recomputed.
- **FR-025**: Every shipped rate MUST carry an exact model id, a rate date and an official source URL, verified against the provider's published pricing at implementation time and documented; a rate that cannot be verified MUST be left out.

### Key Entities

- **Attempt timing**: one attempt's claim time, frozen execution end and derived duration.
- **Job timing**: plane clock, queue wait, first start, end, summed execution time, and the active lease's heartbeat and expiry.
- **Service-information snapshot**: the runner's cumulative, versioned record of one attempt's runtime launches; replaced as a whole.
- **Invocation**: one runtime launch — runtime, model and source, reasoning setting and source, turns, token categories, cost with source and rate date, state.
- **Job spend**: the plane's sum over a job's attempt snapshots with a completeness state.
- **Rate**: an exact model's dated USD prices per million input, cached-input and output tokens, with its official source.
- **Progress view**: the newest attempt's current step, turns and last activity, folded from the event stream in the browser; not stored.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a finished fixture job, a developer reads state, start, finish, wait and run time, total tokens, cost and model from the job detail without opening the log or raw outcome JSON.
- **SC-002**: No time on the job detail is displayed as an age alone; every one shows a date and time.
- **SC-003**: For an active fixture job, the current step and elapsed time change on screen within 10 seconds of the underlying change, without a manual reload.
- **SC-004**: The retry fixture's execution time equals the sum of its attempt intervals, and the two-launch fixture totals exactly 20 tokens.
- **SC-005**: Missing, zero, partial and so-far fixtures are each displayed differently, and a positive cost is never displayed as zero.
- **SC-006**: The spend summary of a terminal job is identical before and after event pruning and a plane restart; a foreign workspace receives 404.
- **SC-007**: A protocol-5 runner completes jobs against the new plane, and the new runner completes jobs against a protocol-5 plane, with event streams identical to today's.
- **SC-008**: Every story's production change is at most 300 added plus deleted code lines and ships as one pull request.

## Assumptions

- "This screen" is the console job detail page. The jobs list, project pages, GitHub comments and the shared relative-time display on other pages are unchanged.
- The operator's comment about the "Update field" applies to every time on the job detail: date and time first, age beside it.
- Bug-finding diagnostics were offered and not selected; they can be a later feature.
- All stories are type feature, priority P2. No human-only step and no incompatible API or SQL change is requested.
- The epic issue is `autop-dev/atc#2`, converted in place; stories are filed in the repository they change.
- Cost is an approximation for comparison. No billing integration, live price lookup, budgets, alerts or dashboards.
- No historical backfill: jobs that ran before the feature show unavailable spend and best-effort timing.
- The stalled branch `feat/issue-2` and draft PR atc#4 are not a starting point.
