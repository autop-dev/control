# Feature Specification: Runners prove their provider logins and the plane never counts a dead login as a review

**Feature Branch**: `029-runner-provider-auth` (spec identifier; authoring on control main)
**Created**: 2026-10-09
**Status**: Ready
**Input**: Operator investigation of 2026-10-09 (autop-dev/atc PR #80) and the operator's follow-up: "We already have on runner `autop agent status` command, which shows the status of the llm authorization. Also claude authorization is obsoleting after some time, need to be renewed." Survey (inferred from the investigation, stated for veto): fix, P1, additive wire change (both repositories bump the runner protocol range in one change set), no human-only steps, repositories `autop-dev/runner` (primary), `autop-dev/atc`, `autop-dev/web`.

## Context

On 2026-10-09 the container runner `macmini-1` (runner 0.1.3, linux/aarch64) claimed two `pre_review` jobs for autop-dev/atc PR #80 (jobs `e7cfe4db` at 09:29 UTC and `c8decb2f` at 09:33 UTC) with an expired Codex login. Each run ended in 14 seconds with zero turns after Codex's five reconnect attempts, every one answered `401 Unauthorized: Missing bearer or basic authentication in header`. What happened next was all Autop:

1. **The runner reported a review failure, not a login failure.** The run's subtype was the generic `error_during_execution`; the only "not a real review" class the runner and the plane share is the *startup fault* (`error_during_execution`, zero turns, under 10 seconds, core 3ad2da6). Codex's reconnect cycle takes longer than that limit, so the in-job startup retry did not run, the plane recorded no review-runtime health fault, no provider circuit opened (the exhaustion detector in `runner/autop_runner/executor/routing.py` deliberately excludes `unauthorized`), and no fallback ran.
2. **Both runs were charged against the per-head pre-review cap.** `atc/atc/flows/gates.py` (`_pre_review`, `MAX_PRE_REVIEW_ATTEMPTS = 2`) counts every claim on the same PR head; the third build at 09:40 UTC stopped the job as `needs_human` ("pre-review attempts exhausted on unchanged head"), posted the PR comment "Autop stopped pre-reviewing after 2 attempts without a new PR head. Push a new commit, then remove the needs-human label to resume", and labelled the PR. No review had run.
3. **The real cause reached no person.** The runner put the 401 text in the attempt's `pre_review.reason`; the verdict poster (`atc/atc/verdicts.py`) replaced it with "pre-review outcome does not approve this job", which became the job note and the commit-status description. The console's job page reads explanations from the outcome's top-level fields, while a pre-review nests them under `pre_review`, so it showed nothing either. Only the raw job record (`atc-diag job`) held the 401.
4. **The runner kept claiming.** The register report (`runner/autop_runner/cli.py` `report`) advertises `runtimes_ready` straight from the configuration file; the worker (`runner/autop_runner/worker.py`) never checks a provider login, and the plane routes on what is advertised (`atc/atc/store/leases.py` `claim_next`). `macmini-1` kept winning every Codex pre-review and ending it in seconds. The same machine's Claude login was broken the same way (`API Error: 400 status code (no body)`, issue #75's implement job).
5. **The probe exists and is right.** `autop agent status` (`runner/autop_runner/setup/agentauth.py`) runs one tiny call per offered runtime (`PROBES`: `claude -p "Reply with the single word ok." --model haiku --max-turns 1 --output-format json`; `codex exec --skip-git-repo-check --ephemeral --sandbox read-only …`; `gemini -p …`), reduces the answer to pass or one redacted line, and never reads a credential value (D34). Today it runs only when an operator types it or during `autop runner setup`. The runner cannot read a token's expiry, so a periodic probe is the only way it can learn that a Claude subscription token or a Codex login has lapsed, which both do over time.
6. **Protocol.** Both `autop-dev/atc` and `autop-dev/runner` main are at `PROTOCOL_MAX = 15`. Spec 027 names version 16 and the unpushed spec 028 names 17; this feature names **18** (the next free value at merge time; if 18 is taken first, the next free one, recorded in `DECISIONS.md`). A plane that does not know the new register field ignores it; a runner that does not send it is shown as "login state not reported".

## Clarifications

