# Feature Specification: Console side navigation with icons, collapse and a phone drawer

**Feature Branch**: `015-console-side-nav` (feature identifier; author on control main)
**Created**: 2026-10-07
**Status**: Ready
**Input**: User description: "Move menu from top header to the side menu. Only underline, no highlight needed. Make it mobile screen adopted." Revised the same day: "The side bar will be collapsible. Add icons to items." and "Make normal order. As it will be commonly friendly for user."

## Context

The tenant console (`autop-dev/web`, `app.autop.dev`) draws one top bar on every signed-in page: the brand link "Autop", the main navigation (Overview, Organisations, Projects, Runners, Jobs) and the account block (tenant login and "Sign out"), followed by the session banner and the page content. Spec 006 (console design, US3) made that bar wrap on phones and at 200% zoom "rather than hiding the navigation behind a menu", asserted that the content between the gutters takes at least 90% of the viewport on desktop, and fixed the keyboard order brand → links → Sign out.

The operator wants the main navigation out of the header and into a side menu with an icon on every item, collapsible on desktop to an icon-only rail, with the current page shown by an underline only (no filled highlight behind the link, neither when current nor on hover), and a layout that adapts to phone screens: a compact header with a "Menu" button opening the same list as a drawer. The header stays slim (brand, and the account at its right), and the keyboard order stays the conventional one: brand, then the navigation, then the account.

This feature deliberately supersedes two spec 006 outcomes: the "no menu system" rule and the 90%-of-viewport content width on desktop (a sidebar takes part of the width). Both are recorded in `DECISIONS.md`.

## Clarifications

### Session 2026-10-07

- Q: Does the whole header move, or only the navigation? → A: Only the navigation links move into a left side menu beside the content; a slim top row with the brand at the left and the account (login, Sign out) at the right stays on desktop.
- Q: What does "only underline, no highlight" cover? → A: The current page shows an underline and no background fill; hover also has no background fill (text colour change or underline only). This applies to the sidebar, the collapsed rail (a rule beneath the icon) and the phone drawer alike.
- Q: What happens on phones? → A: A compact top bar with brand and a "Menu" toggle; the side menu becomes a drawer opened from the toggle, closed by choosing a link, pressing Escape or tapping outside; focus, `aria-expanded` and `aria-controls` are handled accessibly; keyboard order stays sane; no horizontal page overflow at 390 px or at 1280 px with 200% zoom. The drawer is not a modal dialog; Tab cycles within it (accepted).
- Q: Is the desktop sidebar collapsible, and do items get icons? → A: Yes. A toggle inside the sidebar collapses it to a narrow icon-only rail and expands it again; every item gets an icon shown in the expanded sidebar, the rail and the drawer; labels stay available to assistive technology when collapsed, with a tooltip on hover/focus. Collapse applies on desktop only; phones always get the drawer with icons and labels. The collapsed state is not remembered across reloads (the console writes nothing to browser storage; the operator may veto, see `DECISIONS.md`).
- Q: Where do icons come from? → A: Bundled inline SVG, no new runtime origin, no CSP change, decoration hidden from assistive technology.
- Q: What is the keyboard order? → A: The conventional one: skip link → ("Menu" on phones) → brand → navigation links → (collapse toggle) → Sign out → content. Navigation precedes the account whenever the navigation is reachable.
- Q: What must not change? → A: Routes, the navigation's accessible name "Main", `aria-current="page"` on the current link, the skip link, the route focus behaviour, Sign out, the banner, contrast at or above the existing gates, no browser storage, and all workspace and security behaviour.

No `[NEEDS CLARIFICATION]` markers remain.

## User Scenarios & Testing

<a id="user-story-1"></a>

### User Story 1 - A tenant navigates the console from a side menu on any screen (Priority: P1)

As a signed-in tenant on a desktop, I see the brand at the top left and my account at the top right, and the five main pages stacked in a side menu on the left, with the current page underlined and nothing filled behind it; the Tab key walks brand, pages, Sign out, content. On a phone, the bar shows "Menu"; opening it slides the same list in from the left, choosing a page closes it, and I can do all of this with the keyboard.

**Why this priority**: The sidebar, the underline-only indication, the phone drawer and the conventional order change the same shell component and stylesheets and are the foundation story 2 adds icons and collapse to; an intermediate state (sidebar without a phone drawer) would break the console on phones.

