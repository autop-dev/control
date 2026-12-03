# Tasks: Refine the console shell, organisations and runner detail layout

**Input**: spec.md, plan.md, constitution.
**Prerequisites**: three intake clarifications recorded; constitution check
passes. Paths are relative to the product repository `web/` (autop-dev/web).
Write coverage with implementation; run gates only after code and self-review
fixes are complete. All work is future implementation, not authoring execution.

## Story size budgets

| Story | Repo/file | Added + deleted code estimate | Evidence / assumptions |
|---|---|---:|---|
| US1 | web/src/App.tsx | 6–14 | Move `WorkspaceSelector` into the nav with a `collapsed` prop; add `select` to the drawer key selector |
| US1 | web/src/components/WorkspaceSelector.tsx | 10–28 | `collapsed` prop, title tooltip, initial badge, modifier class; same select and options |
| US1 | web/src/styles/shell.css | 70–120 | Delete ~24 header picker lines; add panel picker, compact rail, sticky panel, forced-colours rules |
| US1 | web/src/styles/chat.css | 2–8 | Drop toolbar title rules; keep `.chat-toolbar__actions` |
| US1 | web/src/pages/Chat.tsx | 2–4 | Remove the toolbar div |
| US2 | web/src/pages/Orgs.tsx | 45–90 | Projects resource, nested list per organisation with existing `project-list__*` markup, `ResourceState`, New project action |
| US2 | web/src/styles/org-list.css | 20–45 | Nesting indent, spacing, phone wrap |
| US3 | web/src/App.tsx | 8–20 | Redirect component, import and NAV removal, `isCurrent` for `/projects/*` |
| US3 | web/src/pages/ProjectDetail.tsx, ProjectBoard.tsx, ProjectSettings.tsx, web/src/design/ResourceTemplateCandidate.tsx | 4–8 | One back-link object each |
| US3 | web/src/components/ProjectDanger.tsx, web/src/pages/Overview.tsx | 2–4 | Post-delete target and paused-projects link |
| US3 | web/src/pages/Projects.tsx | 56 | Deleted (56 nonblank lines on the evidence base) |
| US4 | web/src/pages/RunnerDetails.tsx | 35–75 | Projects + `projectRepos` resources, match, row markup inside `ResourceState` |

Upper bounds: US1 <= 174, US2 <= 135, US3 <= 88, US4 <= 75. All count
markup, styles and both sides of rewrites; exclude comments, blank lines, docs
and tests. Excluded test scope (mandatory): mock fixtures, scenario tests and
captures named below. No mass moves or formatting churn. If a bound fails on
the actual base, split and repin.

## Setup and foundation

No separate setup or foundational phase. US1, US2 and US4 are independent;
US3 is blocked by US2 because the nested list must exist before the Projects
list page is deleted. Each story owns its gates.

## User Story 1 — Pin the side panel and house the workspace picker in it (P1)

**Goal**: pinned desktop panel; picker at the top of the panel in expanded,
compact-rail and drawer forms; chat opens on its conversation heading.
**Independent test**: a workspace with a shared second workspace; scroll a
long page at 1280×900, switch workspaces from all three forms, open Chat.