### Session 2026-10-09

- Operator statement: **the existing `autop agent status` probe is the health signal to reuse**; the feature adds *when* it runs and *who sees* the answer, not a new kind of check. Rejected: a new provider-specific health endpoint or reading token expiry from the login files (D34 forbids the runner reading credential values).
- Operator statement: **Claude authorization expires over time and must be renewed**, so a one-time check at setup is not enough; the probe is periodic.
- Q: When a job dies because a runner's provider login is refused, what should the plane do with that job? → A: Requeue automatically, bounded: settle as skipped, refund any attempt charge, queue the same work again for a runner that still advertises the runtime; after three such faults on one job, hand off to a human with a comment naming each runner and the refusal line.
- Q: How often should a runner re-prove each provider login? → A: Every 60 minutes while healthy and every 5 minutes while failed, both configurable, plus at start and immediately after a job fault.
- Q: What priority should these issues carry on the board? → A: P1 for the two contract stories (the plane's login-state contract and the runner's probing), P2 for fault classification, the charge guard and the console.
- Inferred, stated for veto (recorded in `DECISIONS.md` F029-1…F029-7): the probe runs at worker start, every 60 minutes while a runtime passes, every 5 minutes while it fails, and immediately after a job ends with a provider login fault; only an *auth-shaped* probe failure removes a runtime from what the runner advertises (a network outage or a provider 5xx is "inconclusive" and keeps the last state); the state travels on the runner's registration, which the runner repeats whenever a probe changes a runtime's state; a provider login fault on a job is settled by the plane as a *skipped* run that refunds any claim charge and queues the same work again for a runner that still advertises the runtime, with a bound of three such faults per job before a human hand-off that names the runners and the fault; one escalation per runner and runtime, auto-resolved by the next passing report.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The plane records each runner's login state and keeps a dead login out of claims (Priority: P1)

As the operator, when a runner reports that one of its provider logins failed its check, I want the plane to stop offering that runtime's jobs to that runner at once, to remember the state and the one-line cause, and to raise exactly one escalation for that runner and runtime that resolves itself when the login is fixed, so that a lapsed login costs one probe instead of every job the runner can reach.

**Why this priority**: It is the contract every other story builds on (the runner reports into it, the console reads it) and it carries the protocol bump, so it lands first; without it a runner that drops a runtime from its report already stops claiming, but nobody is told why.

**Independent Test**: With the plane's runner-protocol harness: register a protocol-18 runner whose report says `claude` passed and `codex` failed with a detail line; assert the stored inventory offers only `claude`, the Runners API shows both states with their times and the line, a queued Codex pre-review is not claimed by that runner, exactly one open escalation names the runner and `codex`, a second failing report adds no escalation and updates the detail, and a later report with `codex` passing resolves it and offers `codex` again. A protocol-15 runner registers exactly as today.

**Acceptance Scenarios**:

1. **Given** a runner negotiating protocol 18 (or higher), **When** it registers with a login state for each configured runtime (`ok`, `failed` or `inconclusive`, with the time of the check and, for a failure, one redacted line), **Then** the plane stores the state beside the runner's capability, offers for claims only the runtimes the runner listed as ready, and a runner negotiated below 18 registers exactly as today with every runtime's state recorded as "not reported". [FR-001, FR-002, FR-009]
2. **Given** a stored `failed` state for runner R and runtime `codex`, **When** a `pre_review` job routed to `codex` is queued and R claims, **Then** R is not offered that job, and a runner that advertises `codex` is. [FR-002]
3. **Given** no open login escalation for R and `codex`, **When** R reports `codex` as `failed`, **Then** exactly one escalation opens for scope "runner R, runtime codex" with the detail line, the runner's name and the time the failure was first seen, with one audit event; a second `failed` report updates the detail and a repeat count and opens nothing new. [FR-003, FR-004]
4. **Given** an open login escalation for R and `codex`, **When** R reports `codex` as `ok`, **Then** the escalation resolves in the same transaction with an audit event and `codex` is offered again. [FR-004]
5. **Given** a report whose detail line is longer than the bound or contains a credential-shaped string, **When** the plane stores it, **Then** the stored line is cut to the bound and redacted by the plane's own redaction, and no log line carries the detail. [FR-010]
6. **Given** a runner whose report lists every runtime as `failed`, **When** it registers, **Then** it is online with no claimable runtime, every claim returns no job, and one escalation per runtime is open. [FR-002, FR-003]

