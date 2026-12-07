# Feature Specification: A single-story repository is direct even when its story blocks a sibling

**Feature Branch**: `098-direct-blocking-story` (spec identifier; authoring on control main)
**Created**: 2026-12-07
**Status**: Ready for planning. Decisions recorded in `DECISIONS.md`.
**Input**: operator, on `prospin-dev/prospin-api#826`: "was created to the epic branch, but it was single pr in this branch so it should be targeted to main directly." Survey: fix · P2 · `autop-dev/atc`, `autop-dev/runner`, `autop-dev/skills` · not backwards-incompatible · no human task. Operator's choice for the blocked sibling: the direct PR stays held for the coordinated release, and its approval unblocks the sibling.

## Context

### What happens today (atc `46a3d14`, runner `2ab892f`, skills `c8197b7`, read from the code)

- Spec 074 made a repository with exactly one non-human story of an epic a
  **direct repository**: no integration branch, the story's PR targets the
  default branch and is held by `Autop / epic-release` until the epic's
  release set forms. It excluded one shape: a story that **blocks a story in
  another repository** of the same epic. Such a repository stays an
  integration repository, because a direct story's issue closes only when its
  PR merges at release, and a sibling waiting for that closure would never
  start.
- The exclusion is applied in three places: filing derives it
  (`atc/flows/authoring_filing.py` `direct_repos`), dispatch refuses it
  (`atc/flows/epic_routing.py` `resolve`: `epic-base: direct story blocks a
  sibling in another repository`, explained by `sweep._epic_base_explanation`),
  and both authoring surfaces teach it (the runner's
  `executor/authoring_prompt.py`, the `autop-add-issue` skill).
- The common two-repository epic "API change, then its consumer" therefore
  always gets an integration branch in the API repository for a single PR:
  one story PR into `epic/<slug>`, then a second release PR of the same diff
  into the default branch, with a second review and a finalize run. This is
  what `prospin-dev/prospin-api#826` (epic `#825`, sibling
  `prospin-dev/prospin-admin#311`) went through.
- A blocker is "open" in four readers, all by issue state: the sweep
  (`boardrules.open_blockers`, `rule_unblock`, fed by
  `boardsnap.ref_details`), the plane's publication-boundary hold
  (`atc/flows/implementation_hold.py` `reason`, called before ready, review,
  verdict and comment actions and at the terminal re-check), the runner's
  mirror of that hold (`autop_runner/executor/implementation_hold.py`), and
  the epic's own blocker reads (finalize, deploy gate), which this feature
  does not change.

### What this feature changes

- **One story in a repository is direct, whatever it blocks.** The
  cross-repository-blocker exclusion is removed from filing, dispatch and both
  authoring surfaces. Every other direct-repository rule of spec 074 stays.
- **An approved direct story is marked `release-ready`.** When Autop's
  reviewer has approved the current head of a direct story's open, non-draft
  pull request into the default branch, ATC adds the label `release-ready` to
  the story issue. The pull request stays held for the coordinated release
  exactly as today.
- **An open blocker labelled `release-ready` no longer blocks a story.** The
  sweep, the plane's hold check and the runner's hold check treat it as
  satisfied. The blocked sibling is picked, implemented, reviewed and, once
  the release set forms, released in `Release order:`.
- **The label is sticky while the pull request lives.** A later commit or a
  later change request does not re-block a sibling already under way. ATC
  removes the label only when the story has no open pull request left.

### Clarifications

- Q: How does the blocked sibling get unblocked? → A (operator, 2026-12-07):
  the direct PR is not merged early; its approval unblocks the sibling.
  Merging the blocker ahead of the epic was rejected (part of an epic would
  reach the default branch and deploy before its siblings).
- Q: Does the sibling build against the blocker's change? → A: No, as today.
  With an integration branch the change is not on the blocker repository's
  default branch either when the sibling starts. The sibling is specified
  against the contract in the pinned spec.
- Q: Does the label unblock issues outside the epic? → A: Yes, any issue
  blocked by the labelled story. This matches today, where a story merged
  into its epic branch closes and unblocks every dependant before its change
  reaches the default branch.
- Q: May a person add or remove the label? → A: Yes. Adding it releases the
  dependants like removing the blocker link would; ATC re-adds it while the
  approval condition holds and removes it when the story has no open PR.
- Q: Existing epics? → A: unchanged. Routing reads the epic's declared
  lines; an epic filed with an integration repository keeps it.

## User Scenarios & Testing

### User Story 1 - An approved direct story is labelled release-ready and stops blocking in the sweep (Priority: P1, atc)

As the operator of an epic whose API story blocks its consumer story in
another repository, I want Autop to mark the API story `release-ready` once
its held pull request is approved, and to start the consumer story then, so
the epic needs no integration branch for one pull request.

