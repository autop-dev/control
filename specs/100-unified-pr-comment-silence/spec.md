# Feature Specification: Unified `@autop` comments on pull requests go silent

**Feature Branch**: `100-unified-pr-comment-silence`

**Created**: 2026-12-11

**Status**: Ready

**Input**: Operator bug report: "Direct comment does not work" on
stargaze-org/stargaze-serverless#815; "It was working previously."

**Repository**: `autop-dev/atc` only. Type: fix. Priority: P1.

## Background *(evidence)*

- Since atc #15 ("restore cross-repository parent routing", spec 096,
  deployed 2026-12-05 14:09 UTC) no unified `@autop` comment on a pull request
  has received a reply or started work. The last unified reply anywhere was
  2026-12-05 11:42 UTC (autop-dev/runner#2); before that the plane answered
  within seconds (a customer API pull request, 2026-12-02).
- On 2026-12-11 stargaze-org/stargaze-serverless#815 received
  `@autop please review pr` (16:40 UTC) and the exact shortcut
  `@autop review` (16:47 UTC). Neither produced a reply, a status or a job.
- Direct role handles (`@autop-reviewer`, `@autop-coder`) still work
  (a customer web pull request, 2026-12-09): they do not pass through the
  unified-comment policy guard.
- Code path: the unified-comment guard checks a native-parent hold for every
  target. Since #15 that check reads the target's native parent with a
  project-wide credential limited to issue reads. A pull request read through
  the issues API with an issues-only credential is refused by GitHub
  (assumed HTTP 403, "Resource not accessible by integration"; confirm in
  production logs). The guard classifies any non-404 failure as "policy
  unavailable", and recovery treats that as unknown and retries every 30
  seconds without a bound and without a reply. A 404 anywhere in the guard
  instead ends the request as "superseded", also without a reply.
- Before #15 the same read used the repository credential, and a pull
  request's 404 meant "no parent". GitHub pull requests cannot be native
  sub-issues.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A person's `@autop` on a pull request gets work or an answer (Priority: P1)

A person with write access comments `@autop review` (or any unified `@autop`
request) on an open pull request in a project's repository. The plane either
starts the requested work or tells them, in the same thread, why it did not.
It never stays silent because a policy read failed.

**Why this priority**: The unified handle is the documented way to talk to
Autop, and it has been broken for every customer on pull requests since
2026-12-05 with no feedback. The workaround (role handles) is undocumented for
most users.

**Independent Test**: Replay an `issue_comment` webhook carrying
`@autop review` on an eligible pull request against the plane with a fake
GitHub that refuses issues-only credentials on pull-request numbers, and
observe a queued review job; then make a policy read fail persistently and
observe exactly one in-thread refusal after the time bound.

**Acceptance Scenarios**:

1. **S1** **Given** an open, eligible pull request in a project repository
   and GitHub refusing an issues-only credential for that pull request's
   number on the issues API, **When** a person with write access comments
   `@autop review`, **Then** the request is validated, a `pr_review` job for
   that pull request's head is queued, and no native-parent read is made for
   the pull request.
2. **S2** **Given** an open issue in repository A whose native parent epic in
   repository B carries `needs-human`, **When** a person comments a unified
   `@autop` request on the issue, **Then** the request is refused as a policy
   hold exactly as spec 096 defines (cross-repository parent routing and the
   hidden-parent refusal are unchanged for issues).
3. **S3** **Given** a unified request whose policy validation keeps failing
   with an unavailable read, **When** fewer than 30 minutes have passed since
   the request was created, **Then** the plane retries on the existing
   30-second cadence, posts nothing, and starts no work.
4. **S4** **Given** the request of S3, **When** a retry runs 30 minutes or
   more after the request was created and validation is still unavailable,
   **Then** the request is recorded as refused with reason
   `policy_unavailable`, the existing in-thread refusal reply is posted
   exactly once, no work starts, and no further retry is scheduled.
5. **S5** **Given** a unified request whose validation succeeds on a retry
   before 30 minutes have passed, **When** that retry runs, **Then** the
   request proceeds normally and no refusal reply is posted.
6. **S6** **Given** a unified request whose source comment has been deleted,
   **When** validation reads the source and GitHub answers 404, **Then** the
   request ends as superseded without a reply (unchanged behaviour).
7. **S7** **Given** a unified request whose source comment is readable,
   **When** any other read during validation answers 404, **Then** the
   request is treated as policy unavailable (S3/S4), not as superseded.

### Edge Cases

- A request created before this fix and already looping for hours: on its
  next retry after deployment it is past 30 minutes, so it is refused once
  with the reply (S4) unless validation now succeeds (S1), in which case it
  proceeds.
- A pull request's comment that names an epic or issue in its text: the
  native-parent hold still does not apply to the pull request itself; the
  existing implementation-hold checks for the pull request are unchanged.
- An author without write access, or a repository no App covers: the existing
  silent refusals stay silent.
- Plane restart during the 30-minute window: the bound is measured from the
  request's creation time, so a restart neither resets nor extends it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The unified-comment policy guard MUST NOT read a native parent
  for a pull-request target; a pull request has no native-parent hold.
- **FR-002**: For issue targets the native-parent hold MUST behave exactly as
  spec 096 defines, including the project-wide issues-only credential, the
  cross-repository walk and the hidden-parent refusal.
- **FR-003**: When validation of a unified request is unavailable and 30
  minutes or more have passed since the request's creation, the plane MUST
  stop retrying, record the request as refused with reason
  `policy_unavailable`, and post the existing `policy_unavailable` refusal
  reply in the request's thread exactly once.
- **FR-004**: Before the 30-minute bound, an unavailable validation MUST keep
  the existing 30-second retry cadence and post nothing.
- **FR-005**: A 404 during validation MUST end the request as superseded only
  when it comes from reading the source comment or review; a 404 from any
  other validation read MUST be classified as unavailable. The spec 096
  hidden-parent refusal keeps its current result (FR-002).
- **FR-006**: The refusal of FR-003 MUST be planned through the plane-actions
  outbox in the same transaction that records the refused state, like every
  existing refusal reply.
- **FR-007**: Direct role-handle intake (`@autop-reviewer`, `@autop-coder`)
  MUST be unchanged.
- **FR-008**: The test fake of GitHub MUST model the permission split: an
  issues-only installation credential is refused on a pull-request number
  through the issues API.

### Key Entities

- **Comment request**: one unified `@autop` invocation, with its source
  comment identity, target (issue or pull request), state, reason, revision
  and creation time. The creation time bounds the unavailable-retry window.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `@autop review` on an eligible pull request starts a review
  within the same time a direct `@autop-reviewer` mention does (under 2
  minutes in production).
- **SC-002**: Every unified request whose policy cannot be read gets an
  in-thread answer within 31 minutes of being posted; zero requests retry
  for longer.
- **SC-003**: Issue-target behaviour from spec 096 is unchanged: every
  existing spec 096 acceptance test passes unmodified.
- **SC-004**: The regression tests for S1, S4 and S7 fail on the current
  `main` and pass with the fix.

## Assumptions

- The exact GitHub status for an issues-only credential on a pull-request
  number is assumed to be 403; FR-001 removes the read for pull requests, so
  the fix does not depend on the status.
- `comment_requests.created_at` is the request's creation time; no schema
  change is needed.
- The existing `policy_unavailable` refusal text is adequate; no new reply
  text is introduced.
- No runner change and no protocol change.

## Out of Scope

- Interpreting free-text requests faster, or the interpreter's runtime choice.
- Runner changes.
- The separate `epic-base` integration-branch mismatch on stargaze.
