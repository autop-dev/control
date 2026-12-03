# Feature Specification: Refine the console shell, organisations and runner detail layout

**Feature Branch**: `054-console-shell-orgs-layout`
**Feature Directory**: `054-console-shell-orgs-layout`
**Created**: 2026-10-20
**Status**: Draft
**Input**: "Improve the design on the autop dashboard: instead of 'Reported
repositories' a 'Configured projects' list; move the 'Workspace' picker from
the header to the left side panel; the left side panel should not scroll with
the entire screen, it should be pinned; combine the Organisation screen and the
Projects screen, projects as sub-items in orgs; remove 'Autop Chat' on the chat
screen."

## Problem and intake

The tenant console (`app.autop.dev`, repository `autop-dev/web`) has five
layout gaps the operator wants closed:

1. The runner detail page lists "Reported repositories": the raw repository
   names the runner reports as ready. Operators think in projects, so the
   row should name the configured projects those repositories belong to.
2. The Workspace picker sits in the top bar's account cluster, apart from the
   navigation it changes. It belongs at the top of the left side panel.
3. The left side panel scrolls away with long pages; it should stay pinned
   while the content scrolls. The chat screen already behaves this way.
4. Organisations and Projects are two separate list screens although every
   project belongs to one organisation. The Organisations screen should show
   each organisation's projects nested under it, and the separate Projects
   list screen and its navigation entry are retired.
5. The chat screen shows an "Autop Chat" toolbar title above the
   conversation; the page should start at the conversation heading.

- Title: Refine the console shell, organisations and runner detail layout.
- Type: feature (design).
- Priority: P2 (features, the default).
- Affected repository: `autop-dev/web` only; all five changes are console UI
  with no API change. Control owns the planning records.
- Backwards-incompatible: no (no API, SQL or protocol change).
- Human-only: no.
- Hard constraints: keep the spec 052 theme and native select adapters, the
  existing keyboard order and focus management (route focus lands on the page
  heading, the phone drawer's Escape and Tab cycling, the "Workspace changed"
  announcement), the unchanged production content-security policy, at most
  300 changed production-code lines per story, and the console's test gates
  with 1280×900 and 390×844 captures.
- Depends on: nothing.
- Out of scope: API changes; placement of the account cluster (avatar, login,
  new chat, sign out); a dark theme; renaming "Organisations"; the
  organisation detail page's content; search, sorting or filtering.

## Clarifications

### Session 2026-10-20 (intake)

- Q: With projects nested under organisations, what happens to the Projects
  list page and its navigation entry? → A: Retire them: the navigation shows
  Organisations only, the old list address opens Organisations, project
  pages keep their addresses and their back link reads "← Organisations".
- Q: Where does the Workspace picker go when the desktop side panel is
  collapsed to an icon rail? → A: It stays in the rail as a compact control
  that still switches workspaces without expanding the rail.
- Q: Which projects does the runner's "Configured projects" row list? → A:
  The projects whose repositories appear in the runner's reported-ready
  repository list; the "Repository policy" row stays as it is.

## User Scenarios & Testing

<a id="user-story-1"></a>
### User Story 1 - Pin the side panel and house the workspace picker in it (Priority: P1)

As a workspace user, the left side panel stays in view while I scroll a long
page, the Workspace picker lives at the top of that panel at every width, and
the chat screen opens straight on its conversation heading.

**Why this priority**: The shell frames every other screen; the other stories
are laid out against the pinned panel.

**Independent Test**: Sign in to a workspace with a second shared workspace,
open a page longer than the viewport at 1280×900, scroll, switch workspaces
from the panel in its expanded, collapsed and phone-drawer forms, then open
Chat.

**Acceptance Scenarios**:

1. **Given** a signed-in user at desktop width on a page three viewport
   heights long, **When** the page is scrolled to its end, **Then** the side
   panel's workspace picker, navigation links and collapse toggle stay within
   the viewport, and the panel never exceeds the viewport height.
2. **Given** a desktop viewport shorter than the panel's content, **When** the
   user scrolls the panel itself, **Then** the panel's own content scrolls to
   reveal the collapse toggle while the page content stays where it was.
3. **Given** the expanded desktop panel, **When** it renders, **Then** the
   Workspace picker (its "Workspace" label, the current workspace's name as
   the selected option, and the role "Owner" or "Viewer") sits above the
   first navigation link, and the top bar's account cluster no longer
   contains a workspace control.
