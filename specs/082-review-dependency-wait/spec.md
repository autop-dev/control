# Feature Specification: A review blocked only on another PR waits for it instead of spending rounds

**Feature Branch**: `082-review-dependency-wait` (spec identifier; authoring on control main)
**Created**: 2026-11-19
**Status**: Ready for planning. The operator took four direction decisions on 2026-11-19 (§Clarifications); authoring defaults are recorded in `DECISIONS.md` with their rejected alternatives.
**Input**: Operator request (2026-11-19, after example-co/infrastructure#80 stopped at the Reviewer-rounds cap): "Make Autop recover a dependency-blocked PR review loop on its own." Survey: fix · P2 · `autop-dev/atc` (plane) and `autop-dev/runner` (coder and reviewer prompts, gh shim, reviewer sandbox) · not backwards-incompatible.

## Context

### The incident (example-co/infrastructure, 2026-11-19, atc `8e99882`, runner `05884b7`)

PR #80 (`feat/issue-79` → `epic/004-backend-removal`, story #79, `terraform fmt`):

1. 06:42 The coder opens #80; to make `fmt` apply cleanly the branch contains a merge of `origin/main` into the epic.
2. 06:45 Review round 1, CHANGES_REQUESTED: [BLOCKING] "Synchronize the integration branch separately, then submit the formatting-only diff."
3. The coder splits the sync into PR #81 (`sync/epic-004-main-9468e05` → `epic/004-backend-removal`, no `autop` label) and pushes a DECISIONS.md-only commit to #80.
4. 06:48 Review round 2, CHANGES_REQUESTED: [BLOCKING] "NOT FIXED: the scope correction remains conditional on merging #81 … Merge #81 first." The fix was correct; it only waited for #81.
5. 06:49 The coder retargets #80's base to `sync/epic-004-main-9468e05` (stacking #80 on #81). Nothing checks the base: `pull_request` `edited` is ignored (`atc/flows/intake_pr.py`, "pull_request ignored") and `epic_routing.check_pr` runs only at merge time (`epic_routing.unchanged_pr`, `targetmerge`).
6. 06:50 `intake_review._review_refused`, "review rounds exhausted (2 of 2)": round-policy comment, `needs-human`, `Autop / review` failure, `prreview-terminal` = head SHA.
7. 07:02 A human merges #81. #80's diff is now exactly what the reviewer asked for. Autop does nothing: `terminal_review_decision` re-arms only on a new head SHA, and #80 still targets the unmerged-looking sync branch (not deleted, so GitHub did not retarget).

A human retargeted #80, removed `needs-human` and requested a re-review.

Both reviews also said "no checkout was available, GitHub reads returned 404, and the required output wrapper failed under filesystem restrictions". On runner `05884b7` the review job runs in an empty temporary directory with the diff inline (`executor/review.py`), Codex reviews run `--sandbox read-only` (`executor/external.py`), yet the review prompt is prefixed with `TOOL_OUTPUT_INSTRUCTION`, which says the reviewer MUST run `autop-tool-output`, and that wrapper writes the job evidence directory with no fallback (`tools/tool_output.py`). The job's GitHub token covers the job repository only (atc `api/runner_v1.py`), so reads of any other repository 404 by design (spec 079).

### What exists to build on

- `SUPERSEDED_REVIEW_MARKER` (`atc/flows/review_context.py`): a receiver-owned marker that `verdicts.py` appends to a review the cap must not count, and `reviewer_review_count` skips. A dependency wait follows the same pattern.
- The review-continuity marker already records `base-ref-hex` and `merge-base` on every review.
- `epic_routing.check_pr` already computes the expected base of an epic child (integration branch, or the default branch for a direct repository).
- Findings travel as markdown lines tagged `[BLOCKING]`/`[SHOULD]`/`[NIT]` and are parsed by `atc/flows/rubric.py`; no per-finding wire field exists.
- Spec 081 (filed, not yet released) makes the Reviewer-rounds cap the project limit `reviewer_rounds`; this feature changes what is counted, not the cap.

## Clarifications

### Session 2026-11-19 (operator decisions)

- Q: Priority? → A: P2.
- Q: Who declares a dependency? → A: Both, with one shape: the coder writes `Waits-on: #N` in the PR body when it splits work out; the reviewer may tag a BLOCKING finding `[WAITS-ON #N]`. The plane parks on either. Rejected: reviewer tag only; coder line only.
- Q: How is a stacked PR put back when its dependency merges? → A: The plane retargets it through the API to its expected base and queues a review. Nothing is deleted. Rejected: also deleting the dependency's Autop-owned head branch.
- Q: The reviewer environment (no checkout, 404s, wrapper failure)? → A: A separate runner story that fixes the wrapper/sandbox conflict and tells the reviewer what its environment is. It does not block the recovery stories.

### Authoring defaults (2026-11-19, recorded in DECISIONS.md)

- Markers are text, not wire fields: no protocol bump (the verdict body is already free text the plane parses).
- A dependency must be an open PR in the same repository; anything else is ignored with a job note.
- A dependency closed without merging escalates to a person (the split plan is void; that is a decision).
- The base guard corrects a wrong story base by retargeting it back; when the wrong base is the head branch of an open PR in the same repository, the plane also parks the PR waiting on that PR.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - A review blocked only on another PR parks the PR instead of spending a round (Priority: P1, atc)

As a maintainer, when the only thing between a story PR and approval is another PR merging, I want Autop to show "waiting for #N" and stop reviewing, without `needs-human` and without spending a review round.

**Independent Test**: with atc's fakes: a CHANGES_REQUESTED verdict whose every BLOCKING line carries `[WAITS-ON #81]` is posted with the wait marker, `reviewer_review_count` stays at its previous value, `Autop / review` is pending "waiting for #81 to merge", and a following `synchronize` queues no `pr_review`.

**Acceptance Scenarios**:

1. **Given** an open same-repo PR #81 and a REQUEST_CHANGES verdict on #80 whose every BLOCKING finding carries `[WAITS-ON #81]`, **When** the plane posts it, **Then** the review body ends with "This review waits for #81 to merge; it does not count as a review round." and the receiver-owned wait marker naming 81, the Reviewer-rounds count excludes it, `Autop / review` is pending with "waiting for #81 to merge", one comment says the review resumes automatically when #81 merges, the Reviewer App's `pull_request_review` delivery for it queues no `address_review`, and `needs-human` is not added. [FR-001, FR-002, FR-003]
2. **Given** a verdict with one `[WAITS-ON #81]` BLOCKING finding and one ordinary BLOCKING finding, **When** it is posted, **Then** it is an ordinary round: no wait marker, counted, no parking. [FR-001]
3. **Given** a `[WAITS-ON #N]` tag naming a closed PR, an issue, or a PR in another repository, **When** the verdict is posted, **Then** it is an ordinary round and the job note names the ignored reference. [FR-004]
4. **Given** #80's body has the line `Waits-on: #81` and #81 is open, **When** #80 is opened, made ready, or synchronized by the coder, **Then** no `pr_review` is queued, the PR is recorded as waiting on #81, and `Autop / review` is pending "waiting for #81 to merge". [FR-002, FR-005]
5. **Given** a parked PR, **When** a write-access person requests a forced re-review (`@autop review`), **Then** the review runs as today; the park does not block forced reviews. [FR-005]
6. **Given** the incident's round 1 (counted) followed by a round-2 wait verdict, **When** the plane decides the next automatic review, **Then** the observed count is 1, not 2, and no round-policy comment is posted. [FR-002]

<a id="user-story-2"></a>
### User Story 2 - When the dependency merges, the waiting PR is put back on its base and re-reviewed (Priority: P2, atc)

As a maintainer, when I merge the dependency PR, I want every PR waiting on it retargeted to its expected base if it was stacked, and reviewed again, with nothing else to do.

**Independent Test**: the incident replay with fakes (round 1 → split → wait verdict → stacked base → #81 merged) ends with #80's base set to `epic/004-backend-removal`, one `pr_review` queued, no `needs-human`, and the Reviewer-rounds count unchanged by the wait.

**Acceptance Scenarios**:

1. **Given** #80 parked waiting on #81 with base `sync/epic-004-main-9468e05` (#81's head branch), **When** the `pull_request` closed webhook for #81 arrives with `merged: true`, **Then** the plane retargets #80 to its expected base (the parent epic's integration branch; the default branch for a direct-repository story; the default branch for a PR with no epic parent), clears the wait, and queues one `pr_review` for #80. [FR-006, FR-007]
2. **Given** #80 parked waiting on #81 and already based on the integration branch, **When** #81 merges, **Then** no retarget is planned and one `pr_review` is queued. [FR-006]
3. **Given** #81 closed without merging, **When** the webhook arrives, **Then** #80 is escalated `needs-human` with a comment that its dependency #81 was closed unmerged, the wait is cleared, and no review is queued. [FR-008]
4. **Given** two PRs waiting on #81 and one of them closed meanwhile, **When** #81 merges, **Then** only the open one is retargeted and reviewed. [FR-006]
5. **Given** any of the above, **Then** no PR is merged by the plane and the dependency's merge method is not chosen or changed by it. [FR-012]

<a id="user-story-3"></a>
### User Story 3 - A story PR moved to a side branch is corrected before review (Priority: P2, atc)

As a maintainer, I want a story PR whose base is changed away from its expected base corrected right away, not discovered only when the merge is refused.

**Independent Test**: a `pull_request` `edited` delivery with a base change on an `autop` story PR to `sync/x` (the head branch of open PR #81) plans a retarget back to the integration branch, parks the PR waiting on #81, and queues no review; an automatic `pr_review` build on a PR still on a wrong base is refused with an `epic-base` reason that adds no round and no `needs-human`.

**Acceptance Scenarios**:

1. **Given** an `autop`-labelled story PR whose base is changed to the head branch of open same-repo PR #81, **When** the `edited` delivery arrives, **Then** the plane retargets it to its expected base, records it waiting on #81 (as US1), and posts the pending status. [FR-009, FR-005]
2. **Given** the base is changed to any other non-expected branch, **When** the delivery arrives, **Then** the plane retargets it to its expected base and leaves a one-line comment naming the rule; no wait is recorded. [FR-009]
3. **Given** a story PR on a wrong base whose retarget has not landed, **When** an automatic `pr_review` is built, **Then** it is refused with `epic-base: …`, `Autop / review` is set to failure with that reason, a retarget is planned, and neither a round nor `needs-human` results. [FR-010]
4. **Given** a base change on a PR that is not an epic child, or a PR without the `autop` label, or an epic release PR, **When** the delivery arrives, **Then** nothing changes. [FR-009]

<a id="user-story-4"></a>
### User Story 4 - A capped PR re-arms when its effective diff changes, once per change (Priority: P2, atc)

As a maintainer, I want a PR stopped at the round cap to get one more automatic review when its base or merge-base moves, and a genuine loop to stay stopped.

**Independent Test**: with fakes: a PR at the cap with an unchanged head but a new merge-base re-arms once and queues `pr_review`; a second refusal at the new merge-base holds; an unchanged head, base and merge-base holds with today's comment and `needs-human`.

**Acceptance Scenarios**:

1. **Given** a PR whose `prreview-terminal` record holds head H, base ref B and merge-base M, **When** a review is triggered with head H, base B and merge-base M′ ≠ M (or base B′ ≠ B), **Then** the record is cleared and the normal review path runs. [FR-011]
2. **Given** that review again ends at the cap, **When** it is refused, **Then** the record now stores H, B and M′, and a further trigger with the same three values is held. [FR-011]
3. **Given** a real loop — the same BLOCKING finding twice, head, base and merge-base unchanged — **When** the cap is reached, **Then** the round-policy comment, `needs-human` and the failure status are exactly today's. [FR-011]
4. **Given** a `prreview-terminal` record written before this release (head only), **When** a trigger arrives with that head, **Then** it is held as today; a different head re-arms as today. [FR-011]

<a id="user-story-5"></a>
### User Story 5 - The coder declares dependencies instead of stacking, and the reviewer tags them (Priority: P2, runner)

As a maintainer, I want the coder to keep a story PR on its base and declare `Waits-on: #N` when it splits work out, and the reviewer to mark a finding that only waits on a merge, so the plane can park instead of counting.

**Independent Test**: the address_review task text instructs `Waits-on: #N` and forbids base changes; the gh shim refuses `gh pr edit --base` and a `gh api` PATCH of a pull's `base` in an address_review job; the pr_review prompt describes the `[WAITS-ON #N]` tag.

**Acceptance Scenarios**:

1. **Given** an address_review job, **When** its task is built, **Then** it says: never change the PR's base; when a fix needs another PR merged first, open that PR, add the line `Waits-on: #N` to this PR's body, and reply to the finding naming #N. [FR-013]
2. **Given** an address_review job, **When** the provider runs `gh pr edit <n> --base <b>` or `gh api -X PATCH repos/<o>/<r>/pulls/<n> -f base=<b>`, **Then** the shim refuses with a message naming the rule and exits non-zero; other `gh pr edit` flags still pass. [FR-014]
3. **Given** a pr_review job, **When** its prompt is built, **Then** it says that a BLOCKING finding whose only remedy is another open PR merging is written `[BLOCKING] [WAITS-ON #N] …`, and that it must not be used when anything in this PR still needs to change. [FR-015]

<a id="user-story-6"></a>
### User Story 6 - The reviewer knows its environment and its tools work in it (Priority: P3, runner)

As a maintainer, I want review verdicts not to be made conditional by tool failures that come from the review sandbox itself.

**Independent Test**: a pr_review prompt in a read-only sandbox does not require `autop-tool-output`; `autop-tool-output` with an unwritable evidence directory still prints the bounded output and preserves the exit status; the prompt states there is no checkout and that reads outside the job repository are refused by design.

**Acceptance Scenarios**:

1. **Given** a pr_review job on any provider, **When** its prompt is built, **Then** it does not instruct the reviewer that it MUST use `autop-tool-output`, and it states: there is no repository checkout; the inline diff and supplied context are the evidence; GitHub reads are limited to this repository and other repositories answer 404 by design. [FR-016]
2. **Given** `autop-tool-output` runs where the evidence directory cannot be created or written, **When** the command finishes, **Then** the wrapper prints the bounded head/error/tail view with a note that evidence was not saved and exits with the command's status. [FR-017]

### Edge Cases

- A wait verdict on a PR that is also at the cap: the count excludes the wait, so the PR parks rather than escalates.
- A coder push to a parked PR does not review it (the dependency is still open); a forced review does.
- `Waits-on:` naming the PR itself, or more than one `Waits-on:` line: ignored with a note (one dependency per PR in this feature).
- Retarget fails (base branch deleted, 422): the action fails visibly and the PR is escalated as today's failed actions are; nothing loops.
- The dependency merges while the plane is deploying (webhook lost): the sweep is not changed by this feature; a person can still `@autop review`. Recorded as a known limit.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plane MUST treat a REQUEST_CHANGES verdict as a dependency wait only when it has at least one BLOCKING finding and every BLOCKING finding carries `[WAITS-ON #N]` naming the same N.
- **FR-002**: The plane MUST mark a posted dependency-wait review with a receiver-owned marker and a one-line human note, and the Reviewer-rounds count MUST exclude reviews carrying it, as it excludes superseded reviews.
- **FR-003**: Parking MUST set `Autop / review` pending "waiting for #N to merge", post one comment saying the review resumes when #N merges, MUST NOT queue an `address_review` for the wait review, and MUST NOT add `needs-human`.
- **FR-004**: The plane MUST honour a dependency only when N is an open pull request in the same repository and is not the PR itself; otherwise the verdict is an ordinary round and the job note names the ignored reference.
- **FR-005**: While a PR is recorded as waiting on an open dependency, or its body has a valid `Waits-on: #N` line, the plane MUST NOT queue an automatic `pr_review` for it; forced reviews are unaffected.
- **FR-006**: On a `pull_request` closed delivery with `merged: true`, the plane MUST find every open PR waiting on it in that repository, clear their waits and queue one `pr_review` each.
- **FR-007**: Before that review, a waiting PR whose base is the merged PR's head branch MUST be retargeted to its expected base, computed by the same rule as `epic_routing.check_pr`.
- **FR-008**: A dependency closed without merging MUST escalate each waiting PR with `needs-human` and a comment naming the dependency.
- **FR-009**: A `pull_request` `edited` delivery that changes the base of an `autop`-labelled epic child PR away from its expected base MUST plan a retarget back; when the new base is the head branch of an open same-repo PR, the PR MUST also be recorded as waiting on that PR.
- **FR-010**: An automatic `pr_review` build for an epic child on a non-expected base MUST be refused with an `epic-base` reason that sets a failure status and plans the retarget, and adds no round and no `needs-human`.
- **FR-011**: The `prreview-terminal` record MUST store the head SHA, base ref and merge-base at refusal, and the decision MUST re-arm when any of them differs; a record without base fields MUST behave as today.
- **FR-012**: Nothing in this feature MAY merge a pull request, delete a branch, or choose a merge method.
- **FR-013**: The address_review task MUST forbid base changes and instruct `Waits-on: #N` for a split-out dependency.
- **FR-014**: The runner's gh shim MUST refuse a pull-request base change in address_review jobs.
- **FR-015**: The pr_review prompt MUST define the `[WAITS-ON #N]` tag and when it may be used.
- **FR-016**: The pr_review prompt MUST NOT require `autop-tool-output` and MUST describe the review environment (no checkout, inline diff, same-repo-only reads).
- **FR-017**: `autop-tool-output` MUST degrade to printing bounded output, with a note, when the evidence directory is unwritable, preserving the exit status.
- **FR-018**: No wire message, `PROTOCOL_MIN/MAX`, database schema or API route changes.

### Key Entities

- **Dependency wait**: (repo, PR, dependency PR number), held in the existing counters evidence store under a per-PR key and a per-dependency reverse key.
- **Wait marker**: receiver-owned HTML comment on a posted review, trusted only on reviews authored by the Reviewer App.
- **Terminal record**: `prreview-terminal:<repo>#<n>`, gains `base_ref` and `merge_base`.

## Success Criteria *(mandatory)*

- **SC-001**: Replaying the example-co/infrastructure#80 incident ends with #80 retargeted and re-reviewed after #81 merges, with no person acting except the merge.
- **SC-002**: A genuine review loop still stops at the cap with today's comment and `needs-human`.
- **SC-003**: A story PR's base cannot stay on a side branch long enough to be reviewed there.
- **SC-004**: No review verdict in a read-only review sandbox cites a wrapper failure caused by the sandbox.

## Assumptions

- Dependencies are same-repository PRs; a cross-repository dependency is out of scope.
- Integration-branch sync PRs keep their existing merge requirement ("Create a merge commit"); a human merges them.

## Out of Scope

- Merging, auto-merging or choosing the merge method of the dependency PR.
- Deleting the dependency's head branch.
- Sweep-based recovery of a lost merged webhook.
- Cross-repository read access for reviewers (spec 079).
- Configurable caps (spec 081).

## Links

- example-co/infrastructure#80, #81 (the incident)
- Spec 079 (read-only sibling repos), spec 081 (configurable attempt caps), web#1484 / `SUPERSEDED_REVIEW_MARKER` (precedent)