- [ ] T001 [US1] In web/src/App.tsx render `<WorkspaceSelector collapsed={collapsed && !drawerWidth} />` as the first child of `nav#side-nav` (before the NAV links) and remove it from `.account`; extend the drawer key handler's `a, button` selector with `select` so Tab/Shift+Tab cycle through the picker; keep `closeToToggle`, Escape and the widen-to-close behaviour.
- [ ] T002 [US1] In web/src/components/WorkspaceSelector.tsx accept `collapsed`; keep `NativeSelectField` with label "Workspace", role status and the same options in every form; when collapsed add a modifier class, a `title` of "<workspace name> · <role>" on the select and a visible initial-letter badge (`aria-hidden`), so the accessible name and options never change.
- [ ] T003 [US1] In web/src/styles/shell.css delete the header `.workspace-selector*` rules (desktop and phone); add panel rules on the nav's local tokens (full-width select, muted label and role); in `@media (min-width: 40.0625rem)` add `.nav { position: sticky; top: 0; max-height: 100vh; overflow-y: auto; align-self: start; }` and the `.app--nav-collapsed` compact rules (control the rail's width, >=2.75rem hit target, label and role clipped like `.nav__label`, badge with a border that survives forced colours); verify with web/src/styles/chat.css that the chat page has no second scrollbar and trim any now-redundant chat nav rule.
- [ ] T004 [US1] In web/src/pages/Chat.tsx remove the `chat-toolbar` div with the "Autop Chat" title; in web/src/styles/chat.css remove `.chat-toolbar__title` rules (keep `.chat-toolbar__actions`, used by the authoring session).
- [ ] T005 [US1] Update web/tests/support/mockApi.ts only if a longer page fixture is needed; add `shell_panel_pinned` (US1 S1, S2) in web/tests/console-ux-navigation.spec.ts: at 1280×900 on a Jobs list taller than three viewports, scroll to the end and assert the picker, the last nav link and the collapse toggle are within the viewport in expanded and collapsed forms; at a 1280×560 viewport assert the panel scrolls internally while `window.scrollY` is unchanged.
- [ ] T006 [US1] Add `workspace_picker_in_panel` (US1 S3, S4, S6) in web/tests/workspace-selection.spec.ts: the picker precedes the first nav link inside `nav[aria-label="Main"]`, `.account` has no select, the collapsed rail's select keeps accessible name "Workspace", shows the initial badge and a title containing the full name, `selectOption(SHARED_WS)` from expanded and collapsed forms lands on Overview with the "Workspace changed to … Overview is now open." announcement and focused h1; adapt the `expectNativeField(page, 'workspace-select', 'Workspace')` assertion in web/tests/console-ux-system.spec.ts to the panel.
- [ ] T007 [US1] Add `drawer_picker_keyboard` (US1 S5) in web/tests/console-ux-mobile.spec.ts at 390×844: open Menu, the picker is the first control in the drawer, the account row has no select, Tab from the last link wraps to the picker and Shift+Tab from the picker wraps to the last navigation link, Escape closes the drawer and returns focus to Menu, selecting the shared workspace lands on Overview.
- [ ] T008 [US1] Add `chat_starts_at_conversation_heading` (US1 S7) in web/tests/chat.spec.ts: no "Autop Chat" text and no `.chat-toolbar` before the conversation; the first `main` heading is "What do you want to build?" (and the connect/choose headings in the existing empty cases) and is focused on arrival; adjust any existing assertion that referenced the toolbar.
- [ ] T009 [US1] Extend web/tests/screenshots.spec.ts with `shell-pinned-scrolled` (1280×900, scrolled to the end of a long page), `shell-rail-picker` (collapsed rail) and `chat` without toolbar; keep captures ignored. Self-review the full diff of web/src/App.tsx, WorkspaceSelector.tsx, shell.css, chat.css, Chat.tsx and the tests for focus order, accessible names, CSP (no inline styles), forced colours and the 174-line cap; finish fixes, then run all gates in plan.md and inspect both viewports.

## User Story 2 — See each organisation's projects on the Organisations screen (P2)

**Goal**: projects nested under their organisation on Organisations, with a
New project action for owners and independent project loading.
**Independent test**: two linked organisations, one with an active and a
paused project and one with none; owner and viewer; both viewports.

- [ ] T010 [US2] In web/src/pages/Orgs.tsx `OrgsPage` load `endpoints.projects(workspaceId)` with `useResource`; under each `org-list__item`'s organisation `Link` render a `ResourceState` (sourceName "Projects", `allowStale`, retry reloads only `projects`) containing `<ul className="project-list org-list__projects" aria-label="<login> projects">` of the projects whose `org.id` matches, each item a `Link` to `/projects/<id>` with the existing `project-list__link` markup (name, status `Badge`, repository count with singular/plural), or `<p className="muted">No projects yet.</p>` when none; import web/src/styles/project-list.css; add `<Link className="btn btn--primary" to="/projects/new">New project</Link>` to the `CollectionPage` actions for owners beside "Link another organisation"; leave the empty-workspace onboarding untouched.
- [ ] T011 [US2] In web/src/styles/org-list.css add `.org-list__projects` nesting (inset with a left rule, tighter gap, one column) and the 390×844 wrap rules; do not change `.org-list__link` or the detail rules.
- [ ] T012 [US2] In web/tests/support/mockApi.ts add fixtures for a second linked organisation without projects and a paused project under the first (reuse existing mutable `mock.projects` / `mock.orgs` where possible, with workspace-local scope).
- [ ] T013 [US2] Add `orgs_nest_projects` (US2 S1, S2, S3) in web/tests/orgs.spec.ts: each organisation's nested list is named "<login> projects" and holds only its projects with name, status badge and repository count; activating a nested project opens `/projects/<id>` by click and by keyboard; the organisation row still opens `/orgs/<id>`; the empty organisation shows "No projects yet."; no mutation request is sent by navigation.
- [ ] T014 [US2] Add `orgs_new_project_action` (US2 S4) and `orgs_projects_source_independent` (US2 S5) in web/tests/orgs.spec.ts: the owner sees "New project" beside "Link another organisation" and it opens `/projects/new`; the viewer sees neither; with the projects request held the organisation rows are usable and the nested areas show loading; with the projects request failing a retry appears under each organisation and retrying issues only the projects request, leaving the organisations request count unchanged. Adapt web/tests/viewer-projects.spec.ts assertions that counted actions on Organisations.
- [ ] T015 [US2] Add `orgs_nested_responsive` (US2 S6) and `orgs_empty_onboarding_unchanged` (US2 S7) in web/tests/orgs.spec.ts: long organisation and project names at 390×844 wrap with no horizontal page overflow and the nested list is visually inset; a workspace with no organisations shows the existing onboarding and no nested list. Update web/tests/screenshots.spec.ts `orgs` and `orgs-shared-viewer` fixtures to include nested projects; keep captures ignored.
- [ ] T016 [US2] Self-review the full diff of web/src/pages/Orgs.tsx, web/src/styles/org-list.css and the tests for workspace scope, link semantics (no nested interactive controls), stale-data handling, viewer parity and the 135-line cap; finish fixes, then run all gates in plan.md and inspect the Organisations captures at both viewports.

