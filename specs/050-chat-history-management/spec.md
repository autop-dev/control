# Feature Specification: Consistent chat navigation and conversation management

**Feature**: `050-chat-history-management`
**Created**: 2026-10-16
**Status**: Approved for backlog publication (2026-10-16)
**Input**: User description:

> Improve chat
> - Left panel has different width when chat is selected other then other functions
> - Add conversation deletion instead of closing (jsut delete from db and from list)
> - Right panel does not show the conversation for all projects, only for autop, they should be in chronological decending order of last modified.

## Context

The chat layout uses its own left navigation widths. The right panel chooses the selected project, or the first project, and displays only twenty of that project's conversations. Closing keeps the conversation and transcript in storage and lists. People need stable navigation geometry, history across their workspace's projects, and permanent conversation removal.

## Clarifications

### Session 2026-10-16

- Inferred: “all projects” means every project in the active workspace; the project chosen for new work does not filter history.
- Operator-approved policy (2026-10-16): wait until active work stops; deletion does not implicitly cancel a turn or filing.
- Inferred compatibility: retain the legacy close service operation and existing closed sessions; replace the console's close action with Delete conversation.

## User Scenarios & Testing *(mandatory)*

<a id="user-story-1"></a>
### User Story 1 - Manage stored conversations safely (Priority: P1)

A workspace member can retrieve the workspace's history and permanently remove an idle conversation while active work retains the records it needs.

**Why this priority**: This durable contract enables both console improvements. P1 denotes relative story ordering; all backlog issues use inferred priority P2.

**Independent Test**: Exercise the authenticated service with two projects in one disposable workspace and a second workspace; inspect persisted conversation rows after deletion.

**Acceptance Scenarios**:

1. **Given** conversations in two active-workspace projects and another workspace, **When** a member requests active-workspace history, **Then** it contains every conversation of both local projects with owning project identifier and name, excludes the other workspace, and orders modification time descending with deterministic ties. [S1.1; FR-001, FR-002]
2. **Given** an idle open, failed, proposed, filed or historical closed conversation, **When** an authorized member deletes it, **Then** its conversation and all messages are removed atomically with a metadata-only deletion audit, later reads answer not found, and project and workspace histories omit it. [S1.2; FR-003, FR-004]
3. **Given** a queued/running turn, a filing conversation, or an associated pending/running authoring action, **When** deletion is attempted, **Then** it answers conflict with an actionable explanation and changes no conversation, message, job, action or external artifact. [S1.3; FR-005]
4. **Given** deletion races with starting a turn, confirming a proposal or discarding a proposal, **When** both operations contend for the conversation, **Then** they serialize on its lock: deletion cannot remove records needed by work that won, and work cannot start on a conversation whose deletion won. [S1.4; FR-005, FR-006]
5. **Given** unauthenticated requests, viewer mutations, invalid mutation session protections, or unknown, foreign-workspace and wrong-project identifiers, **When** history or deletion is requested as applicable, **Then** existing authentication and role rules apply, invalid mutations are refused, and unknown or foreign identifiers return indistinguishable not-found responses without row changes. [S1.5; FR-007]
6. **Given** a filed conversation with completed work and existing GitHub issues, branches and commits, **When** it is deleted or that deletion is repeated, **Then** the first removes only conversation/messages, GitHub artifacts and operational history remain intact, no GitHub operation is scheduled, and a repeat answers not found. [S1.6; FR-004, FR-008]

---

<a id="user-story-2"></a>
### User Story 2 - Browse every project's conversations by recency (Priority: P2)

A person resumes conversations from any project through the right panel without first changing the project chosen for new work.

**Why this priority**: The current project filter hides other recent conversations.

**Independent Test**: Stub interleaved modification times across two projects, more than twenty conversations and a second workspace.

**Acceptance Scenarios**:

1. **Given** two projects with interleaved conversation modification times, **When** a person opens chat welcome or a conversation from either project and changes the new-chat project selection, **Then** the right panel continues to show both projects in one modification-descending list with owning project names and the service's deterministic tie order. [S2.1; FR-001, FR-002, FR-009]
2. **Given** more than twenty conversations and duplicate titles in different projects, **When** a person scrolls history and chooses any row, **Then** every conversation is reachable without a silent twenty-row limit, the row opens its own project's conversation, and only the current conversation is marked current. [S2.2; FR-009, FR-010]
3. **Given** empty history, an initial request in progress or a history failure, **When** the panel is opened and a failed request is retried, **Then** loading, empty and retry messages remain usable and successful retry restores the complete ordered list. [S2.3; FR-011]
4. **Given** the active workspace changes while old history is still in flight, **When** the old response resolves and new history loads, **Then** no old-workspace row appears under the new workspace and late responses cannot replace its history. [S2.4; FR-007, FR-012]
5. **Given** a conversation is modified or deleted and the next successful history refresh completes, **When** history is shown, **Then** the changed row has its correct recency position, deleted rows are absent, and phone history still collapses after following a row without horizontal page overflow at 390 pixels. [S2.5; FR-010, FR-012, FR-015]

---

<a id="user-story-3"></a>
### User Story 3 - Delete an unwanted conversation from the console (Priority: P2)

A workspace member explicitly deletes an unwanted conversation, understands the permanent effect and returns to chat after success.

**Why this priority**: Closing retains unwanted conversations in storage and lists.

**Independent Test**: Confirm header deletion with the stubbed service, revisit history and project lists, and simulate refusal/network failure.

**Acceptance Scenarios**:

1. **Given** an idle open, failed, proposed, filed or historical closed conversation, **When** a member chooses Delete conversation and confirms that its transcript is permanently removed while filed GitHub work remains, **Then** one successful deletion returns to chat welcome with its project selected and the conversation is absent from both history and project list after successful refreshes and reload. [S3.1; FR-003, FR-013]
2. **Given** deletion confirmation is visible, **When** it is canceled or activated repeatedly while a confirmed request is pending, **Then** cancellation sends no mutation and pending deletion sends one request with a visible busy state. [S3.2; FR-013]
3. **Given** a turn or filing is active or the service refuses deletion for pending authoring work, **When** the delete control is inspected or used, **Then** it explains why deletion must wait, keeps the conversation visible, and neither requests cancellation nor falls back to close. [S3.3; FR-005, FR-013]
4. **Given** deletion fails with a network or service error, **When** the request finishes, **Then** a visible error is available even for proposed, filed and closed conversations, the person stays on the conversation, and deliberate retry is possible without losing its transcript. [S3.4; FR-011, FR-013]
5. **Given** keyboard use on desktop or a 390-pixel phone, **When** deletion confirmation is opened, canceled or completed, **Then** accessible names and focus remain usable, the control does not overflow, and no Close conversation action remains in the console. [S3.5; FR-013, FR-015]

---

<a id="user-story-4"></a>
### User Story 4 - Keep the left navigation width stable (Priority: P2)

A person moving between Chat and other functions sees the same left navigation width for the same viewport and expanded/collapsed state.

**Why this priority**: Route changes currently alter navigation geometry despite an unchanged preference.

**Independent Test**: Compare navigation bounds on Overview, chat welcome and a conversation at fixed viewports and sidebar states.

**Acceptance Scenarios**:

1. **Given** expanded navigation at a fixed viewport width of 1024, 1280 or 1440 pixels, **When** the person moves between Overview, chat welcome and a conversation, **Then** its width is equal within one CSS pixel at each viewport and chat history retains its right panel. [S4.1; FR-014]
2. **Given** collapsed navigation at those desktop sizes or either sidebar state at 800 pixels, **When** the person moves between those routes or reloads, **Then** navigation widths remain equal within one CSS pixel for the same state and the saved collapse preference remains effective. [S4.2; FR-014]
3. **Given** a 390-by-844-pixel viewport and keyboard navigation, **When** the drawer is opened and closed on Chat and Overview, **Then** drawer interaction and visible focus remain usable, horizontal page overflow is absent, and chat history disclosure remains available. [S4.3; FR-015]

### Edge Cases

