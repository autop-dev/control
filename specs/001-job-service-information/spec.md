# Feature Specification: Job service information

**Feature Branch**: `001-job-service-information` (feature identifier; authoring stays on main)

**Created**: 2026-09-30

**Status**: Superseded on 2026-10-02 by [004-job-detail-insight](../004-job-detail-insight/spec.md). Kept for history; do not implement or pin.

**Input**: User description: "In the job description add more service information: model and reasoning level; task duration; spent tokens and approximate cost"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Understand a job's execution and consumption (Priority: P2)

As a workspace operator viewing a job in the Autop console, I can see which model and reasoning settings ran, how long execution took, how many tokens were consumed, and the approximate cost, without reading raw outcome JSON or logs.

**Why this priority**: This is an operator-facing feature for judging the time and resources a job used; no foundation or production outage was reported.

**Independent Test**: Run the same recorded fake-provider job through runner events, the workspace-scoped job response, and the console detail view. Check the visible summary and attempt breakdown for success, interruption, retries, missing telemetry, and retained history. This is one user outcome and one issue; deliver one PR per affected repository under the control playbook.

**Acceptance Scenarios**:

1. **Given** a completed job with a reported model, configured reasoning effort, a 65-second execution attempt, 100 input tokens and 20 output tokens, and a reported USD estimate of 0.0123, **When** its job detail is opened, **Then** the service information shows the model and effort, duration of 1 minute 5 seconds, 120 total tokens with the input/output breakdown, and approximate USD cost preserving the nonzero amount, without requiring logs or outcome JSON, with readable labelled fields at 1280×900 and 390×844. [FR-001, FR-002, FR-003, FR-004]
2. **Given** an unclaimed job, an active job, and an interrupted job with some reported consumption, **When** their details are viewed and refreshed, **Then** the unclaimed job shows not started, the active job shows elapsed execution time and labels consumption as so far, and the interrupted job stops its duration and retains the available consumption as partial rather than inventing a final total. [FR-002, FR-005]
3. **Given** a job that uses a fallback model and two execution attempts, with cumulative snapshots of 10 then 14 tokens for a session continued within an attempt and a separate attempt reporting 6 tokens, **When** duplicate deliveries and repeated terminal snapshots are processed and the detail is reopened, **Then** the job total is 20 tokens, each executed model and its reasoning settings remain identifiable in the attempt breakdown, and execution duration excludes queue and retry waiting time. [FR-002, FR-003, FR-006]
4. **Given** legacy or unsupported telemetry, explicit zero consumption, an unknown model price, and reasoning settings that were not explicitly selected, **When** each job is viewed, **Then** missing values show unavailable, explicit zero remains zero, unknown prices show cost unavailable, reasoning shows provider default or not applicable only when that fact is known, and configured model identity is labelled as configured when actual identity was not reported. [FR-001, FR-004, FR-005]
5. **Given** a supported model with complete usage and a documented rate table, **When** no provider cost is supplied, **Then** the approximate USD estimate follows that model's input/output/cache pricing without counting cached input twice, identifies its source and rate date, and never claims to be an invoice or subscription charge. [FR-003, FR-004]
6. **Given** recorded service information on a terminal job with more than 500 events, **When** event details are truncated in the response or pruned by retention and the service restarts, **Then** the same durable model, reasoning, duration, token and cost information remains available. [FR-007]
7. **Given** two workspaces and runners negotiating older or newer protocol versions, **When** a foreign job is requested or stale, malformed, or retried metrics are delivered, **Then** foreign jobs remain 404, stale leases cannot alter metrics, invalid numbers or secret-bearing arbitrary payloads cannot enter the summary, and older runners still execute through their supported protocol with unavailable new fields. [FR-005, FR-008, FR-009]

### Edge Cases

