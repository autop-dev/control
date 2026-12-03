# Implementation Plan: Refine the console shell, organisations and runner detail layout

**Branch**: `054-console-shell-orgs-layout` | **Date**: 2026-10-20 | **Spec**: [spec.md](spec.md)
**Integration branch**: `epic/054-console-shell-orgs-layout`

## Summary

Four web-only stories, one PR each, under one epic in `autop-dev/web`: pin the
side panel and move the Workspace picker into it (with a compact rail form) and
drop the chat toolbar title (US1); nest projects under organisations on the
Organisations screen with a New project action (US2); retire the Projects list
route and navigation entry and repoint every link at Organisations (US3);
replace the runner's "Reported repositories" row with a "Configured projects"
row (US4). No API, SQL, protocol, configuration key, label or board change.
US3 depends on US2; the others are independent.

## Technical Context

- Web: React 19, TypeScript, Vite, plain CSS with the spec 052 Ant theme and
  native select adapters (`src/components/NativeSelectField.tsx`); the
  existing history router (`src/lib/router.ts`) with `navigate`,
  `navigateUnblocked`, `match`, `useRouteFocus` (focuses `main h1`).
- Tests: Playwright against the production build with the stubbed API in
  `tests/support/mockApi.ts`; `SCREENSHOTS=1` captures at 1280×900 and
  390×844 in `tests/screenshots.spec.ts`; hosting emulator gate.
- Storage: existing workspace-scoped ATC data; no new client persistence
  beyond the existing sidebar-collapsed preference
  (`src/lib/sidebarPreference.ts`).
- Target: existing desktop and phone console; the drawer breakpoint is
  `(max-width: 40rem)` (`DRAWER_QUERY` in `src/App.tsx`, mirrored in
  `src/styles/shell.css`).
- Performance: no invented target. US2 adds one projects request to the
  Organisations screen (already made by Overview); US4 adds the projects and
  per-organisation repository requests the runner edit form already makes
  through `src/lib/projectRepos.ts`.
- Source evidence: web `main` at `97c09171e9e5437638574950915c6cc2fdf8ae4a`
  (2026-10-20, "Implement the console UX system (#226)"): `src/App.tsx`
  (Shell, NAV, ROUTES, `isCurrent`, drawer key handling), `src/styles/shell.css`,
  `src/styles/chat.css`, `src/components/WorkspaceSelector.tsx`,
  `src/components/NativeSelectField.tsx`, `src/components/SessionProvider.tsx`
  (`selectWorkspace` navigates to `/`), `src/pages/Chat.tsx` (toolbar at the
  top of `ChatPage`), `src/pages/Orgs.tsx`, `src/pages/Projects.tsx`,
  `src/styles/org-list.css`, `src/styles/project-list.css`,
  `src/pages/ProjectDetail.tsx`, `ProjectBoard.tsx`, `ProjectSettings.tsx`,
  `src/components/ProjectDanger.tsx`, `src/pages/Overview.tsx`,
  `src/design/ResourceTemplateCandidate.tsx`, `src/pages/RunnerDetails.tsx`,
  `src/lib/projectRepos.ts`, `src/api/types.ts` (`Runner.capabilities.repos`
  are full names; `Project.repo_ids` and `control_repo_id` are numeric;
  `Repo.full_name` joins them). Recheck the implementation base for drift.

## Constitution Check

Before and after design: PASS. Every read uses the current workspace through
existing endpoints; no new mutation, no change to session, CSRF or Origin
handling, tenancy, ownership, leases, scheduling, credentials or protocol.
Runner reports still cannot widen plane policy: US4 only projects a report
onto project names and leaves the policy row untouched. No new dependency,
no CSP change, no inline script or style attribute. Product clones are
read-only during authoring; decisions live in this feature's `DECISIONS.md`.

## Design and integration points

### US1: pinned side panel, workspace picker in it, chat toolbar title gone

`src/App.tsx` Shell: render `<WorkspaceSelector collapsed={collapsed && !drawerWidth} />`
as the first child of `nav#side-nav`, before the `NAV` links, and remove it
from `.account`. The drawer's key handler collects `a, button`; add `select`
so Tab cycles through the picker (FR-005). Document order stays skip link,
Menu, brand, picker, links, collapse toggle, account, banner, content.

`src/components/WorkspaceSelector.tsx`: accept `collapsed`. Expanded and
drawer forms keep today's `NativeSelectField` (label "Workspace", role
status). The compact rail form keeps the same `<select>` and options (so the
accessible name, the options and `selectOption` in tests are unchanged) and
adds: a `title` of "<workspace name> · <role>", a visible initial-letter badge
beside or under the select, and a modifier class so CSS reduces the select to
the rail width while the label and role text are visually hidden (clip
pattern already used for `.nav__label`). Do not remove the `<label>`; do not
replace the select with a button. `selectWorkspace` already navigates to
Overview and the Shell already announces the change (FR-004): no change.

