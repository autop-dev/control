# Feature Specification: Show compact organisation and project lists

**Feature Branch**: `authoring/46a5b9f4-e41c-4dc0-b0a2-5664bcc2c840`
**Feature Directory**: `049-compact-entity-lists`
**Created**: 2026-10-15
**Status**: Reviewed for proposal
**Input**: "Orgs, Projects should be A compacts list in 1 column with base information about item. on click (tap) opened full detailed information."

## Problem and intake

Organisations currently displays installation tables, repository coverage and
management actions inline for every organisation. Projects uses cards containing
name, organisation, status, repository count, board, pause reason and update time;
project names link to an existing detail page. Workspace users need compact
summaries in one column and full details when selecting an item. The intended
benefit is easier scanning; no measured impact was supplied.

- Title: Show compact organisation and project lists.
- Type: feature; presentation and navigation enhancement.
- Priority: P2, the default for features; no urgent blocker reported.
- Affected repository: `autop-dev/web`; control owns planning records.
- Backwards-incompatible: no API, SQL or protocol changes expected.
- Human-only: no exclusive human implementation step identified.
- Hard constraints: single column on desktop and mobile; preserve existing
  information, permissions, action safeguards and error handling.
- Depends on: existing organisation/project data and navigation; no external
  issue dependency identified.
- Links: existing `/orgs`, `/projects` and `/projects/:id` console screens.
- Out of scope: other screens, new metrics, search, sorting, filtering,
  backend changes and changes to onboarding or management-action semantics.

## Clarifications

### Session 2026-10-15

- Q: When you click or tap a row, where should details open? → A: Separate detail page.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Scan organisations and open details (Priority: P2)

As a workspace user, I can scan organisation summaries and open one organisation
for its full installation and repository information and available actions.

**Why this priority**: Delivers the requested organisation presentation.
**Independent Test**: Open Organisations with several organisations and activate
an item using pointer, touch and keyboard input.

**Acceptance Scenarios**:

1. **Given** several organisations, **When** the list loads on desktop or phone,
   **Then** one column of compact rows shows name, readiness and ownership state,
   without installation or repository tables in the summary.
2. **Given** a row, **When** anywhere in its linked summary is clicked, tapped or activated
   by keyboard, **Then** the selected organisation’s separate detail page opens, supports direct
   opening and refresh, and offers an Organisations link back to the list; browser
   Back also returns to the list after row navigation. Navigation causes no mutation.
3. **Given** opened details, **When** inspected, **Then** verification information,
   ownership warnings, installation statuses and links, repository coverage,
   verify and unlink controls remain available with existing safeguards.
4. **Given** loading, failed or empty data, **When** the organisation list or details are visited,
   **Then** loading feedback or retry is available; the empty list retains onboarding.
5. **Given** long names or setup-needed organisations, **When** viewed at phone
   width or reached by keyboard, **Then** summaries remain readable without
   horizontal page overflow and focused controls have visible focus.

6. **Given** an invalid, unknown or unlinked organisation address, **When**
   opened, **Then** an unavailable/not-found state offers a return to Organisations,
   and no other organisation’s details or management controls appear.
7. **Given** an organisation detail page, **When** ownership verification succeeds,
   **Then** ownership, readiness, verification time and coverage refresh; successful
   unlink returns to Organisations, while a failed unlink stays on details and
   shows the existing server reason.

<a id="user-story-2"></a>
### User Story 2 - Scan projects and open details (Priority: P2)

As a workspace user, I can scan project summaries and open a selected project's
full information and management capabilities.

**Why this priority**: Completes the requested project presentation independently
of the organisation screen.
**Independent Test**: Open Projects with active and paused projects and activate
an item using pointer, touch and keyboard input.

**Acceptance Scenarios**:

1. **Given** several projects, **When** Projects loads on desktop or phone,
   **Then** one column of compact rows shows name, organisation, status and
   repository count.
2. **Given** a row, **When** anywhere in its linked summary is clicked, tapped or activated
   by keyboard, **Then** the selected project’s existing separate detail page opens, supports direct
   opening and refresh, and offers a Projects link back to the list; browser Back
   also returns to the list after row navigation. Navigation causes no mutation.
