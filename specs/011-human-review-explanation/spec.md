# Feature Specification: Explain human review requests

**Feature Branch**: `011-human-review-explanation` (feature identifier; author on control main)
**Created**: 2026-10-05
**Status**: Ready
**Input**: User description: "Write comment when you re requesting my review, explaining why you are requesting."

## Context

A requested human review should carry a clear reason and an action on the same PR. The triggering example is autop-dev/web#21, where the operator was requested after automated review approved because policy required a human decision for a restricted change. Reviewers otherwise have to reconstruct why their approval or intervention is needed. This story covers every existing ATC human-review request path, including obligatory review, restricted paths, needs-human policy and escalation.

## Clarifications

No material product ambiguity remains after read-only discovery. The operator confirmed on 2026-10-05: ATC-only scope, feature type, P2 priority, backwards compatibility, no blockers, no human-only step, one issue, all existing request paths, 145–250 changed production lines and ten tasks.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - Understand and act on a human review request (Priority: P2)

As a requested human reviewer, I want an explanation on the PR saying why my review is needed and what decision to make, so I can review the relevant changes or unblock the stated handoff without reconstructing ATC policy.

**Why this priority**: This fills a reviewer-facing explanation gap without changing execution or merge policy.
**Independent Test**: With fake GitHub and disposable PostgreSQL, trigger every existing handoff and inspect the bot-authored explanation, recipients and write order. Denied handoffs and repeated retries produce no inappropriate or duplicate explanation.

**Acceptance Scenarios**:

1. **Given** an open, ready PR requires human review because of restricted-path policy and has configured human reviewers, **When** ATC requests their review from verdict posting or target merge policy, **Then** an Autop ATC comment lists verified matching paths, explains that they require a human decision even if automated review approves, names the requested reviewers, and asks them to review those changes and approve or request changes; if changed-file evidence was unavailable, it states that uncertainty instead of presenting a synthetic fallback path as a real change.
2. **Given** an open, ready non-epic PR has configured obligatory reviewers and its existing request gate permits notification, **When** ATC requests routine human review, **Then** its comment explains that project policy requires their approval of the current head and asks them to review and approve or request changes; it reports automated approval only when verified and does not claim CI passed without verification.
3. **Given** an open, ready PR is handed to a human through needs-human policy or an escalation, **When** ATC requests the designated reviewer, **Then** its comment identifies the actual available hold/escalation reason and the decision needed, reusing or enriching the existing ATC escalation explanation instead of adding a duplicate explanation; if only the needs-human label is known it states that limited fact without inventing a cause.
4. **Given** the live PR is draft, closed or merged, or no human reviewer is configured, **When** a request path runs, **Then** it produces no new human-review request or request-explanation comment, while existing escalation comments/labels and missing-reviewer outcomes retain their behavior.
5. **Given** a request explanation already exists for the same PR head, canonical reason and normalized reviewer set, **When** delivery, verdict posting, an action or a sweep retries/reconciles that handoff, **Then** ATC finds its own marked comment and produces no duplicate explanation; a different head, reason or reviewer set receives a distinct current explanation and another author's copied marker does not suppress ATC's explanation.
6. **Given** GitHub fails a comment read/write or reviewer request, **When** ATC attempts the handoff, **Then** it does not notify a reviewer before its explanation exists, follows that caller's existing retry/failure policy, reconciles a comment whose write landed before an outage, and never claims a reviewer request succeeded when it failed.
7. **Given** routine review is gated by exact-head automated approval or the PR targets an epic integration branch, **When** the existing gate withholds a routine request, **Then** no routine explanation is posted and all restricted-path exceptions, pre-review/ready sequencing and merge decisions remain unchanged.
8. **Given** a stale runner epoch, a foreign-workspace target, lost organisation ownership or an uncovered repository, **When** the guarded request flow is attempted, **Then** the existing refusal prevents new GitHub writes, and successful explanation text contains only bounded reason/path/reviewer evidence and no credentials or raw provider output.

### Edge Cases

