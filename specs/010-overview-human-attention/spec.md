# Feature Specification: Overview human attention

**Feature Branch**: `010-overview-human-attention` (feature identifier; authoring stays on control `main`)

**Created**: 2026-10-03

**Status**: Ready for backlog

**Input**: User description: "Improvements: Needs a human block -block should not be on the Project page. -Should have clickable links to the PR"

## Clarifications

### Session 2026-10-03

- Q: Should the block remain on Overview only, as a P2 fix? → A: Yes — Overview only, P2 fix.
- The operator explicitly approved the reviewed single-issue proposal, including its console-design release blocker, bounded scope and existing safe GitHub destination.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>

### User Story 1 - Inspect human escalations from Overview (Priority: P2)

As an operator, I want human escalations in one workspace Overview area with clickable GitHub targets, so I can inspect the affected PR without reconstructing its destination or encountering a duplicate block in Project detail.

**Why this priority**: This is a console usability fix using existing information, after the console-design release.

**Independent Test**: With stubbed open, closed and malformed escalations, inspect Overview links and resource states, then visit Project detail and exercise its existing actions; no live GitHub or API calls are required.

**Acceptance Scenarios**:

1. **Given** an open escalation with a valid GitHub PR target, **When** Overview displays that escalation, **Then** its target is a keyboard-accessible GitHub link with the original target as its visible label, the correct repository and number, and the existing safe external-link attributes. [S1.1; FR-001]

2. **Given** an escalation whose target is malformed or is not an `owner/repo#number` reference, **When** Overview displays it, **Then** its target remains readable text and no executable, arbitrary-host or invented GitHub link is rendered. [S1.2; FR-002]

3. **Given** a project with open escalations, **When** I visit its Project detail page, **Then** no “Needs a human” escalation block is present and the page makes no dedicated project-escalation request, while its existing project actions, summary, flows, queue, recent jobs and sweeps remain available. [S1.3; FR-003]

4. **Given** open and closed workspace escalations, **When** Overview renders, **Then** it keeps the inherited open-only filtering, displayed-row selection and escalation metadata, and gives every displayed valid target its own matching GitHub link. [S1.4; FR-001, FR-004]

5. **Given** loading, empty, error or retained-stale escalation data and other Overview attention categories, **When** Overview renders, **Then** the console-design resource-state messages, retry behavior, section ordering and other attention categories remain unchanged by the target-link change. [S1.5; FR-004]

6. **Given** a long valid escalation target, **When** I inspect Overview at 1280×900 and 390×844 and navigate its link using the keyboard, **Then** the target remains readable, focus is visible, and the linked target causes no horizontal document overflow. [S1.6; FR-005]

### Edge Cases

- A valid target can identify an issue or PR; retain the original target label and the existing destination that works for either.
- Malformed references and hostile URL-like strings remain plain text.
- Closed escalations remain excluded; inherited row selection does not expand.
- Loading, empty, error and retained-stale states keep their released console-design treatment.
- Long references retain readable wrapping and visible keyboard focus at both required screen sizes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every displayed valid escalation reference MUST be a keyboard-accessible link to the matching GitHub issue or PR, with its original target label and existing external-link protections.
- **FR-002**: A malformed or non-reference escalation target MUST remain readable text without an executable, arbitrary-host or invented destination.
- **FR-003**: The human-escalation block MUST appear on Overview only; Project detail MUST remove its dedicated escalation request and retain existing project actions and other sections.
- **FR-004**: The change MUST preserve the released console-design Overview ordering, other attention categories, open-only filtering, displayed-row selection, metadata and loading/empty/error/stale/retry behavior.
- **FR-005**: Long linked targets MUST remain readable without horizontal document overflow at 1280×900 and 390×844, with visible keyboard focus.

### Key Entities

- **Escalation**: Existing workspace-scoped human-attention fact containing target, policy, status, reason, project identity and creation time. No fields or state transitions change.
- **GitHub target**: Existing repository-and-number reference identifying an issue or PR. The data does not discriminate between them.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of displayed valid escalation references in the acceptance fixtures have their matching GitHub destination, while all malformed fixture targets remain text.
- **SC-002**: Project detail contains zero human-escalation blocks and zero dedicated escalation requests in the acceptance fixture, with existing actions still available.
- **SC-003**: All six acceptance scenarios pass, including both required screen sizes and keyboard access.

## Assumptions

- The console-design epic `autop-dev/control#1` is fully released to the default branch before implementation; closing children into its integration branch is insufficient.
- Existing GitHub issue/PR destination behavior remains suitable for PR references; this fix adds no target-kind lookup.
- This later requirement supersedes spec 006 S6.1's Project detail escalation placement only. Preserve its remaining project, queue and board requirements; update conflicting inherited tests in this follow-up.
- Existing backlog issues and their pinned specs remain untouched.

## Boundaries

UI-only implementation in `autop-dev/web`; `autop-dev/control` owns planning. No API/schema/protocol/config/board-field/scheduler change; preserve workspace scope, session/CSRF behavior, safe links, CSP and text-node rendering. No escalation resolution controls, new detail surface, extra metrics, expanded list, PR-type discovery, production infrastructure changes or edits to existing backlog issues.
