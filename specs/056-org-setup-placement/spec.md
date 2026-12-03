# Feature Specification: Keep Set up inside its organisation item

**Feature Branch**: `authoring/cd755db1-1759-4095-b580-af0d0a89cf92`
**Feature Directory**: `056-org-setup-placement`
**Created**: 2026-10-20
**Status**: Reviewed for proposal
**Input**: "Set up button on organization must be inside the organization item"

## Problem and intake

On Organisations, the organisation summary has its own rounded border and
the setup controls appear as a separate bordered strip underneath. Workspace
owners should see the Set up action as part of the organisation it operates
on. The separation weakens that association, especially with several items.

- Title: Keep Set up inside its organisation item.
- Type: fix; this changes placement of an existing control.
- Priority: P2, the default; no blocking incident was reported.
- Affected repository: `autop-dev/web`; control contains planning only.
- Backwards-incompatible: no; preserve all existing service contracts.
- Human-only: no; one automated implementation story.
- Hard constraints: one PR, at most 300 changed production-code lines,
  separate keyboard-accessible navigation and setup controls, existing theme,
  workspace permissions, desktop/mobile verification and repository gates.
- Depends on: none; the existing setup control is present in the inspected
  web source. This change does not require spec 054's other layout work.
- Evidence/links: web commit
  `3e122d97d07a05d599543bc1a883df72346e4c82` (locally available
  `origin/main`), `src/pages/Orgs.tsx`, `src/styles/org-list.css`,
  `src/styles/authoring.css`; see plan.md for the exact source findings.
  The checked-out web HEAD is older; authoring inspected the remote-tracking
  commit without changing that checkout. Live remote freshness is unverified.
- Out of scope: changing setup workflow or project membership; organisation
  onboarding/detail redesign; adding setup to viewers; merging Projects and
  Organisations screens; backend, database, routing or deployment changes.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Find Set up within its organisation item (Priority: P2)

As a workspace owner, I see Set up inside the same visible item as its
organisation, so I can identify the action's context before starting setup.

**Why this priority**: A bounded usability fix for an existing action.

**Independent Test**: Open Organisations with two organisations and zero,
one and multiple projects; inspect and operate each item on desktop and phone.

**Acceptance Scenarios**:

1. **S1 — Single visual item (FR-001): Given** an owner and a linked
   organisation with a project, **When** Organisations is displayed,
   **Then** its name, status, role and Set up action are enclosed by one
   continuous outer card border and background; Set up is within the card,
   not a separately outlined strip below it.
2. **S2 — Correct project (FR-002): Given** two organisations and an
   organisation with one or multiple projects, **When** the owner activates
   Set up (selecting a project when several exist), **Then** setup opens for
   that organisation's selected project, retains the existing default for
   one project and never selects a project from another organisation.
3. **S3 — Empty and read-only states (FR-003): Given** an organisation
   without projects or a viewer, **When** Organisations is displayed,
   **Then** the owner sees the existing Create a project guidance inside
   the same item without a Set up button, while the viewer sees the
   organisation summary without setup or project-creation controls.
4. **S4 — Independent keyboard controls (FR-004): Given** an organisation
   item, **When** navigating by Tab and activating controls by keyboard or
   pointer, **Then** the summary link opens organisation details, project
   selection only changes the selection, and Set up opens setup; focus is
   visible and no action is nested inside another interactive control.
5. **S5 — Responsive containment (FR-005): Given** long organisation and
   project names, **When** viewed at 1280×900 and 390×844, **Then** the
   summary, selector and action remain inside their item's border without
   overlap, clipped controls or horizontal page overflow; controls may wrap
   within the card.
6. **S6 — Pending and failed setup (FR-006): Given** a delayed or failed
   setup request, **When** Set up is activated, **Then** its existing busy
   state prevents repeat submission while pending; a failure keeps the
   user on Organisations and displays the existing error within that
   organisation's item, leaving other items usable.
7. **S7 — Project loading and failure (FR-007): Given** project data is
   initially loading or fails without cached data, **When** Organisations
   is displayed, **Then** organisation links remain usable, setup controls
   remain absent until project data is available, and the existing page-level
   project-error retry remains available on failure.

### Edge Cases

Zero projects, multiple organisations and multiple projects are covered by
S2–S3. Long labels and phone wrapping are covered by S5. Request errors are
covered by S6–S7. Cached project-data behavior is preserved; this layout fix
does not redesign loading, refresh or retry semantics.

## Requirements

### Functional Requirements

- **FR-001**: Each linked organisation MUST have one visual card enclosing
  the summary and its existing setup controls; no separately bordered setup strip.
- **FR-002**: Existing organisation-scoped project selection and setup
  creation/navigation MUST be preserved.
- **FR-003**: Existing zero-project guidance and viewer restrictions MUST
  be preserved, with owner guidance contained within the organisation item.
- **FR-004**: Navigation, project selection and setup MUST remain separate,
  keyboard-operable controls with visible focus and no nested interaction.
- **FR-005**: Card content MUST remain contained and usable at 1280×900
  and 390×844, including long names, without horizontal page overflow.
- **FR-006**: Setup pending and failure behavior MUST be preserved; the
  action error MUST remain inside its organisation's visual card.
- **FR-007**: Existing project-loading and failure behavior MUST be
  preserved without blocking organisation navigation.

### Key Entities

- Organisation: the linked workspace organisation whose item contains the
  summary and setup affordance.
- Project: an existing project belonging to one organisation; setup still
  belongs to a selected project, not to the organisation itself.
- Setup conversation: the existing conversation opened by Set up.
  No entity or lifecycle change is introduced.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every tested owner item with available projects encloses its
  Set up action within the same visible card at both required viewports.
- **SC-002**: All seven acceptance scenarios pass, including keyboard,
  viewer, empty, failure and multiple-project cases.
- **SC-003**: Both viewport captures show no detached setup strip, clipped
  controls, overlapping content or horizontal page overflow.

## Assumptions

- "Inside the organization item" means visual containment on Organisations,
  inferred from the existing split-border presentation; no new flow is requested.
- Desktop may align setup alongside the summary and mobile may wrap it below,
  provided both stay within one card. Exact spacing uses existing theme values.
- Existing source behavior is the baseline, not a requirement to import the
  unrelated spec 054 changes. Preserve such work if already present at execution.

## Clarification review

2026-10-20: No critical ambiguity requires a question. Functional scope,
entities, interaction, accessibility, integration, failure, constraints and
terminology are clear for a layout-only change. Scale and new lifecycle rules
are not applicable. No product decision beyond the stated containment request
is needed; the placement assumption is explicit above.