4. **Given** the collapsed icon rail, **When** it renders, **Then** a compact
   workspace control the rail's width shows the current workspace's initial
   letter, exposes the full workspace name and role as its tooltip, keeps the
   accessible name "Workspace", and activating it offers the same workspace
   options as the expanded picker.
5. **Given** a phone-width viewport, **When** the Menu drawer opens, **Then**
   the Workspace picker is the first control inside the drawer, the account
   row under the top bar holds no workspace control, Escape still closes the
   drawer and Tab cycles through the picker and the links without leaving the
   drawer.
6. **Given** any of the three forms, **When** the user selects another
   workspace, **Then** Overview opens for that workspace, the "Workspace
   changed to <name>. Overview is now open." announcement is made and the
   page heading takes focus, exactly as before the move.
7. **Given** the chat screen, **When** it opens, **Then** no "Autop Chat"
   toolbar title or empty toolbar precedes the conversation; the page starts
   at the conversation heading ("What do you want to build?" or the connect
   or choose-a-project heading), which takes focus on arrival.

---

<a id="user-story-2"></a>
### User Story 2 - See each organisation's projects on the Organisations screen (Priority: P2)

As a workspace user, I open Organisations and see every linked organisation
with its projects nested beneath it, so one screen tells me what Autop runs
where, and as an owner I can start a new project from the same screen.

**Why this priority**: It delivers the combined screen the operator asked
for; the old Projects screen can only be retired once it exists.

**Independent Test**: Seed two linked organisations, one with two projects
(one paused) and one with none, open Organisations as the owner and as a
viewer at both capture sizes, and activate a nested project.

**Acceptance Scenarios**:

1. **Given** linked organisations with projects, **When** Organisations
   loads, **Then** each organisation's summary row is followed by a nested
   list of that organisation's projects, each showing the project name, its
   status badge and its repository count, and no project appears under any
   other organisation.
2. **Given** a nested project, **When** it is clicked, tapped or activated by
   keyboard, **Then** that project's page opens; the organisation row still
   opens the organisation's detail page as before.
3. **Given** a linked organisation with no projects, **When** Organisations
   loads, **Then** its nested area says the organisation has no projects
   yet.
4. **Given** an owner, **When** Organisations loads, **Then** a "New project"
   action is offered beside "Link another organisation" and opens the
   existing project-creation flow; a viewer sees neither action.
5. **Given** the organisation list has loaded but projects are still
   loading or failed to load, **When** the screen is viewed, **Then** the
   organisation rows stay usable, the nested areas show loading feedback or
   a retry affordance for projects, and retrying loads the projects without
   reloading the organisation list.
6. **Given** long organisation and project names at 390×844, **When**
   viewed, **Then** rows and nested items wrap without horizontal page
   overflow and the nesting is visible.
7. **Given** a workspace with no linked organisations, **When** Organisations
   loads, **Then** the existing onboarding (connect an organisation, missing
   organisation help, personal-account note) is unchanged and no project
   nesting appears.

---

<a id="user-story-3"></a>
### User Story 3 - Retire the Projects list screen and navigation entry (Priority: P2)

As a workspace user, I find projects only through Organisations: the main
navigation no longer offers "Projects", the old list address opens
Organisations, and every project page leads back to Organisations.

**Why this priority**: It completes the combination started in User Story 2
and removes a duplicate way to reach the same projects.

**Independent Test**: With User Story 2 in place, open the old list address,
each project page, Overview with a paused project, and delete a project.

**Acceptance Scenarios**:

1. **Given** a signed-in user, **When** the main navigation renders at
   desktop, collapsed-rail and phone-drawer widths, **Then** its entries are
   Chat (owners only), Overview, Organisations, Runners and Jobs, in that
   order, with no "Projects" entry.
2. **Given** the old Projects list address, **When** it is opened directly
   or by Back navigation, **Then** Organisations opens in its place without
   adding a history entry, so Back from there does not bounce.
3. **Given** a project's overview, work, board, settings or authoring page,
   **When** it opens, **Then** its address is unchanged, its back link reads
   "← Organisations" and leads to Organisations, and the Organisations
   navigation entry is marked current (authoring pages keep marking Chat
   current, as today).
4. **Given** Overview with a paused project, **When** the "Paused projects"
   group renders, **Then** its heading link leads to Organisations and each
   project still links to its own page.
5. **Given** an owner deleting a project from its settings, **When** the
   deletion completes, **Then** the console lands on Organisations.
6. **Given** the "New project" flow, **When** a project is created, **Then**
   the console opens the new project's page as before.

---