3. **Given** a paused project, **When** details open, **Then** the pause reason
   and existing information and actions remain available with existing
   permission and confirmation behavior; board link and last-updated time removed
   from the list are available on the detail page.
4. **Given** loading, failed or empty data, **When** the project list or details are visited,
   **Then** existing loading/retry feedback is retained; the empty list retains
   create-first-project feedback.
5. **Given** long names at phone width, **When** the list is displayed or reached
   by keyboard, **Then** it remains one column without horizontal page overflow
   and focused controls have visible focus.

6. **Given** an unknown or deleted project address, **When** opened, **Then**
   the existing not-found feedback is retained and no other project is displayed.

### Edge Cases

- Long names wrap without hiding statuses or activation targets.
- Missing/suspended installations and non-owner organisations retain their
  current readiness and ownership meaning.
- Empty screens retain existing onboarding or creation entry points.
- Failed list/detail requests retain appropriate failure and retry feedback.
- Opening details does not invoke verify, unlink, pause, resume or delete actions.

## Requirements

### Functional Requirements

- **FR-001**: Both lists MUST show one item per row in one column at desktop and
  phone widths, with detailed tables and management controls absent from compact
  summaries. Covered by US1.1 and US2.1.
- **FR-002**: Organisation summaries MUST show name, readiness and ownership
  state; project summaries MUST show name, organisation, status and repository
  count. Field selection is the labelled assumption stated during intake.
  Covered by US1.1 and US2.1.
- **FR-003**: Each row’s entire summary MUST be one semantic link that opens
  the selected item’s separate detail page by click, tap or keyboard activation.
  Details MUST support direct opening and refresh, a named return link and browser
  Back after list navigation. Opening details MUST NOT invoke a management action.
  Covered by US1.2 and US2.2.
- **FR-004**: Full existing information and management capabilities MUST remain
  available with unchanged permission and confirmation behavior. Covered by
  US1.3, US1.7 and US2.3.
- **FR-005**: Existing loading, empty, failure and retry states and linking or
  creation entry points MUST remain available. Covered by US1.4 and US2.4.
- **FR-006**: Both lists MUST support visible keyboard focus and long labels
  without horizontal page overflow at phone width. Covered by US1.5 and US2.5.

- **FR-007**: Invalid/unavailable detail addresses MUST show not-found feedback
  without substituting another item; organisation details MUST offer a return to
  the list. Covered by US1.6 and US2.6.

### Key Entities

- Organisation: linked GitHub organisation, ownership/readiness, installations
  and repository coverage.
- Project: named organisation-bound project, status, repository membership and
  existing configuration and operational information.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Both screens display exactly one column at 1280×900 and 390×844.
- **SC-002**: Opening details requires one click, tap or keyboard activation.
- **SC-003**: All existing detail information and management capabilities remain
  reachable after the presentation change.
- **SC-004**: Both lists pass keyboard, long-name, empty, failure and retry checks
  without horizontal page overflow at the specified phone viewport.

## Assumptions

- Web-only scope follows from existing data and detail content already being
  available. No new server behavior is requested.
- Summary fields reuse existing values; their selection is a product assumption
  which the requester can change.
- Separate detail pages are confirmed by the requester. Compact means only the
  stated summary fields in a full-width row, no detail tables, card footers or
  management actions; labels may wrap on phones rather than being truncated.
- Preserve current order and current theme; no new pagination, telemetry,
  performance target, access policy or persistence is introduced.
- Evidence is read-only inspection of the supplied web checkout, principally
  `src/pages/Orgs.tsx`, `src/pages/Projects.tsx`, `src/pages/ProjectDetail.tsx`,
  `src/api/endpoints.ts` and routes in `src/App.tsx`. No live UI inspection or
  product tests ran during authoring. Planning records exact source revision.
- Two independently testable P2 stories cover the two screens; neither needs a
  human-only step or an external issue blocker. Each ships as one web PR.