**Why this priority**: the label and the sweep's reading of it are what every
other story relies on.

**Independent Test**: board fixture with epic `acme/api#1`
(`Direct repositories: acme/api, acme/web`), story `acme/api#2` with an open
non-draft PR into `main` approved by the reviewer App on its head, and story
`acme/web#3` blocked by `acme/api#2`: one sweep plans the label on `api#2`;
the next sweep, with the label present, moves `web#3` to Todo and picks it.

**Acceptance Scenarios**:

1. **Given** an open epic naming `acme/api` on `Direct repositories:`, its open non-human sub-issue `acme/api#2` without the label, and that story's open non-draft pull request into the default branch whose latest review by Autop's reviewer App is `APPROVED` on the pull request's current head, with no reviewer's latest review requesting changes, **When** the sweep runs, **Then** exactly one `label` action adding `release-ready` to `acme/api#2` is planned, and the sweep notes it. [FR-001]
2. **Given** the same story where the approval is on an older head, or any latest review requests changes, or the pull request is a draft, or it targets an `epic/` branch, or the story's repository is not on `Direct repositories:`, or the story is a `human-task`, **When** the sweep runs, **Then** no label is planned. [FR-001]
3. **Given** the story already carries `release-ready`, **When** the sweep runs, **Then** no pull-request detail is read for it and no label action is planned. [FR-001]
4. **Given** the pull-request detail read fails, **When** the sweep runs, **Then** no label is planned, the sweep notes the failed read, and the next sweep tries again. [FR-001, FR-003]
5. **Given** a card in Todo whose only blocker is an open issue carrying `release-ready`, **When** the sweep runs, **Then** the card is not moved to Blocked and is eligible for the pick. [FR-002]
6. **Given** a card in Blocked whose blockers are all closed or open with `release-ready`, **When** the sweep runs, **Then** the card moves to Todo with the `unblocked` effect. [FR-002]
7. **Given** a card with an open blocker without the label, or a blocker whose state or labels could not be read, **When** the sweep runs, **Then** the blocker counts as open exactly as today. [FR-003]
8. **Given** an open issue carrying `release-ready` whose linked pull-request list is complete and contains no open pull request, **When** the sweep runs, **Then** one `unlabel` action removing `release-ready` is planned; with an incomplete list nothing is planned. [FR-004]
9. **Given** an epic whose own blocker is an open issue carrying `release-ready`, **When** the sweep evaluates the epic's finalize and its deploy-blockers gate, **Then** that blocker still counts as open. [FR-005]

---

### User Story 2 - The plane's hold check accepts a release-ready blocker and gates the job to a runner that does too (Priority: P1, atc)

As the operator, I want the plane's publication-boundary hold to accept a
`release-ready` blocker, and the blocked story's implement job to go only to
a runner that accepts it as well, so the story is not stopped at publication
or looped through an old runner.

**Why this priority**: without it the sweep picks the sibling and every later
boundary (ready, review, verdict, terminal re-check) stops it again.

**Independent Test**: `implementation_hold.reason` over a fake read where the
worked issue has an open native dependency carrying `release-ready` returns
no hold; `build_job` for that issue yields a packet with `min_protocol` 35.

**Acceptance Scenarios**:

1. **Given** a worked issue whose native dependency row is open and carries `release-ready`, **When** the plane checks its holds, **Then** that row is not a hold. [FR-006]
2. **Given** a worked issue whose `Blocked-by:` body reference reads as an open issue carrying `release-ready`, **When** the plane checks its holds, **Then** that reference is not a hold. [FR-006]
3. **Given** an open dependency without the label, **When** the plane checks its holds, **Then** the result is today's `open native implementation dependency` or `open implementation dependency <ref>`. [FR-007]
4. **Given** an open dependency whose `labels` value is missing or malformed, **When** the plane checks its holds, **Then** the result is `could not verify implementation holds`. [FR-007]
5. **Given** a hold label on the worked issue itself and a `release-ready` blocker, **When** the plane checks its holds, **Then** the hold label still holds. [FR-007]
6. **Given** an implement job built for an issue with at least one open native blocker carrying `release-ready`, **When** the job is built, **Then** its packet carries `min_protocol` of at least 35. [FR-008]
7. **Given** an implement job built for an issue whose native blockers are all closed or absent, **When** the job is built, **Then** `min_protocol` is what it is today. [FR-008]
8. **Given** the native blocker read fails at build time, **When** the job is built, **Then** the job is built with `min_protocol` of at least 35 and no refusal is added. [FR-008]
9. **Given** the plane, **When** it reports its protocol range, **Then** the maximum is 35 and the minimum is unchanged; a claim negotiated below 35 is not offered a job whose packet requires 35 (existing claim rule). [FR-009]

---

### User Story 3 - Routing and console filing accept a direct story that blocks a sibling (Priority: P2, atc; blocked by US1 and US2)