<a id="user-story-4"></a>
### User Story 4 - Show a runner's configured projects (Priority: P2)

As a workspace user, a runner's detail page names the projects the runner is
ready to work on instead of listing raw repository names.

**Why this priority**: It replaces an operator-facing fact with the term
operators actually use; it is independent of the shell and list work.

**Independent Test**: Open a runner whose reported-ready repositories cover
all repositories of one project and some of another, then a runner that
reports none.

**Acceptance Scenarios**:

1. **Given** a runner whose reported-ready repositories include at least one
   repository (including the control repository) of a workspace project,
   **When** its detail page renders, **Then** a "Configured projects" row
   lists that project by name as a link to the project's page, and no
   "Reported repositories" row exists.
2. **Given** a project only some of whose repositories are in the
   reported-ready list, **When** the row renders, **Then** that project's
   entry notes how many of its repositories are ready (for example "2 of 3
   repositories ready"); a fully covered project carries no such note.
3. **Given** a runner whose reported-ready list matches no workspace
   project (including an empty list), **When** the row renders, **Then** it
   says "none ready".
4. **Given** the projects or their repositories are still loading or failed
   to load, **When** the detail page renders, **Then** the row shows loading
   feedback or a retry affordance while every other runner fact, control
   and the "Repository policy" row stay present and usable.
5. **Given** a viewer (non-owner) opening the same runner, **When** the row
   renders, **Then** the same projects are listed and linked; no management
   control appears that did not appear before.
6. **Given** a runner detail page during the periodic refresh of runner
   facts, **When** the reported-ready list changes, **Then** the configured
   projects row reflects the new list on the next render.

### Edge Cases

- A project whose only repository is its control repository: it counts as
  configured when that control repository is reported ready.
- A reported-ready repository that belongs to no project: it is ignored by
  the "Configured projects" row (the repository policy row is unchanged).
- The same repository in two projects: both projects are listed.
- A workspace with many workspaces in the picker: the compact rail control
  shows only the current workspace's initial; its tooltip carries the full
  name so two workspaces sharing an initial are still distinguishable on
  hover and focus, and the options list names them in full.
- A single-workspace user: the picker still renders with its one option in
  every form, as today.
- Widening the window past the drawer breakpoint while the drawer is open:
  the drawer closes as today and the picker appears in the desktop panel.
- Forced-colours mode: the compact rail control keeps a visible border and
  focus ring; the pinned panel's edge remains visible.
- A linked organisation that is no longer owned or lacks App installations:
  its projects still nest under it with their status badges (paused projects
  stay visible); the organisation's own setup-needed badge is unchanged.
- The project-creation page: it keeps its address and marks Organisations
  current in the navigation, since it is reached from that screen.
- The old Projects address with a query string or trailing segment that
  matches no project route: it falls to the existing not-found page, not to
  Organisations.
- Chat-mode layout (viewport-height grid) is unchanged by the pinned panel;
  the panel must not become doubly scrollable there.

## Requirements

### Functional Requirements

- **FR-001**: At widths above the phone drawer breakpoint, the side panel
  MUST stay within the viewport while the page content scrolls, MUST take at
  most the viewport height and MUST scroll its own content when taller, with
  the collapse toggle reachable. (US1 S1, S2)
- **FR-002**: The Workspace picker MUST render at the top of the side panel,
  above the first navigation link, in the expanded desktop panel and as the
  first control in the phone drawer; the top-bar account cluster MUST
  contain no workspace control. (US1 S3, S5)
- **FR-003**: In the collapsed icon rail the picker MUST be a compact control
  the rail's width showing the current workspace's initial letter, MUST
  expose the full workspace name and role as a tooltip, MUST keep the
  accessible name "Workspace" and MUST offer the same options when
  activated. (US1 S4)
- **FR-004**: Selecting a workspace from any form of the picker MUST behave
  as today: Overview opens, the "Workspace changed to <name>. Overview is now
  open." announcement is made and the page heading takes focus. (US1 S6)
- **FR-005**: The phone drawer's keyboard handling MUST include the picker:
  Escape closes the drawer and Tab/Shift+Tab cycle through the picker and
  the links without leaving the drawer. (US1 S5)
- **FR-006**: The chat screen MUST NOT render an "Autop Chat" title or an
  empty toolbar above the conversation; its first heading MUST be the
  conversation heading and MUST take focus on arrival. (US1 S7)
- **FR-007**: The Organisations screen MUST nest each linked organisation's
  projects (name, status badge, repository count, each linking to the
  project's page) under that organisation's summary row, and MUST show a
  "no projects yet" note under an organisation without projects. (US2 S1,
  S2, S3)
- **FR-008**: The Organisations screen MUST offer owners a "New project"
  action beside "Link another organisation" that opens the existing
  project-creation flow, and MUST offer viewers neither. (US2 S4)
- **FR-009**: Project loading and failure on the Organisations screen MUST
  be independent of the organisation list: organisation rows stay usable,
  nested areas show loading or retry, and retry reloads only projects. (US2
  S5)
- **FR-010**: At 390×844 the organisation rows and nested projects MUST wrap
  without horizontal page overflow, with the nesting visible. (US2 S6)
- **FR-011**: The organisation onboarding content for a workspace with no
  linked organisation MUST be unchanged. (US2 S7)
- **FR-012**: The main navigation MUST offer Chat (owners only), Overview,
  Organisations, Runners and Jobs, in that order, and no Projects entry.
  (US3 S1)
- **FR-013**: The retired Projects list address MUST open Organisations by a
  history-replacing redirect; other unknown project addresses MUST still
  reach the not-found page. (US3 S2)
- **FR-014**: Project overview, work, board, settings and authoring pages
  MUST keep their addresses, their back link MUST read "← Organisations" and
  lead to Organisations, and the Organisations navigation entry MUST be
  marked current on them and on the project-creation page (authoring pages
  keep marking Chat current). (US3 S3)
- **FR-015**: Overview's "Paused projects" heading link MUST lead to
  Organisations; a completed project deletion MUST land on Organisations;
  project creation MUST still open the new project's page. (US3 S4, S5, S6)
- **FR-016**: The runner detail page MUST replace the "Reported
  repositories" row with a "Configured projects" row listing every workspace
  project with at least one repository (its control repository included) in
  the runner's reported-ready repository list, each linked to the project's
  page. (US4 S1)
- **FR-017**: A partially covered project's entry MUST note how many of its
  repositories are ready; a fully covered project carries no note; no match
  (or an empty reported list) reads "none ready". (US4 S2, S3)
- **FR-018**: Loading or failure of the project data MUST affect only the
  "Configured projects" row (loading feedback or retry), never the other
  runner facts, controls or the "Repository policy" row. (US4 S4)
- **FR-019**: The "Configured projects" row MUST render identically for
  owners and viewers apart from controls that already differ, and MUST
  follow the runner's periodic refresh. (US4 S5, S6)

### Key Entities

- **Workspace**: the tenant scope the picker switches; has a name and the
  user's role (owner or viewer).
- **Organisation**: a linked GitHub organisation with a readiness state;
  owns zero or more projects.
- **Project**: belongs to one organisation; has a name, a status, a set of
  repositories plus a control repository, and its own page.
- **Runner**: reports a list of ready repositories by full name; its policy
  may restrict repositories independently of that report.

## Success Criteria

### Measurable Outcomes

- **SC-001**: On a page three viewport heights long at 1280×900, the side
  panel's picker, links and collapse toggle are visible at every scroll
  position, in both expanded and collapsed forms.
- **SC-002**: Switching workspaces takes one control activation from the
  side panel at 1280×900 expanded, 1280×900 collapsed and 390×844, with the
  same announcement and Overview landing in all three.
- **SC-003**: Every project in a workspace is reachable from Organisations
  in one activation, and no screen other than Organisations lists projects.
- **SC-004**: A runner's detail page names each configured project as a
  link and shows no raw repository-name list.
- **SC-005**: The chat screen's first heading is the conversation heading.
- **SC-006**: All existing console gates pass with the 1280×900 and 390×844
  captures of Organisations, a project page, a runner page and the chat
  screen inspected, and each story's production-code change stays at or
  below 300 lines.

## Assumptions

- The top bar (brand and account cluster) keeps scrolling with the page;
  only the side panel is pinned. Pinning the top bar is a separate request.
- The compact rail control is realised with the same native select the
  expanded picker uses, visually reduced to the initial letter, so the
  native options list and the accessible name stay identical; the exact
  technique is the plan's choice.
- The organisation detail page keeps its current content; projects nest only
  on the Organisations list screen.
- "Configured projects" is computed from the runner's reported-ready
  repository names matched against the workspace's projects and their
  repositories; it does not read or change the runner's policy.
- Viewers can already open project and runner pages, so project links in
  the new rows need no new permission handling.
- The "New project" action opens the existing creation flow without
  preselecting an organisation.
