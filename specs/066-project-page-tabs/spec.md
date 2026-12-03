# Feature Specification: Project page tabs — Jobs leads with the queue, Runners and Members get tabs, the facts join Settings, the Danger zone joins Advanced, and Sweep now / Implement issue move to the heading

**Feature Branch**: `066-project-page-tabs` (spec identifier; authoring on control main)
**Created**: 2026-11-10 · **Planned**: 2026-11-10
**Status**: Ready for backlog. No plane decision is pending; the authoring defaults in §Clarifications are recorded in `DECISIONS.md` with their rejected alternatives and can be vetoed before filing.
**Input**: Operator request (2026-11-10): "UI improvements for project page: move Danger Zone in the Advanced tab; Members in separate tab; Runners from About to separate tab; remaining About tab content move to Settings; Queue from Work move to Jobs as first section; implement an issue move to the modal popup, by pressing the button 'Implement issue' on the top of the page (where title and status are); move 'Sweep now' button to the top of the page (as previous point)."

## Context

The console's project page (`web/src/pages/Project.tsx`, inspected at web `aa22e4f`) keeps one heading (name, status badge, organisation, paused reason, GitHub board link; a `Resume` action while paused) and one project read mounted across its tabs (`web/src/components/ProjectSections.tsx`). Today's tabs and their homes:

| Tab | Route | Who | Content today |
|---|---|---|---|
| Work | `/projects/:id`, `/work` | everyone | Queue panel (`ProjectQueue.tsx`, with the **Sweep now** button in its header for managers), then the **Implement an issue** panel (`TriggerImplement` form in `ProjectDetail.tsx`, managers) |
| Pull requests | `/pulls` | everyone | `PullsPanel` |
| Jobs | `/jobs` | everyone | **Recent jobs** (`ProjectJobs.tsx`) |
| Chats | `/authoring` | managers | conversations |
| About | `/about` | everyone | **Summary** (board, control repository, repositories with coverage and worktree cleanup, Last sweep, Created, Updated) and **Flows** (routing) in a two-column grid; **Runners** (`ProjectRunners.tsx`) for managers |
| Settings | `/settings` | managers | General, Project audit, Board connection, Commit identity and automation, Dispatch, **Members** (owner only, `ProjectMembers.tsx`), **Danger zone** (`ProjectDanger.tsx`) |
| Advanced | `/advanced` | managers | Advanced configuration (JSON) |

Roles: a *viewer* (`workspace.role === 'viewer'`, spec 047) sees Work, Pull requests, Jobs and About and no management control; a *member* (spec 061) sees every manager tab except the Members section and manages the project as the owner does; the *owner* sees everything. `canManageProject` (owner or member) gates the manager tabs and controls; `canManage` (owner) gates Members. Route guards in `web/src/App.tsx`: `access: 'project'` (viewer → "Read-only workspace"), `access: 'owner'` (member → "Not available to project members", viewer → "Read-only workspace").

`ProjectDetail.tsx` also carries a legacy effect from spec 052 that maps the old single-page hashes (`#implement`, `#queue`, `#pulls`, `#recent-jobs`, `#plan-work`) on the Work route to a tab or a scroll target, and two panels shown wherever the project opens: the coverage-pause panel (spec 032) and the repository-load error. Confirmations use the native `<dialog>` wrapper `web/src/components/NativeDialog.tsx` (title, description, action buttons, focus trap over buttons, Escape/backdrop dismiss unless pending), through `ConfirmButton`.

