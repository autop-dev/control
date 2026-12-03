# Feature Specification: Compact the Runners list

**Feature Branch**: `authoring/513cac9d-a733-44b5-888e-8a4422a35039`
**Feature Directory**: `049-compact-runners`
**Created**: 2026-10-15
**Status**: Reviewed — ready for proposal
**Input**: “The Runners list should be more compact: no need to list all repos, enough to list projects it works on. Reduce amount of information in the list of runners, make separate screen for 1 runner with all controls and detailed information.”

## Problem and intake

The current Runners list repeats repository names, runtime capabilities, concurrency, policy, build/protocol/platform information, last-seen time, enrollment information, and runner actions in each active runner card. Operators must scan these details to find a runner. The desired outcome is a compact overview and a separate screen for inspecting and managing one runner.

- Title: Compact the Runners list and add runner details.
- Type: feature; priority: P2 (default feature priority, no reported outage).
- Affected repository: `autop-dev/web`; control stores the design.
- Backwards incompatible: no intended API, SQL, or runner protocol changes.
- Human-only: no; implementation and verification are automated work.
- Hard constraints: workspace scope, existing action semantics and confirmations, keyboard access, desktop/mobile usability, and one-time enrollment handling remain intact.
- Depends on: existing runner detail reads, runner actions and workspace project reads; no external issue dependency identified.
- Links: user request in the authoring conversation; inspected source paths recorded in DECISIONS.md.
- Out of scope: new runner operations, job history, telemetry, scheduling changes, backend policy changes, and redesign of runner creation.

## Clarifications

### Session 2026-10-15

- Q: Which projects should the list show: configured or reported-ready? → A: Configured projects (user selected the recommendation).

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - Inspect and manage one runner (Priority: P1)

As a workspace operator, I can open a dedicated screen for one runner to inspect its full existing information and use its existing controls.

**Why this priority**: This is the foundation for US2: a separate destination makes it possible to remove operational detail from the overview without losing access.

**Independent Test**: Open one runner directly, inspect its details, and exercise its existing actions through mocked responses.

**Acceptance Scenarios**:

1. **Given** an existing runner, **When** I open its dedicated screen or reload that screen, **Then** it shows that runner's name, status, reported repositories/runtimes, concurrency and policy, build/protocol/platform, last-seen time, drain intent, and enrollment-pending information where applicable.
2. **Given** a non-revoked runner, **When** I use Edit, Drain/Resume claiming, Re-enroll, or Revoke from its detail screen, **Then** the existing controls, confirmation steps, busy handling, error feedback and refresh behavior are preserved; editing returns me to that runner's details, and re-enrollment information clears on Done, navigation or reload.
3. **Given** a revoked runner, **When** I open its details, **Then** its available information remains readable and mutation controls are unavailable.
4. **Given** a loading, missing, inaccessible, or failed runner read, **When** I visit its details, **Then** I see the appropriate loading/error state and a route back to Runners, without another runner's details.
5. **Given** a desktop or mobile viewport, **When** I navigate using the keyboard and open a runner, **Then** navigation and controls are accessible and the page has no horizontal overflow at 1280×900 or 390×844.

<a id="user-story-2"></a>
### User Story 2 - Scan a compact runner overview (Priority: P2)

As a workspace operator, I can scan runners by name, status and associated projects, then open a runner when I need details or controls.

**Why this priority**: This directly addresses the requested reduction in list information.

**Independent Test**: Populate a workspace with multiple runners and projects, verify compact project summaries and follow runner links.

**Acceptance Scenarios**:

1. **Given** multiple runners, **When** I open Runners, **Then** each active or expanded revoked row shows its linked name, status, drain-request indicator when applicable, and a project summary; repository lists, detailed facts and per-runner mutation controls are absent.
2. **Given** a runner associated with multiple repositories from the same project, **When** project names are summarized, **Then** each configured project appears once by identity rather than once per repository, including projects matched through their control repository; a pending runner with no reported repositories still shows its configured projects.
3. **Given** loading, no associated projects or a failure to load project associations, **When** I view a row, **Then** it distinguishes loading, no configured projects and unavailable association data and keeps the runner detail link usable.
4. **Given** pending, offline, draining or revoked runners, **When** I browse the list, **Then** their status remains clear, revoked runners remain in their existing collapsed group with detail links, and New runner plus existing empty/loading/error states remain available.
5. **Given** long runner/project names and desktop/mobile viewports, **When** I browse the overview using the keyboard, **Then** detail links are reachable and names wrap accessibly without horizontal overflow at 1280×900 or 390×844.
6. **Given** unrestricted repository policy, **When** I view the project summary, **Then** all current workspace projects appear, including paused projects; an explicit empty repository policy or an explicit policy with no matching project instead shows no configured projects.
7. **Given** changed policy or project membership, **When** I return from editing or the next successful refresh completes, **Then** the summary reflects the current configuration; delayed responses for a previous runner or workspace cannot populate the new view.

### Edge Cases

- Multiple project repositories must not duplicate the project label.
- Pending runners may not yet have reported repositories; do not claim observed readiness from configuration alone.
- Project association failures must not masquerade as an empty association.
- Missing or inaccessible runner identifiers must not display another workspace's data.
- Existing revoked-runner grouping remains usable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The overview MUST limit active and expanded revoked runner rows to linked name, status, drain intent when applicable, and project summary. (US2.1, US2.4)
- **FR-002**: The overview MUST summarize distinct projects instead of repository names. A configured project is one with at least one member repository (including its control repository) allowed by the runner repository policy. Unrestricted policy includes all current workspace projects; an explicit empty policy includes none. Include paused projects, deduplicate by project identity, and do not use reported readiness or runtime eligibility to infer membership. (US2.2, US2.3, US2.6)
- **FR-003**: Every runner MUST have a directly navigable detail screen with its existing detailed information. (US1.1, US1.3)
- **FR-004**: Existing per-runner controls MUST be available from details with existing action behavior, confirmation and error handling preserved. (US1.2, US1.3)
- **FR-005**: Navigation MUST support list → details → edit → details and details → list; revoked list entries MUST link to details. (US1.2, US1.4, US2.4)
- **FR-006**: Loading, missing, unavailable, empty and revoked states MUST remain explicit and workspace-scoped. (US1.3, US1.4, US2.3, US2.4, US2.7)
- **FR-007**: Both screens MUST support keyboard navigation and avoid horizontal overflow at desktop/mobile evidence sizes. (US1.5, US2.5)

- **FR-008**: Project summaries MUST refresh with current configuration on return from editing and during the existing periodic refresh, without stale cross-workspace data. Project loading, unavailable data and no configured projects MUST be distinct. (US2.3, US2.7)

### Key Entities *(include if feature involves data)*

- **Runner**: Existing workspace-scoped machine record, reported capabilities, policy, lifecycle status and operator controls.
- **Project**: Existing workspace-scoped project with repository membership; configured association follows permitted repository membership, including the control repository.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: No overview row enumerates repositories or exposes per-runner mutation controls.
- **SC-002**: A runner's existing details and controls are reachable in one navigation from its overview entry.
- **SC-003**: A project appears at most once in each runner summary.
- **SC-004**: Both screens remain keyboard usable and have no horizontal page overflow at 1280×900 and 390×844.

## Assumptions

- “All controls and detailed information” means the existing runner information and operations, not new capabilities, telemetry or history. Reason: the request describes relocation of the current list contents.
- Name, status, project summary and drain intent are the proposed compact overview fields. Reason: they identify the runner and retain the existing distinction between drain intent and reported status.
- Existing Edit remains a separate form launched from details. Reason: a shared creation/edit form already exists; this request does not ask to redesign it.
- Web-only scope is supported by existing workspace-scoped runner and project reads. Both use repository identifiers, so no organisation repository-name lookup is necessary.
- Project names remain visible, in a stable order, with wrapping for long names; no new filtering or pagination. Reason: the request asks to list projects and gives no project-count cap.
- Configured projects indicate repository access only, not readiness to claim a job. Reason: the user explicitly chose configuration and existing runtime/readiness constraints are separate.
