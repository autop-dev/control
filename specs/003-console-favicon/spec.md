# Feature Specification: Autop console favicon

**Feature Branch**: `003-console-favicon`
**Created**: 2026-10-02
**Status**: Draft
**Input**: Replace the console's starter favicon with the supplied `control/assets/github-apps/autop-atc.svg`. The user permits simplification for small sizes.

## User Scenarios & Testing

### User Story 1 - Recognize the Autop console tab (Priority: P2)

A person with the Autop console open can identify its browser tab by the ATC tower mark, rather than the starter purple favicon.

**Why this priority**: This fixes a visible product branding gap without changing application behavior.

**Independent Test**: Build and serve the console, load a route, request the favicon, and inspect it at 16 × 16 and 32 × 32 pixels.

**Acceptance Scenarios**:

1. **Given** the console is opened in a browser, **when** the browser follows the page's favicon link, **then** it receives an SVG of the recognizable ATC tower in the supplied gold/orange and charcoal palette, with no starter purple or substitute blue mark.
2. **Given** the production build is served, **when** `/favicon.svg` is requested directly, **then** the response contains SVG image content rather than the SPA HTML fallback.
3. **Given** the favicon is rendered at 16 × 16 and 32 × 32 pixels, **when** both versions are inspected, **then** the tower silhouette, antenna, and contrasting cabin remain distinguishable against the charcoal field.
4. **Given** a user opens a direct console route or reloads it, **when** the document loads, **then** it still links to the same working favicon and the route's application shell loads normally.

### Edge Cases

- Browser cache may retain the old favicon after deployment; verify the new build with an uncached or cache-busted request.
- Small-size simplification may remove minor geometry but must retain the tower, antenna, contrast, and source palette.

## Requirements

### Functional Requirements

- **FR-001**: The console MUST use an SVG favicon derived from the supplied ATC tower asset, preserving a recognizable tower and its gold/orange and charcoal palette. Minor shape simplification for browser icon sizes is permitted.
- **FR-002**: The favicon URL advertised by the console MUST return SVG image content in the production build and MUST be served as a static asset rather than application HTML.
- **FR-003**: The favicon MUST remain legible at 16 × 16 and 32 × 32 pixels, including the antenna, tower silhouette, and cabin contrast.
- **FR-004**: The favicon link MUST work when a direct console route loads or reloads, without disrupting the application shell.

## Success Criteria

### Measurable Outcomes

- **SC-001**: The favicon is present on 100% of tested console routes and direct asset requests return an image.
- **SC-002**: At both 16 × 16 and 32 × 32 pixels, visual review identifies the supplied tower silhouette, antenna, and contrasting cabin.

## Assumptions

- The supplied control-repository asset is the authoritative visual reference. It can be simplified as the user allowed, but a different icon design is outside scope.
- Only the console browser favicon is in scope; touch icon families, PWA assets, app-page branding, API behavior, and hosting configuration changes are excluded.