`src/styles/shell.css`: delete the header picker rules (`.workspace-selector*`
and the phone `.account .workspace-selector` rules) and add panel rules on
the nav's local tokens; add the collapsed-rail compact rules under the
existing `@media (min-width: 40.0625rem)` block and a forced-colours border
for the badge. Pin the panel: in the desktop media range give `.nav`
`position: sticky; top: 0; max-height: 100vh; overflow-y: auto;
align-self: start` (FR-001). The sticky collapse toggle rule can stay.
`src/styles/chat.css` already gives `.app--chat .nav` its own overflow; keep
the chat grid at `100dvh` and verify no double scrollbar.

`src/pages/Chat.tsx`: remove the `chat-toolbar` div with the "Autop Chat"
title; `src/styles/chat.css`: remove `.chat-toolbar__title` rules
(`.chat-toolbar__actions` is still used by the authoring session and stays).
`useRouteFocus` then focuses the conversation heading (FR-006).

### US2: projects nested under organisations

`src/pages/Orgs.tsx` `OrgsPage`: add `projects = useResource(() =>
endpoints.projects(workspaceId), [workspaceId])`. Inside each `org-list__item`,
after the organisation `Link`, render a nested `<ul className="project-list
org-list__projects" aria-label="<login> projects">` of that organisation's
projects (`p.org.id === org.id`), each item the existing `project-list__link`
markup (name, status `Badge`, repository count) imported from
`src/styles/project-list.css`, so the nested items reuse the current project
summary styling and US3 can delete only `Projects.tsx`. Wrap the nested area
in `ResourceState` driven by `projects` (sourceName "Projects", `allowStale`)
so a projects failure offers retry under each organisation without touching
`orgs` (FR-009); an empty match renders `<p className="muted">No projects
yet.</p>` (FR-007). Add `<Link className="btn btn--primary"
to="/projects/new">New project</Link>` to the `CollectionPage` actions beside
"Link another organisation" for owners only (FR-008). `src/styles/org-list.css`:
indent the nested list under the row (left rule or inset), tighten its gap,
keep one column at 390×844 (FR-010). The empty-workspace path and onboarding
blocks are untouched (FR-011).

### US3: retire the Projects list route and navigation entry

`src/App.tsx`: replace the `/projects` route's render with a redirect
component that calls `navigate('/orgs', { replace: true })` in an effect (same
shape as `SetupRedirect`) (FR-013); remove the `ProjectsPage` import and the
`Projects` `NAV` entry (FR-012); in `isCurrent`, mark `/orgs` current when the
path is `/orgs`, `/orgs/*` or `/projects/*` except authoring paths (FR-014).
Back links: `src/pages/ProjectDetail.tsx` (`back` constant),
`src/pages/ProjectBoard.tsx`, `src/pages/ProjectSettings.tsx` and
`src/design/ResourceTemplateCandidate.tsx` become
`{ to: '/orgs', label: 'Organisations' }`. `src/components/ProjectDanger.tsx`
navigates to `/orgs` after deletion; `src/pages/Overview.tsx` "Paused
projects" link becomes `{ to: '/orgs', label: 'Organisations' }` (FR-015).
Delete `src/pages/Projects.tsx`; keep `src/styles/project-list.css` (used by
US2). `/projects/new` and every `/projects/:id…` route stay registered.

### US4: configured projects on the runner detail page

`src/pages/RunnerDetails.tsx`: load `projects = useResource(() =>
endpoints.projects(workspaceId), [workspaceId])` and `repos = useResource(()
=> projectRepos(workspaceId, projects.data), [workspaceId, projects.data])`
(or one resource that calls `projectRepos` after `endpoints.projects`, which
is how `RunnerForm` does it). Build `ready = new Set(caps.repos)`; for each
project, `ids = new Set([...p.repo_ids, p.control_repo_id])`, `names = repos
with ids.has(id)`, `readyCount = names.filter(n => ready.has(n.full_name))`.
List projects with `readyCount > 0` as `<Link to={`/projects/${p.id}`}>`; when
`readyCount < ids.size` append `<span className="muted"> — {readyCount} of
{ids.size} repositories ready</span>` (FR-016, FR-017). Replace the "Reported
repositories" `dt/dd` with "Configured projects"; wrap the `dd` content in
`ResourceState` (sourceName "Configured projects", `allowStale`, retry) so
loading or failure stays inside the row (FR-018). The match is computed on
each render from `runner.capabilities.repos`, so the 15 s runner refresh
updates it (FR-019). The "Repository policy" row is unchanged.

### Shared UI contract and boundaries

Widths: desktop rules apply above 40rem; the collapsed rail is
`--shell-nav-collapsed-width` (3.5rem). The compact control fits that width
with a 2.75rem minimum hit target. Nested project items are real links with
no nested interactive controls; organisation rows remain links to
`/orgs/:id`. Nothing changes the organisation detail page, project pages'
content, runner controls, the account cluster or the top bar. No API, SQL,
config key, label, board field or protocol change; ATC and the runner need
no coordinated rollout. No new dependency and no CSP change.

## Project Structure

