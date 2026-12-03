# Feature Specification: Epic merging follows project config

**Feature Branch**: `009-epic-merge-config`

**Created**: 2026-10-03

**Status**: Approved for backlog publication

**Input**: User description: "epic-automerge label is extra, remove this
condition. The main rule is in config, where /epic branches are not requiring
human approve."

**Scope refinement**: "Did you removed epic-automerge label mention from entire
project? It's obsolete" — remove obsolete active label guidance and definitions
throughout the project; retain historical records and explicit regression
coverage of the retired behavior.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Merge epic children under configured policy (Priority: P2)

As a project operator, I want child integration PRs to follow the configured
epic target rule, so an extra label cannot stall work or enable merging
outside that rule.

**Why this priority**: Correct an existing merge-policy inconsistency in a
bounded fix.

**Independent Test**: With an unlabeled native epic and an otherwise eligible
child PR, demonstrate the configured merge; vary configured approvals and
remaining guards to demonstrate that they continue to block unsafe merges.

**Acceptance Scenarios**:

1. **S1 — Unlabeled epic child merges:** **Given** a ready, reactive child PR
   targets its native parent's integration branch, the matching
   receiver-owned target rule requires bot approval but no human approval,
   the current head has that bot approval and successful checks, and all
   existing merge guards pass, **When** ATC considers it with the root epic
   lacking `epic-automerge`, **Then** ATC performs the configured squash
   merge of that head; adding the label produces the same decision.

2. **S2 — Explicit human requirement remains:** **Given** the matching
   receiver-owned epic target rule requires a designated human's approval
   and that approval is missing or belongs to an older head, **When** ATC
   considers the PR regardless of `epic-automerge` presence, **Then** it
   waits for that person's current-head approval and merges only after the
   approval and every other guard pass.

3. **S3 — Bot approval remains:** **Given** a receiver-owned epic target rule
   requires bot approval and the reviewer bot has no approval of the current
   head, **When** ATC considers the otherwise eligible child PR without
   `epic-automerge`, **Then** it performs no merge and records
   `approver-not-approved-current-head`.

4. **S4 — Existing receiver-owned safeguards remain:** **Given** an otherwise
   eligible receiver-owned child PR has an active existing hold, unmet
   requested/restricted-path human review, unsuccessful or absent checks,
   or unsafe mergeability, **When** ATC considers it without
   `epic-automerge`, **Then** it performs no merge and retains the applicable
   existing wait/refusal reason.

5. **S5 — Queued legacy actions obey current config:** **Given** an already
   queued `epic_automerge` action and an unlabeled parent epic, **When** ATC
   executes the action after fetching current PR state and current project
   config, **Then** no matching target causes no merge/arming, a
   receiver-owned target follows its configured approval/check decisions,
   and an explicit native-arming target follows the existing configured
   native merge/arming behavior without a label-consent requirement.

6. **S6 — Native parent and base remain binding:** **Given** a child PR has
   the wrong integration base, its parent is unreadable or outside the
   project's repos, or its head/base/parent declaration changes before a
   mutation, **When** ATC considers it through the ordinary or queued legacy
   entry point, **Then** it performs neither merge nor native arming and
   retains the existing routing refusal.

7. **S7 — Final release policy remains:** **Given** an epic release PR
   targets the default branch and its matching target/`epic_finalize`
   configuration requires current-head human approval, **When** ATC
   considers it without that approval, **Then** it waits under the existing
   release policy; removing child label consent does not authorize release.

8. **S8 — Intake has one configured merge path:** **Given** an unlabeled
   epic child's reactive PR is opened, reopened or marked ready for review,
   **When** ATC processes the webhook, **Then** it schedules no unconditional
   legacy `epic_automerge` action, preserves normal review dispatch, and
   configured merge-consider events or the normal sweep can still evaluate it;
   active operator docs, skills, label catalogs and ordinary test fixtures no
   longer instruct or imply that the obsolete label authorizes merging.

### Edge Cases

- Exact target rules retain precedence over matching globs.
- A missing, disabled or nonmatching target never becomes label-authorized.
- Stale bot or designated-human approval does not approve a new head.
- Native parent/base mismatch or unavailable parent lookup remains fail-closed.
- Configured native arming continues to use existing GitHub-enforced checks
  and review rules, including already-armed handling.
- Existing holds retain their existing release conditions; this fix does not
  introduce broader human exemptions.
- Previously queued legacy actions remain executable after their producer
  is retired.

## Requirements

### Functional Requirements

- **FR-001**: Child integration merge permission MUST derive from the
  existing matching project target rule; `epic-automerge` presence MUST
  neither grant nor withhold permission. Covered by S1 and S5.
- **FR-002**: Receiver-owned merges MUST preserve configured current-head
  bot and designated-human approval requirements. Covered by S2 and S3.
- **FR-003**: Existing receiver-owned holds, requested/restricted-path review,
  checks and mergeability guards MUST remain effective. Covered by S4.
- **FR-004**: Both ordinary and previously queued legacy entry points MUST
  use current project config and freshly read PR state, with no unconditional
  native arming path. Covered by S5.
- **FR-005**: Native-parent organisation/repository boundaries, integration
  routing and pre-mutation state checks MUST remain effective. Covered by S6.
- **FR-006**: Default-branch release and epic-finalization policy MUST retain
  its existing approval obligations. Covered by S7.
- **FR-007**: Child PR intake MUST stop producing legacy unconditional
  auto-merge actions while preserving normal review dispatch and configured
  merge evaluation through existing events/sweeps. Active operator docs,
  skills, label catalogs and ordinary fixtures MUST no longer prescribe the
  obsolete label. Covered by S8.
- **FR-008**: Existing configuration shapes and configured native-arming
  behavior MUST remain compatible; no new label or config authorization
  mechanism may replace the removed condition. Covered by S1 and S5.

### Key Entities

- **Project target policy**: Existing base rules, approval obligations and
  native-arming mode; authoritative for automated merge eligibility.
- **Epic child PR**: A PR whose native parent's integration declaration binds
  its base; head-specific reviews and checks retain their meaning.
- **Queued legacy action**: Existing durable plane action executed under
  current policy after its unconditional producer is retired.

## Success Criteria

### Measurable Outcomes

- **SC-001**: All eligible test child PRs merge under the configured rule
  without an authorization label.
- **SC-002**: Label presence changes zero outcomes in the paired policy cases.
- **SC-003**: All approval, routing, check and release-policy negative cases
  produce zero merge/arming mutations where the existing policy forbids them.
- **SC-004**: New child open/reopen/ready events produce zero unconditional
  legacy auto-merge actions.

## Assumptions

- This is a fix, default P2, with ATC implementation and control operator-doc
  correction; no known issue dependencies. The active audit found no obsolete
  label matches in runner, web, landing or their skills/catalogs.
- Existing target-rule semantics express the requested policy. Configuration
  itself is not changed by this work.
- One independently shippable ATC story fits the 300-line/12-task limits.
- Removing the consent condition does not imply removing human approval
  explicitly required by config, requested review or restricted paths.
- Remove obsolete active label definitions/instructions if discovered; the
  read-only audit found no active catalog definition. Historical specs and
  decisions and explicit regression coverage may name the retired label.
- Existing GitHub-label mutation, live scheduling/config changes and manual
  merge of the example PR are outside scope.
