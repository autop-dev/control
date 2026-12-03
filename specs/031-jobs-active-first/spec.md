# Feature Specification: Show queued and running work above finished entries in the Jobs list

**Feature Branch**: `031-jobs-active-first` (spec identifier; authoring on control main)
**Created**: 2026-10-10
**Status**: Ready for backlog; the user answered the three clarifications on 2026-10-10 (see §Clarifications)
**Input**: User description: "in the epic #81: Queued and leased jobs should be displayed separately from the other, finished. Always above job, that have terminal state."

## Context

The console's Jobs page (`autop-dev/web`, spec 024 US4, web PR #60, released to `main` in PR #66) shows one list of the workspace's work: up to 100 jobs and up to 100 board sweeps are read once each, merged, ordered newest first by job creation time or sweep start time (type then identifier ascending on equal times) and cut to the newest 100 entries. The State filter offers the groups `Queued or running` (`queued`, `leased`, `reconciling`), `Needs attention`, `Succeeded` and `Cancelled or skipped`; the Project filter narrows both sources and a specific State or Kind hides sweeps with a hint.

In that order a job that is still queued or running sits wherever its creation time puts it. A `leased` job created forty minutes ago appears below every job and sweep created since, so a tenant looking for what Autop is doing right now scans past finished rows or switches the State filter to `Queued or running` and loses the finished context. The user, working inside epic atc#81 (console operational clarity), asked for queued and leased jobs to be displayed separately from finished ones and always above every entry with a terminal state.

The plane already returns each job's `state` on the list read and the console already knows the terminal states (`succeeded`, `failed`, `exhausted`, `cancelled`, `needs_human`, `skipped`); no API change is needed for the grouping.

## Clarifications

### Session 2026-10-10

- Q: Which entries sit above the line, and in what order? → A: Every job in a non-terminal state (`queued`, `leased`, `reconciling`) and every board sweep that has not finished form the in-flight group. Inside it, **running entries come first** (`leased` and `reconciling` jobs and running sweeps, newest first as today), **then queued jobs, oldest queued first** (FIFO, matching the order in which runners pick them up). Rejected: keeping the plain newest-first order inside the group; promoting only `queued` and `leased` with sweeps left chronological.
- Q: Does the in-flight group come from the same newest-100 sample, or is it read completely? → A: The same sample. The merged newest-100 entries are partitioned, no additional request is made per refresh and spec 024 FR-016 (one jobs read and one sweep read per refresh) holds; an in-flight job older than the 100 newest entries is not shown, as today. Rejected: a third read per refresh for non-terminal jobs.
- Q: How is the separation shown? → A: Labelled group rows inside the one table — `Queued or running` with the group's count above the in-flight entries and `Finished` above the rest — shown only when the list contains entries of both groups; nothing changes when every entry is on one side (for example under the `Queued or running` or `Succeeded` filter). Rejected: two separate tables; a divider line without text.