As a person filing an epic through the console chat, and as the operator
whose epic was filed by the skill, I want a repository with one story to be
direct even when that story blocks a story in another repository, so the
story's pull request targets the default branch.

**Why this priority**: it turns the new shape on; it must not ship before the
plane can unblock the sibling.

**Independent Test**: `authoring_filing.direct_repos` for a plan with one
`acme/api` story that blocks one `acme/web` story returns both repositories
and the filing plan has no branch action; `epic_routing.resolve` for the
`acme/api` story returns no base and the epic's ref.

**Acceptance Scenarios**:

1. **Given** an epic naming `acme/api` on `Direct repositories:` and a non-human sibling in `acme/web` whose native blockers or `Blocked-by:` line name the `acme/api` story, **When** the story's implement job is built, **Then** it is routed to the default branch (no base, the epic's ref) and no sibling's blockers are read. [FR-010]
2. **Given** a direct story that mirrors `Integration branch:`, or whose repository is also on `Integration repositories:`, or already has the integration branch, or has a second non-human story, **When** its implement job is built, **Then** each refusal of spec 074 is raised unchanged, including the `epic-direct-second-story` escalation. [FR-011]
3. **Given** a confirmed console plan with one non-human story in `acme/api` that blocks the one story in `acme/web`, **When** the filing is planned, **Then** no `authoring_branch` action exists, the epic body carries `Direct repositories: acme/api, acme/web`, and neither story body carries `Integration branch:`. [FR-012]
4. **Given** a confirmed plan with two stories in `acme/api` and one in `acme/docs` that blocks an `acme/api` story, **When** the filing is planned, **Then** `acme/docs` is direct and the only branch action is for `acme/api`. [FR-012]
5. **Given** a recorded refusal text `epic-base: direct story blocks a sibling in another repository` from before this release, **When** the sweep explains a refusal, **Then** it falls under the generic explanation; the plane no longer produces that text. [FR-010]

---

### User Story 4 - The runner accepts a release-ready blocker, creates the label and teaches the rule (Priority: P2, runner)

As the operator of a runner, I want its pre-publication hold to accept a
`release-ready` blocker, `autop issue labels` to create the label, and the
console authoring prompt to state the new rule, so a sibling's job publishes
and newly filed epics use the shape.

**Why this priority**: the plane gates such jobs to protocol 35; until a
runner speaks it they wait.

**Independent Test**: `implementation_hold.reason` over a fake read with an
open native row carrying `release-ready` returns no hold; the protocol
module reports maximum 35; the rendered authoring prompt contains the new
rule and not the phrase "blocks no story".

**Acceptance Scenarios**:

1. **Given** a worked issue whose native dependency row is open and carries `release-ready`, **When** the runner checks its holds, **Then** that row is not a hold. [FR-013]
2. **Given** a `Blocked-by:` reference in the worked repository that reads as an open issue carrying `release-ready`, **When** the runner checks its holds, **Then** it is not a hold. [FR-013]
3. **Given** an open dependency without the label, or one whose `labels` value is missing or malformed, **When** the runner checks its holds, **Then** the result is today's hold or `could not verify implementation holds`. [FR-013]
4. **Given** the runner, **When** it registers, **Then** it offers protocol maximum 35 with the minimum unchanged, and negotiation with a plane at 34 settles on 34. [FR-014]
5. **Given** `autop issue labels <org>/<repo>`, **When** it runs, **Then** `release-ready` is created or refreshed with its colour and description, alongside the existing labels. [FR-015]
6. **Given** the console authoring prompt, **When** it is rendered, **Then** it says a repository with exactly one non-human story is direct, that an approved direct story is labelled `release-ready` and then no longer blocks its siblings, and it does not contain "blocks no story". [FR-016]

---

### User Story 5 - The `autop-add-issue` skill files a blocking single story as direct (Priority: P3, skills)

As a person filing an epic with the skill, I want its rules to say that one
story in a repository makes the repository direct whatever it blocks, so the
skill and the console file the same shape.

**Why this priority**: documentation of the rule; the plane must route the
shape first (`Release order:`).

**Independent Test**: the skills repository's validation passes and
`skills/autop-add-issue/SKILL.md` no longer contains "blocks no story".

**Acceptance Scenarios**:

1. **Given** `skills/autop-add-issue/SKILL.md`, **When** it is read, **Then** both statements of the direct-repository rule (the "What Autop needs" bullet and "Issue structure") define a direct repository as one with exactly one non-human story, with no condition on blockers. [FR-017]
2. **Given** the same file, **When** it is read, **Then** it explains in one place that Autop labels an approved direct story `release-ready`, that the label releases the stories it blocks while the pull request stays held for the epic's release, and that nobody needs to add the label by hand. [FR-017]
3. **Given** the skills repository, **When** its CI validation runs, **Then** it passes, and no file under `skills/` contains the phrase "blocks no story". [FR-017]