- Failed, cancelled, lost and abandoned attempts retain observed work; reconciliation must not prolong a finished execution interval.
- Resumed sessions and fallback invocations can reuse model/session identities; cumulative counters must not be added as deltas.
- Cache read/write counters are provider-specific: totals use non-overlapping token categories, and unsupported categories remain unknown.
- A job with mixed known and unknown consumption shows a known subtotal labelled partial, not a falsely complete total.
- Missing historical cost cannot be inferred from existing coerced zero fields. Existing records are not backfilled with invented usage.
- Long model names, multiple invocations, and very small nonzero costs remain readable on mobile; formatting cannot silently round a positive cost to zero.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The job detail MUST show runtime/model and reasoning effort or thinking budget for each executed invocation; prefer reported actual model identity, otherwise label configured identity. Provider default, not applicable, and unavailable MUST be distinct when supported by evidence.
- **FR-002**: Job duration MUST be execution time summed across claimed execution attempts, including setup and publication within an attempt, excluding pre-claim queue time and gaps between attempts. Running duration advances; duration freezes when execution ends, including loss/cancellation, and is not extended by later reconciliation.
- **FR-003**: Job detail MUST show total consumed tokens and available input, output, cache-read and cache-write breakdowns with explicit counting conventions. Provider snapshots, duplicate events, resumed sessions and retries MUST not double-count consumption.
- **FR-004**: Job detail MUST show approximate cost in USD from provider-reported cost when present, otherwise a documented, dated model-rate estimate when supported usage is complete. Sources MUST be identified; unknown model rates or incomplete needed usage MUST remain unavailable or a labelled partial subtotal. Estimates MUST not represent actual billing or subscription cost; pricing updates MUST not rewrite recorded historical estimates.
- **FR-005**: Unclaimed, running, terminal, historical and partially observed jobs MUST distinguish not started, so far, partial, unavailable and explicit zero; missing fields MUST never become zero. Other job states, outcomes and actions MUST retain their existing behavior.
- **FR-006**: Each attempt MUST preserve the execution identity/settings and consumption of every model invocation, including fallbacks and continuations. The summary MUST aggregate all observed attempts of this job only; a console re-run starts a separate job total.
- **FR-007**: Service information MUST remain available for retained job/attempt records independently of log/event truncation, pruning and process restarts.
- **FR-008**: Service information MUST keep existing workspace authorization and lease fencing, accept only bounded non-secret identity/settings and finite nonnegative consumption values, and never transmit provider credentials, raw transcripts or arbitrary runtime payloads.
- **FR-009**: New telemetry contracts MUST be versioned consistently on plane and runner with a compatible rollout; existing supported runners and older job responses MUST continue to work with unavailable new fields.

### Key Entities

- **Job service summary**: One job's execution duration and observed token/cost totals, completeness labels and source provenance, with no consumption inherited from other jobs.
- **Attempt**: One fenced claim of a job, its execution interval, durable consumption and executed invocations.
- **Invocation**: An actual provider runtime launch or continuation, with stable accounting identity, observed/configured model and explicit reasoning settings; cumulative usage is normalized before aggregation.
- **Cost estimate**: Immutable observed estimate with USD value, reported or rate-table source, model and dated pricing basis where applicable.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Operators can read all four requested categories directly in the job description for a fully observed fixture, without opening logs or JSON.
- **SC-002**: The duplicate/resume/retry fixture produces exactly 20 tokens and duration equals only the summed execution intervals.
- **SC-003**: All missing/zero/partial fixtures remain distinguishable, and positive small costs are displayed as positive.
- **SC-004**: The same terminal service summary survives event pruning and restart while foreign-workspace access remains 404.
- **SC-005**: The service summary and attempt breakdown are readable at 1280×900 and 390×844 and expose labels programmatically for assistive technology.

## Assumptions

- "Job description" means the Autop console job detail page. The user confirmed this scope on 2026-09-30; GitHub issue/PR descriptions and comments are out of scope.
- Type is feature and priority P2; no blocker, human-only task or incompatible removal is requested.
- Primary issue repository is `autop-dev/atc` because durable job/API semantics belong there; implementation also changes `autop-dev/runner` and `autop-dev/web`.
- Existing provider telemetry is reused, with a small static documented rate mapping for supported models where needed. No live pricing fetch, billing integration, budget alerts or analytics dashboard is introduced.
- No bulk historical backfill is required; historical information is surfaced only when its provenance and completeness can be established.