Assumption about sweeps, stated explicitly for veto: a running board sweep is a running entry, so it sorts among the `leased` and `reconciling` jobs by its start time (newest first, type then identifier on ties), never among the queued jobs; sweeps have no queued state. Further details inferred by the author, stated for veto: the change applies to the Jobs page only, so a project's Recent jobs table keeps the plane's order (it links to the project's Jobs list); a `leased` job with a cancellation requested is a running entry until the plane reports a terminal state; a job whose state the console does not recognise is treated as finished rather than promoted; scope is `autop-dev/web` only, type feature, priority P2 like its sibling stories, backwards compatible, no human-only step, one story, filed as a child of epic atc#81 on `epic/024-console-operations`.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - See in-flight work before finished work in the Jobs list (Priority: P2)

As a tenant watching the console, I want the Jobs list to show the jobs that are queued or running (and the board sweep that is running) as their own group at the top, above everything that has finished — what is running first, then what is waiting in the order it will be picked up — so that I can see what Autop is doing right now and what comes next without scanning the finished history or losing it behind a filter.

**Why this priority**: console usability improvement authored under epic atc#81 and now standalone (filed as web#65, P1 per the operator's label); the information is already on the page, only its order hides it. No plane, protocol or API change.

**Independent Test**: With the Playwright suite's stateful API stub (`tests/support/mockApi.ts`), seed jobs in every non-terminal and terminal state with creation times that interleave them (several queued jobs with distinct creation times), a running and finished board sweeps, open the Jobs page under the production build at 1280×900 and 390×844 and assert the order, the group rows, the unchanged request budget and the unchanged project-detail table.

**Acceptance Scenarios**:

1. **Given** jobs in the states `leased`, `reconciling` and at least three `queued` jobs with distinct creation times, all interleaved by creation time with finished jobs, plus a running board sweep that started before several finished entries and after one of the running jobs, and finished sweeps, **When** Jobs opens with All projects, Any state and Any kind, **Then** every non-terminal job and the running sweep precede every terminal job and finished sweep; inside the in-flight group the running entries (`leased` and `reconciling` jobs and the running sweep) come first, newest first by creation or start time with type then identifier on ties, followed by the queued jobs oldest first; the finished group keeps the existing newest-first order; a group row reading `Queued or running` with the group's count precedes the first group and a group row reading `Finished` precedes the second; and the list still holds at most 100 entries. [S1; FR-001, FR-002, FR-004]
2. **Given** 100 jobs and 100 sweeps returned by the two reads, where one `queued` job is older than the 100 newest entries, **When** Jobs renders, **Then** the newest 100 merged entries are shown, partitioned into the two groups, the older queued job is absent, the group rows do not count toward the 100, and the page made exactly one jobs read and one sweep read for that render. [S2; FR-003, FR-007]
3. **Given** a `leased` job and an older `queued` job shown in the in-flight group, **When** the next five-second refresh reports the leased job as `succeeded` and the queued job as `leased`, **Then** the first appears in the finished group at its creation-time position, the second moves from the queued tail to the running head of the in-flight group, and the in-flight count decreases by one; **When** a later refresh of the jobs read fails, **Then** the last loaded grouped entries remain visible under the existing stale notice and the retry control, and no request other than the jobs read and the sweep read was made. [S3; FR-003, FR-007]
4. **Given** a list whose entries are all finished, or the State filter `Queued or running`, `Needs attention` or `Succeeded`, or a Kind filter, **When** Jobs renders, **Then** no group row appears and the rows are exactly the filtered entries in their existing order; **Given** a mixed list, **When** the Project filter changes, **Then** both groups narrow to that project and the group rows persist only while both groups are non-empty. [S4; FR-004, FR-006]
5. **Given** the mixed list, **When** its rows are inspected and used by keyboard, **Then** each group row spans the table, carries no link, state badge or attention mark, is exposed to assistive technology as the header of the rows that follow it, is skipped by Tab, and every job row keeps its job link, project link, repository link, runner, state badge, attention mark and sweep rows keep their `Board sweep` and `Control plane` cells. [S5; FR-005, FR-007]
6. **Given** a project whose recent jobs include a `queued` job created before several finished jobs, **When** the project detail page renders its Recent jobs table, **Then** the rows keep the plane's newest-first order with no group row, and its All jobs link still opens that project's grouped Jobs list. [S6; FR-008]
7. **Given** long project names, a long sweep error and both groups present at 1280×900 and 390×844, **When** Jobs renders, **Then** the group rows and their counts are readable, the page's description says that running work comes first, then queued work in pickup order, then finished work newest first, the document has no horizontal overflow, and inspected captures of the grouped list at both sizes are in the CI screenshot artifact. [S7; FR-009, FR-010]

### Edge Cases

- `reconciling` is a non-terminal state and a running entry; a `leased` job with a cancellation requested stays a running entry (its existing `cancelling` note remains) until the plane reports `cancelled`.
- A state the console does not know (a newer plane) is treated as finished: only the known in-flight states are promoted, so an unknown value never claims the top of the list.
- A running board sweep is a running entry: it sorts by start time among the `leased` and `reconciling` jobs and precedes every queued job and every finished entry; a sweep whose finish time is set is finished regardless of its report error.
- Queued jobs with equal creation times keep their identifier order (ascending); running entries and finished entries keep the existing tie rule (type then identifier ascending).
- When the sweep read is loading or has failed, the in-flight group may hold jobs only; the sweep source's loading, error, retry or stale state is shown exactly as before and is never represented as an empty group.
- Group membership comes from the last loaded data of each source; a stale read keeps its grouping and its stale notice.
- Under the `Queued or running` State filter every entry is in flight and under the other State filters every entry is finished, so no group row appears in either case; the filter hint about hidden sweeps is unchanged.
- An in-flight entry older than the 100 newest merged entries is outside the bounded sample and is not shown (Q2 default); the list never claims to be complete history.
- An empty list shows the existing empty state; group rows never appear without entries.

## Requirements

### Functional Requirements

- **FR-001**: The Jobs list MUST show every in-flight entry (a job in a non-terminal state or a board sweep without a finish time) before every finished entry. [S1]
- **FR-002**: Inside the in-flight group the running entries (`leased` and `reconciling` jobs, running sweeps) MUST come first in the existing order (newest first by job creation time or sweep start time, then type ascending, then identifier ascending on equal times), followed by the `queued` jobs oldest first (creation time ascending, identifier ascending on equal times); the finished group MUST keep the existing newest-first order. [S1]
- **FR-003**: The two groups MUST be a partition of the same bounded merged sample (the newest 100 entries of the existing jobs and sweep reads); grouping MUST add no request, and an entry MUST move between groups on the refresh that reports its state change. [S2, S3]
- **FR-004**: When the list contains entries of both groups, a group row labelled `Queued or running` with the group's count MUST precede the in-flight entries and a group row labelled `Finished` MUST precede the finished entries; when every entry is in one group, no group row MUST appear. [S1, S4]
- **FR-005**: A group row MUST span the table, carry no link, badge or attention mark, be exposed to assistive technology as the header of the rows that follow, not take keyboard focus and not count toward the 100-entry limit. [S5]
- **FR-006**: The Project, State and Kind filters MUST apply before grouping with their existing behaviour (Project narrows both sources; a specific State or Kind hides sweeps with the existing hint). [S4]
- **FR-007**: Job rows, sweep rows, attention marks, links, columns, the five-second refresh, the one-jobs-read-and-one-sweep-read budget, the source loading/error/retry/stale states and the empty state MUST remain as spec 024 US3 and US4 define them. [S2, S3, S5]
- **FR-008**: Grouping MUST apply to the Jobs page only; a project's Recent jobs table MUST keep the plane's order with no group row. [S6]
- **FR-009**: The grouped list MUST render without horizontal overflow at 1280×900 and 390×844 with readable group rows, and inspected captures at both sizes MUST be in the CI screenshot artifact. [S7]
- **FR-010**: The page's description MUST state the order truthfully: running work first, then queued work in pickup order, then finished work newest first. [S7]

### Key Entities

- **In-flight entry**: a running entry (a job whose state is `leased` or `reconciling`, or a board sweep whose finish time is absent) or a queued entry (a job whose state is `queued`).
- **Finished entry**: any other job (a terminal or unrecognised state) or a board sweep with a finish time.
- **Group row**: a labelled, non-interactive table row introducing a group; present only when both groups have entries.

## Success Criteria

### Measurable Outcomes

- **SC-001**: On the default Jobs list, the last in-flight entry is always above the first finished entry and the last running entry is above the first queued one; a tenant finds every running job in the first rows and reads the queued jobs in pickup order without using a filter.
- **SC-002**: A refresh of the Jobs page still makes at most two reads (jobs and sweeps); the grouped list never exceeds 100 entries.
- **SC-003**: All seven scenarios have named Playwright tests in `autop-dev/web` that pass in `npm test` against the production build, `npm run lint` and `npm run typecheck` pass, and the spec 024 US3/US4 tests pass with only their ordering and row-count expectations amended.
- **SC-004**: The `jobs` captures at 1280×900 and 390×844 in the CI artifact show both group rows with no horizontal overflow.

## Assumptions

- The plane's job list read already carries `state` for each job and the sweep read carries `finished_at`; no plane change is required (verified in `atc/api/v1_runners.py` `list_jobs` and web `src/api/types.ts`).
- The State filter's `Queued or running` group (`queued`, `leased`, `reconciling`) is the console's existing definition of in-flight work; the group row reuses its label so the two never disagree.
- The grouping is computed in the console from the merged sample; it is a presentation order, not a plane-side query. Oldest-first for queued jobs mirrors the plane's pickup order (jobs are leased by priority and age); the console shows creation order only and does not reproduce priority tie-breaks.
- Test and screenshot changes in `autop-dev/web` are required work but are not counted as production code.

## Out of Scope

- Any ATC or API change; the runner; the project detail Recent jobs table; Overview; the job detail page.
- Pagination, a complete in-flight read, a separate in-flight page or a sweep-specific filter.
- Changing the State filter groups, the 100-entry limit, the refresh interval, the sweep row contents or Sweep now.
- Reordering by priority, runner or project inside a group; reproducing the plane's exact lease order (priority before age) among queued jobs.
