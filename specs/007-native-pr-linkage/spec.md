# Feature Specification: Native issue and PR linkage

**Feature identifier**: `007-native-pr-linkage`
**Created**: 2026-10-03
**Status**: Ready for implementation
**Input**: User description: "Why https://github.com/autop-dev/web/issues/11 does not have visible attached PR in the Project board? This is must have condition in our system. Check and if something is missing in autop logic, create ticket."

## Context

An issue's published implementation PR must be attached through GitHub's native relationship so operators can see it in the organisation board's existing Linked pull requests field. A PR body reference or Autop's internal inference does not satisfy that condition. The observed incident is web issue #11, Ready for Review, and open non-draft PR #18 targeting `epic/006-console-design`: the PR says `Closes #11`, yet GitHub reports no native relationship. This work fixes the deterministic control plane's publication and sweep behavior.

## User Scenarios & Testing

### User Story 1 - See the implementation PR attached before review readiness (Priority: P1)

As a project operator, I can inspect a worked issue on the GitHub organisation board and find its published implementation PR in Linked pull requests, including stories targeting an epic integration branch. Autop verifies that association before it advances review readiness and repairs existing missing associations.

**Why this priority**: Issue-to-PR traceability is a required lifecycle invariant. The current card claims Ready for Review while the board cannot identify its PR.

**Independent Test**: Publish an implementation PR against an epic base using fake GitHub, run plane actions and sweep, and assert a native association is created and read back before any ATC ready/card-ready mutation; repeat with the association removed and with failed reads.

**Acceptance Scenarios**:

1. **Given** an open issue on the project's board and its newly published Autop PR targeting an epic integration branch with no native issue link, **When** ATC handles successful publication, **Then** it creates and reads back the native issue-to-PR association before dependent pre-review dispatch, ATC ready promotion or Ready for Review card movement, and the issue's Linked pull requests field includes that PR. (FR-001, FR-002)
2. **Given** a default-branch PR already natively linked to its worked issue, **When** publication handling or repeated sweeps run, **Then** the association is accepted without a duplicate link mutation and existing publication, review and merge behavior is preserved. (FR-001, FR-004, FR-006)
3. **Given** an eligible existing open Autop PR inferred from the existing same-repository issue-reference rules but absent from GitHub's native relationships, including an already non-draft PR whose card is Ready for Review, **When** a complete project sweep runs and its repair action completes, **Then** the missing native association is created and read back without changing the PR's head, base, draft state, issue state or existing human-controlled board status. (FR-003, FR-004, FR-006)
4. **Given** native-link creation or verification fails, is truncated, unreadable or temporarily unavailable, **When** ATC publication actions or the review-ready backstop run, **Then** no dependent ATC ready promotion or Ready for Review card movement occurs, inference alone never counts as proof, and a bounded retry or recorded failure explains the linkage problem without exposing credentials. (FR-002, FR-005)
5. **Given** a link mutation may have succeeded before an interruption or ambiguous response, **When** its action is retried or the next sweep observes the pair, **Then** ATC rereads GitHub first, accepts an existing verified association without replaying the mutation, and does not create duplicate pending repair work for the same observed missing pair. (FR-004, FR-005)
6. **Given** a foreign workspace, out-of-project repository, cross-organisation issue reference or stale execution authority, **When** linkage or a dependent review-ready mutation is attempted, **Then** ATC performs no GitHub mutation for that target and records the scoped refusal. (FR-005, FR-007)
7. **Given** multiple PRs or incomplete candidate evidence for an issue, **When** ATC selects linkage repairs or review-ready backstop work, **Then** it retains every existing native link, adds only individually proven eligible same-repository pairs, and withholds review-ready movement unless at least one open non-draft candidate has a live verified native association. (FR-002, FR-003, FR-004)

### Edge Cases