Control: `spec.md`, `plan.md`, `tasks.md`, `DECISIONS.md`, `research.md`,
`data-model.md`, `quickstart.md`, `checklists/`, `analysis.md`. No extra
task-bound input beyond spec, plan, tasks and constitution; no `inputs.json`.

Web production files per story:

- US1: `src/App.tsx`, `src/components/WorkspaceSelector.tsx`,
  `src/styles/shell.css`, `src/styles/chat.css`, `src/pages/Chat.tsx`.
- US2: `src/pages/Orgs.tsx`, `src/styles/org-list.css`.
- US3: `src/App.tsx`, `src/pages/ProjectDetail.tsx`, `src/pages/ProjectBoard.tsx`,
  `src/pages/ProjectSettings.tsx`, `src/design/ResourceTemplateCandidate.tsx`,
  `src/components/ProjectDanger.tsx`, `src/pages/Overview.tsx`,
  `src/pages/Projects.tsx` (deleted).
- US4: `src/pages/RunnerDetails.tsx`.

Test files (excluded from counting, required): `tests/workspace-selection.spec.ts`,
`tests/console-ux-system.spec.ts`, `tests/console-ux-mobile.spec.ts`,
`tests/console-ux-navigation.spec.ts`, `tests/chat.spec.ts`, `tests/orgs.spec.ts`,
`tests/projects.spec.ts`, `tests/viewer-projects.spec.ts`,
`tests/runner-detail.spec.ts`, `tests/screenshots.spec.ts`,
`tests/support/mockApi.ts`. US2 and US3 both touch `tests/orgs.spec.ts` and
`tests/screenshots.spec.ts`; US1 and US3 both touch `src/App.tsx` and
`tests/console-ux-navigation.spec.ts`: ordinary merge reconciliation on the
integration branch, no runtime dependency.

## Sizing

Count added + deleted nonblank production lines, including markup, styles and
both sides of moved code; exclude comments, docs and tests.

| Story | File | Estimate range |
|---|---|---:|
| US1 | src/App.tsx | 6–14 |
| US1 | src/components/WorkspaceSelector.tsx | 10–28 |
| US1 | src/styles/shell.css | 70–120 |
| US1 | src/styles/chat.css | 2–8 |
| US1 | src/pages/Chat.tsx | 2–4 |
| US1 | **Total upper bound** | **174** |
| US2 | src/pages/Orgs.tsx | 45–90 |
| US2 | src/styles/org-list.css | 20–45 |
| US2 | **Total upper bound** | **135** |
| US3 | src/App.tsx | 8–20 |
| US3 | src/pages/ProjectDetail.tsx, ProjectBoard.tsx, ProjectSettings.tsx, ResourceTemplateCandidate.tsx | 4–8 |
| US3 | src/components/ProjectDanger.tsx, src/pages/Overview.tsx | 2–4 |
| US3 | src/pages/Projects.tsx (deleted, 56 nonblank lines) | 56 |
| US3 | **Total upper bound** | **88** |
| US4 | src/pages/RunnerDetails.tsx | 35–75 |
| US4 | **Total upper bound** | **75** |

Assumptions: the shell's header picker rules (about 24 nonblank lines) are
deleted and replaced in place; the compact rail form reuses the select rather
than adding a component; US2 reuses `project-list.css` classes and adds only
nesting rules; US3 deletes `Projects.tsx` but not `project-list.css`; US4
reuses `projectRepos` and `ResourceState`. If a bound cannot hold on the
actual base, split and repin before implementation; never omit acceptance
coverage or gates to fit.

## Verification and runtime

All web gate runtimes are **unknown** in authoring (no product tests were
run). Spec 052's D052 notes set the web CI job budget at 30 minutes; the
runner-side wall clock on a Mac is longer than CI's. After all code, coverage
and self-review fixes, run each separately in the foreground:

- `autop-tool-output npm run lint`
- `autop-tool-output npm run typecheck`
- `autop-tool-output npm test -- --reporter=line`
- `SCREENSHOTS=1 autop-tool-output npx playwright test tests/screenshots.spec.ts --reporter=line`
- `autop-tool-output npm run test:hosting -- --reporter=line`

Inspect the 1280×900 and 390×844 captures named in each story's tasks;
generated images stay ignored and CI's `screenshots-<head sha>` artifact is
the proof of record. No baseline or mid-implementation runs; after a failure
finish the fix batch, then rerun only affected gates.

## Rollout and publication

All four children target `epic/054-console-shell-orgs-layout` in
`autop-dev/web`; one release PR integrates the feature to `main`, whose CI
may deploy the production console under D90. Order: US1, US2 and US4 are
independent; US3 is blocked by US2 (the nested list must exist before the
old list page goes). Rollback is a normal revert; no schema or data work.

## Complexity Tracking

No constitution deviations. The compact rail control deliberately keeps the
native select instead of a custom menu so the spec 052 native-select contract,
keyboard behaviour and existing tests hold; the trade-off is a visually
reduced select rather than a bespoke popover.