### Edge Cases

- A direct story is approved, labelled, then receives a change request: the label stays; the sibling continues. The direct PR merges only after re-approval and the release set, as today.
- The direct PR is closed unmerged: the label is removed on the next sweep with a complete PR list; a sibling not yet picked is blocked again; one already under way is stopped at its next publication boundary by the existing hold.
- The direct story is closed (merged at release): the label is irrelevant; closed blockers never block.
- A project without an automerge target: labelling happens in the sweep, not the merge pass, so it does not depend on the policy.
- A plane at 35 with a runner at 34: the sibling's job waits for a runner at 35; other jobs are unaffected.
- Two direct stories that block each other: filing already refuses blocker cycles (`blocked_by_cycle`); unchanged.

### Verification by a person after release

Not a task. After the release, file a two-repository epic in a test project
where the first story blocks the second: both stories' PRs target the default
branch, the first story gets `release-ready` after approval, the second
starts, and both merge in `Release order:` when the release set forms.

## Requirements

### Functional Requirements

- **FR-001**: The sweep MUST plan the `release-ready` label on an open, non-human, unlabelled story of a direct repository when the story's open non-draft pull request into a non-`epic/` base has, on its current head, a latest `APPROVED` review by Autop's reviewer App and no latest review requesting changes. It MUST read the pull-request detail only for unlabelled candidates.
- **FR-002**: The sweep MUST treat an open blocker carrying `release-ready` as satisfied when blocking Todo cards, unblocking Blocked cards and picking.
- **FR-003**: Unknown blocker state or labels, and a failed detail read, MUST leave the blocker open and the story unlabelled (fail closed).
- **FR-004**: The sweep MUST plan removal of `release-ready` from an open issue whose complete linked pull-request list has no open pull request.
- **FR-005**: The label MUST NOT change how an epic's own blockers are read (finalize deferral, deploy-blockers gate, `epic.open_blockers`).
- **FR-006**: The plane's implementation hold MUST NOT treat an open native dependency or `Blocked-by:` reference carrying `release-ready` as a hold.
- **FR-007**: Every other hold result of the plane's check MUST stay as today; a dependency whose labels cannot be read as a list of named labels is unverifiable.
- **FR-008**: An implement job for an issue with an open `release-ready` native blocker, or whose native blockers could not be read at build time, MUST carry `packet.min_protocol` ≥ 35.
- **FR-009**: The protocol maximum MUST be 35 in atc and runner, with the feature constant documented in both `protocol.py` files; the minimum is unchanged.
- **FR-010**: ATC MUST route a direct story that blocks a sibling in another repository to the default branch, and MUST no longer produce `epic-base: direct story blocks a sibling in another repository`.
- **FR-011**: Every other direct-repository refusal and the merge guard of spec 074 MUST be unchanged.
- **FR-012**: Console filing MUST derive a direct repository as one with exactly one non-human story of the epic, regardless of blockers.
- **FR-013**: The runner's implementation hold MUST apply FR-006 and FR-007 to the rows and references it can read.
- **FR-014**: The runner MUST offer protocol maximum 35.
- **FR-015**: `autop issue labels` MUST create or refresh `release-ready`.
- **FR-016**: The console authoring prompt MUST state the rule of FR-012 and the `release-ready` behaviour.
- **FR-017**: The `autop-add-issue` skill MUST state the same rule and behaviour, in the same release as FR-016.

### Key Entities

- **`release-ready` label**: on a story issue; set and removed by ATC through the outbox, readable by the sweep, the plane's hold and the runner's hold. No plane table or record.
- **Direct repository**: a repository the epic changes with exactly one non-human story (spec 074, minus the blocker condition).

## Success Criteria

- **SC-001**: A two-repository epic whose first story blocks the second is filed with no integration branch and releases with one pull request per repository.
- **SC-002**: In the fixture of US1, the blocked sibling is picked on the first sweep after the label is present, and never while the blocker is open and unlabelled.
- **SC-003**: No existing test of spec 074's other refusals, of the epic-release hold or of the hold checks changes its assertions, except the tests of the removed exclusion.
- **SC-004**: A job that depends on a `release-ready` blocker is never claimed by a runner negotiated below 35.

## Assumptions

- A1: The native dependency rows GitHub returns and the issue read both include `labels` as a list of objects with `name` (the hold checks already read `labels` this way on the worked issue).
- A2: Adding a label that does not exist in the repository creates it (GitHub's behaviour for `POST /issues/{n}/labels`); `autop issue labels` only gives it a colour and description.
- A3: `targetmerge.detail` returns the reviews with their commit ids, as `mergepolicy.latest_reviews` already consumes them.
- A4: The web console needs no change: it shows labels and wait reasons it receives.
