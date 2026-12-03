# Feature Specification: Console design and operational clarity

**Feature Branch**: `006-console-design` (identifier only; authoring stays on control main)
**Created**: 2026-10-02
**Status**: Approved for backlog publication (operator YES, 2026-10-02)
**Input**: User description: "Update the atc web design: Goals: - Effectively use the space of the screen. Important information first (with color and forn weight). This dashboard is used by developers and managers. - Style of the page should be shifted towards the Landing page design styling (console style things), but preserving effectivenes (embedded max compatible fonts, best accesability, simple and standard UI components, no heavy UI frameworks)".

## Context

The tenant console currently uses a narrow centered main area, blue accents and generic rounded surfaces. Its Overview places inventory totals and onboarding above human escalations. Developers and managers need operational attention and activity to be easier to find while keeping forms, tables, navigation and existing actions familiar. Adopt the landing page's bordered console surfaces, sage accent and typography at readable application sizes.

## Clarifications

### Session 2026-10-02

- The optional hierarchy question received no answer after a reasonable reply window. The communicated assumption is needs attention first, recent activity second, inventory totals third; the operator explicitly accepted the reviewed plan at Step 4 on 2026-10-02. This records accepted scope, not a fabricated answer to the earlier optional question.
- Scope inference: implementation is entirely the `web` console. `landing` is a read-only visual/font reference; planning belongs in `control`. No ATC, runner, API or database changes.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Consistent readable console identity (Priority: P1)

As a console user, I see a familiar landing-inspired identity and readable text even when embedded fonts cannot load.

**Why this priority**: Shared colors and typography are the foundation for all later visual work.
**Independent Test**: Open sign-in and Overview with fonts enabled and blocked, under both operating-system color preferences.

**Acceptance Scenarios**:

1. **Given** sign-in and an authenticated console route, **When** I open them under either light or dark system preference, **Then** both use the same landing-inspired dark canvas, bordered surfaces and sage primary accent with body text at least 16px. [S1.1; FR-001]
2. **Given** locally embedded fonts, **When** font requests succeed or are blocked and non-Latin text appears, **Then** body and code text remain visible through system fallbacks without external font requests. [S1.2; FR-002]
3. **Given** normal, muted, primary, warning and error text, **When** their foreground and background colors are checked, **Then** normal text meets 4.5:1 contrast and large text meets 3:1. [S1.3; FR-003]

<a id="user-story-2"></a>
### User Story 2 - Accessible shared components (Priority: P2)

As a keyboard or assistive-technology user, I use standard controls and identify status or errors through text and emphasis as well as color.

**Why this priority**: Shared component styling reaches every existing console route.
**Independent Test**: Exercise sign-in, an invalid settings form, an enrollment panel and a job detail using keyboard controls.

**Acceptance Scenarios**:

1. **Given** buttons, forms, cards, tables, badges and errors across console routes, **When** I use them, **Then** they share bordered console styling with secondary/status text at least 14px and preserve labels, validation, disabled states and confirmation behavior. [S2.1; FR-004, FR-012]
2. **Given** status, priority and invalid-form indicators, **When** color is unavailable or forced colors is active, **Then** their text, emphasis and control boundaries remain distinguishable, and keyboard focus is visible. [S2.2; FR-005, FR-006]
3. **Given** shared interactive controls, **When** their geometry and visible boundaries are checked, **Then** targets are at least 24 by 24 CSS pixels or have qualifying spacing, and focus/control indicators meet 3:1 contrast; reduced-motion preference suppresses decorative animation. [S2.3; FR-006]

<a id="user-story-3"></a>
### User Story 3 - Effective responsive screen use (Priority: P2)

As a developer or manager, I use more desktop space while navigation and content remain usable on small screens and at zoom.

**Why this priority**: The current 72rem maximum main width leaves wide screens underused.
**Independent Test**: Compare shell geometry at 1280 and 1920 pixels, then traverse routes at 390 pixels and 200% zoom.

**Acceptance Scenarios**:

1. **Given** a dashboard or table route at 1280 and 1920 pixels wide, **When** I view the main content, **Then** its outer content width after gutters is at least 90% of viewport width, while forms are constrained to at most 48rem and prose to at most 75ch. [S3.1; FR-007]
2. **Given** 390-pixel width, long account and repository names, or a 1280-pixel viewport at 200% zoom, **When** I navigate and read content, **Then** the document has no horizontal overflow, navigation wraps, and necessary two-dimensional tables scroll only within their own region. [S3.2; FR-008]
3. **Given** keyboard navigation between routes, **When** I use the skip link and main navigation, **Then** the existing route focus behavior, current-page indication and sign-out control remain usable. [S3.3; FR-012]