**Independent Test**: Run the console's Playwright suite against the production build with the stubbed API at 1280 px, 1920 px, 390 px and 640 CSS px at device scale 2 (1280 px at 200% zoom); assert the geometry, indication, drawer behaviour, keyboard order and the preserved shell behaviour below; capture the 1280×900 and 390×844 screenshots.

**Acceptance Scenarios**:

1. **Given** a signed-in tenant at 1280 px or 1920 px on any console route, **When** the page renders, **Then** the top row shows the brand link at its left and the account block (login, Sign out) at its right with no navigation link in it, the navigation named "Main" is rendered as a column at the left beside the content with its five links stacked vertically (one link per row, sharing one left edge) in the order Overview, Organisations, Projects, Runners, Jobs, the navigation is at most 14 rem wide, the navigation plus the content area between its gutters cover at least 90% of the viewport width, the content area alone is at least 75% of the viewport width, and forms stay at most 48 rem and prose at most 75 ch wide. [S1.1; FR-001, FR-008]
2. **Given** the side menu or the open drawer on every console route, **When** the current page's link and a hovered non-current link are inspected, **Then** exactly one link carries `aria-current="page"`, it is underlined (2 px thickness, 0.35 em offset) in the foreground colour with a fully transparent background, the hovered link takes the foreground colour with a fully transparent background, and non-current links keep the muted colour at a contrast of at least 4.5:1 against the surface they sit on. [S1.2; FR-002]
3. **Given** a 390 px wide viewport, or a 640 CSS px viewport at device scale 2, with the long account login fixture, **When** any console route renders, **Then** the top row shows the "Menu" button with `aria-expanded="false"` and `aria-controls` naming the navigation and the brand, the account block sits on its own row directly beneath it with the login breaking anywhere and Sign out visible, the five navigation links are neither visible nor reachable with Tab, the content area spans the viewport width minus its gutters, and the document has no horizontal overflow. [S1.3; FR-003, FR-008]
4. **Given** the closed drawer at 390 px, **When** I tap "Menu", **Then** `aria-expanded` becomes `"true"`, the navigation appears as an overlay anchored to the left edge over a dimmed backdrop, at most 85% of the viewport wide, with its five links stacked and inside the viewport and no horizontal overflow; **When** I then tap "Runners", **Then** the URL is `/runners`, the drawer is closed (`aria-expanded="false"`, links hidden), the page heading "Runners" has focus and the "Runners" link is the only current one; **When** I open the drawer again and tap the backdrop outside it, **Then** the drawer closes and the URL is unchanged. [S1.4; FR-003, FR-004]
5. **Given** the closed drawer at 390 px, **When** I press Tab to reach "Menu" and press Enter, **Then** the drawer opens and focus moves to the "Overview" link with a visible focus ring; **When** I press Tab repeatedly, **Then** focus visits Organisations, Projects, Runners, Jobs and wraps to Overview, each with a visible ring, and Shift+Tab from Overview reaches Jobs; **When** I press Escape, **Then** the drawer closes and focus returns to "Menu"; **When** I open it again, Tab to "Jobs" and press Enter, **Then** the URL is `/jobs`, the drawer is closed and the heading "Jobs" has focus. [S1.5; FR-004, FR-005]
6. **Given** a fresh load of Overview, **When** I press Tab from the top, **Then** at 1280 px the stops are, in order, "Skip to content", "Autop", Overview, Organisations, Projects, Runners, Jobs, "Sign out", then the first focusable element inside the content; at 390 px with the drawer closed they are "Skip to content", "Menu", "Autop", "Sign out", then the first focusable element inside the content; and activating "Skip to content" moves the next Tab into the content on both widths. [S1.6; FR-005]
7. **Given** the new shell on both widths, **When** I follow a navigation link, dismiss or read the session banner, sign out, or load the console with forced colours or reduced motion, **Then** the new page's heading receives focus and the scroll position resets, the banner renders between the top row and the navigation/content row and spans the full width, "Sign out" posts exactly `POST /api/v1/session/logout` and lands on `/signin?signed_out=1`, the current link's underline is present under forced colours, no animation runs under reduced motion, and the page requests no origin other than the console and the API and writes nothing to `localStorage` or `sessionStorage`. [S1.7; FR-006]
8. **Given** the stubbed API, **When** the screenshot suite runs, **Then** it writes `overview-1280x900.png`, `overview-390x844.png` and a new `nav-drawer-390x844.png` showing the open drawer, and the pull request carries the 1280×900 and 390×844 pair plus the drawer capture as inline attachments. [S1.8; FR-007]