- A filed conversation can still have a pending merge; a discarded proposal can leave pending branch cleanup. Both block deletion despite their apparently idle visible state.
- Filing conversations remain protected after failed/skipped filing actions: deletion must not remove the execution hold on incompletely filed issues.
- Include empty/untitled conversations, duplicate titles, equal timestamps and old closed sessions. Deletion does not require an available model route.
- Deletion removes conversation/message rows. It is not a global erasure of job payloads, audit/outbox records, provider sessions or GitHub artifacts.
- No archive or soft-delete substitutes for permanent conversation removal.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: History MUST include conversations from every active-workspace project, identify their owning projects, and be independent of project selection and current chat route.
- **FR-002**: History MUST sort by last modification descending with deterministic ties preserved by the console.
- **FR-003**: Members MUST be able to permanently delete idle open, failed, proposed, filed and historical closed conversations and their full transcripts.
- **FR-004**: Conversation/message removal MUST be atomic with a metadata-only audit; subsequent reads and both history views MUST omit the conversation.
- **FR-005**: Deletion MUST refuse queued/running turns, filing conversations and associated pending/running authoring actions, explain why, and leave all work intact.
- **FR-006**: Deletion and operations starting work MUST serialize on the same conversation, so accepted work retains required records.
- **FR-007**: Reads/mutations MUST preserve workspace scope, role permissions and session protections; unknown/foreign identifiers MUST be indistinguishable.
- **FR-008**: Deletion MUST preserve GitHub work and operational history, schedule no GitHub mutation, and answer not found when repeated.
- **FR-009**: Every conversation MUST be reachable in the right panel without a silent twenty-row cutoff; project selection MUST only choose where new work is created.
- **FR-010**: Rows MUST link to their own project's conversation, mark only the current one and close phone disclosure after navigation.
- **FR-011**: History/deletion MUST expose loading/busy, empty where applicable, failure and deliberate retry states; failed deletion MUST retain the transcript.
- **FR-012**: Refreshes MUST reflect modification/deletion; workspace changes MUST clear old history and reject its late responses.
- **FR-013**: The header MUST replace Close conversation with confirmed Delete conversation for members, explain permanent transcript removal and preserved GitHub work, prevent duplicate pending requests, and return to chat with the owning project selected after success.
- **FR-014**: Navigation width MUST be route-independent at a given viewport/sidebar state and respect the saved collapse preference.
- **FR-015**: History, deletion and navigation MUST remain keyboard-accessible and avoid horizontal page overflow at 390 pixels; retain the phone drawer/disclosure.

### Key Entities

- **Conversation**: Workspace/project-owned session with title, state, creation/modification time, transcript and optional proposal/filing results.
- **Workspace history row**: Conversation summary and owning project identifier/name; no transcript.
- **Associated authoring work**: Live turn or authoring outbox group, including filing, merge and discard cleanup.
- **Deletion audit**: Workspace/project/conversation/requesting-account identifiers, without title, transcript, proposal or credentials.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A two-project fixture with at least twenty-five conversations exposes every conversation in one ordered history, with every row opening the correct project.
- **SC-002**: Successful deletion plus reload leaves zero conversation/message copies in conversation storage or either list; every active-work deletion attempt preserves them.
- **SC-003**: Navigation widths differ by at most one CSS pixel between the three routes at every specified viewport/sidebar state.
- **SC-004**: Desktop and 390-by-844-pixel acceptance flows complete by keyboard with zero horizontal page overflow.

## Assumptions

- Type fix, backlog P2, affected product repos atc/web; no human-only credential, account, infrastructure or payment step.
- Equal width adopts the existing non-chat shell geometry.
- All-project history means the active workspace and all states. Existing ten-second visible-tab refresh and route-change reload are sufficient.
- Active work finishes or is stopped through existing controls before deletion. Filing failures retain existing recovery; no new cancellation or bypass.
- The legacy close service operation stays compatible; no bulk purge of old closed sessions.

## Out of Scope

Provider-session cleanup, deletion of jobs/audit/outbox records, GitHub artifact deletion, new role policy, search/pagination redesign, runner protocol changes, scheduler activation and production infrastructure changes.