## User Story 3 — Retire the Projects list screen and navigation entry (P2)

**Goal**: no Projects nav entry or list page; every path to projects runs
through Organisations.
**Independent test**: with US2 merged on the integration branch, open
`/projects`, each project page, Overview with a paused project, delete a
project, create a project.
**Depends on**: US2.

- [ ] T017 [US3] In web/src/App.tsx replace the `/projects` route render with a `ProjectsRedirect` component that calls `navigate('/orgs', { replace: true })` in an effect and renders `Loading`; remove the `ProjectsPage` import and the `Projects` entry from `NAV`; in `isCurrent` mark `/orgs` current when `pathname` is `/orgs`, starts with `/orgs/` or starts with `/projects/` and is not an authoring path; keep the Chat rule. Delete web/src/pages/Projects.tsx; keep web/src/styles/project-list.css.
- [ ] T018 [US3] Change the back link to `{ to: '/orgs', label: 'Organisations' }` in web/src/pages/ProjectDetail.tsx, web/src/pages/ProjectBoard.tsx, web/src/pages/ProjectSettings.tsx and web/src/design/ResourceTemplateCandidate.tsx; in web/src/components/ProjectDanger.tsx navigate to `/orgs` after deletion; in web/src/pages/Overview.tsx point the "Paused projects" group link at `{ to: '/orgs', label: 'Organisations' }`.
- [ ] T019 [US3] Add `nav_without_projects` (US3 S1) in web/tests/console-ux-navigation.spec.ts: the Main navigation lists exactly Chat, Overview, Organisations, Runners, Jobs for an owner (no Chat for a viewer) at 1280×900 expanded, collapsed and 390×844 drawer; replace the existing assertions that click the Projects nav link (lines around 206, 263, 305, 376 on the evidence base) with Organisations.
- [ ] T020 [US3] Add `projects_list_redirects` (US3 S2) in web/tests/console-ux-navigation.spec.ts: `/projects` opens Organisations with `history.length` unchanged and Back leaving the console page before it; `/projects/does-not-exist/extra` still shows the not-found page; `/projects/new` still opens the creation flow.
- [ ] T021 [US3] Add `project_pages_return_to_organisations` (US3 S3) in web/tests/projects.spec.ts: overview, work, board, settings and authoring pages keep their URLs, the back link reads "← Organisations" and leads to `/orgs`, the Organisations nav entry has `aria-current="page"` on them (authoring keeps Chat current); update the existing `← Projects` assertions in web/tests/console-ux-navigation.spec.ts.
- [ ] T022 [US3] Add `overview_paused_link_and_delete_landing` (US3 S4, S5, S6) split as: in web/tests/human-attention.spec.ts the Overview "Paused projects" heading link goes to `/orgs` while each project links to its page; in web/tests/projects.spec.ts deleting a project lands on `/orgs` and creating a project still opens the new project's page. Remove or retarget the retired list tests in web/tests/projects.spec.ts and web/tests/viewer-projects.spec.ts; retarget `projects` and `projects-shared-viewer` in web/tests/screenshots.spec.ts to a project page with the new back link.
- [ ] T023 [US3] Self-review the full diff of web/src/App.tsx, the six edited files, the deleted page and the tests for route coverage (every `/projects/*` route still registered), history semantics, current-page marking and the 88-line cap; finish fixes, then run all gates in plan.md and inspect a project page capture at both viewports.