<a id="user-story-2"></a>

### User Story 2 - A tenant recognises pages by icon and collapses the desktop sidebar to a rail (Priority: P2)

As a signed-in tenant, I see an icon beside every page name in the side menu and the phone drawer, and on desktop I can collapse the menu to a narrow rail of icons to give the content more room, then expand it again; the current page stays marked by a line under its icon, and I can do it all with the keyboard.

**Why this priority**: Icons and the collapse are additions on top of story 1's shell; they need the sidebar, the drawer and the order in place and change the same files, so they follow story 1 on the integration branch.

**Independent Test**: With story 1 merged on the integration branch, run the Playwright suite at 1280 px, 1920 px, 390 px and 640 CSS px at device scale 2; assert the icons, the toggle, the rail geometry and indication, the keyboard order with the toggle, the unchanged drawer and the absence of browser storage; capture the collapsed-rail screenshot.

**Acceptance Scenarios**:

1. **Given** the expanded sidebar at 1280 px or the open drawer at 390 px on any console route, **When** the navigation renders, **Then** each of the five links shows one inline vector icon before its label, the icon is hidden from assistive technology, every link's accessible name is exactly its label (Overview, Organisations, Projects, Runners, Jobs), the icons differ from one another, and the page requests no image, font or icon file for them. [S2.1; FR-009]
2. **Given** the expanded sidebar at 1280 px, **When** I activate the sidebar's toggle, **Then** its accessible name was "Collapse menu" with `aria-expanded="true"` and `aria-controls` naming the navigation, the sidebar becomes a rail at most 4 rem wide showing the five icons stacked with their labels hidden from sight but still each link's accessible name, each link offers its label as a tooltip (`title`), the content area between its gutters is at least 85% of the viewport, the toggle now reads "Expand menu" with `aria-expanded="false"` and keeps focus; **When** I activate it again, **Then** the sidebar is at most 14 rem wide with the labels visible and the toggle reads "Collapse menu". [S2.2; FR-010]
3. **Given** the collapsed rail on every console route, **When** the current page's link and a hovered non-current link are inspected, **Then** the current link shows a 2 px solid rule in the foreground colour beneath its icon and a fully transparent background, the hovered link takes the foreground colour with a fully transparent background, and no link has a background fill; **When** the sidebar is expanded, **Then** the underline-only indication of story 1 applies unchanged. [S2.3; FR-011]
4. **Given** a fresh load of Overview at 1280 px, **When** I press Tab from the top, **Then** the stops are, in order, "Skip to content", "Autop", Overview, Organisations, Projects, Runners, Jobs, "Collapse menu", "Sign out", then the first focusable element inside the content, each with a visible focus ring, and the same order holds with the rail collapsed (with "Expand menu" in place of "Collapse menu"). [S2.4; FR-010]
5. **Given** the rail collapsed at 1280 px, **When** I reload the page, **Then** the sidebar is expanded again and nothing was written to `localStorage` or `sessionStorage`; **When** the viewport is 390 px or 640 CSS px at device scale 2, **Then** no collapse toggle is visible or reachable, the drawer shows icons and labels regardless of any earlier collapse, story 1's drawer scenarios still hold, and the document has no horizontal overflow; **When** the existing text-contrast, focus-ring, forced-colours and reduced-motion sweeps run, **Then** they pass with the rail collapsed and expanded. [S2.5; FR-012]
6. **Given** the stubbed API, **When** the screenshot suite runs, **Then** it writes `nav-collapsed-1280x900.png` showing the rail, and the pull request carries it together with the 1280×900 and 390×844 overview and drawer captures as inline attachments. [S2.6; FR-013]

### Edge Cases

