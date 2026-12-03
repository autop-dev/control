# Feature Specification: Pre-review job state reports the run, not the gate

**Feature Branch**: `017-pre-review-job-state` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "Currently pre_review job has status failed even it job itself successfully with "requested_changes" verdict. THis is wrong. it should have succeeded status."

## Context

Under C15 a `pre_review` job runs a second model over a coder's draft PR; BLOCKING findings go to a bounded repair; and only a fresh approval of the current head marks the draft ready. When the reviewer requests changes, the runner's run is complete and healthy: it reports `succeeded` with a `pre_review` block whose `result` is `verdict`, the verdict `REQUEST_CHANGES`, and, when blockers existed, a `fix` block that either pushed a repair or declined it with a rationale. The plane then correctly withholds publication (the draft stays a draft) but also turns that complete run into a failed job: the verdict poster flags the withheld result as a job failure, the attempt is recorded as `failed`, and the settle returns `failed` with either "pre-review requires approval after repairs; still draft" or, when the repair pushed, the retry note "pre-review repair incomplete — retryable" and a pending commit status. The console lists these jobs under "Needs attention", the retrospective counts them as incidents, and the operator cannot tell a reviewer that did its job from a reviewer that crashed.

Two signals are being conflated. The job state says whether the run did what it was dispatched to do; the GitHub commit status `pre_review` on the reviewed head and the draft's readiness say whether the head passed the gate. A changes-requested pre-review is a successful run whose gate result is "not yet": the job should end `succeeded`, with a note that says why the draft is still held, while the gate, the per-head attempt budget and every failure path keep today's behaviour.

## Clarifications

### Session 2026-10-07

- Inferred, stated for veto: scope is `autop-dev/atc` only (the runner already reports the run as `succeeded`; the console renders whatever state the plane records); type fix; priority P2; backwards compatible (no protocol, schema, runner or console change); no human-only step; one story.
- Inferred: the GitHub commit status on the reviewed head keeps today's state (`failure` when nothing was pushed, `pending` when a repair was pushed), because that status is the gate signal on the draft, not the run signal.
- Inferred: withheld *approvals* (head moved after review, PR closed or held, an implementation hold on the linked issue, a block not bound to this job) keep today's `failed` job state; they are outside this fix and listed under Out of Scope.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A changes-requested pre-review ends as a succeeded job that still holds the draft (Priority: P2)

As a project operator reading the console or the retrospective, I want a `pre_review` job whose reviewer produced a `REQUEST_CHANGES` verdict (with or without a completed repair) to end in state `succeeded` with a note explaining why the draft is still a draft, so that "needs attention" and incident lists contain only runs that did not complete, while the draft stays held exactly as today until a fresh review approves its current head.

**Why this priority**: A bounded correctness fix in one plane module pair; it removes false failures from the console, the retrospective evidence and the operator's triage without touching the publication gate, the attempt caps or the protocol.
**Independent Test**: With the existing `pre` world (fake GitHub, draft PR 12 at head `SHA`, disposable PostgreSQL), complete `pre_review` jobs with `REQUEST_CHANGES` blocks (no blockers; blockers with a pushed repair; blockers with a declined repair) and assert the job and attempt states, notes, commit statuses, the draft's unchanged state and labels, the `review_posts` row and the per-head counter; then replay the existing failure, retry and approval scenarios unchanged.

**Acceptance Scenarios**:

1. **Given** a draft PR at head `SHA` and a `pre_review` job completed by the runner as `succeeded` with a block `{result: "verdict", verdict: "REQUEST_CHANGES", blockers: false, note: "no blockers"}`, **When** the plane settles the report, **Then** the job state is `succeeded`, the job note is `pre-review requested changes; still draft`, the attempt row state is `succeeded`, the PR is still a draft with no `autop` label and no comment, the `review_posts` row is `withheld`, and the commit status `pre_review` on `SHA` is `failure` with that note. [FR-001, FR-002, FR-003, FR-005, FR-008]
2. **Given** the same draft and a job completed as `succeeded` with `verdict: "REQUEST_CHANGES"`, `blockers: true` and `fix: {ok: true, declined: false, pushed_sha: MOVED}` (the PR head is now `MOVED`), **When** the plane settles the report, **Then** the job state is `succeeded`, the job note is `pre-review repair pushed; awaiting a fresh review of the new head`, the commit status `pre_review` on `SHA` is `pending` with that note, the per-head counter keeps its charge (attempts 1) and its evidence head becomes `MOVED`, no card moves and no reviewer is requested. [FR-001, FR-003, FR-004, FR-005]
3. **Given** the same draft and a job completed as `succeeded` with `verdict: "REQUEST_CHANGES"`, `blockers: true` and `fix: {ok: true, declined: true, pushed_sha: ""}`, **When** the plane settles the report, **Then** the job state is `succeeded`, the job note is `pre-review repair declined; still draft`, the commit status on `SHA` is `failure` with that note, the PR stays a draft and the per-head counter is not reset. [FR-001, FR-003, FR-004, FR-005]
4. **Given** two consecutive `pre_review` jobs on the unchanged head `SHA` both settled as in scenario 1 or 3, **When** the sweep creates a third `pre_review` for that head, **Then** creation stops with `needs_human` and the existing `pre-review-head-attempt-cap` escalation: a succeeded changes-requested run buys no fresh per-head budget. [FR-004]
5. **Given** a job the runner reports as `failed` with `result: "fix_retryable"`, **When** the plane settles it, **Then** the job state is `failed` with the note `pre-review repair incomplete — retryable`, the commit status is `pending`, the charge is kept and the retrospective still lists the job as a `retrying` incident, exactly as today. [FR-006]
6. **Given** a job the runner reports as `failed` with `result` `fail_open`, `fix_failed` or `cancelled`, or whose reviewer runtime is unhealthy, **When** the plane settles it, **Then** the job state is `failed` and the draft, statuses and notes are as today. [FR-006]
7. **Given** a job completed as `succeeded` with an `APPROVE` verdict whose publication is withheld because the PR head moved after the review, or because the PR is closed or carries a hold label, **When** the plane settles it, **Then** the job state is `failed` as today and the draft stays a draft. [FR-007]
8. **Given** a job completed as `succeeded` with an `APPROVE` verdict, no blockers and no repair on the current open head, **When** the plane settles it, **Then** the PR is marked ready with the `autop` label, the card moves to Ready for Review, the per-head counter is reset, the status is `success`, and the job state is `succeeded`, exactly as today. [FR-002, FR-004]
9. **Given** the full atc suite, **When** it runs after the change, **Then** every existing pre-review, verdict, retry, runtime-health and retrospective test passes, with only the assertions deliberately added for scenarios 1–4 and 7. [FR-009]

### Edge Cases

- A `REQUEST_CHANGES` verdict without BLOCKING findings (the reviewer withheld approval on SHOULD/NIT findings alone) is scenario 1: no repair runs, the job succeeds, the draft stays held, and the per-head cap still bounds re-runs.
- An `APPROVE` verdict that nevertheless carries BLOCKING findings or a `fix` block is treated as not approved today and keeps being withheld; its job state follows the same rule as scenario 1 (the run succeeded). The runner only produces a `fix` block after blockers, so this is a defensive path.
- A `fix_failed` run with a partial `pushed_sha` (the runner reports `failed`) keeps today's retry handling: `failed`, the retry note, a pending status and the pushed head as the sequence head.
- The commit status for a pushed repair is set on the reviewed head (`SHA`), as today; the new head gets its own status from the next pre-review's claim.
- The retrospective selects incidents by job state; a succeeded changes-requested run is no longer an incident, while `fix_retryable` stays one.
- The console needs no change: the Jobs page's "Succeeded" filter and the job detail's state badge and status note render the recorded state and note.

## Requirements