## User Story 4 — Show a runner's configured projects (P2)

**Goal**: the runner detail names configured projects instead of raw
repository names, with loading and retry inside the row.
**Independent test**: a runner reporting all repositories of one project and
some of another, a runner reporting none, as owner and viewer.

- [ ] T024 [US4] In web/src/pages/RunnerDetails.tsx load the workspace projects and their repositories with `useResource` and `projectRepos` from web/src/lib/projectRepos.ts; compute, per project, the repository ids (`repo_ids` plus `control_repo_id`), their full names from the repositories list and how many are in `runner.capabilities.repos`; replace the "Reported repositories" `dt`/`dd` with "Configured projects" whose `dd` is a `ResourceState` (sourceName "Configured projects", `allowStale`, retry) holding a `ul.plain` of `Link`s to `/projects/<id>` for projects with at least one ready repository, each partial one followed by a muted "k of n repositories ready" note, or the muted text "none ready"; leave "Repository policy" and every other row and control unchanged.
- [ ] T025 [US4] In web/tests/support/mockApi.ts give the runner fixtures reported-ready lists that fully cover one project and partially cover another project of three repositories (two repositories plus its control repository, with two of the three reported ready; reuse `acme/api`, `acme/web` and the control repository ids), plus a runner reporting nothing; keep repository lists workspace-scoped.
- [ ] T026 [US4] Replace the "Reported repositories" assertions (lines around 35, 151 and 191 on the evidence base) in web/tests/runner-detail.spec.ts and add `runner_configured_projects` (US4 S1, S2, S3): the row lists the fully covered project as a link to its page with no note, the partial project with "2 of 3 repositories ready", excludes unmatched projects, and reads "none ready" for the empty reporter; no "Reported repositories" text remains.
- [ ] T027 [US4] Add `runner_configured_projects_source_state` (US4 S4, S6) in web/tests/runner-detail.spec.ts: with the projects or repositories request held the row shows loading while runtimes, concurrency, "Repository policy" and the controls stay visible; with it failing the row offers retry and retrying issues only that request; after the periodic runner refresh returns a changed reported list the row updates without a page reload.
- [ ] T028 [US4] Add `runner_configured_projects_viewer` (US4 S5) in web/tests/viewer-runners-jobs.spec.ts: the viewer sees the same linked projects and no control that was absent before; add a `runner-configured-projects` capture in web/tests/screenshots.spec.ts at both viewports (ignored).
- [ ] T029 [US4] Self-review the full diff of web/src/pages/RunnerDetails.tsx and the tests for workspace scope, no policy widening, stale-data handling, viewer parity and the 75-line cap; finish fixes, then run all gates in plan.md and inspect the runner captures at both viewports.

## Required gates and observed runtime

Each story must run, separately and in the foreground, after implementation,
coverage and self-review: `autop-tool-output npm run lint`;
`autop-tool-output npm run typecheck`; `autop-tool-output npm test -- --reporter=line`;
`SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`;
`autop-tool-output npm run test:hosting -- --reporter=line`.
Observed runtime: **unknown for every web gate**, not measured in authoring;
the web CI job budget is 30 minutes (spec 052 decisions). Install pinned
dependencies, browser and emulator prerequisites as needed. No baseline or
intermediate test runs; finish failed-gate fix batches before rerunning
affected gates. Inspect desktop and mobile captures; CI `screenshots-<head sha>`
is proof of record. Do not commit proof images.

## Dependencies and delivery

Epic and all four stories: autop-dev/web. Each child is one PR targeting
`epic/054-console-shell-orgs-layout`; integration repositories: autop-dev/web.
US1: T001–T009 (9 tasks). US2: T010–T016 (7 tasks). US3: T017–T023 (7 tasks).
US4: T024–T029 (6 tasks). No foundational phase, no human-only work and no
cross-repo rollout. US3 is blocked by US2 (native blocked-by and
`Blocked-by:` line). US1, US2 and US4 may be implemented in parallel; US1 and
US3 both edit web/src/App.tsx and web/tests/console-ux-navigation.spec.ts,
and US2 and US3 both edit web/tests/orgs.spec.ts and
web/tests/screenshots.spec.ts: reconcile on the integration branch. No API,
schema or protocol changes. Existing main CI can deploy the web site after
the epic release; PRs never deploy. Authoring publishes only control
planning artifacts.