- A long tenant login at 390 px: the account row beneath the brand row keeps the login breaking anywhere and Sign out inside the viewport; nothing overlaps the brand or the Menu button.
- The viewport grows past 40 rem while the drawer is open (rotation, window resize): the navigation shows as the desktop sidebar regardless of the open state, and the backdrop is not shown on desktop; the stale open state is harmless and may be reset.
- The viewport shrinks to 40 rem or narrower while the rail is collapsed: the drawer ignores the collapsed state and shows icons with labels; the toggle is hidden; expanding again on return to desktop works.
- Browser Back or Forward while the drawer is open: the route changes, so the drawer closes like after a chosen link.
- Escape when the drawer is closed, or on desktop: nothing happens; Escape does not expand or collapse the rail.
- The `/setup` redirect and the Not-found page render inside the shell and get the same navigation; the sign-in page has no shell and is unchanged.
- The session banner appears while the drawer is open: the drawer overlays it like the rest of the page; the banner is read when the drawer closes.
- Forced colours drop background fills; the current link is still told apart by its underline (expanded, drawer) or its rule beneath the icon (rail), and the drawer's edge by its border; icons draw in `currentColor`, so they follow forced palettes.
- A screen reader on the rail reads each link by its label; the tooltip is a convenience for pointer users only.

## Requirements

### Functional Requirements

- **FR-001**: On viewports wider than 40 rem the top row MUST show only the brand link at its left and the account block at its right, and the navigation named "Main" MUST render as a column beside the content, left of it, at most 14 rem wide, with its five links stacked vertically in the existing order; the navigation plus the content area between its gutters MUST cover at least 90% of the viewport width and the content area alone at least 75%. [S1.1]
- **FR-002**: Navigation links MUST never have a background fill in any state (rest, hover, focus, current). The current page's link MUST carry `aria-current="page"` and be underlined (2 px thickness, 0.35 em offset) in the foreground colour; hovered and focused links MUST take the foreground colour; resting non-current links MUST keep the muted colour with at least 4.5:1 contrast against the surface behind them. The same rules apply in the sidebar and in the drawer. [S1.2]
- **FR-003**: At 40 rem and narrower (phones; 1280 px at 200% zoom) the top row MUST show a "Menu" button carrying `aria-expanded` (`"false"` when closed, `"true"` when open) and `aria-controls` with the navigation's id, followed by the brand, with the account block on its own row beneath; the navigation MUST be hidden (not visible, not in the tab order) until opened; when open it MUST render as an overlay anchored to the left edge over a backdrop, at most 85% of the viewport wide, scrolling internally if taller than the viewport; the document MUST have no horizontal overflow in either state. [S1.3, S1.4]
- **FR-004**: The drawer MUST close when a navigation link is followed (any route change, including Back/Forward), when Escape is pressed, when the backdrop is tapped or clicked, and when "Menu" is pressed while open. On open, focus MUST move to the first link; on close by Escape or by "Menu", focus MUST return to "Menu"; on close by navigation, the existing route focus moves focus to the new page's heading. While open, Tab and Shift+Tab MUST cycle within the drawer's links. The drawer is not a modal dialog. [S1.4, S1.5]
- **FR-005**: Keyboard order MUST follow the document order skip link → ("Menu" on narrow viewports) → brand → navigation links (sidebar, or drawer when open) → (sidebar toggle, story 2) → "Sign out" → content; the navigation MUST precede the account block whenever the navigation is reachable, and the skip link MUST keep moving focus to the content. The account block's visual position at the right of the top row MUST be achieved by placement, not by reordering focus. [S1.5, S1.6]
- **FR-006**: The following MUST stay as they are: routes and the `NAV` entries, the "current page" rule (exact match for `/`, prefix match for the others), the navigation's accessible name "Main", the skip link, the route focus and scroll reset, the account block and "Sign out" (one `POST /api/v1/session/logout`, then `/signin?signed_out=1`), the session banner's content and dismissal, the single API origin, the absence of inline scripts and of browser storage, the forced-colours and reduced-motion behaviour, and the existing text-contrast (4.5:1) and focus-ring (3:1, 2 px) gates on every route. [S1.7]
- **FR-007**: The Playwright suite MUST cover every story 1 scenario with named tests (rewriting the spec 006 shell tests that the new layout contradicts rather than deleting their checks), the screenshot suite MUST add a `nav-drawer` screen with the drawer open at 390×844, and the pull request MUST carry the 1280×900 and 390×844 screenshots as inline attachments. [S1.8]
- **FR-008**: The content area MUST keep its fluid gutters, the 48 rem form limit and the 75 ch prose limit; on narrow viewports it MUST span the viewport width minus the gutters, with no sidebar column. [S1.1, S1.3]
- **FR-009**: Every navigation link MUST show one inline vector icon before its label in the sidebar, the rail and the drawer; icons MUST be bundled with the application (no request to any file or origin for them), hidden from assistive technology, drawn in the text colour so they follow hover, current and forced-colour states, and distinct per page; each link's accessible name MUST remain exactly its label. [S2.1]
- **FR-010**: On viewports wider than 40 rem the sidebar MUST contain, after the links, a toggle button named "Collapse menu" when expanded and "Expand menu" when collapsed, carrying `aria-expanded` (`"true"` expanded, `"false"` collapsed) and `aria-controls` with the navigation's id. Collapsed, the navigation MUST be a rail at most 4 rem wide showing the icons, with each label hidden visually but kept as the link's accessible name and offered as a `title` tooltip, and the content area between its gutters MUST be at least 85% of the viewport; expanded, FR-001 applies. The toggle keeps focus when activated and takes its place in the FR-005 order between the links and "Sign out". [S2.2, S2.4]
- **FR-011**: In the rail, the current link MUST show a 2 px solid rule in the foreground colour beneath its icon (a border, so it survives forced colours) and no background; hovered and focused links take the foreground colour; no link state has a background fill. Expanded and in the drawer, FR-002 applies. [S2.3]
- **FR-012**: The collapsed state MUST NOT be persisted (component state only; a reload restores the expanded sidebar; nothing is written to browser storage); it MUST have no effect at 40 rem and narrower, where the toggle is hidden and the drawer always shows icons with labels; every story 1 scenario and the existing contrast, focus-ring, forced-colours, reduced-motion and security checks MUST still pass with the rail collapsed and expanded. [S2.5]
- **FR-013**: The Playwright suite MUST cover every story 2 scenario with named tests, the screenshot suite MUST add a `nav-collapsed` screen at 1280×900, and the pull request MUST carry it with the overview and drawer captures as inline attachments. [S2.6]

