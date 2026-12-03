# Feature Specification: Finalize orphaned Autop statuses and show merge hold reasons

**Feature Branch**: `037-orphaned-status-finalize` (spec identifier; authoring on control main)
**Created**: 2026-10-10
**Status**: Ready for backlog; the user answered the two intake questions on 2026-10-10 (see §Clarifications)
**Input**: User description: "Why https://github.com/autop-dev/runner/pull/60 has ci_fix stalled, we need to detect stalled checks and how cancel them? … Add proposed fix as /autop-add-issue"

## Context

The plane reports its own work on a pull request through GitHub commit statuses under the `Autop / ` prefix: `Autop / ci-fix` for a `ci_fix` job, `Autop / revise` for an `address_review` job, `Autop / pre_review` and `Autop / review` for the reviews. When a runner claims a `ci_fix` or `address_review` job, the plane posts `pending` with the description "working…" so a person sees that Autop is on it; the job's terminal report later replaces it with a `success` or `failure`. The merge policy (`atc/atc/flows/mergepolicy.py` `evaluate`) reads the PR head's status rollup, counts every pending context, the plane's own included, and holds the merge with the reason `checks-pending:<contexts>` until nothing is pending.

Two gaps let a `pending` outlive its job:

1. **The claim-time status names no commit.** For `ci_fix` and `address_review` the plane posts the pending without a sha, and the status executor (`atc/atc/actions.py` `_status`) then resolves it to the PR's *current* head at execution time. The job itself was built for the head recorded in its packet (`head_sha`). When a push lands between the job being queued and claimed, the pending lands on the new head. `pre_review` and `pr_review` already pass their built head and do not have this problem.
2. **Not every exit resolves what the claim posted.** The superseded exit of `ci_fix` (control C51, runner#45: the PR head moved before the fix ran) deliberately posts nothing, because a `failure` for the old head's problem on the new head would be false. An operator cancellation (`POST /jobs/{id}/cancel`, `LeaseStore.request_cancel`) ends the job with no status at all. A report without a run (`_reported`) posts nothing either. With gap 1 the pending they leave behind can sit on the live head.

Observed on 2026-10-09 (autop-dev/runner#60, job `643ad5c5`): head `48a61c19` failed CI at 21:42 (a Docker Hub 504 in the deploy job); a `ci_fix` for that head was queued at 21:46; the pre-review repair pushed head `d669884` at 21:56:19; the runner claimed the job at 21:56:35 and the pending landed on `d669884`; at 21:57:00 the plane finalised the job as superseded and posted nothing. CI on `d669884` was green by 22:00, pre-review and review approved by 22:03, and the merge policy has held the PR on `checks-pending:Autop / ci-fix` ever since. The same race had hit the previous head (`48a61c19`, job `fbe4488a`) harmlessly because that head was replaced.

The plane already has a narrow repair for one context: `targetmerge._orphaned_revise` finalises a lone pending `Autop / revise` as `failure` when no `address_review` job is live, but only when it is the *only* pending context and the PR is `UNSTABLE`, only for that context, and by a direct GitHub write outside the outbox (no rerun fence, no record). It would not have caught runner#60. The merge pass also records each decision and its reasons per PR in `pr_snapshots` (`targetmerge._record`), but no API or console page reads that table, so a person cannot see what holds a merge without reading the plane's database.

GitHub commit statuses cannot be deleted; a stale one is cancelled only by posting a newer status on the same context, which wins regardless of who posted it. "Cancel" in this feature therefore means posting the terminal status the job owed.

## Clarifications

### Session 2026-10-10

- Q: What priority? → A: P1. A stale status silently blocks automerge on green, approved PRs and recurs on every push that lands between a `ci_fix` being queued and claimed. Rejected: P0 (nothing else waits on it today), P2 (it is a correctness bug on the merge path, not a feature).
- Q: Include the console part? → A: Yes, as its own stories: an atc read of the per-PR merge snapshot the plane already records, and a web panel that shows each pull request's decision and hold reasons on the project page. Rejected: an atc-only fix (a person would still have to read the database to see why a PR waits).
- Inferred by the author, stated for veto: type fix; an epic in `autop-dev/atc` (the source of truth) with `Integration branch: epic/037-orphaned-status-finalize` in atc and web and four stories (three atc, one web); backwards compatible; no protocol change (no wire message changes; the claim event detail gains one plane-internal field); no human-only step; the finalised `Autop / ci-fix` of an orphan is `success` with a description that says no fix job is running and the repository's CI decides, because every `ci-fix` success already means "Autop has nothing outstanding here" (`fix submitted; CI unverified`, `CI green after a rerun`), never "Autop made it green"; the orphaned `Autop / revise` stays `failure` as today, because an unaddressed review must not merge as a side effect; the surface for hold reasons is a `Pull requests` panel on the project detail page beside the existing `Queue` panel, because Autop's board cards are issues and pull requests rarely have a card.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A job's claim-time status is pinned to its built head and resolved on every exit (Priority: P1)

As the control plane, I want the `pending` I post when a runner claims a `ci_fix` or `address_review` job to name the head the job was built for, and I want every terminal outcome of that job (a submitted fix, a failure, a cancellation, a superseded head, a report without a run) to leave that context on that head in a non-pending state, so that a status I posted can never outlive its job on a head the merge policy reads.

**Why this priority**: It removes the cause. After it, a superseded or cancelled job leaves its pending on the head it was built for, which the merge policy never reads once the PR has moved on, and a cancelled job on the live head says so instead of saying "working…" forever.

**Independent Test**: With the fake GitHub, the fake runner reports and the disposable PostgreSQL fixtures in `atc/tests/test_outcomes.py`, queue `ci_fix` and `address_review` jobs for a PR, move the fake PR's head before the claim, claim and settle through every exit (fix submitted, no published fix, cancelled, superseded, a report without a run), and assert on which sha each status landed and what state it has after the actions ran.

**Acceptance Scenarios**:

1. **Given** a `ci_fix` job built for head `A` of an open PR whose current head is `B`, **When** a runner claims it, **Then** the `Autop / ci-fix` `pending` ("working…") is posted on `A`, no status is posted on `B`, and the claim event's detail records `status_sha: A`. [FR-001, FR-002]
2. **Given** that job, **When** its report shows the PR head had moved before the fix started (`remote_head_before` is `B`, packet `head_sha` is `A`, no fix head), **Then** the job ends `skipped` with the note "PR head moved before the fix ran; superseded", its charge is refunded as today, `Autop / ci-fix` on `A` becomes `error` with a description naming the superseding head, and `B` carries no `Autop / ci-fix` status at all. [FR-003]
3. **Given** a `ci_fix` or `address_review` job built for the PR's current head `A`, **When** an operator cancels it (queued or leased) and the job ends `cancelled`, **Then** the job's context on `A` becomes `failure` with the description "cancelled by operator" and the job's state and note are unchanged ("cancelled", "cancelled by operator"). [FR-004]
4. **Given** a `ci_fix` or `address_review` job built for head `A`, **When** the runner's terminal report carries no run (a refusal before any agent started) and the job ends `failed`, **Then** the context on `A` becomes `failure` with the report's note, truncated to the status description limit. [FR-004]
5. **Given** a `ci_fix` job whose run submitted a fix pushed as head `C`, **When** it settles, **Then** `Autop / ci-fix` on `C` is `success` ("fix submitted; CI unverified") exactly as today, and the pending on `A` is also resolved (`success`, same description) so no head the job touched keeps a pending. [FR-005]
6. **Given** a `ci_fix` job whose run ended without a published fix on the PR's current head `A`, **When** it settles, **Then** `Autop / ci-fix` on `A` is `failure` ("no published fix") as today and nothing else is posted. [FR-005]
7. **Given** an `address_review` job built for head `A`, **When** its run succeeds or fails on `A`, **Then** the `Autop / revise` outcome lands on `A` as today, and **When** the PR head had moved to `B` before the run and the run ended without a verified change, **Then** the pending on `A` becomes `failure` with the run's note and `B` carries no `Autop / revise` status. [FR-004, FR-005]
8. **Given** the existing `ci_fix` and `address_review` suites, **When** they run, **Then** every expectation holds except those that asserted a pending left on the fixture's head after a superseded or cancelled job, which now assert the terminal status of scenarios 2 and 3. [FR-006]

---

<a id="user-story-2"></a>

### User Story 2 - The merge pass finalises an orphaned Autop status on the current head (Priority: P1)

As a project operator, I want the plane to notice, on every merge evaluation of a reactive PR, an `Autop / ci-fix` or `Autop / revise` status that is still `pending` on the PR's current head while no job of that kind is live for the PR and no plane action is about to post its outcome, and to finalise it through the outbox with a recorded reason, so that a stale pending from any cause (a status posted before this feature, a plane restart between a claim and its outcome, a lost outbox row) holds a merge for at most one sweep interval.

**Why this priority**: It is the backstop and the repair for every PR already held today, including runner#60. User Story 1 prevents new orphans; this story ends existing ones and any the plane produces by paths nobody foresaw.

**Independent Test**: With `atc/tests/test_epic_routing.py`'s `merge_context` fixture (unpatched for the orphan finaliser), seed a fake PR whose head carries a pending `Autop / ci-fix` or `Autop / revise`, with and without a live job of the kind, with and without a pending `status` plane action for that PR and kind, with and without a live rerun sequence on the head; run `targetmerge.consider` and the plane's action loop; assert the planned action, the posted status, the recorded `pr_snapshots` reasons and the decision string.

**Acceptance Scenarios**:

1. **Given** an open reactive PR whose current head carries `Autop / ci-fix` `pending`, no `ci_fix` job for the PR in `queued`, `leased` or `reconciling`, no non-terminal `status` plane action for that PR and kind, and no live CI rerun sequence on that head, **When** the merge pass evaluates the PR, **Then** one outbox `status` action is planned for that head with state `success` and the description "no fix job running; repository CI decides", deduplicated per head and context so a second evaluation plans nothing new; after the action runs the context on that head is `success`, and the PR's `pr_snapshots` row records `orphaned-autop-status-finalized:Autop / ci-fix`. [FR-007, FR-008, FR-010]
2. **Given** the same PR but with `Autop / revise` pending and no live `address_review` job and no pending `status` action for it, **When** the merge pass evaluates it, **Then** the finalisation posts `failure` with the description "orphaned revise status" (today's state and words) through the outbox, and the decision and reason are recorded as in scenario 1. [FR-007, FR-008]
3. **Given** a pending `Autop / ci-fix` whose `ci_fix` job is `queued`, `leased` or `reconciling`, **or** a `status` plane action for that PR and kind still `pending` or `running`, **When** the merge pass evaluates the PR, **Then** no finalisation is planned and the evaluation proceeds as today. [FR-009]
4. **Given** a pending `Autop / ci-fix` posted by a live CI rerun sequence ("<category>: rerun n/6 in m min") on the PR's current head, **When** the merge pass evaluates the PR, **Then** no finalisation is planned (the sequence owns the status), and if one were planned anyway the status action's rerun fence skips it. [FR-009]
5. **Given** a PR whose rollup has both a real pending check and an orphaned `Autop / ci-fix`, **When** the merge pass evaluates it, **Then** the orphan is finalised (no longer only when it is the sole pending context or the PR is `UNSTABLE`) and the merge still waits on the real check. [FR-007]
6. **Given** the Autop ATC installation lacks *Commit statuses: write*, **When** an orphan is found, **Then** the action is planned and skipped by the executor with its existing note, and nothing is written to GitHub. [FR-008]
7. **Given** runner#60's shape (green CI, approved reviews, a pending `Autop / ci-fix` on the current head, the `ci_fix` job `skipped`), **When** the next sweep's merge pass runs, **Then** the orphan is finalised and the following evaluation of the PR reaches `merge` on the current head. [FR-007, FR-010]

---

<a id="user-story-3"></a>

### User Story 3 - The console API returns each pull request's last merge decision and hold reasons (Priority: P2)

As a tenant's console, I want a workspace-scoped, read-only endpoint that returns, for a project, the merge snapshot the plane recorded for each pull request it evaluated (repository, number, title, head, base, decision, reasons, when it was captured), so that the console can show why a PR waits without any new GitHub read.

**Why this priority**: It exposes data the plane already writes on every merge evaluation; nothing else in the plane depends on it, and User Story 4 consumes it.

**Independent Test**: With `atc/tests/test_api_v1.py`'s signed-in workspace fixtures and disposable PostgreSQL, insert `pr_snapshots` rows for repositories in and outside the project and in another workspace, call the endpoint, and assert the rows, their order, the limit, and the 404s for foreign ids and the 401 when signed out.

**Acceptance Scenarios**:

1. **Given** `pr_snapshots` rows for two repositories of the project, one repository of another project in the same workspace and one repository in another workspace, **When** the console reads the project's pull requests, **Then** the response lists only the project's rows, newest `captured_at` first, each with `repo` (full name), `number`, `url` (the PR's GitHub web URL), `title`, `head`, `base`, `decision`, `reasons` (a list of strings) and `captured_at`. [FR-011, FR-012]
2. **Given** more than 100 rows for the project, **When** the console reads them, **Then** the newest 100 are returned with `truncated: true`; otherwise `truncated: false`. [FR-012]
3. **Given** a project id of another workspace, or a workspace the caller is not a member of, **When** the console reads the endpoint, **Then** the answer is the audited 404 used by every console route; signed out, it is 401. [FR-013]
4. **Given** a merged PR (its snapshot is deleted on merge today) and a PR whose evaluation recorded `wait` with `checks-pending:Autop / ci-fix`, **When** the console reads the endpoint, **Then** the merged PR is absent and the waiting PR's `reasons` contains exactly the plane's recorded strings, unmodified. [FR-011]

---

<a id="user-story-4"></a>

### User Story 4 - The project page shows each pull request's merge decision and hold reasons (Priority: P2)

As a tenant watching a project, I want a `Pull requests` panel on the project detail page listing every pull request the plane last evaluated with its decision and the reasons it waits, so that when a PR is green and approved but not merging I can read the hold (for example `checks-pending:Autop / ci-fix`) in the console instead of asking.

**Why this priority**: The console story of the epic; it completes the user's second request and depends on User Story 3's contract.

**Independent Test**: With the Playwright suite's stateful API stub (`web/tests/support/mockApi.ts`), seed pull-request snapshots with every decision the plane records (`merge`, `wait`, `merge-failed`, `disabled`) and several reasons including plane text with markup, open the project page under the production build at 1280×900 and 390×844 and assert the panel, its rows, its links, the refresh budget, the empty and error states and the absence of horizontal overflow.

**Acceptance Scenarios**:

1. **Given** four snapshots for the project, **When** the project page renders, **Then** a `Pull requests (4)` panel appears beside the `Queue` panel; each row shows the PR as `repo#number` linking to its GitHub URL, the title as text, the short head, the decision as a badge and every reason as text, newest captured first. [FR-014, FR-015]
2. **Given** a reason string containing markup or a `javascript:` URL in a title, **When** the panel renders, **Then** the markup is shown as text, no script runs and no link other than the GitHub web URL is rendered. [FR-016]
3. **Given** the endpoint returns no rows, **When** the panel renders, **Then** it says that no pull request has been evaluated yet; **Given** the read fails, **Then** the existing error panel with a retry control is shown and the rest of the page is unaffected. [FR-017]
4. **Given** the page is open, **When** ten seconds pass, **Then** the panel re-reads the endpoint once (the Queue panel's cadence) and no other request is added to the page's budget. [FR-018]
5. **Given** long titles, many reasons and both viewports, **When** the page renders, **Then** the panel has no horizontal overflow at 1280×900 or 390×844, the reasons wrap, and inspected captures of the project page at both sizes are in the CI screenshot artifact. [FR-019]

### Edge Cases

- A `ci_fix` job whose packet lacks `head_sha` (a legacy row) keeps today's behaviour: the pending resolves to the PR's current head and the exits post on the current head; the orphan finaliser (US2) remains the backstop.
- A job that posts a pending and is then handed to another runner (lease lost, re-claimed) posts the pending again on the same built head; the status is idempotent.
- The superseded exit refunds the charge as today; the `error` on the old head is informative and never read by the merge policy once the PR moved on.
- A cancelled `implement` or review job is out of scope: those kinds post no claim-time "working…" status.
- The orphan finaliser never touches `Autop / pre_review`, `Autop / review`, `Autop / implement` or any context outside the `Autop / ` prefix; those have their own lifecycles.
- A pending planned by a live rerun sequence is owned by the sequence (spec 020): the finaliser checks the sequence counter and head before planning, and the status action's existing rerun fence is the second guard.
- A PR closed without merging keeps its last snapshot; the console shows it with its recorded decision until the plane deletes or replaces it.
- The console panel is a presentation of recorded plane text; it never computes a decision of its own.

## Requirements

### Functional Requirements

- **FR-001**: On claim of a `ci_fix` or `address_review` job the plane MUST post the `pending` status on the head recorded in the job's packet (`head_sha`), not on the PR's current head; a packet without a head keeps today's current-head behaviour. [S1.1]
- **FR-002**: The claim event's detail MUST record the sha the pending was posted on (`status_sha`). [S1.1]
- **FR-003**: The superseded exit of `ci_fix` MUST post `error` on the built head with a description naming the superseding head, keep its refund and `skipped` state, and post nothing on the new head. [S1.2]
- **FR-004**: Every terminal state of a `ci_fix` or `address_review` job that posts no status of its own (cancelled; a report without a run; a run whose outcome lands on another head) MUST resolve the pending on the built head with `failure` and the job's note ("cancelled by operator" for a cancellation), so no built head keeps a pending once the job is terminal. [S1.3, S1.4, S1.7]
- **FR-005**: The outcomes that already post a status (fix submitted on the pushed head; no published fix, exhausted, stopped on the current head; the revise outcomes) MUST keep their state, description and target sha; when the pushed head differs from the built head, the built head's pending MUST also be resolved with the same state and description. [S1.5, S1.6, S1.7]
- **FR-006**: Existing `ci_fix` and `address_review` expectations MUST hold except those that asserted a pending remained after a superseded or cancelled job. [S1.8]
- **FR-007**: On every merge evaluation of an open reactive PR the plane MUST detect each `Autop / ci-fix` and `Autop / revise` context `pending` on the current head with no live job of its kind (`queued`, `leased`, `reconciling`) for the PR and no non-terminal `status` plane action for that PR and kind, regardless of other pending contexts and of `mergeStateStatus`. [S2.1, S2.2, S2.5, S2.7]
- **FR-008**: Each detected orphan MUST be finalised by one outbox `status` action on the current head, deduplicated per repository, PR, head and context: `Autop / ci-fix` → `success`, "no fix job running; repository CI decides"; `Autop / revise` → `failure`, "orphaned revise status"; the action is skipped with its existing note when the installation lacks *Commit statuses: write*. [S2.1, S2.2, S2.6]
- **FR-009**: No finalisation MUST be planned while a job of the kind is live, while a `status` plane action for that PR and kind is `pending` or `running`, or, for `Autop / ci-fix`, while a CI rerun sequence is live on that head; the status action's rerun fence remains in force. [S2.3, S2.4]
- **FR-010**: The merge evaluation MUST record `orphaned-autop-status-finalized:<context>` among the PR's snapshot reasons and return a `wait` decision naming it, as today's revise repair does. [S2.1, S2.7]
- **FR-011**: The plane MUST expose `GET /workspaces/{workspace_id}/projects/{project_id}/pulls`, returning the project's `pr_snapshots` rows joined to their repositories, each with `repo`, `number`, `url`, `title`, `head`, `base`, `decision`, `reasons` and `captured_at`, with the recorded strings unmodified. [S3.1, S3.4]
- **FR-012**: The list MUST be ordered by `captured_at` descending and limited to 100 rows with a `truncated` flag. [S3.1, S3.2]
- **FR-013**: The endpoint MUST be workspace-scoped through the existing console scope: foreign ids answer the audited 404; signed out answers 401; rows of other projects and workspaces are never returned. [S3.3]
- **FR-014**: The project detail page MUST show a `Pull requests` panel listing the endpoint's rows newest first with the count in its heading. [S4.1]
- **FR-015**: Each row MUST show `repo#number` as a link to the PR's GitHub web URL, the title, the short head (first seven characters), the decision as a badge and every reason as text. [S4.1]
- **FR-016**: Every string from the plane MUST be rendered as text; the only link is the GitHub web URL, rendered through the console's existing GitHub link component. [S4.2]
- **FR-017**: The panel MUST show an empty message when there are no rows and the console's error panel with retry when the read fails, without affecting the rest of the page. [S4.3]
- **FR-018**: The panel MUST re-read on the Queue panel's ten-second cadence and add no other request. [S4.4]
- **FR-019**: The panel MUST render without horizontal overflow at 1280×900 and 390×844, and inspected captures of the project page at both sizes MUST be in the CI screenshot artifact. [S4.5]

### Key Entities

- **Claim-time status**: the `pending` the plane posts when a runner claims a `ci_fix` (`Autop / ci-fix`) or `address_review` (`Autop / revise`) job; owned by that job; resolved by its terminal outcome.
- **Built head**: the PR head recorded in the job's packet (`head_sha`) when the job was built.
- **Orphaned status**: a plane-owned `pending` on a PR's current head with no live job of its kind and no plane action about to resolve it.
- **Merge snapshot**: the `pr_snapshots` row the merge pass writes per PR: title, head, base, decision, reasons, captured time.

## Success Criteria

### Measurable Outcomes

- **SC-001**: After the epic ships, a `ci_fix` or `address_review` job in any terminal state leaves no `pending` of its context on any head it posted to; the suites prove it for every exit.
- **SC-002**: A pending `Autop / ci-fix` or `Autop / revise` with no live job is finalised within one sweep interval of being observed, and runner#60's shape merges on the following evaluation.
- **SC-003**: A tenant reads a waiting PR's hold reason on the project page within ten seconds of the plane recording it, without any GitHub read by the console.
- **SC-004**: All atc scenarios have named pytest tests that pass with `.venv/bin/pytest -v`, `ruff format --check` and `ruff check` pass; all web scenarios have named Playwright tests that pass in `npm test`, with `npm run lint` and `npm run typecheck` passing.

## Assumptions

- `job.packet["head_sha"]` is the built head for both kinds (verified: `atc/atc/flows/pr_jobs.py` sets it for `ci_fix` and `address_review` jobs).
- The outbox `status` executor resolves an empty `sha` to the PR's current head (verified: `atc/atc/actions.py` `_status`); passing a sha bypasses that lookup.
- A newer commit status on the same context supersedes the older one in GitHub's combined view regardless of creator; the merge policy reads the rollup's current state per context.
- `pr_snapshots` is written on every merge evaluation (`targetmerge._record`) and deleted on merge (`_forget`); the endpoint reads it as is and adds no write.
- Tests and fixtures are required work but not production code for the sizing gate.

## Out of Scope

- Changing the merge policy's treatment of pending plane statuses, required checks or human approvals.
- Finalising `Autop / pre_review`, `Autop / review` or `Autop / implement` statuses, or any status not posted by the plane.
- A console action to cancel a job or re-post a status by hand; the runner API's existing cancel is unchanged.
- The runner, the wire protocol and the `ci_fix` agent's prompt.
- Showing merge snapshots on the board page or the overview; a per-PR detail page.