<a id="user-story-4"></a>
### User Story 4 - Attention first on Overview (Priority: P2)

As a developer or manager, I find operational attention before recent work and inventory totals without being misled by incomplete data.

**Why this priority**: Existing data already supports this hierarchy without new metrics or endpoints.
**Independent Test**: Seed open escalations, paused projects, offline runners, recent failed and active jobs, then test empty, loading and failed refresh states.

**Acceptance Scenarios**:

1. **Given** open escalations, paused projects and offline non-revoked runners, **When** Overview loads, **Then** a labelled attention area appears before recent jobs and inventory totals, distinguishes the three source categories without adding them into a misleading single total, and links to the existing relevant surfaces. [S4.1; FR-009]
2. **Given** a mixture of active and failed jobs in the existing latest-eight job response, **When** Overview displays them, **Then** state and target are prominent, the section explicitly says these are recent jobs, and it makes no workspace-wide active or failed-job count claim. [S4.2; FR-010]
3. **Given** empty, loading, initial-error or failed-refresh responses for runners, escalations or recent jobs, **When** Overview renders, **Then** each affected area distinguishes unavailable/loading data from zero, offers its existing retry action for errors, and labels any retained successful data as stale rather than implying a current healthy state. [S4.3; FR-011]
4. **Given** an unconfigured workspace or no attention items, **When** Overview loads, **Then** actionable onboarding and existing inventory links remain available, and a no-attention message appears only after all attention sources have successfully loaded. [S4.4; FR-009, FR-011, FR-012]

<a id="user-story-5"></a>
### User Story 5 - Scannable jobs (Priority: P2)

As a developer, I identify job target and state quickly while keeping existing filters and newest-first order.

**Why this priority**: Jobs is the existing drill-down from Overview.
**Independent Test**: Open mixed-state jobs and apply project, state and kind filters at desktop and mobile widths.

**Acceptance Scenarios**:

1. **Given** mixed job states and long targets, **When** the job table renders, **Then** job identity, target and state have a clear type hierarchy, failed/exhausted and needs-human states use text plus stronger emphasis, and rows retain their original newest-first order. [S5.1; FR-013]
2. **Given** URL-based project, state and kind filters, **When** I change filters and open a job or target, **Then** the existing URLs, request parameters and safe GitHub links remain unchanged. [S5.2; FR-012]
3. **Given** 390-pixel width or 200% zoom with long targets, **When** I use the filters and table, **Then** job identity, target and state remain available and all content is reachable without document-level horizontal overflow. [S5.3; FR-008, FR-013]

<a id="user-story-6"></a>
### User Story 6 - Scannable project work (Priority: P2)

As a developer or manager, I find project attention, queue blockers and board priority without altering scheduling order.

**Why this priority**: These are existing operational surfaces, with authoritative ordering supplied by the plane.
**Independent Test**: Open a project with escalations, held queue entries, long board titles and a truncated board response.

**Acceptance Scenarios**:

1. **Given** a project with open escalations, **When** I view its detail, **Then** existing human-attention content is visually prominent and placed before summary/routing and manual implementation content, while current project state and actions stay available. [S6.1; FR-014, FR-012]
2. **Given** queue blockers and board cards with priority labels, **When** I inspect them, **Then** waiting reasons and priority text are emphasized while queue start order, canonical board-column order and cached/truncated/closed notices are preserved. [S6.2; FR-014]
3. **Given** long board titles and queue targets at 390-pixel width or 200% zoom, **When** I browse the project surfaces, **Then** text wraps, board columns stack on narrow screens, queue content stays reachable and the document does not overflow horizontally. [S6.3; FR-008, FR-014]

<a id="user-story-7"></a>
### User Story 7 - Scannable runner readiness (Priority: P2)

As an operator, I distinguish available runners from offline, pending or draining machines before reading detailed capabilities.

**Why this priority**: Existing runner status and drain intent already describe readiness.
**Independent Test**: Open online, offline, pending, draining and revoked runner fixtures and exercise existing controls.

**Acceptance Scenarios**:

1. **Given** online, offline, pending and draining runners, **When** their cards render, **Then** name, textual status and any drain-request intent appear before capability details with stronger emphasis for unavailable or transitioning states, and revoked runners remain in the existing separate disclosure. [S7.1; FR-015]
2. **Given** Edit, Drain/Resume claiming, Re-enroll and Revoke controls, **When** I use them with the keyboard, **Then** existing mutation payloads, busy/disabled behavior, confirmations and enrollment-token handling remain unchanged. [S7.2; FR-012, FR-015]
3. **Given** long runner names, repositories and runtime lists at 390-pixel width or 200% zoom, **When** I inspect a runner, **Then** readiness and actions remain visible, capability text wraps and the document does not overflow horizontally. [S7.3; FR-008, FR-015]