### Key Entities

None. The feature changes the console's shell layout and navigation behaviour; no data, API, configuration or state shape is involved.

## Success Criteria

- **SC-001**: At 1280 px and 1920 px, every console route shows the navigation as a vertical column at most 14 rem wide beside a content area of at least 75% of the viewport, the two together at least 90%; collapsed, the rail is at most 4 rem and the content at least 85%; asserted by tests.
- **SC-002**: At 390 px and at 640 CSS px with device scale 2, every console route has zero horizontal document overflow with the drawer closed and with it open, with the long-login fixture, regardless of the collapse state; asserted by tests.
- **SC-003**: No navigation link has a non-transparent background in any state on any route; the current link is underlined when labels are shown and ruled beneath its icon in the rail; asserted by tests.
- **SC-004**: The documented keyboard order (brand, links, toggle, Sign out, content) and the drawer's open, cycle, Escape, backdrop and link-navigation behaviour hold; asserted by tests.
- **SC-005**: Every link exposes an icon hidden from assistive technology and an unchanged accessible name; the build makes no extra request for icons; the collapse state survives no reload and no storage is written; asserted by tests.
- **SC-006**: Every existing console gate passes (`npm run lint`, `npm run typecheck`, `npm test`, `npm run test:hosting`) including the text-contrast, focus-ring, reduced-motion, forced-colours and security checks, and the screenshots are attached to each pull request.

## Assumptions

- The 40 rem breakpoint already used by the console separates the two layouts; 390 px phones and a 1280 px window at 200% zoom (640 CSS px) both fall on the narrow side, as in spec 006.
- The drawer and the collapse need no animation; if one is added it must be disabled under reduced motion, which the global stylesheet already enforces.
- The sidebar does not scroll with the page on desktop; keeping it in view while the content scrolls (sticky) is allowed but not required.
- The drawer is not a modal dialog: it has no `role="dialog"`, and the page behind it stays in the accessibility tree; the backdrop is pointer-only and keyboard users close the drawer with Escape.
- Icons are simple single-colour outline glyphs (for example a grid for Overview, a building for Organisations, a folder for Projects, a terminal for Runners, a list for Jobs); their exact drawing is the implementer's choice as long as they are distinct, legible at 1.25 rem and drawn in `currentColor`.
- The screenshot suite stays opt-in (`SCREENSHOTS=1`).

## Out of Scope

- New routes or navigation entries; remembering the collapse or drawer state across reloads (not persisted by decision; may be revisited); resizing the sidebar by dragging.
- Any change to the API client, endpoints, session handling, CSP or hosting configuration; any new runtime dependency or origin.
- The sign-in page and the landing site.
- A redesign of the console's palette, type or surfaces beyond the navigation's own rules.
