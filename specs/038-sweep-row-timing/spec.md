# Feature Specification: Drop the Started/finished text from board sweep rows

**Feature Branch**: `038-sweep-row-timing` (spec identifier; authoring on control main)
**Created**: 2026-10-10
**Status**: Ready for backlog; no intake question was needed (see §Clarifications)
**Input**: User description: "Started 41m ago, finished 41m ago sound weird. This block is not needed at all."

## Context

The console's Jobs list (spec 024 US4) interleaves the plane's board sweeps with jobs. A sweep row (`web/src/pages/Jobs.tsx` `SweepRow`) fills its State cell with a badge (`running`, `finished`, or `finished with error`), then a second line of text, then any report error:

- while the sweep runs: `Started 41m ago, running`
- once it has finished: `Started 41m ago, finished 41m ago`

A board sweep takes seconds, so the two relative ages in the finished form are the same value nearly every time, and the sentence reads as if something is wrong. Everything it says is already on the row: the badge says whether the sweep is running or finished, and the row's Updated column shows the sweep's finish time, or its start time while it runs (`sweep.finished_at ?? sweep.started_at`), with the absolute time on hover like every other time in the console. The sentence is pure repetition.

The text is rendered by one span (`className="sweep-timing"`, Jobs.tsx lines 97–106 on `main`), styled by one rule in `web/src/styles/jobs.css` shared with `.sweep-error`, and asserted by two expectations in `web/tests/sweep-history.spec.ts` (`sweep_rows_plane_timing_error_no_fake_links`: `/^Started .*, finished /` on the failed sweep and `/^Started .*, running$/` on the running one). Spec 024's FR-014 and scenario S4.2 asked for "start plus finish or running status" to be readable on the row; this feature narrows that to the badge and the Updated column, recorded in this feature's `DECISIONS.md`.

The project detail page on `main` no longer renders sweeps (spec 024 US4 moved the history to Jobs), so the Jobs list is the only place the sentence appears.

## Clarifications

### Session 2026-10-10

- Inferred by the author, stated for veto: type fix; priority P2 (a readability defect on a list people read daily, blocking nothing); one plain issue in `autop-dev/web` (the Jobs page is console code; no API, protocol or schema change); backwards compatible; no human-only step; the whole sentence goes, including the `running` form, because the badge already carries that state; on narrow viewports, where the Updated column is hidden, a sweep row then shows no time at all, exactly as job rows do there, and the badge still says whether it runs.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A sweep row states its outcome once (Priority: P1)

As a project operator reading the Jobs list, I want a board sweep row to tell me its state with its badge and its time in the Updated column, and nothing else, so that I am not shown the same moment twice as "Started 41m ago, finished 41m ago" and do not wonder what that is meant to say.

**Why this priority**: It is the whole feature: a single user-visible defect with a single fix.

**Independent Test**: With the Playwright mock API's sweep history fixture (`addSweepHistory` in `web/tests/support/mockApi.ts`: one running sweep, one finished with an error, one finished cleanly), open `/jobs` with Any state and Any kind and read each sweep row's cells.

**Acceptance Scenarios**:

1. **Given** a finished sweep without an error, **When** its row renders, **Then** its State cell contains exactly the `finished` badge and no text beginning with `Started`, and its Updated cell shows the sweep's finish time as a relative age with the absolute time as its title. [FR-001, FR-003]
2. **Given** a finished sweep whose report carries an error, **When** its row renders, **Then** its State cell contains the `finished with error` badge followed by the error text, no text beginning with `Started`, the row keeps its attention styling, and the project name remains its only link. [FR-001, FR-002, FR-003]
3. **Given** a running sweep (no finish time), **When** its row renders, **Then** its State cell contains exactly the `running` badge, with neither `Started` nor `running` as text outside the badge, and its Updated cell shows the sweep's start time. [FR-001, FR-003]
4. **Given** the Jobs list at 1280×900 and 390×844 with the three fixture sweeps, **When** the page renders, **Then** the document has no horizontal overflow, the badge and any error text stay readable, and inspected captures of both sizes are in the CI screenshot artifact. [FR-004]
5. **Given** the existing Jobs and sweep-history suites, **When** they run, **Then** every expectation holds except the two that asserted the `Started …` sentence, which now assert its absence per scenarios 2 and 3. [FR-005]

---

### Edge Cases

- A sweep with a finish time earlier than its start time (clock skew on the plane) renders the badge and the finish time as before; nothing in this feature compares the two.
- A sweep with a malformed or missing start time and no finish time shows `never` in the Updated cell, as the shared time component already does; the State cell is unaffected.
- The report error may be long: it still wraps inside the State cell under the badge, as today, without the removed line above it.

## Requirements

### Functional Requirements

- **FR-001**: The sweep row's State cell MUST NOT render the start time, the finish time, or the words `Started` / `running` as text; the badge is the only state indicator in that cell. [S1.1, S1.2, S1.3]
- **FR-002**: The sweep row MUST keep rendering its badge states (`running`, `finished`, `finished with error`), its report error text under the badge, its attention styling on an error, the control-plane runner label, the inapplicable repository and priority cells, and the project name as its single link. [S1.2]
- **FR-003**: The sweep row's Updated cell MUST keep showing the finish time, or the start time while the sweep runs, as a relative age with the absolute time as its title. [S1.1, S1.3]
- **FR-004**: The Jobs list with sweep rows MUST remain free of horizontal overflow and readable at 1280×900 and 390×844, with inspected captures in the CI screenshot artifact. [S1.4]
- **FR-005**: The style rule that existed only for the removed text MUST be removed, and the existing automated expectations on the removed text MUST be replaced by expectations that it is absent, with no other expectation weakened. [S1.5]

### Key Entities

- **Sweep history entry**: one control-plane board sweep with its project, start time, nullable finish time and report (spec 024); unchanged by this feature.

## Success Criteria

### Measurable Outcomes

- **SC-001**: No sweep row in the Jobs list shows two relative times for one sweep; the only time on a sweep row is in the Updated column.
- **SC-002**: A person reading a sweep row can tell whether it is running, finished, or finished with an error from the badge alone, and reads the error text in the same cell when there is one.
- **SC-003**: Every automated check of the Jobs list and sweep history passes with the two sentence expectations replaced, and the two viewport captures show no overflow.

## Assumptions

- The Updated column stays hidden on narrow viewports (the existing `hide-narrow` rule), so a sweep row on a phone carries no time at all after this change, as job rows already do; the user's "not needed at all" is read as covering that case.
- The `running` badge is a sufficient live indicator; no spinner or "so far" duration replaces the removed `running` text.
- Only the Jobs list is in scope: the project detail page on `main` does not render sweeps, and the API is unchanged.