### Edge Cases

- Loading or failed source data never becomes a green zero; retained data on failed refresh is labelled stale.
- Jobs on Overview are an eight-entry recent sample, not global totals; recent activity is not re-sorted to invent plane priority.
- Paused projects may be intentional; describe their actual state rather than infer incident severity. Offline excludes revoked; pending/draining retain their literal states.
- Missing fonts and non-Latin text use local system fallbacks; long untrusted text wraps and stays plain text.
- Board and queue order remain authoritative; no new sorting or drag-and-drop behavior.
- Existing job insight work remains compatible with shared styles; this feature adds no status/progress/spend/attempt panels.

## Requirements

### Functional Requirements

- **FR-001**: All existing console routes MUST share a landing-inspired dark console palette and bordered surfaces under both light and dark system preferences, with body text at least 16px.
- **FR-002**: Typography MUST use locally embedded fonts with visible system fallbacks for loading failure and unsupported characters; no external font dependency.
- **FR-003**: Normal and muted text MUST meet 4.5:1 contrast; large text MUST meet 3:1, including text on status and action surfaces.
- **FR-004**: Shared native controls, forms, tables, panels and errors MUST retain familiar semantics while receiving consistent console styling with secondary/status text at least 14px.
- **FR-005**: Status, priority, errors and important information MUST convey meaning through visible text and weight as well as color.
- **FR-006**: Keyboard focus and functional field/control boundaries MUST remain visible at 3:1 contrast; decorative panel borders are not subject to this threshold. Forced colors and reduced-motion modes MUST be respected; target sizing MUST meet the 24px minimum or qualifying-spacing rule.
- **FR-007**: Dashboard and table content widths after gutters MUST use at least 90% viewport width at 1280 and 1920 pixels; form sections MUST be at most 48rem and prose at most 75ch wide.
- **FR-008**: All affected surfaces MUST reflow at 390px and at 200% zoom without document-level horizontal overflow; necessary table scrolling MUST be localized.
- **FR-009**: Overview MUST order attention, recent jobs and inventory totals in that sequence, preserve onboarding, and represent open escalations, paused projects and offline non-revoked runners separately.
- **FR-010**: Overview MUST label its existing eight-job response as recent activity and MUST NOT present sampled counts as workspace-wide job totals.
- **FR-011**: Overview MUST distinguish loading, initial errors, valid empty data and stale retained data with source-specific retries.
- **FR-012**: Existing route navigation, request shapes, workspace scoping, safe links, validation, busy states, confirmations and token/auth protections MUST remain unchanged.
- **FR-013**: Jobs MUST emphasize identity, target and state while preserving filters and row order.
- **FR-014**: Project detail, queue and board MUST emphasize attention, waiting reasons and priority while preserving existing ordering and response notices.
- **FR-015**: Runner cards MUST emphasize identity, literal status and drain intent before capability details while preserving existing controls and revoked disclosure.

### Key Entities

Existing workspace-scoped organisations, projects, runners, jobs and escalations are read and rendered. No new domain entities, persisted preferences or state transitions are introduced.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Every existing console route presents the shared identity, and all tested text/status/control color combinations pass the specified contrast thresholds.
- **SC-002**: At 1280 and 1920px, dashboard/table main areas use at least 90% viewport width; at 390px and 200% zoom, affected routes have zero document-level horizontal overflow.
- **SC-003**: In a loaded mixed-state workspace, attention precedes recent jobs and totals, with zero sampled-job totals mislabelled as global totals.
- **SC-004**: Keyboard journeys through navigation, filters, validation and destructive confirmations remain complete, and existing functional/security/hosting gates pass.

## Assumptions

- This is a feature at backlog priority P2; US1's P1 is a story rank denoting foundation, not a P1 issue label.
- A consistent landing-inspired dark default is the styling choice; no theme switcher or persisted preferences are added.
- Existing local Geist and JetBrains Mono assets and their OFL notices are reused; text stays at application-appropriate sizes rather than landing-page microcopy sizes.
- No heavy UI framework, additional production dependency, new metric, endpoint, polling interval, schema/protocol change, production operation or landing modification is required.
- Existing endpoints and source-specific load state suffice; no changes to `useResource` are required.