- Reviewers may be users written as login/@login or configured org/team recipients; explanation identity normalizes casing/order/prefixes while preserving existing request translation.
- A PR may become draft/closed or move heads between planning and execution; use the existing live boundary and exact-head guards, and do not imply unverified review/CI state.
- Changed-file evidence may be unavailable; preserve the existing conservative policy and explain that uncertainty without inventing paths.
- GitHub may apply a comment and lose its response; retries reconcile the bot's marked comment.
- An existing escalation explanation must remain the single explanation for that handoff; retain escalation behavior for non-PR/draft/unconfigured cases.
- An unrelated author may copy a marker; only the acting ATC bot's comment establishes the explanation.

## Requirements

### Functional Requirements

- **FR-001**: Every existing ATC request for human PR review MUST have a comment authored by Autop ATC identifying the requested reviewers, factual reason, relevant head context and required human action before reviewer notification. [S1–S3, S6]
- **FR-002**: Restricted-path explanations MUST list verified matching paths and explain why human review remains needed independent of an automated substantive approval; unavailable changed-file evidence MUST be stated as uncertainty. [S1]
- **FR-003**: Obligatory-review explanations MUST identify the configured human-approval obligation and current-head action, and report automated review/CI success only when verified. Existing requests at ready without configured final automated review MUST remain supported. [S2, S7]
- **FR-004**: Needs-human and escalation explanations MUST use the actual available reason, identify the requested decision, reuse/enrich the existing ATC escalation explanation for the same handoff, and never invent an unknown hold cause. [S3]
- **FR-005**: System MUST NOT emit a new request explanation or human-review notification for a live draft/closed/merged PR, no configured human, or a routine handoff denied by the existing approval/epic gate; existing escalation and missing-reviewer outcomes MUST remain intact. [S4, S7]
- **FR-006**: Explanation identity MUST be stable across retries/reconciliation for one repository/PR, head, canonical reason and normalized recipient set; the same identity MUST reuse the acting bot's marked explanation, while changed identity MUST have a distinct explanation. [S5]
- **FR-007**: A failed explanation lookup/write MUST prevent reviewer notification without explanation, and GitHub outages/rejections MUST retain each caller's existing retry/failure outcome; wording MUST never claim a failed reviewer request succeeded. [S6]
- **FR-008**: Existing readiness, pre-review/final-review sequencing, exact-head automated approvals, epic rules, restricted-path exceptions, review verdicts, labels and merge policy MUST remain unchanged. [S1, S4, S7]
- **FR-009**: Existing workspace/organisation/repository and current-epoch guards MUST continue to cover new explanation writes; new rendered reason text MUST be capped at 2,000 characters, restricted evidence MUST show at most 20 paths with an omitted count when needed, and all displayed evidence MUST be escaped/redacted and contain no credentials, raw provider output or forged trust markers. [S8]

### Key Entities

- **Human review handoff**: Existing request decision, PR/head, recipient set and factual reason; no new runtime state authority.
- **Request explanation**: Bot-authored PR comment with human-readable reason/action and a hidden reconciliation identity.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Each of the four existing handoff categories has passing acceptance coverage proving the reviewer can read a factual reason and required action on the PR.
- **SC-002**: Retry/reconciliation cases produce zero duplicate explanations for a fixed handoff identity and distinct current explanations for changed head/reason/recipients.
- **SC-003**: Failure/readiness/approval/tenant/epoch refusal cases produce zero reviewer notifications without their required explanation and zero new writes across refused boundaries.
- **SC-004**: All affected ATC repository gates pass with disposable database-backed coverage and no secret canary appearing in comments, responses or logs.

## Assumptions

- Human-review requests retain current user/team configuration and timing; no reviewer selection, automerge or hold policy changes.
- A needs-human label alone is sufficient evidence to explain that a human decision is required, but not to infer the unknown original cause.
- Feature-only P2, one ATC story, no known blocker or person-only preparation step.
- No console/runner/landing work, new API/schema/config/protocol/label/board contract, live deployment or historical PR backfill.