**Spec 063 (in flight).** `autop-dev/web#257` (PR #260, draft, on `epic/063-manual-sweep-projects`) adds an "Automatic sweeps" row to About → Summary and a manual-only variant of the Sweep now confirmation text, both in `ProjectDetail.tsx`. Its epic `autop-dev/atc#276` is open; the atc half (`#277`) is merged on its integration branch. This feature moves exactly those regions, so the stories that touch them wait for 063 to be on `main` (§Clarifications, `DECISIONS.md`).

### What the operator wants changed

1. The Danger zone belongs with the other rarely used, careful operations on **Advanced**, not under the everyday Settings forms.
2. **Members** and **Runners** are each a concern of their own and deserve a tab, not a section at the end of Settings or About.
3. The remaining About content (Summary, Flows) is project configuration in read-only form and belongs on **Settings**; About goes away.
4. The **Queue** is the project's pending work and belongs at the top of **Jobs**, above Recent jobs; Work then has nothing left and goes away.
5. **Implement an issue** is an occasional action, not a permanent panel: a button **Implement issue** in the heading (where the title and status are) opens it as a modal dialog.
6. **Sweep now** is likewise a heading action, available from every tab.

## Direction

- **Heading actions (US1, US3).** For a manager the heading's action area carries `Sweep now` and `Implement issue` on every tab (after `Resume` when that shows); both are disabled while the project is not `active`. A viewer's heading has no action. `Implement issue` opens the implement form as a modal dialog built on `NativeDialog` (US1); `Sweep now` requests a sweep and reports in the page's status slot exactly as the queue-panel button did (US3).
- **Tabs (US3, US4).** Owner: Jobs · Pull requests · Chats · Runners · Members · Settings · Advanced. Member: the same without Members. Viewer: Jobs · Pull requests. `/projects/:id` opens Jobs. Old addresses redirect: `/work` → `/jobs`; `/about` → `/settings` for a manager, `/jobs` for a viewer. The legacy Work hashes are retired with the Work tab.
- **Jobs (US3).** Queue first (its header no longer carries a button), Recent jobs second; each still polls only while the tab is open.
- **Settings and Advanced (US4).** Settings opens with Summary and Flows (unchanged content, including spec 063's "Automatic sweeps" row), then the existing forms; Advanced ends with the Danger zone, styled and behaving as today.
- **Dependency on spec 063 (US2, human task).** The integration branch is cut from `main` at filing; once `autop-dev/atc#276` closes, the operator merges `origin/main` into `epic/066-project-page-tabs` so US3 and US4 move the Summary row and the notice text that 063 added. US1 needs nothing from 063 and is not blocked.

No plane, API, runner or protocol change: every endpoint the console calls today is called with the same arguments; only *when* and *from which tab* three reads happen changes (§Requirements FR-016).

## Clarifications

### Authoring defaults (2026-11-10, recorded in DECISIONS.md; veto before filing if wrong)

- Q: Does About disappear for viewers too, who cannot open Settings? → A: Yes. Viewers keep Jobs (Queue with the board-sweep time, Recent jobs) and Pull requests, plus the heading's status, organisation and GitHub board link. The Summary and Flows facts are configuration and go with Settings. Rejected: a read-only Settings tab for viewers (changes the `access: 'project'` guard and shows forms-shaped pages read-only); keeping About for viewers only (the same facts in two places by role).
- Q: Tab order? → A: Jobs · Pull requests · Chats · Runners · Members · Settings · Advanced: the work in flight, the conversations that plan it, who and what serves the project, then its configuration. Rejected: Runners and Members after Settings (configuration before the people and machines they configure).
- Q: Who sees the new tabs? → A: Runners: owner and member (today's `canManageProject` gate on the About section; a member attaches their own runner there). Members: owner only (`canManage`, spec 061: only the owner manages membership). A direct URL answers as the existing guards do: `/runners` is `access: 'project'`, `/members` is `access: 'owner'`.
- Q: Heading buttons for a viewer or a paused project? → A: Viewers see none (today's invariant: a viewer's project page has no `Sweep now`, `Implement`, `Pause`, `Resume`, `Delete project`). For a paused project both buttons render disabled, as the queue's `Sweep now` and the form's `Implement` are disabled today; `Resume` precedes them when it shows. Rejected: hiding the buttons while paused (a manager would look for them).
- Q: What does `/projects/:id` open now that Work is gone? → A: Jobs, with the Jobs tab current; `/projects/:id/jobs` is the same page. `/work` and `/about` redirect (history `replace`) rather than 404, as `/board` already does. Rejected: keeping `/work` as an alias of Jobs (two live addresses for one tab) and a 404 (old bookmarks and PR #260's "Sweep now" link to the project root must keep working).
- Q: Where do Summary and Flows sit on Settings? → A: First, before General: they are the read-only overview a manager checks (last sweep, cadence, repository coverage, worktree cleanup) before editing anything below. Rejected: after General (the primary form stays first but the operational facts sink below forms) and at the end (below Dispatch).
- Q: What happens to the legacy Work hashes (`#implement`, `#queue`, `#pulls`, `#recent-jobs`, `#plan-work`)? → A: Retired with the Work tab: `/projects/:id#…` renders Jobs and ignores the hash; the `queue` and `recent-jobs` ids stay on their headings. No console page produces these links (verified by search at web `aa22e4f`; only tests do). Rejected: re-targeting the effect to Jobs and having `#implement` open the dialog (code for links nothing emits).
- Q: How does the dialog obtain the repository list, and what of spec 052 FR-021's stale/unavailable states? → A: The dialog reads `GET /orgs/:org/repos` when it opens and never refreshes while open; a failed read shows the repository error with `Retry repositories` inside the dialog and an empty, disabled form ("No repositories are available."); a successful retry offers the choices with the project's first repository selected. The in-page coverage panel keeps its own repository read and its "Repository choices are stale." message. The stale and unavailable-selection states of the implement form had one trigger — a background refresh while the form was visible — which a modal, mounted-per-open form no longer has; the `Repository N (unavailable)` branch stays in the form (it is how an empty choice list reads) and is asserted with the error case. Rejected: lifting the repository read into `Project.tsx` and threading it to both consumers (a second prop chain for one case that cannot occur).
- Q: How is the dependency on spec 063 handled? → A: One `human-task` story (US2) blocked by `autop-dev/atc#276`: merge `origin/main` into `epic/066-project-page-tabs` once 063 has released; US3 and US4 are blocked by it; US1 is not. Rejected: filing after 063 releases (the operator asked for the backlog now); blocking on `autop-dev/web#257` alone (it closes when its PR merges into *063's* integration branch, before `main` carries the change); cutting our branch from 063's integration branch (would release its commits twice).
- Q: Where does the epic live? → A: `autop-dev/web`: the feature is console-only and the previous console epics (#159, #227) are there; `Integration repositories: web`, no release order.

## User Scenarios & Testing *(mandatory)*

Roles below use the console's existing fixtures (`web/tests/support/mockApi.ts`): the owner workspace (`WS`), a shared viewer workspace (`addSharedWorkspace`), a member workspace (`addMemberWorkspace`), the active project `p-alpha`, the coverage-paused `p-waiting` (`addWaitingProject`), the runner fixtures (`addProjectRunnerFixtures`) and the members fixture. Every scenario is a Playwright test against the production build over the mock API; captures are ignored local output, inspected by the implementer (control C41/C80).

<a id="user-story-1"></a>
### User Story 1 - "Implement issue" in the heading opens the implement form as a modal dialog (Priority: P1, web)

As a project manager (owner or member), I want to press **Implement issue** next to the project's title and status and get the implement form in a dialog, so that queuing one issue is one click away from every tab and no longer a permanent panel on a tab of its own.

**Why this priority**: it is the one piece of new interaction; everything else is moving existing panels between tabs, and US3 needs the Work tab to be empty of the form before it retires Work.

**Independent Test**: on `/projects/p-alpha` the heading shows `Implement issue`; pressing it opens a `dialog` named "Implement an issue" with the Repository select and Issue number field; submitting sends one implement job request and lands on the job page; Escape and Cancel close it and return focus; the Work tab no longer has an "Implement an issue" panel; a viewer sees no button; a paused project's button is disabled.

**Acceptance Scenarios**:

1. **Given** the owner on `/projects/p-alpha` (active), **When** the heading's `Implement issue` button is pressed, **Then** a `dialog` named "Implement an issue" opens with the text "Queue an implement job for one issue now, without waiting for the board sweep.", a form named "Implement an issue" whose Repository select lists the project's repositories (`acme/api`, `acme/web`) with the first selected and whose Issue number field is empty, and the buttons `Cancel` and `Implement` (`Implement` disabled until the issue number is valid); focus is on the Repository select; the page behind has no region or heading "Implement an issue"; one `GET …/orgs/800/repos` was sent when the dialog opened. [FR-006, FR-007]
2. **Given** the open dialog, **When** `167` is typed into Issue number and `Implement` is pressed, **Then** exactly one `POST …/projects/p-alpha/jobs` with `{kind: "implement", repo_id: 8001, issue: 167}` and the CSRF header is sent and the page navigates to `/jobs/<returned id>`; **When** instead `abc` is typed, **Then** the field is `aria-invalid`, the error text under it reads the console's positive-integer message, `Implement` is disabled, and `form.requestSubmit()` sends nothing. [FR-007]
3. **Given** the open dialog, **When** Tab is pressed repeatedly, **Then** focus cycles Repository → Issue number → `Cancel` → `Implement` → Repository and never leaves the dialog; **When** Escape is pressed, or `Cancel`, or the backdrop is clicked, **Then** the dialog closes, nothing is sent and focus returns to the heading's `Implement issue` button; **When** the request is in flight (held by the mock), **Then** Escape and the backdrop do not close the dialog and `Implement` is not re-entered. [FR-006, FR-008]
4. **Given** `GET …/orgs/800/repos` fails with 503, **When** the dialog opens, **Then** it shows the alert "Repositories could not be loaded." with the error detail and a `Retry repositories` button, the Repository select is disabled with the status "No repositories are available." and `Implement` is disabled; **When** the mock is repaired and `Retry repositories` is pressed, **Then** exactly one more `GET …/orgs/800/repos` is sent, the select offers `acme/api` and `acme/web` with `acme/api` (`8001`) selected and, after `167` is typed, `Implement` is enabled. [FR-007]
5. **Given** a member of the shared workspace on `/projects/p-alpha` (paused by the owner), **When** the page renders, **Then** the heading shows `Resume` and `Implement issue`, the latter disabled; **Given** `p-waiting` (coverage-paused) for the owner, **Then** `Implement issue` is disabled and `Resume` is absent; **Given** a viewer of the shared workspace, **Then** the heading has no button at all and the page has no form "Implement an issue". [FR-004, FR-006]
6. **Given** the viewports 1280×900 and 390×844, **When** the dialog is open with the Repository select, the Issue number field and both buttons, **Then** nothing overflows horizontally (`scrollWidth ≤ clientWidth`), the fields stack on the phone, both captures are written by the screenshot suite and inspected locally. [FR-008]

<a id="user-story-2"></a>
### User Story 2 - Refresh the integration branch after spec 063 releases (human task, web)

As the operator, once spec 063's epic `autop-dev/atc#276` has closed (its atc and web release PRs merged to `main`), I merge `origin/main` into `epic/066-project-page-tabs` in `autop-dev/web`, so that US3 and US4 move the "Automatic sweeps" Summary row and the manual-only Sweep now text that 063 added instead of conflicting with them at release.

**Why this priority**: a sequencing step only a person performs (`human-task`; Autop never picks it). It is blocked by `autop-dev/atc#276` and blocks US3.

**Independent Test**: on `epic/066-project-page-tabs`, `web/src/pages/ProjectPlaneWork.tsx` exports `SweepCadence` and `manualOnly` and `web/src/pages/ProjectDetail.tsx` renders the "Automatic sweeps" row; `git log --oneline main..epic/066-project-page-tabs` shows only this epic's commits plus the merge.

**Acceptance Scenarios**:

1. **Given** `autop-dev/atc#276` is closed and `origin/main` of `autop-dev/web` contains PR #260's commits (`git log origin/main -- src/pages/ProjectPlaneWork.tsx` shows `SweepCadence`), **When** the operator runs, in a clean checkout of `autop-dev/web`, `git fetch origin && git checkout epic/066-project-page-tabs && git merge --no-ff origin/main` (never reset, rebase or force-push), resolves any conflict keeping both the epic's and 063's intent, and pushes, **Then** `origin/epic/066-project-page-tabs` contains 063's web commits, US1's merged PR (if already merged) still builds (`npm run lint`, `npm run typecheck`, `npm run build:prod` pass), and this issue is closed with the merge commit's SHA in a comment. [FR-017]
2. **Given** `autop-dev/atc#276` is still open, **When** the operator looks at this task, **Then** nothing is merged (the task stays blocked; merging early would pull 063's half-released work into this epic). [FR-017]

<a id="user-story-3"></a>
### User Story 3 - Jobs leads with the Queue, Work retires, Sweep now moves to the heading, Runners and Members get tabs (Priority: P2, web)

As anyone opening a project, I want the project to open on **Jobs** with the Queue first and Recent jobs below, and as a manager I want **Sweep now** in the heading on every tab and **Runners** and **Members** (owner) as tabs of their own, so that pending and recent work are one view and the project's people and machines are first-class pages.

**Why this priority**: the restructure the operator asked for, once the form has left Work (US1) and the integration branch carries 063 (US2).

**Independent Test**: `/projects/p-alpha` renders the Jobs tab current with headings "Queue (4)" then "Recent jobs"; the tab bar reads Jobs · Pull requests · Chats · Runners · Members · Settings · Advanced for the owner; `/projects/p-alpha/work` lands on `/projects/p-alpha/jobs`; `Sweep now` in the heading posts the sweep and shows the status text; `/runners` and `/members` render their components with the existing role guards; a viewer sees Jobs · Pull requests and no heading button.

**Acceptance Scenarios**:

1. **Given** the owner, the member of the shared workspace and the viewer of the shared workspace, **When** each opens `/projects/p-alpha`, **Then** the "Project sections" navigation reads, in order, `Jobs, Pull requests, Chats, Runners, Members, Settings, Advanced` for the owner, `Jobs, Pull requests, Chats, Runners, Settings, Advanced` for the member and `Jobs, Pull requests` for the viewer, with hrefs `/projects/p-alpha/jobs`, `/pulls`, `/authoring`, `/runners`, `/members`, `/settings`, `/advanced`; no `Work` or `About` link exists for any role; the `Jobs` link is `aria-current="page"`. [FR-001, FR-013]
2. **Given** `/projects/p-alpha`, `/projects/p-alpha/jobs` and `/projects/p-alpha/work`, **When** each is opened, **Then** the URL ends `/projects/p-alpha` or `/projects/p-alpha/jobs` respectively and, for `/work`, `/projects/p-alpha/jobs` by history replacement; the visible `h2` headings in `main` are `Queue (4)` then `Recent jobs` (the queue table "Work waiting to start, in start order" above the jobs table); the Queue panel's header has no button; the project read was sent once; after 11 s of clock the queue and the jobs list were each re-read and `…/pulls` was not; **When** the Pull requests tab is opened and 11 s pass, **Then** no further queue or jobs read is sent. [FR-002, FR-003]
3. **Given** the owner on `/projects/p-alpha/pulls` (any tab), **When** the heading's `Sweep now` is pressed and the mock answers 202, **Then** exactly one `POST …/projects/p-alpha/sweep` with the CSRF header is sent, the URL is unchanged, and a `status` element reads "Sweep requested; it runs within about 15 seconds." — or, when `p-alpha` carries `scheduler.poll_minutes` 0, "Sweep requested; it runs within about 15 seconds. Automatic sweeps are off for this project, so this runs one sweep." (spec 063 FR-010 text, moved unchanged); **Given** `p-waiting` (paused), **Then** `Sweep now` is disabled; **Given** the mock refuses with 409, **Then** the refusal text is shown in the page's error slot and the page stays on the project (the existing `sweep_now_stays_on_the_project` behaviour). [FR-004, FR-005]
4. **Given** the owner with `addProjectRunnerFixtures(mock, 'owner')`, **When** the `Runners` tab is opened, **Then** the URL is `/projects/p-alpha/runners`, the region "Runners" lists the serving runners with owner, status and the `Detach` controls exactly as the About section did (`tests/project-runners.spec.ts` re-targeted from `/about` to `/runners` passes unchanged in its assertions); **Given** the member persona, **Then** the attach select and `Attach` behave as today; **Given** the viewer, **Then** there is no `Runners` tab, `/projects/p-alpha/runners` renders "Read-only workspace" and no `…/projects/p-alpha/runners` request is sent; **Then** the About page no longer exists to host Runners (US4 removes About; until then About shows no Runners section). [FR-009]
5. **Given** the owner, **When** the `Members` tab is opened, **Then** the URL is `/projects/p-alpha/members` and the region "Members" behaves exactly as the Settings section did (`tests/project-members.spec.ts` re-targeted from `/settings` to `/members` passes: add, remove with confirmation, waitlist link, keyboard order at both viewports); the Settings tab has no "Members" heading; **Given** the member, **Then** there is no `Members` tab, `/projects/p-alpha/members` renders "Not available to project members" and no `…/members` request is sent; **Given** the viewer, **Then** `/projects/p-alpha/members` renders "Read-only workspace" and no `…/members` request is sent. [FR-010]
6. **Given** `/projects/p-alpha#implement`, `/projects/p-alpha#queue`, `/projects/p-alpha/work#pulls` and `/projects/p-alpha#plan-work`, **When** each is opened, **Then** the page renders Jobs (after the `/work` redirect where applicable) with the Jobs tab current, no further navigation happens within 2 s, and `#queue` and `#recent-jobs` still name the two headings (`document.getElementById`). [FR-013]
7. **Given** 390×844 and the member workspace's paused `p-alpha` (heading with `Resume`, `Sweep now`, `Implement issue`), **When** the page renders, **Then** the heading wraps without horizontal overflow, each button is at least 2.75 rem tall, the tab bar scrolls horizontally as today, and the `project-detail`, `project-detail-shared-member`, `project-runners-owner`, `project-runners-member` and `project-members` captures at 1280×900 and 390×844 are inspected locally. [FR-004, FR-014]

<a id="user-story-4"></a>
### User Story 4 - Summary and Flows move to Settings, the Danger zone to Advanced, About retires (Priority: P2, web)

As a manager, I want the project's facts (Summary, Flows) at the top of **Settings** and the Danger zone at the bottom of **Advanced**, with no About tab, so that configuration — read-only and editable — is one place and deletion sits with the other careful operations.

**Why this priority**: completes the operator's list; depends on US3 (About's Runners already moved) and on US2 (063's Summary row is on the branch).

**Independent Test**: `/projects/p-alpha/settings` shows headings Summary, Flows, General, Project audit, Board connection, Commit identity and automation, Dispatch and no Danger zone; `/projects/p-alpha/advanced` shows Advanced configuration then Danger zone and deletes the project from there; no role has an About tab; `/about` redirects.

**Acceptance Scenarios**:

1. **Given** the owner on `/projects/p-alpha/settings`, **When** the page renders, **Then** the visible `h2` headings in `main` are, in order, `Summary`, `Flows`, `General`, `Project audit`, `Board connection`, `Commit identity and automation`, `Dispatch`; the region "Summary" shows the board link (`https://github.com/orgs/acme/projects/1`), `Control repository`, `Repositories` (with the "lost App coverage" note and the worktree-cleanup line per repository as `tests/project-plane-work.spec.ts` asserts today), `Last sweep`, `Automatic sweeps` ("every 15 minutes" for the fixture; the notice with its two links for `poll_minutes` 0, exactly as spec 063 S2.1–S2.3 state, with "set poll_minutes" a link for the owner and plain text for a member), `Created`, `Updated`; the region "Flows" lists the routing rows and the open-circuits notice as About did; no "Danger zone" region or "Delete project" button is on Settings. [FR-011, FR-012]
2. **Given** `/projects/p-alpha/advanced`, **When** the page renders, **Then** the visible `h2` headings are `Advanced configuration` then `Danger zone`, the Danger zone keeps its top border and padding separation, and `Delete project` with the slug typed sends one `DELETE …/projects/p-alpha` and lands on `/orgs` with no "Discard unsaved settings?" prompt even with a dirty JSON draft (the existing deletion test, re-targeted to Advanced); **Given** `/projects/p-alpha/settings`, **Then** the JSON editor and the Danger zone are hidden, and the Advanced draft survives Settings ↔ Advanced and browser history as today. [FR-012]
3. **Given** the owner, the member and the viewer, **When** `/projects/p-alpha/about` is opened directly, **Then** the URL becomes `/projects/p-alpha/settings` for the owner and the member and `/projects/p-alpha/jobs` for the viewer, by history replacement, and the project heading stays visible throughout; **Given** the viewer of the paused shared workspace on `/projects/p-waiting/about`, **Then** the URL becomes `/projects/p-waiting/jobs` and the "Waiting for App access to acme/beta-autopilot" panel is visible there. [FR-002, FR-013, FR-014]
4. **Given** the owner, **When** `/projects/p-alpha/jobs` and `/projects/p-alpha/pulls` are open for 11 s of clock, **Then** no `…/routing`, `…/sweeps` or `…/jobs?kind=reap_worktrees` request is sent; **When** Settings is opened, **Then** each is sent (the `routing` read once; the sweeps and worktree-cleanup reads as today's About did) and the sweeps read repeats every 10 s while Settings stays open. [FR-011, FR-016]
5. **Given** the member of the shared workspace, **When** `/projects/p-alpha/settings` is opened, **Then** Summary and Flows render with the member's data (the "Automatic sweeps" notice's `set poll_minutes` as plain text, as 063 FR-010 renders it for `canManage` false), followed by the forms the member may use today, and no `Members` heading. [FR-011]
6. **Given** 1280×900 and 390×844, **When** the `project-settings` and `project-advanced` captures render (Settings with Summary and Flows above General; Advanced with the Danger zone), **Then** nothing overflows horizontally and both pairs are inspected locally; the `project-about` capture is removed. [FR-014]

### Edge Cases

- **Project unavailable** (404 or failed read): `ItemPage` conceals the heading's actions, so neither `Sweep now` nor `Implement issue` renders and no dialog can open; the tabs render as today for the concealed state.
- **Project paused while the dialog is open** (not reachable through polling — the project read is not polled — but through `Resume`/pause races): the form's `Implement` stays disabled while `status !== 'active'`, as today.
- **Workspace switch or sign-out with the dialog open**: the project page unmounts (`workspace-content` is keyed by workspace); the dialog unmounts with it and no request is sent.
- **Member workspace**: `Members` is not a tab; `/members` answers "Not available to project members"; `Runners` shows the attach controls (spec 061 US11 behaviour unchanged).
- **A very long queue** (`addLongProjectWork`): Jobs scrolls; Recent jobs sits below the queue table; the phone view keeps the queue's stacked rows.
- **Seven tabs at 390 px**: the tab bar keeps today's horizontal scroll (`.project-sections__links`), no page overflow.
- **`/projects/:id/about` while the project read is pending**: the redirect waits for the role (known from the session, not the project), so it resolves at once; the heading shows the loading state on the destination tab.
- **PR #260's "Sweep now" link** in the manual-only notice points at `/projects/:id` → Jobs, where the heading's `Sweep now` is visible; unchanged.
- **Keyboard-only use of the heading**: `Sweep now` and `Implement issue` are buttons in the heading's action area, reachable after the title; the dialog returns focus to `Implement issue`.

## Requirements *(mandatory)*

### Functional Requirements

**Tabs and routes (US3, US4)**

- **FR-001**: The project tab bar MUST read Jobs · Pull requests · Chats · Runners · Members · Settings · Advanced for a workspace owner; Jobs · Pull requests · Chats · Runners · Settings · Advanced for a project member; Jobs · Pull requests for a viewer. Chats, Runners, Settings and Advanced require `canManageProject`; Members requires `canManage`. Links: `/projects/:id/jobs`, `/pulls`, `/authoring`, `/runners`, `/members`, `/settings`, `/advanced`. No tab is named Work or About.
- **FR-002**: `/projects/:id` MUST render the Jobs section with the Jobs tab current. `/projects/:id/work` MUST navigate (history replace) to `/projects/:id/jobs`; `/projects/:id/about` MUST navigate (history replace) to `/projects/:id/settings` when `canManageProject`, else to `/projects/:id/jobs`. `/projects/:id/runners` has route access `project`; `/projects/:id/members` has route access `owner`. The sidebar's project context and the route-focus continuity that today cover `work|pulls|jobs|authoring|about|settings|advanced` MUST cover `runners` and `members` as well.
- **FR-003**: The Jobs section MUST render the Queue panel first (heading `Queue (n)`, no action in its header) and Recent jobs second, each reading and polling (10 s) only while the Jobs section is mounted, as the two panels do today on their separate tabs.

**Heading actions (US1, US3)**

- **FR-004**: For `canManageProject`, the heading's action area MUST show, on every tab, `Sweep now` then `Implement issue`, after `Resume` when `Resume` shows today; both MUST be disabled while `project.status !== 'active'` (and `Sweep now` while its request is in flight). For a viewer the heading MUST show no button. The heading, its subtitle and the tab bar stay mounted across tab changes as today.
- **FR-005**: `Sweep now` MUST call `endpoints.sweepNow` exactly as the queue-panel button did and MUST show the same confirmation text in the page's `role="status"` notice slot — "Sweep requested; it runs within about 15 seconds.", with spec 063 FR-010's manual-only suffix when `manualOnly(project)` — and the same refusal handling in the page's error slot. The Queue panel MUST no longer render a `Sweep now` button.
- **FR-006**: `Implement issue` MUST open a modal dialog (`NativeDialog`) titled "Implement an issue" with the description "Queue an implement job for one issue now, without waiting for the board sweep.". Initial focus is the Repository select; Tab and Shift+Tab cycle through the dialog's select, input and enabled buttons only; Escape, the backdrop and `Cancel` close it and return focus to `Implement issue`, except while a request is pending; a successful submission navigates to `/jobs/<id>` as today.
- **FR-007**: The dialog's form MUST keep today's form semantics and texts: `aria-label="Implement an issue"`, the Repository select (`id="impl-repo"`, the project's repositories in `project.repo_ids` order, first selected; the `Choose a repository` / `Repository N (unavailable)` option and `impl-repo-unavailable` status when the selection is not offered or the list is empty) and the Issue number input (`id="impl-issue"`, numeric input mode, `aria-invalid` and the `impl-issue-error` message with the console's positive-integer text, validated on blur and change); `Implement` is `type="submit"`, disabled unless a repository is available, the issue is a positive integer and the project is active; the submit handler rejects programmatic submission under the same rule; one `POST …/projects/:id/jobs {kind: 'implement', repo_id, issue}`. Repositories are read (`endpoints.orgRepos(workspaceId, project.org.id)`) when the dialog opens, with "Loading repositories…" meanwhile; a failed read shows the repository error (`Repositories could not be loaded.`, the error detail, `Retry repositories`) inside the dialog above the form, whose select is then disabled with "No repositories are available."; `Retry repositories` re-reads once; the form remounts when choices arrive so the first repository is selected.
- **FR-008**: The dialog MUST fit both gated viewports: no horizontal overflow at 390×844, fields stacked, buttons at least 2.75 rem tall on the phone; it MUST honour `prefers-reduced-motion` and forced colours as `NativeDialog` does. `NativeDialog`'s existing confirmation behaviour (`ConfirmButton`) MUST be unchanged.

**Runners and Members (US3)**

- **FR-009**: `/projects/:id/runners` MUST render the existing `ProjectRunners` component for the owner and a member (unchanged behaviour: serving list, owner, status, `Detach`, the member's attach controls and empty states); a viewer MUST not see the tab, MUST receive the "Read-only workspace" route page at that URL and no runners request MUST be sent. About MUST no longer render Runners.
- **FR-010**: `/projects/:id/members` MUST render the existing `ProjectMembers` component for the owner (unchanged behaviour); a member MUST not see the tab and MUST receive "Not available to project members" at that URL; a viewer MUST receive "Read-only workspace"; in both cases no members request MUST be sent. Settings MUST no longer render Members.

**Settings, Advanced, About (US4)**

- **FR-011**: Settings MUST open with the Summary and Flows panels (the two-column `grid-2` as About rendered it, contents unchanged: board, control repository, repositories with coverage note and worktree cleanup, Last sweep, Automatic sweeps per spec 063 FR-008/FR-009/FR-010 with `canManage` deciding the `set poll_minutes` link, Created, Updated; Flows rows and the open-circuits notice), followed by General, Project audit, Board connection, Commit identity and automation, Dispatch in today's order. The routing, sweeps and worktree-cleanup reads MUST run only while Settings is mounted. Settings MUST NOT render the Danger zone or Members.
- **FR-012**: Advanced MUST render Advanced configuration then the Danger zone (same markup, `.project-danger` separation, confirmation by slug, `DELETE` then `navigateUnblocked('/orgs')`); the Danger zone MUST be hidden on Settings and the Settings/Advanced draft guards MUST behave as today.
- **FR-013**: No role MUST see an About or Work tab; the legacy Work hash handling (`#implement`, `#queue`, `#pulls`, `#recent-jobs`, `#plan-work`) MUST be removed; a hash on the project URL is ignored; the `queue` and `recent-jobs` heading ids remain.

**Preserved behaviour (all stories)**

- **FR-014**: The coverage-pause panel (spec 032) and the repository-load error MUST still render on the Jobs and Pull requests sections wherever the project opens; a viewer's project page MUST still show no `Pause`, `Resume`, `Sweep now`, `Implement`, `Implement issue`, `Settings`, `Delete project`, `Chat` or `New Task` control and no form; a member's inventory (spec 061 S6.1: `Resume`, `Sweep now`, `Implement issue`, job `Cancel`/`Re-run`) MUST hold with the new tab list; every visual change ships with inspected 1280×900 and 390×844 captures.
- **FR-015**: Every console test that names a moved surface MUST be re-targeted, never deleted, except tests whose only subject is a retired behaviour (Work-hash routing, the implement form's background-refresh states), which are replaced by the scenarios above.
- **FR-016**: No API, route-contract, storage or protocol change: the endpoints called (`project`, `orgRepos`, `routing`, `queue`, `jobs`, `sweeps`, `pulls`, `authoringSessions`, `projectRunners`, `projectMembers`, `sweepNow`, `createJob`, `patchProject`, `deleteProject`) and their arguments are unchanged; only the tab on which `routing`/`sweeps`/worktree-cleanup are read (Settings instead of About) and the moment `orgRepos` is read for the implement form (dialog open) change.

**Sequencing (US2)**

- **FR-017**: `epic/066-project-page-tabs` in `autop-dev/web` MUST contain `origin/main` as of spec 063's release before US3 starts: `git merge --no-ff origin/main` by the operator, no reset, rebase or force-push; US3 and US4 are blocked by that human task, US1 is not.

### Key Entities

- **Project section**: `'jobs' | 'pulls' | 'chats' | 'runners' | 'members' | 'settings' | 'advanced'` (`ProjectSections.tsx`); the route table maps `/projects/:id` and `/jobs` to `jobs`, redirects `/work` and `/about`.
- **Heading actions**: `Resume` (existing), `Sweep now`, `Implement issue` — rendered by `Project.tsx` into `ItemPage`'s `actions`.
- **Implement dialog**: `NativeDialog` with a body slot holding the implement form and its own repository read; opened from the heading, closed by Cancel/Escape/backdrop/success.
- **Project facts**: the Summary and Flows panels, now a component rendered first on Settings with the Settings page's repository read.

## Success Criteria *(mandatory)*

- **SC-001**: Each item of the operator's list is observable in one session on `/projects/p-alpha` as the owner: Danger zone on Advanced and not on Settings; Members as a tab; Runners as a tab and not on About; Summary and Flows on Settings; no About tab; Queue above Recent jobs on Jobs and no Work tab; `Implement issue` in the heading opening the dialog; `Sweep now` in the heading on every tab.
- **SC-002**: Viewer and member action inventories are unchanged in meaning (`tests/viewer-projects.spec.ts`, `tests/member-role.spec.ts` pass with the new tab lists); no viewer can open Runners, Members, Settings or Advanced; a member cannot open Members.
- **SC-003**: The web gates pass (`npm run lint`, `npm run typecheck`, `npm run build:prod`, `npm test`) with every moved surface's tests re-targeted (FR-015), and the OpenAPI snapshot test is untouched (no API change).
- **SC-004**: Inspected captures at 1280×900 and 390×844 exist for: the Jobs landing (`project-detail`), the open dialog, Runners (owner and member), Members, Settings with the facts, Advanced with the Danger zone; none shows horizontal overflow.

## Assumptions

- Button labels: `Implement issue` (the operator's words) in the heading; the dialog title keeps today's heading "Implement an issue"; `Sweep now` unchanged.
- Spec 063 releases before US3 is picked; if the operator decides otherwise, US2 is closed without a merge and US3/US4's implementer resolves the release conflict (recorded as the accepted risk in `DECISIONS.md`).
- The console's existing fixtures (`mockApi.ts`) carry everything the scenarios need; `addMemberWorkspace` pauses `p-alpha` (so the member scenarios show `Resume`), `addProjectRunnerFixtures` and the members fixture are reused; `setSweepCadence` arrives with PR #260.
- `NativeDialog` gains a body slot and a wider focus trap without changing `ConfirmButton`'s observable behaviour (spec 052 US17 tests keep passing).

## Non-goals

- Any plane or API change; a new endpoint for repositories scoped to the project (the dialog keeps `orgRepos`).
- Changing the Queue, Pull requests, Recent jobs, Runners, Members, Danger zone, Dispatch or Flows components' internals, texts or polling intervals.
- Viewer access to Settings or to the facts elsewhere; a read-only Settings.
- Re-targeting the legacy Work hashes or opening the dialog from `#implement`.
- A keyboard shortcut for the heading actions; a `Pause` action in the heading (Dispatch stays on Settings).
- Changing how spec 063's `SweepCadence` decides its links (`canManage`) or where they point.