---

### User Story 2 - The runner proves each login at start and on a timer, and advertises only what passes (Priority: P1)

As the operator, I want each runner to prove every configured provider login with the same tiny call `autop agent status` makes, at start and about hourly, and to stop advertising a runtime whose login fails, so that a lapsed Claude token or Codex login is noticed within an hour without anyone typing a command, and the work goes to a runner that can do it.

**Why this priority**: It is the half of the contract that prevents the incident: the runner that cannot review must stop winning reviews. It ships with the runner's protocol bump to 18.

**Independent Test**: With the runner's fake plane and a fake provider CLI: start the worker with `claude` and `codex` configured where the `codex` probe answers 401; assert the registration carries `runtimes_ready: ["claude"]` and both states, that a later passing `codex` probe causes a new registration with both ready, that the probe timer fires at the configured interval and the failed-runtime interval, that a probe answering a network error leaves the previous state and marks it inconclusive, and that no probe output beyond one redacted line reaches logs, events or the report. In container mode the same probe runs inside the runner's own container environment.

**Acceptance Scenarios**:

1. **Given** a runner configured with `claude` and `codex`, **When** the worker starts, **Then** before registering it runs the probe for each configured runtime with exactly the `autop agent status` argv for that provider, in the environment jobs run with, and registers with `runtimes_ready` holding only the runtimes whose probe passed, plus each runtime's state, check time and failure line. [FR-005, FR-006, FR-007]
2. **Given** a running worker whose `codex` probe passed, **When** 60 minutes pass (the healthy interval), **Then** the probe runs again; a `failed` answer re-registers the runner without `codex` and with the failure line; a passing answer changes nothing and does not re-register. [FR-005, FR-008]
3. **Given** a running worker whose `codex` probe failed, **When** 5 minutes pass (the failed interval), **Then** the probe runs again; a passing answer re-registers the runner with `codex` ready. [FR-005, FR-008]
4. **Given** a probe that exits non-zero because of a network failure, a provider 5xx, or a rate limit, **When** the worker classifies it, **Then** the runtime's state becomes `inconclusive` with the line, its readiness is unchanged from the last conclusive probe (a runtime never probed conclusively stays ready), and nothing is escalated for it. [FR-006]
5. **Given** a probe that hangs, **When** the probe timeout (180 seconds, the same as `autop agent status`) passes, **Then** the probe is killed and counted as `failed` with the line "no answer within 180s". [FR-006]
6. **Given** a probe whose output contains a credential-shaped string, **When** the runner reports, **Then** the reported line is redacted and cut to 300 characters, and the full output is never logged, stored or sent. [FR-007, FR-010]
7. **Given** a runner registering at protocol 18 against a plane whose highest version is 15, **When** it registers, **Then** the negotiated version is 15, the report still omits nothing (an older plane ignores the login field), and the runner behaves as today otherwise. [FR-009]
8. **Given** every configured runtime fails its probe, **When** the worker starts, **Then** it registers with no ready runtime, logs one line per runtime naming the remedy (`autop agent auth <runtime>` for a container runner, the provider's own login command for a direct-host runner), keeps probing at the failed interval, and does not exit. [FR-005, FR-008]

---

### User Story 3 - A job that dies on a provider login is reported as a provider login fault, and the runner re-proves that login at once (Priority: P2)

As the operator, when a job's model call is refused for want of a valid login, I want the runner to say so in those words and to re-check that login immediately, so that the plane can treat it as a runner problem rather than a verdict, and the runner stops advertising the runtime without waiting for the hourly probe.

**Why this priority**: The periodic probe bounds the damage; this story removes the window between a login lapsing and the next probe, and gives the plane the typed signal User Story 4 acts on.

**Independent Test**: With a fake provider CLI that answers 401 (Codex), `API Error: 400 status code (no body)` (Claude) or "not logged in": run a `pre_review`, a `pr_review`, an `address_review` and an `implement` job through the runner; assert each terminal report carries the run subtype `provider_auth_fault`, the one-line reason, the runtime and the runner's name, that the runner re-probes that runtime before its next claim, and that a failed re-probe re-registers without it. A 429, a 5xx and a max-turns ending keep their existing subtypes.

**Acceptance Scenarios**:

1. **Given** a job whose provider CLI ends with runtime-owned evidence (its error events, terminal reason or stderr) matching a provider login refusal (HTTP 401, "Unauthorized", "Missing bearer or basic authentication", Claude's `API Error: 400 status code (no body)`, "not logged in", "invalid API key", "authentication_error", "token has expired"), **When** the runner classifies the run, **Then** the run's subtype is `provider_auth_fault`, its reason is one redacted line of that evidence, and the terminal report names the runtime and the runner. [FR-011, FR-012]
2. **Given** a run whose evidence matches a rate limit, a quota, a provider 5xx, a turn cap or a timeout, **When** the runner classifies it, **Then** the subtype is what it is today (provider exhaustion, `error_max_turns`, `timeout`); the login patterns never override an exhaustion match. [FR-011]
3. **Given** a `provider_auth_fault` report, **When** the job ends, **Then** the runner probes that runtime before claiming again; a failed probe re-registers the runner without the runtime and with the line; a passing probe keeps the runtime and records the fault as transient in the runner's log. [FR-013]
4. **Given** a `pre_review` or `pr_review` that ends with `provider_auth_fault`, **When** the runner builds its report, **Then** `reviewer_healthy` is false, no verdict is reported, no PR comment or status is attempted by the runner, and the `pre_review.reason` carries the one line. [FR-012]
5. **Given** an `implement` job that ends with `provider_auth_fault` before any publication, **When** the runner reports, **Then** the report is an unpublished ending with that subtype and the worktree is left as the existing unpublished-ending rules leave it. [FR-012]

---

### User Story 4 - The plane never counts a provider login fault as a review or an attempt, and the work waits for a working runner (Priority: P2)

As the operator, I want a provider login fault to cost nothing on the plane: no attempt-cap charge, no verdict, no "pre-review failed" comment, no Blocked card; the same work is queued again for a runner that advertises the runtime, and after three such faults on one job a human is told exactly which runners refused and why.

**Why this priority**: It is the direct fix for the incident's damage (the head cap and the misleading comment); it depends only on the subtype name from User Story 3 and ships behind it.

**Independent Test**: With the plane's job harness: report `provider_auth_fault` on a leased `pre_review`, `pr_review`, `address_review` and `implement`; assert the per-head pre-review counter is back to its pre-claim value, the review-retry record is untouched, implement's unclassified-failure count and unchanged suppression are untouched, the job settles `skipped` with a note naming the runner and runtime, the commit status for review kinds is `pending` with "waiting for a runner with a working <runtime> login", the card stays where it was, a new job under the same logical key is queued with the fault count incremented, and a third fault on the same work stops as `needs_human` with a comment that names the runners, the runtime and the line.

**Acceptance Scenarios**:

1. **Given** a leased `pre_review` whose claim charged the per-head counter, **When** the terminal report's run subtype is `provider_auth_fault`, **Then** the charge is refunded in the same transaction, the head's attempt evidence is unchanged, the job settles `skipped` with the note "provider login failed on runner <name> (<runtime>); waiting for a runner with a working login", the commit status `pre_review` is `pending` with that text, no PR comment is posted, and the draft stays a draft. [FR-014, FR-015, FR-016]
2. **Given** a leased `pr_review` or `address_review`, **When** the report's subtype is `provider_auth_fault`, **Then** no verdict is posted, the review-retry record and the review-runtime health window are untouched, the status is `pending` with the same text, and the job settles `skipped`. [FR-014, FR-016]
3. **Given** a leased `implement` with no publication, **When** the report's subtype is `provider_auth_fault`, **Then** the card stays in its column (not Blocked, no `needs-human`), the unclassified-failure count and the unchanged-terminal suppression are untouched, and the job settles `skipped`. [FR-014]
4. **Given** a job settled `skipped` for a provider login fault with fewer than three such faults, **When** the terminal transaction commits, **Then** one new job under the same logical key is queued with the fault count incremented and the fault's runner and runtime recorded, and only a runner that advertises that runtime can claim it. [FR-017]
5. **Given** a job whose third consecutive ending is a provider login fault, **When** it settles, **Then** it stops as `needs_human` with the note "provider login failed on 3 attempts", a comment on the PR (or issue) that names each runner and runtime and the one line, and the `needs-human` label; removing the label resumes as the existing paths do. [FR-018]
6. **Given** the incident's two reports replayed against the plane, **When** both are `provider_auth_fault`, **Then** the per-head cap for the PR is at zero afterwards and no "attempts exhausted" hand-off occurs. [FR-014, FR-015]

---

### User Story 5 - The console shows each runtime's login state and the exact remedy (Priority: P2)

As the operator, I want the Runners page to show, for each runner and runtime, whether its login passed its last check, when, and what to run if it failed, and the Overview's attention list to carry open login escalations with a link to the runner, so that I learn about a lapsed login from the console instead of from a stuck PR.

**Why this priority**: It is the visible half; the plane already stops routing without it, but the operator still needs to know which machine to fix.

**Independent Test**: Against the mock API with a runner reporting `claude: ok (checked 12 min ago)` and `codex: failed since 09:29 — "401 Unauthorized …"`: the Runners page shows both states beside the runtime names with the failure line and the remedy, the runner card gets the attention edge, a runner below protocol 18 shows "login state not reported", the Overview lists the open login escalation under "Open escalations" linking to the runner, and screenshots at 1280×900 and 390×844 are captured.

**Acceptance Scenarios**:

1. **Given** a runner whose stored login states are `claude: ok` and `codex: failed`, **When** the Runners page renders, **Then** each configured runtime shows its state, the time of its last check, and for a failure the one line and the remedy (`autop agent auth codex` on a container runner, "sign in with `codex login` on the runner host" on a direct-host runner, or "on the runner" when the execution mode is unknown), and the runner card carries the attention edge. [FR-019, FR-020]
2. **Given** a runner below protocol 18, **When** the page renders, **Then** its runtimes show "login state not reported". [FR-019]
3. **Given** an open login escalation, **When** the Overview renders, **Then** it appears under "Open escalations" as "runner <name> · <runtime> login failed · <time>" linking to the Runners page, not to GitHub. [FR-021]
4. **Given** the two viewports, **When** the screenshot suite runs, **Then** the Runners page with a failed login is captured at 1280×900 and 390×844 (CI artifact `screenshots-<head sha>`). [FR-022]

---

### Edge Cases

- A probe runs while a job is executing on the same runner: the probe is one short call in its own process and does not take a job slot; a probe never cancels or delays a running job.
- A runtime configured on the runner but excluded by the plane's policy is still probed and reported; the plane keeps ignoring it for claims as today.
- The plane's redaction cuts any report line at its own bound; a line that is already redacted by the runner passes through unchanged.
- A direct-host runner whose provider CLI binary is missing: the probe fails with "binary not found"; that is `failed` (the runtime cannot serve) with the remedy "install <cli> on the runner host".
- A runner that is draining still probes and reports; a revoked runner's reports are refused as today.
- A `provider_auth_fault` on a job whose runtime the plane routes with fallbacks: the fault is not an exhaustion and opens no circuit; the fallback rules are untouched.
- Two runners both report a fault on the same job in turn: the fault count is per job (across runners), so the third fault hands off and the comment names both runners.
- The re-probe after a job fault passes (a transient refusal): the runtime stays advertised; the job is still queued again; if it faults three times it hands off with the lines, which show whether the refusals were transient.
- A probe interval shorter than one minute or longer than one day in configuration is clamped to that range.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A runner's registration MAY carry, at protocol 18 or higher, a login state per configured runtime: `ok`, `failed` or `inconclusive`, the time of the check, and for a non-ok state one line of at most 300 characters; the plane MUST store it beside the runner's capability and MUST treat a registration without it as "not reported" for every runtime.
- **FR-002**: The plane MUST offer a runner for claims only the runtimes its latest registration lists as ready, as today; a runtime whose login state is `failed` MUST NOT be in that list, and the console MUST show the failed state even though it is not claimable.
- **FR-003**: On a registration whose login state for a runtime is `failed`, the plane MUST open one escalation scoped to that runner and runtime (reason `runner-provider-auth`) with the runner's name, the runtime, the first-seen time, the line and a repeat count, with an audit event when it opens; a repeated failure MUST update the line and count and open nothing new.
- **FR-004**: On a registration whose login state for a runtime is `ok`, the plane MUST resolve any open escalation for that runner and runtime in the same transaction, with an audit event.
- **FR-005**: The runner MUST probe every configured runtime before its first registration, again every healthy interval (default 60 minutes) while the runtime's last conclusive state is `ok`, every failed interval (default 5 minutes) while it is `failed`, and immediately after a job ends with a provider login fault for that runtime; both intervals MUST be configurable through the runner's settings and clamped to 60 seconds … 24 hours.
- **FR-006**: The probe MUST use exactly the argv `autop agent status` uses for the provider, run in the environment jobs run with, with the same 180-second timeout; its answer MUST be classified as `ok` (exit zero and no error result), `failed` (an error result or an auth-shaped failure line: HTTP 401, "Unauthorized", "Missing bearer or basic authentication", Claude's `API Error: 400 status code (no body)`, "not logged in", "invalid API key", "authentication_error", "token has expired", a missing binary, or a timeout) or `inconclusive` (any other non-zero exit, for example a network error, a provider 5xx or a rate limit); `inconclusive` MUST leave the runtime's readiness as it was.
- **FR-007**: The runner MUST register with `runtimes_ready` holding only the runtimes whose last conclusive probe passed (a runtime never probed conclusively counts as passed), plus each runtime's state, check time and, for a non-ok state, one redacted line; the runner MUST NOT read, copy, log or send any credential value, and MUST reduce probe output to that one line before anything leaves the probe.
- **FR-008**: The runner MUST register again whenever a probe changes a runtime's state, and MUST NOT register again when nothing changed; a runner with no ready runtime MUST stay online, keep probing at the failed interval and log one remedy line per failed runtime.
- **FR-009**: Both `autop-dev/atc` and `autop-dev/runner` MUST raise `PROTOCOL_MAX` to 18 in one change set (`PROTOCOL_MIN` unchanged); a plane below 18 MUST ignore the login field, and a runner below 18 MUST be shown as "not reported".
- **FR-010**: The plane MUST redact and cut every reported line with its own redaction before storing it, MUST NOT log it, and MUST return it to the console only through the Runners and escalations APIs.
- **FR-011**: The runner MUST classify a finished job run whose runtime-owned evidence (error events, terminal reason, stderr tail, never the agent's prose) matches the login patterns of FR-006 as subtype `provider_auth_fault`, unless the evidence also matches a provider-exhaustion pattern, which keeps today's classification; `error_max_turns`, `timeout`, `spawn_failed` and `cancelled` are never reclassified.
- **FR-012**: A terminal report with subtype `provider_auth_fault` MUST carry the runtime, the runner's name and one redacted line as its reason; for review kinds it MUST report `reviewer_healthy: false`, no verdict and no publication; for implement it MUST be an unpublished ending with that subtype.
- **FR-013**: After reporting a `provider_auth_fault`, the runner MUST probe that runtime before its next claim and apply FR-007 and FR-008 to the result.
- **FR-014**: The plane MUST settle a terminal report whose run subtype is `provider_auth_fault` as `skipped` with the note "provider login failed on runner <name> (<runtime>); waiting for a runner with a working login", MUST NOT count it against any attempt cap (the per-head pre-review cap, the review-retry record, the review-runtime health window, implement's unclassified-failure cap or unchanged-terminal suppression), MUST NOT move the card, label the issue or post a comment, and MUST NOT settle it as a verdict.
- **FR-015**: For a kind whose claim charged a counter, the plane MUST refund that charge in the terminal transaction with the existing refund guard, and MUST leave the head's attempt evidence unchanged.
- **FR-016**: For `pre_review`, `pr_review` and `address_review`, the plane MUST set the kind's commit status on the reported head to `pending` with the FR-014 text.
- **FR-017**: After settling a `provider_auth_fault` with fewer than three faults recorded for the job's logical key, the plane MUST queue one new job under that key in the same transaction with the fault count incremented and the runner and runtime appended to its fault list; the existing runtime gating MUST ensure only a runner advertising the runtime claims it.
- **FR-018**: On the third consecutive `provider_auth_fault` for a logical key, the plane MUST stop the job as `needs_human` with the note "provider login failed on 3 attempts", post one comment on the PR or issue naming each runner, runtime and line, and apply the `needs-human` label; the existing label-removal resume paths apply.
- **FR-019**: The Runners API and page MUST show, per configured runtime, the login state, the check time and, for a non-ok state, the line; a runner without a reported state shows "login state not reported".
- **FR-020**: The Runners page MUST show the remedy for a failed runtime: `autop agent auth <runtime>` when the runner's execution mode is container, "sign in with <provider login command> on the runner host" when it is direct-host, and "on the runner" when the mode is unknown; a runner with a failed login MUST carry the page's attention edge.
- **FR-021**: The Overview's "Open escalations" MUST list open `runner-provider-auth` escalations as "runner <name> · <runtime> login failed · <time>" linking to the Runners page.
- **FR-022**: The console's screenshot suite MUST capture the Runners page with a failed login at 1280×900 and 390×844.

### Key Entities

- **Runtime login state**: per runner and configured runtime: `state` (`ok` | `failed` | `inconclusive` | not reported), `checked_at`, `detail` (one redacted line, ≤ 300 characters, empty when `ok`). Stored with the runner's inventory; produced by the runner's probe; shown by the console.
- **Provider login fault**: a job run ending classified by the runner (`subtype: provider_auth_fault`, runtime, runner name, one line). Settled by the plane as a skipped run that is never charged.
- **Login escalation**: one open row per runner and runtime (`scope: runner:<id>/runtime:<name>`, `reason: runner-provider-auth`, evidence: runner name, runtime, line, first seen, count); opened and resolved by registrations.
- **Fault count**: per logical job key, the number of consecutive provider login faults and the list of (runner, runtime, line); reset by any ending that is not a provider login fault.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A runner whose provider login has lapsed stops being offered that runtime's jobs within one healthy probe interval (60 minutes) with no operator action, and within one probe after its first job fault.
- **SC-002**: A provider login fault consumes zero attempts on any cap: replaying the 2026-10-09 reports leaves the PR's pre-review cap at zero and produces no "attempts exhausted" hand-off.
- **SC-003**: The operator can identify the runner, the runtime and the exact command to run from one view of the Runners page, and the first failure appears there and in the Overview within one registration of the failing probe.
- **SC-004**: One lapsed login produces exactly one open escalation, however many probes or jobs fail; it resolves within one registration of a passing probe.
- **SC-005**: Probing costs at most one tiny model call per runtime per hour per healthy runner, and no probe output beyond one redacted line ever leaves the runner.
- **SC-006**: Work that hits a dead login is finished by another runner with no human step when one is online; when none is, it waits in the queue and is visible there instead of failing.

## Assumptions

- Intervals: 60 minutes healthy, 5 minutes failed, 180 seconds probe timeout, clamped to 60 s … 24 h; the fault bound is three consecutive faults per job key. Operator may veto any of these.
- Probe cost is acceptable: one single-turn Haiku call or one ephemeral Codex exec per runtime per hour per runner.
- A runtime never probed conclusively (every probe inconclusive) stays advertised: an outage must not silently empty a runner's capability.
- The login state travels on registration only; there is no runner-level heartbeat today (liveness is the claim long-poll), and re-registering on change is the smallest contract.
- The remedy text uses the execution mode spec 028 adds to the registration when present; until then the remedy says "on the runner".
- The review-runtime health incident of core 3ad2da6 and the 10-second startup-fault rule are unchanged; a provider login fault is classified before either and never reaches them.
- Spec 027 and spec 028 name protocol versions 16 and 17; this feature names 18 regardless of merge order, and `DECISIONS.md` records the final value.
- `autop agent status` and `autop agent auth` keep their behaviour; this feature only reuses the probe argv and classification.
- Fixing any particular machine's login, webhook delivery visibility, and the console job page's nested-explanation gap are out of scope.