### Functional Requirements

- **FR-001**: A `pre_review` job whose runner report is `succeeded` with a block bound to this job and `result: "verdict"` MUST end in job state `succeeded` whatever the verdict and whether or not a repair ran, pushed or declined. [S1, S2, S3]
- **FR-002**: The publication gate MUST be unchanged: only an `APPROVE` verdict with no blockers and no repair on the current open head marks the draft ready, adds the `autop` label, moves the card and requests obligatory reviewers; every other verdict records a `withheld` post and leaves the draft, labels and card untouched. [S1, S8]
- **FR-003**: The commit status `pre_review` on the reviewed head MUST keep today's state: `failure` when no repair was pushed, `pending` when a repair was pushed; its description MUST be the job note of FR-005. [S1, S2, S3]
- **FR-004**: Per-head attempt accounting MUST be unchanged: an unpublished verdict never resets the counter; a pushed repair's head becomes the sequence head without a reset; an approval resets it; the per-head cap hands an exhausted head to a human. [S2, S3, S4, S8]
- **FR-005**: The job note and the status description for a withheld `REQUEST_CHANGES` run MUST be exactly `pre-review requested changes; still draft` when no repair ran, `pre-review repair declined; still draft` when the repair declined without a push, and `pre-review repair pushed; awaiting a fresh review of the new head` when the repair pushed. [S1, S2, S3]
- **FR-006**: Every run the runner reports as `failed` (`fail_open`, `fix_failed`, `fix_retryable`, `cancelled`, `credential_invalid`, an unhealthy reviewer runtime) MUST keep today's job state, note, status and retry handling, including the `retrying` retrospective incident for `fix_retryable`. [S5, S6]
- **FR-007**: A withheld `APPROVE` (head moved, PR closed or held, implementation hold, block not bound to the job) MUST keep today's `failed` job state. [S7]
- **FR-008**: The attempt row's state MUST equal the runner's reported outcome for a changes-requested run (`succeeded`), so the job and attempt badges agree. [S1]
- **FR-009**: No change to the runner protocol range, the database schema, the runner package, the console, or any GitHub mutation path; existing tests pass with only deliberate assertion additions. [S9]

### Key Entities

- **Pre-review block**: the runner's `pre_review` outcome (`result`, `verdict`, `blockers`, `fix{ok, declined, pushed_sha}`, `note`), bound to repo, PR and head.
- **Posted record**: the plane's verdict-post result (`posted`, `withheld`, `failed`) and whether it fails the job.
- **Job state and note**: the plane's terminal record per job, rendered by the console and read by the retrospective.

## Success Criteria

- **SC-001**: Scenarios 1–4 and 7 have named tests in the atc suite; scenarios 5, 6, 8 and 9 are covered by existing tests that still pass.
- **SC-002**: A changes-requested pre-review no longer appears under the console's "Needs attention" filter nor in retrospective evidence; a retryable incomplete repair still does.
- **SC-003**: No draft PR is marked ready, labelled or moved by this change in any scenario where it was not before.
- **SC-004**: The change touches two atc production files and no other repository.

## Assumptions

- The runner's mapping (`result == "verdict"` → `succeeded`, everything else → `failed`) is the run signal the plane should trust; it is already enforced by the runner's tests.
- The core's job-state names for this stage (`succeeded`/`failed`/`retrying`) predate C15's draft-first order; under C15 a changes-requested pre-review is the expected happy path of a repair cycle, so reporting it as a failure is a porting artefact, not a preserved semantic. The decision is recorded in `DECISIONS.md`.

## Out of Scope

- Changing the commit status semantics (a `failure`/`pending` status on a withheld draft is the gate signal and stays).
- Reclassifying withheld approvals (head moved, closed/held PR, implementation hold) as `skipped` the way `pr_review` does; a follow-up may align them once the operator wants it.
- Any console copy, filter or rendering change; any runner or protocol change; retrospective selection rules beyond the natural effect of the state change.