- Draft and already-ready PRs both need native attachment; repair alone must not make a draft ready.
- An existing card at Ready for Review still needs repair; it is not forcibly moved backwards.
- Native links may be manually removed after publication; a later sweep observes and repairs eligible missing pairs using a new observed repair attempt, never a permanently suppressing historical dedup key.
- Eligible drafts, timeout drafts and recovery PRs are included in attachment repair without removing holds or promoting readiness. Closed/merged PRs are outside this repair scan; preserve existing issue closure and epic completion behavior.
- Unreadable or truncated link/candidate lists cannot be treated as an empty, complete list or as permission to promote readiness.
- Existing unrelated native PR links must never be removed.

## Requirements

### Functional Requirements

- **FR-001**: Autop MUST create and verify GitHub's native association for a worked issue and its published implementation PR, regardless of whether the base is the default branch or an epic integration branch.
- **FR-002**: ATC-managed readiness transitions MUST require live native-link proof for the relevant issue/PR pair; internal inference alone MUST NOT qualify. Verification failure MUST block dependent readiness and cannot be swallowed as cosmetic board failure.
- **FR-003**: The project sweep MUST repair missing native associations for existing open eligible Autop PRs using the current same-repository issue-reference mapping, including cards already at Ready for Review; candidate inference and native proof MUST remain distinguishable.
- **FR-004**: Linking and repair MUST be idempotent, preserve existing native relationships, reconcile before mutation retry, and bound and deduplicate pending repair work. A later observed removal MUST remain repairable.
- **FR-005**: Unknown, partial, denied and transient linkage reads/writes MUST fail closed for dependent readiness and use existing bounded retry/failure reporting, with current execution authority checked at mutation boundaries and no credential disclosure.
- **FR-006**: The fix MUST preserve epic PR bases, issue closure timing, draft/pre-review policy, review/merge rules and operator-owned card statuses; native attachment alone MUST NOT close issues or merge/rebase/retarget PRs.
- **FR-007**: Every repair and readiness check MUST use the action's workspace/project and validated project organisation/repository membership; this scope adds no arbitrary cross-repository linking.

### Key Entities

- **Worked issue**: Same-repository issue identified by trusted publication context or the existing issue-reference rules, with a card on the configured organisation board.
- **Implementation PR**: Open PR published by Autop for that issue, with its own unchanged head/base/draft state.
- **Native association**: GitHub-maintained issue/PR relationship supporting Linked pull requests; authoritative evidence comes from a live bounded GitHub read.
- **Repair action**: Durable scoped work to establish one proven missing pair; it records attempt/result and reconciles against GitHub before retry.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every successful publication regression case has its expected PR attached natively and visible through the existing board relationship before ATC advances review readiness.
- **SC-002**: The web #11 / PR #18 regression fixture gains its native association after one successful complete sweep-and-action cycle, including when its card already says Ready for Review.
- **SC-003**: All unknown/failed-link and stale/foreign-authority regression cases perform zero dependent readiness mutations.
- **SC-004**: Repeating a successful repair performs zero additional native-link mutations; existing epic/default-base closure and review regressions retain their prior outcomes.

## Assumptions and boundaries

- Scope is one P1 fix in `autop-dev/atc`; the defect is plane behavior, not web rendering or runner transport. No schema, public API, runner protocol, label, board field or configuration change is required.
- The configured organisation board already has Linked pull requests. Creating/customising board fields and repairing unrelated human PRs are outside scope.
- Repair eligibility reuses current Autop author/label and issue-reference semantics, validates the target against project membership, and does not widen to arbitrary cross-repository links.
- Standalone PRs without a worked-issue mapping keep current readiness behavior; known/expected issue-backed pairs with unreadable or ambiguous evidence fail closed rather than inventing a mapping.
- This ticket authoring does not repair production web #18 or modify live scheduling, credentials or infrastructure.
- Implementation must fit the per-file added-plus-deleted production-code budget in plan/tasks; tests remain mandatory and are excluded only from the code count.

## Clarification review — 2026-10-03

No critical ambiguities require a user question. Scope, priority, repository responsibility and native visible attachment follow the request and inspected behavior. Reliability/security boundaries follow the existing constitution; concrete implementation choices are documented in plan.md.
