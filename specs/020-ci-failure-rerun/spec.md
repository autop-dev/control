# Feature Specification: Classify non-code CI failures and rerun them with backoff

**Feature Branch**: `020-ci-failure-rerun` (feature identifier; authored on control's main)
**Created**: 2026-10-08
**Status**: Ready
**Input**: User description: "We need improve ci_fix, which will detect, that the reason of job failure is not the code, but the network, github, billing problem or something else and just restart needed. With the exponential retry."

## Context

When a workflow run on a reactive pull request ends in failure, the plane queues one `ci_fix` job for the PR. The runner's agent is told the checks failed, reads them, finds the root cause, fixes the code and pushes. The plane charges one code-fix attempt when the job is claimed, refunds nothing, and after two attempts without a submitted fix hands the PR to a human (`ci-fix-retry-cap`). A submitted fix never means green: only the PR's own checks say that.

Some failures have nothing to do with the code: a GitHub Actions or API incident, a hosted runner that never started or lost contact with the service, a network, DNS or package-registry failure during a job, a third-party service the pipeline uses being down, or the organisation's Actions spending limit or a failed payment. Today the agent either makes a pointless change or exits without progress, the attempt is charged, and the PR ends needs-human although a rerun of the failed jobs would have been enough.

The operator decided on 2026-10-08: the classification is made by the runner's `ci_fix` agent only (the plane computes no verdict); a non-code verdict makes no commit and is reported as a structured classification with a category and bounded evidence; the plane re-runs the failed jobs itself, as the Autop ATC App, which requires the App to gain *Actions: write* (an operator-only change, a human task); the schedule is at most six reruns with exponential backoff starting at five minutes and doubling (5, 10, 20, 40, 80, 160 minutes, jitter allowed), kept durably in the plane's database; infrastructure classifications never consume the two code-fix attempts; a billing verdict escalates at once and schedules nothing; after the sixth rerun still fails, the plane escalates naming the category and evidence; a green head ends the sequence and a new commit starts a fresh one. The wire contract is in `contracts/protocol.md`; the plane's rerun and schedule contract is in `contracts/rerun.md`.

## Clarifications

### Session 2026-10-08

- Q: Who classifies? → A: The runner's `ci_fix` agent only, from the failing checks and logs it already reads; the plane validates the shape and vocabulary of the verdict and never derives one from logs or run metadata.
- Q: How does the plane rerun? → A: It calls GitHub's "re-run failed jobs" on every failed workflow run of the PR head, as the Autop ATC App, which must hold *Actions: write*. Granting it (App settings, then accepting the new permission on the organisation installation, then the registration document) is a `human-task`; until it is done, a classified infrastructure failure is escalated to a human with that reason instead of being rerun.
- Q: What is the retry policy? → A: Six reruns per PR head, due 5, 10, 20, 40, 80 and 160 minutes after the classification that schedules each (a cumulative wait of 2 h 35 min before the sixth), each delay extended by at most ten percent of jitter. The seventh classification on the same head escalates `ci-rerun-cap`. Reruns are counted separately from the two code-fix attempts, which an infrastructure or billing classification refunds. The schedule lives in PostgreSQL and is executed by the plane's existing loops; a green head ends the sequence; a new commit on the PR starts fresh.
- Q: Billing? → A: `spending_limit` and `payment_failed` verdicts escalate needs-human immediately with a billing reason and schedule no rerun; a person fixes billing and re-runs the jobs or pushes.
- Q: Does the agent still fix code failures? → A: Yes, unchanged: a code verdict means the agent fixes and pushes as today, with today's charge, cap and "fix submitted; CI unverified" status.
- Q: Which failures are in scope? → A: Failed workflow runs on reactive PRs, as today. Default-branch failures keep control C24's outage-first triage; cancelled and timed-out runs, runs on non-reactive PRs and the console are out of scope.
- Q: Protocol? → A: The terminal report of a `ci_fix` gains an optional `ci_failure` object; the range is widened in atc and runner in the same change set to the next unused version above spec 018's (expected 15). An older runner never sends the field and keeps today's behaviour; no `min_protocol` is needed.
- Inferred, stated for veto: type feature; priority P2; an epic with `Integration branch: epic/020-ci-failure-rerun` in atc and runner, four sub-issues (two atc stories, one runner story, one human task); backwards compatible beyond the negotiated bump; the core's `ci_fix` semantics are preserved and every divergence is recorded in `DECISIONS.md`.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Re-run the failed jobs of a PR head on the plane (Priority: P1)

As the control plane, I want a durable, fenced plane action that re-runs the failed jobs of every failed workflow run of one PR head as the Autop ATC App, so that a later classification can schedule reruns without any in-memory timer and without ever replaying a rerun blindly.

**Why this priority**: It is the mutation every other story relies on, and it ships inert: nothing plans the action until User Story 2 lands, so it can be tested and released on its own.

**Independent Test**: With the existing fake GitHub and disposable PostgreSQL fixtures, plan the action directly for a PR with two failed runs and one green run, run the plane's action loop, and assert which runs were rerun, what the row records, and that re-executing the row (a reconciliation) reruns nothing a second time; repeat with a moved head, a closed PR, a `needs-human` label, a changed sequence, a paused project and an installation without *Actions: write*.

**Acceptance Scenarios**:

1. **Given** a scheduled rerun for PR head `H` of an open reactive PR, two completed workflow runs on `H` with conclusion failure, one with conclusion success and one still in progress, **When** the action becomes due and runs, **Then** exactly the two failed runs get a "re-run failed jobs" request, the successful and the in-progress run get none, and the row's result lists the rerun run ids. [FR-010, FR-011]
2. **Given** that same row interrupted after its first request, **When** it is handed out again (a reconciliation), **Then** it re-reads the runs first, the run already queued or in progress is left alone, and only a run still completed-with-failure is requested. [FR-012]
3. **Given** a scheduled rerun whose PR head has moved, whose PR is closed, or whose PR carries `needs-human`, **When** the action runs, **Then** no rerun request is made and the row ends with a note naming the reason. [FR-013]
4. **Given** a scheduled rerun whose sequence record no longer matches it (a green head reset it, or a later classification advanced it), **When** the action runs, **Then** no rerun request is made and the row ends with a note that it is stale. [FR-013]
5. **Given** the project is paused or the organisation's Autop ATC installation lacks *Actions: write*, **When** the action runs, **Then** no request is made; for the missing permission the PR is escalated needs-human with the `ci-rerun-unavailable` reason naming the permission to grant. [FR-014, FR-023]
6. **Given** GitHub answers a rerun request with a server error, **When** the action runs, **Then** the row is retried on the outbox's bounded schedule and the next attempt reconciles first. [FR-012]

---

<a id="user-story-2"></a>

### User Story 2 - Settle a classified ci_fix report: refund, schedule with backoff, escalate (Priority: P1)

As a project operator, I want a `ci_fix` report that classifies the failure as infrastructure or billing to refund the code-fix attempt, schedule a rerun of the failed jobs with exponential backoff (or escalate billing at once), stop at six reruns with a needs-human hand-off that names the category and evidence, and explain each step on the PR, so that a flaky or unavailable CI never spends the two code-fix attempts and never leaves the PR silently idle.

**Why this priority**: It is the behaviour the operator asked for; it consumes User Story 1's action and defines the wire field User Story 3 produces.

**Independent Test**: With the existing fake GitHub, fake runner reports and disposable PostgreSQL fixtures, claim `ci_fix` jobs and post terminal reports carrying each kind of `ci_failure` and each kind of malformed one; assert the counters, the job state and note, the planned actions with their due times, the escalations and their reasons; replay green and red workflow-run deliveries and new PR heads; claim `ci_fix` while a rerun is pending.

**Acceptance Scenarios**:

1. **Given** a claimed `ci_fix` (code-fix attempts charged to 1) and a report whose `ci_failure` says `infrastructure` / `github_outage` with evidence, whose remote head did not move and whose run ended successfully, **When** the plane settles it, **Then** the code-fix charge is refunded to 0, the rerun sequence for that head is at 1, a rerun action for that head is planned due 5 minutes later (plus at most 10 % jitter), a PR comment explains the classification, the evidence and the schedule, the job ends `succeeded` with a note naming the category and "rerun 1/6", and no `needs-human` label is added. [FR-004, FR-005, FR-006, FR-008, FR-016]
2. **Given** the same head classified again after the first rerun failed, **When** settled, **Then** the sequence is at 2 and the rerun is due 10 minutes later; the third, fourth, fifth and sixth classifications schedule 20, 40, 80 and 160 minutes. [FR-006]
3. **Given** a head whose sequence is at 6, **When** a seventh infrastructure classification is settled, **Then** no rerun is planned, the PR is escalated needs-human with the `ci-rerun-cap` reason that names the category, the evidence and the six reruns, and the job ends `needs_human`. [FR-007]
4. **Given** a report whose `ci_failure` says `billing` / `spending_limit`, **When** settled, **Then** the code-fix charge is refunded, no rerun is planned, the PR is escalated needs-human with the `ci-billing-hold` reason naming the category and evidence, and the job ends `needs_human`. [FR-009]
5. **Given** a head at sequence 3 and a green workflow-run delivery after which the head's complete check rollup is success, **When** the delivery is handled, **Then** the sequence record is removed; **Given** the rollup still has a failing or pending check, **Then** the record stays. [FR-017]
6. **Given** a head `H1` at sequence 2 and a `ci_fix` for the PR's new head `H2` classified as infrastructure, **When** settled, **Then** the sequence restarts at 1 for `H2` with a 5-minute delay. [FR-018]
7. **Given** a rerun action pending for the PR's current head, **When** another failed workflow run of that head queues a `ci_fix`, **Then** the job is created already `skipped` with the note "CI rerun pending" and no agent runs; **Given** the pending action is for an older head, **Then** the job is created as today. [FR-019]
8. **Given** a report whose `ci_failure` has an unknown category, an inconsistent cause and category, a non-object value, a moved remote head or a run that did not end successfully, **When** settled, **Then** the classification is ignored, the report is settled exactly as today (a failed attempt whose charge stays, or a submitted fix) and the note records that the classification was ignored. [FR-003, FR-020]
9. **Given** a report from a runner negotiated below the new protocol version (no `ci_failure`), **When** settled, **Then** every state, counter, status and action equals today's. [FR-020]
10. **Given** the organisation's Autop ATC installation lacks *Actions: write*, **When** an infrastructure classification is settled, **Then** the charge is refunded, no rerun is planned and the PR is escalated needs-human with the `ci-rerun-unavailable` reason naming the permission. [FR-014]
11. **Given** the existing `ci_fix` suite (submitted fix, no published fix, cancelled, exhausted, crash cap), **When** it runs, **Then** every expectation is unchanged. [FR-020]

---

<a id="user-story-3"></a>

### User Story 3 - Classify the failure on the runner before fixing (Priority: P2)

As a project operator, I want the `ci_fix` agent to decide, from the failing checks and logs, whether the failure is caused by the PR's code or by infrastructure or billing, and in the latter case to change nothing and report a structured verdict, so that the plane can rerun instead of fixing.

**Why this priority**: It produces the wire field User Story 2 consumes; until it lands, every `ci_fix` behaves as today.

**Independent Test**: With the runner's fake CLI and fake plane, run `ci_fix` under scenarios where the fake agent writes a valid verdict, an invalid one, a verdict plus a push, and no verdict; assert the terminal report, the prompt text and the advertised protocol range; assert that a stale verdict file left in a reused worktree is removed before the agent starts.

**Acceptance Scenarios**:

1. **Given** a `ci_fix` whose agent writes a valid verdict (`infrastructure` / `runner_unavailable`, evidence, failing check names) and makes no commit, **When** the run ends, **Then** the terminal report is `succeeded`, carries `ci_failure` with the cause, category, the evidence redacted and cut to the bound, and the check names, reports the remote head unchanged, and the status fact names the category instead of claiming a fix. [FR-001, FR-002, FR-021]
2. **Given** a `ci_fix` whose agent pushes a fix and also writes a verdict, **When** the run ends, **Then** the report is today's submitted fix and carries no `ci_failure`. [FR-002]
3. **Given** a verdict whose category is unknown, whose cause and category disagree, whose evidence is not text, or which is not a JSON object, **When** the run ends, **Then** the report carries no `ci_failure`, notes why the verdict was ignored, and is otherwise today's "no published fix" failure. [FR-003]
4. **Given** a reused worktree holding a verdict file from an earlier run, **When** a new `ci_fix` starts, **Then** the file is removed before the agent runs, and a run that writes no verdict reports no `ci_failure`. [FR-002]
5. **Given** a `ci_fix` prompt, **When** it is built, **Then** it tells the agent to classify first, names the categories and the verdict file, says a non-code verdict means no change and no commit, and says a billing failure must not be worked around; today's fix instructions follow unchanged. [FR-001]
6. **Given** the runner and the plane both at the new protocol version, **When** the runner registers, **Then** that version is negotiated and the CLI prints the widened range; **Given** a plane at the previous version, **Then** the previous one is negotiated and the runner still writes no `ci_failure` into a report the plane would ignore. [FR-015]

---

<a id="user-story-4"></a>

### User Story 4 - Grant Autop ATC the Actions: write permission (Priority: P2, human task)

As the operator, I grant the Autop ATC GitHub App *Actions: read & write* (repository permission), accept the new permission on the `autop-dev` organisation installation, and record it in the App registration document, so that the plane may re-run failed jobs.

**Why this priority**: Without it every infrastructure classification ends as `ci-rerun-unavailable`; nothing else in the epic depends on it to be implemented or tested.

**Independent Test**: The installation's permission set shows `actions: write`; a manual "re-run failed jobs" request with an installation token of the App on a test repository answers 201; the registration document names the permission.

**Acceptance Scenarios**:

1. **Given** the App settings page of Autop ATC, **When** the operator sets *Actions* to *read & write* and saves, **Then** the organisation installation shows a pending permission request. [FR-022]
2. **Given** the pending request, **When** the operator accepts it on the `autop-dev` installation, **Then** the plane's stored installation permissions show `actions: write` after the installation webhook, and the registration document's Autop ATC row says *Actions: read & write (re-run failed jobs, spec 020)*. [FR-022, FR-023]

---

### Edge Cases

- A failure with several failed workflows on one head produces one `ci_fix` (today's one live job per PR); the rerun action re-runs the failed jobs of every failed run of the head, so the second workflow's late failure delivery is skipped by the pending-rerun gate rather than classified twice.
- A rerun request for a run that has no failed jobs any more (a person reran it meanwhile) is not made: the action re-reads each run and only requests a completed run whose conclusion is failure.
- A person's manual rerun or push during the backoff is honoured: a moved head makes the action a no-op; a green rollup removes the sequence; a `needs-human` label holds the action.
- A classification whose evidence exceeds the bound is cut at the bound by the runner and again by the plane; a verdict that names a check not among the failing checks is still valid (names are evidence, not a key).
- The code-fix charge is refunded only when nobody charged the PR's counter since the claim, as the existing refund rule says; a concurrent charge keeps the counter as it is.
- A billing verdict does not touch an existing rerun sequence; the next human action (a push, a green run) resets it as usual.
- A runner that classifies but lost its lease reports nothing the plane accepts, as today.
- The plane never reads workflow logs: the only Actions reads it makes are the runs of one head (already permitted) and the only write is the rerun request.
- Reruns past GitHub's own rerun window (30 days) or a run GitHub refuses to rerun answer an error: the action fails permanently for that row with the GitHub status, the group stops, and the next classification schedules the next attempt normally.

## Requirements

### Functional Requirements

- **FR-001**: The `ci_fix` agent MUST be instructed to classify the failure before changing anything: `code` (fix as today), `infrastructure` (`github_outage`, `runner_unavailable`, `network`, `external_service`) or `billing` (`spending_limit`, `payment_failed`); a non-code verdict is written to a verdict file in the worktree with the category, a short evidence text and the failing check names, with no commit and no push. [US3-S1, US3-S5]
- **FR-002**: The runner MUST remove any verdict file before the agent starts, read and remove it after the run, and report `ci_failure` only when the verdict is valid, the run ended successfully and the PR's remote head did not move; a submitted fix always wins over a verdict. [US3-S1, US3-S2, US3-S4]
- **FR-003**: Both the runner and the plane MUST validate a verdict against the fixed vocabulary (cause, category and their consistency), bound and redact its evidence, and ignore an invalid one with a recorded reason, settling the report as today. [US3-S3, US2-S8]
- **FR-004**: A valid infrastructure or billing classification MUST refund the code-fix attempt charged at claim, under the existing refund rule. [US2-S1, US2-S4]
- **FR-005**: An infrastructure classification MUST advance the PR head's rerun sequence and plan one rerun action for that head in the same transaction as the settle. [US2-S1]
- **FR-006**: The rerun action's due time MUST be 5 × 2^(n−1) minutes after the classification for sequence position n (5, 10, 20, 40, 80, 160), plus a jitter of at most ten percent of that delay; the delay MUST be stored on the planned action, never in process memory. [US2-S1, US2-S2]
- **FR-007**: The seventh infrastructure classification on one head MUST plan no rerun and escalate the PR needs-human with `ci-rerun-cap`, naming the category, the evidence and the six reruns. [US2-S3]
- **FR-008**: Each scheduled rerun MUST be explained once on the PR (classification, evidence, which rerun of six, when it is due, how the sequence ends), and the `ci_fix` job's note MUST name the category and the rerun position. [US2-S1]
- **FR-009**: A billing classification MUST plan no rerun and escalate the PR needs-human at once with `ci-billing-hold`, naming the category and evidence. [US2-S4]
- **FR-010**: The rerun action MUST request "re-run failed jobs" for every completed workflow run of the head whose conclusion is failure, as the Autop ATC App, and record the rerun run ids. [US1-S1]
- **FR-011**: The rerun action MUST NOT request a rerun for a run that is successful, cancelled, queued or in progress. [US1-S1]
- **FR-012**: Every attempt of the rerun action after the first MUST re-read the runs before requesting anything, and a server error MUST be retried on the outbox's bounded schedule. [US1-S2, US1-S6]
- **FR-013**: Before any request the rerun action MUST confirm its claim is current, the PR is open, its head equals the scheduled head, it carries no `needs-human`, and the durable sequence record still matches the action's head and position; any mismatch ends the action without a request and with a note. [US1-S3, US1-S4]
- **FR-014**: When the organisation's Autop ATC installation lacks *Actions: write*, the settle MUST escalate `ci-rerun-unavailable` instead of scheduling, and the action, finding the permission missing at run time, MUST escalate the same way instead of requesting. [US1-S5, US2-S10]
- **FR-015**: The runner protocol range MUST be widened in atc and runner in the same change set to the next unused version above spec 018's; the new field is optional and an older runner keeps today's behaviour without `min_protocol`. [US3-S6]
- **FR-016**: An infrastructure or billing classification MUST NOT add `needs-human` except through FR-007, FR-009 and FR-014. [US2-S1]
- **FR-017**: A green workflow-run delivery whose head's complete check rollup is success MUST remove the head's rerun sequence record. [US2-S5]
- **FR-018**: A classification for a head different from the sequence record's MUST restart the sequence at 1. [US2-S6]
- **FR-019**: While a rerun action is pending for the PR's current head, a new `ci_fix` for that head MUST be created `skipped` with the note "CI rerun pending" instead of running an agent. [US2-S7]
- **FR-020**: Reports without a valid `ci_failure` MUST produce identical states, counters, statuses, actions and notes as before this feature. [US2-S8, US2-S9, US2-S11]
- **FR-021**: No log excerpt, transcript or secret MAY cross the protocol: the evidence is the agent's own bounded summary, redacted by the runner and again by the plane. [US3-S1]
- **FR-022**: The Autop ATC App MUST be granted *Actions: read & write* and the organisation installation MUST accept it (human task). [US4-S1, US4-S2]
- **FR-023**: The App registration document MUST record the permission and its purpose, and the plane MUST read the live installation permissions rather than assume them. [US1-S5, US4-S2]

### Key Entities

- **Verdict (`ci_failure`)**: cause (`infrastructure` | `billing`), category (one of six), evidence (text, at most 600 characters after redaction), checks (at most 20 failing check names of at most 120 characters). Produced by the agent, validated by the runner and the plane.
- **Rerun sequence**: per (repository, PR) record keyed to one head: position (0–6), head, category, the last schedule; reset by a green rollup, restarted by a new head.
- **Rerun action**: a durable plane action for (repository, PR, head, position) with its due time; executes the GitHub rerun requests under the fences of FR-013.
- **Escalation reasons**: `ci-billing-hold`, `ci-rerun-cap`, `ci-rerun-unavailable`, beside today's `ci-fix-retry-cap`.

## Success Criteria

- **SC-001**: Every acceptance scenario has a named test (seventeen in the atc suite with disposable PostgreSQL and fake GitHub, six in the runner suite with the fake CLI and plane) and passes; the human task has a recorded manual check.
- **SC-002**: A PR whose only problem is a CI outage reaches green without a human and without consuming a code-fix attempt whenever the outage ends within the sequence's window (about 5 h 15 min from the first classification to the sixth rerun's start).
- **SC-003**: A PR whose CI is red because of billing carries `needs-human` with a billing reason within one `ci_fix` run, and no rerun is ever requested for it.
- **SC-004**: No rerun request is ever made twice for the same run attempt, for a moved head, a closed PR, a held PR or a stale schedule, under interruption and retry.
- **SC-005**: The only wire-visible change is the optional `ci_failure` object with the widened protocol range; no database schema change, no console change, no new label.

## Assumptions

- GitHub's "re-run failed jobs" request needs the App's *Actions: write* repository permission and answers 201; the plane already reads workflow runs with *Actions: read*.
- The Autop Coder App already holds *Actions: read* (D40), so the agent's reading of check logs on the runner is unchanged.
- The plane's existing outbox of plane actions is the durable timer: a planned action with a due time is claimed by the plane's action loop when due, retried on a bounded schedule, and reconciled on every later attempt.
- Commit statuses posted by the plane remain subject to the existing *Commit statuses: write* skip; the PR comment and the escalations are the human-visible evidence.
- Spec 018's protocol number is released before this feature's atc settle story merges to main; this feature takes the next version (expected 15) and the DECISIONS record notes any renumbering.
