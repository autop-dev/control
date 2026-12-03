# Feature Specification: Hold escalation cause and re-run gate

**Feature Branch**: `026-hold-escalation-rerun-gate` (spec identifier; authoring on control main)
**Created**: 2026-10-09
**Status**: Ready for backlog; operator asked for both defects to be filed as P1 bugs on 2026-10-09
**Input**: Two plane defects observed on 2026-10-09 (atc#75, atc#82, atc#83). (1) A runner reported an implement run as blocked because it "could not verify implementation holds" (its agent CLI had failed with a provider error and its post-run hold read failed too); the plane moved the card to Blocked without a label or comment, and the next board sweep escalated the blocker-less Blocked card as a "freeform blocker" with the text "Blocked-card policy: this card is Blocked but has no structured `Blocked-by:` reference", so the operator read a wrong cause while the real one sat only in the console job note. (2) The console re-run of a terminal implement job is documented as going through the same gates as a fresh trigger, but the implement job builder checks no hold label, so a re-run of a `needs-human` issue ran a full implementation (about 13 minutes each) that the runner's own post-run hold guard then refused to publish, preserving a draft PR and ending `needs_human` again.

## Clarifications

### Session 2026-10-09

- The operator asked for both defects to be filed as bugs; priority P1 for both (they mislead operators and waste runner time on every occurrence). No open product question remains; the defaults below are authoring choices recorded in `DECISIONS.md`.

## User Scenarios & Testing

Both stories are plane-only (`autop-dev/atc`), one PR each, verifiable with the disposable PostgreSQL/API harness and fake GitHub calls. No runner wire message, schema, label set or GitHub App permission changes.

<a id="user-story-1"></a>

### User Story 1 - Escalate the real cause of an unverified hold ending (Priority: P1)

When a runner (or the plane's own terminal re-check) ends an implement run as blocked because the holds on the issue could not be read, the operator must learn that from the issue itself: one comment stating that the holds could not be verified, the runner's recorded cause and the runner that ran the job, plus the `needs-human` label, so the board sweep never later describes the same card as a freeform blocker.

**Why this priority**: P1. Every occurrence sends the operator to the wrong diagnosis ("add a structured blocker") while the actual fault (a broken runner login, a failed GitHub read) stays hidden in the console. It also spends the sweep's escalation budget on a card the plane already handed off.

**Independent Test**: With the outcome settlement harness and fake runner reports, settle an implement report whose run is `implementation_blocked` with the unverified sentinel and assert the planned outbox group; then run the board rules against the resulting card state and assert no freeform escalation. No live GitHub I/O.

**Acceptance Scenarios**:

1. **Given** an implement job claimed by runner `macmini-1` whose report is `implementation_blocked` with the result "could not verify implementation holds" and a recorded runner headline, **When** the plane settles the report, **Then** it plans, in one settlement group, an escalation on the worked issue under the existing unverified-hold policy whose text says the holds could not be verified before publication, includes the runner's name and the redacted recorded cause, and tells the operator to inspect the runner and either publish the draft by hand or remove `needs-human` and return the card to Todo; the card move to Blocked and the failing commit status are kept, and the job ends `needs_human`. [S1.1; FR-001, FR-002]
2. **Given** the same report settled twice (a redelivered terminal report) or an issue that already carries `needs-human`, **When** the plane settles or the outbox executes, **Then** at most one comment is posted on the issue and the label is present once; nothing is posted a second time. [S1.2; FR-003]
3. **Given** a Blocked card whose issue carries `needs-human` from scenario 1 and has no structured blocker, **When** the next board sweep runs, **Then** the sweep posts no "Blocked-card policy" freeform escalation for that card and leaves it Blocked; and a card the plane did not hand off (a person moved it to Blocked without a blocker and without a label) still receives today's freeform escalation. [S1.3; FR-004]
4. **Given** an implement report that is `implementation_blocked` with a confirmed hold reason (a `needs-human`, `human-task` or `blocked-on-question` label on the issue, or an open dependency) or a `paused-on-question` report, **When** the plane settles it, **Then** today's behaviour is unchanged: the card moves to Blocked, the job ends `needs_human` with that reason as its note, and no new comment or label is added. [S1.4; FR-005]
5. **Given** the plane's own terminal re-check could not read the holds (no usable installation token or a rejected read), **When** the runner's report is rewritten with the unverified sentinel, **Then** settlement escalates exactly as in scenario 1, with the recorded cause naming the plane-side verification. [S1.5; FR-001, FR-002]

<a id="user-story-2"></a>

### User Story 2 - Refuse to build an implement job for a held issue (Priority: P1)

Every path that builds an implement job for an issue (console re-run, board sweep pick, P0 webhook, question resume) must refuse while the issue is held, with a reason the console can show, instead of running a full implementation that the runner's publication guard will stop at the end.

**Why this priority**: P1. A re-run of a held issue costs a full agent run (about 13 minutes each on 2026-10-09), produces a draft the hold then strands, and ends `needs_human` again, so the operator sees the same state after waiting; the console's stated contract ("labels, holds, caps apply as for a fresh trigger") is false today.

**Independent Test**: With the API harness, fake GitHub issue reads and a terminal implement job, POST the console re-run for an issue carrying each hold and assert the 422 reason and that no job row is created; then build through the sweep pick and the P0 intake path with the same issue state and assert the same refusal. No live GitHub I/O.

**Acceptance Scenarios**:

1. **Given** a terminal implement job for issue #82 whose live GitHub issue carries `needs-human`, **When** a signed-in tenant re-runs it from the console, **Then** the request is refused with HTTP 422 and a reason naming the issue, the label, and the action to take (remove the label and return the card to Todo), and no new job exists for the issue. [S2.1; FR-006, FR-008]
2. **Given** an issue carrying `human-task`, an issue whose parent epic carries `human-task`, or an issue carrying `blocked-on-question`, **When** an implement job is built for it by any path, **Then** the build is refused with a reason naming that hold, and no job is created. [S2.2; FR-006, FR-007]
3. **Given** an issue whose labels cannot be read from GitHub, **When** an implement job is built for it, **Then** the build is refused with a reason saying the holds could not be verified (unknown is not clear), and no job is created. [S2.3; FR-007]
4. **Given** an issue with no hold label and no `human-task` parent, **When** an implement job is built by the console re-run, the sweep pick, the P0 webhook path or the question resume, **Then** the job is created exactly as today (same packet, base, epic, priority and idempotency key), and the existing refusals (pull request number, pending exact-SHA recovery, repo outside the project, unresolvable spec) still apply in their current order. [S2.4; FR-008, FR-009]
5. **Given** a pending exact-SHA credential recovery (a no-agent republish of a kept commit), **When** it is built, **Then** the new hold refusal does not apply to it; its own hold check at publication is unchanged. [S2.5; FR-009]

### Edge Cases

- A report whose result text is the unverified sentinel but whose subtype is not `implementation_blocked` is not an unverified-hold ending; it keeps today's classification.
- The runner's recorded cause may be empty: the escalation then says the runner recorded no reason, and still names the runner.
- The runner name may be unknown to the plane (a removed runner): the escalation names the runner id instead and never another runner's name.
- The escalation text and the console job note are redacted with the existing redaction before posting; no token, authenticated URL or packet content appears.
- A `needs-human` label removed by a person between settlement and outbox execution: the outbox still posts the comment and re-adds the label for this hand-off (it is the plane's own, not the removed one); a person removing it afterwards resolves it as today.
- The sweep's freeform rule already skips cards carrying `needs-human`; the fix orders the escalation ahead of the card move so a sweep between the two sees the label first, or sees the card still In Progress.
- The hold gate reads the live issue once; it must not add a second GitHub read for the labels when the builder already reads the issue.

## Requirements

### Functional Requirements

- **FR-001**: The plane MUST, when settling an implement report whose run is `implementation_blocked` with the unverified-hold sentinel (from the runner or from its own terminal re-check), plan an escalation on the worked issue under the existing `implement-hold-unverified` policy in the same settlement group as the Blocked card move and the failing commit status. [S1.1, S1.5]
- **FR-002**: The escalation text MUST state that the holds could not be verified before publication, name the runner that ran the attempt (name when known in the workspace, otherwise id), include the redacted recorded cause (or say none was recorded), and give the operator's next steps; it MUST contain no secret, token, authenticated URL or packet content. [S1.1, S1.5]
- **FR-003**: The escalation MUST be idempotent per job: a replayed report, a retried outbox row or an issue already labelled `needs-human` results in at most one comment and one label. [S1.2]
- **FR-004**: The board sweep MUST NOT post the freeform "Blocked-card policy" escalation for a Blocked card whose issue carries `needs-human`; cards a person blocked without a blocker or label keep today's freeform escalation. [S1.3]
- **FR-005**: Confirmed hold endings (label holds, open dependencies, `paused-on-question`) MUST keep today's settlement: card Blocked, job `needs_human` with the reason as note, no new comment or label. [S1.4]
- **FR-006**: The implement job builder MUST refuse an issue that carries `needs-human`, `human-task` or `blocked-on-question`, or whose parent epic carries `human-task`, with a reason that names the hold and the action to take; the console re-run returns that reason with HTTP 422 and creates no job. [S2.1, S2.2]
- **FR-007**: The builder MUST fail closed: when the issue's labels or parent cannot be read, it refuses with a reason saying the holds could not be verified. [S2.2, S2.3]
- **FR-008**: The refusal MUST apply uniformly to every builder caller (console re-run, sweep pick, P0 webhook, question resume) without changing their existing behaviour for unheld issues, their idempotency keys, packets or the runner protocol. [S2.1, S2.4]
- **FR-009**: The exact-SHA credential recovery build MUST be exempt from the new refusal, keeping its own publication-time hold check; the builder's existing refusals keep their order. [S2.4, S2.5]

### Key Entities

- **Implement report**: the runner's terminal outcome for an implement job; its run carries a subtype, a result text and a recorded headline. The unverified-hold sentinel is the fixed result text "could not verify implementation holds".
- **Escalation**: a planned outbox action that posts one marked comment on an issue and adds `needs-human`, recorded under a policy id; idempotent per dedup key.
- **Hold**: a `needs-human`, `human-task` or `blocked-on-question` label on an issue, a `human-task` label on its parent epic, or an open native/body dependency; a hold keeps an issue from being picked and from being published.
- **Implement job builder**: the single function every trigger path uses to turn an issue into an implement job; a refusal is a `Rejected` reason the console maps to HTTP 422.

## Success Criteria

### Measurable Outcomes

- **SC-001**: After an unverified-hold ending, the issue carries exactly one plane comment that names the runner and the recorded cause, and the "Blocked-card policy" text never appears on that issue for that ending (0 occurrences across the settlement and the following sweeps in the harness).
- **SC-002**: A console re-run of a held issue is refused in the same request with a reason the operator can act on; the plane creates 0 jobs and spends 0 runner minutes on it (today: one full run, about 13 minutes).
- **SC-003**: Every existing hold, pick, settlement, intake and console test keeps passing unchanged except for assertions the two stories explicitly supersede.
- **SC-004**: No runner protocol range bump, schema migration, new label or GitHub App permission is needed; the fix deploys with the existing atc main CI path.

## Assumptions

- The plane already has an outbox `escalate` action that posts a marked comment, adds `needs-human`, skips the comment when the label is present and records the escalation; both stories reuse it and the existing `implement-hold-unverified` policy id rather than adding a new mechanism.
- The runner name is resolved from the attempt's runner id within the job's workspace, as the console job list already does; no new table.
- `blocked-on-question` counts as a hold for the builder because the question-resume path runs on the label's removal event and reads the live issue after removal; the plan verifies that path's ordering.
- Open dependencies (native blocked-by and `Blocked-by:` lines) are not checked at build time: the sweep already keeps such cards out of Todo, and the runner's publication guard plus the plane's terminal re-check keep enforcing them unchanged.
- Fixing the broken runner login that triggered the 2026-10-09 incident, console (web) presentation, and any runner-side change are out of scope.
