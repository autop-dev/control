# Research: console shell, organisations and runner detail layout

Evidence base: web `main` at `97c09171e9e5437638574950915c6cc2fdf8ae4a`
(2026-10-20), read-only. No product tests were run.

## Decision: keep the native select for the compact rail picker

- Decision: the collapsed rail renders the same `<select>` (label "Workspace",
  same options) with a visible initial-letter badge, a `title` tooltip and CSS
  that clips the label and role text, instead of a custom button and popover.
- Rationale: spec 052 standardised the workspace, project and model selects
  on native controls (US20) and the tests address the picker by its
  accessible label; a popover would add keyboard and CSP surface for a rail
  that already relies on title tooltips for its icon links.
- Alternatives considered: a button that expands the rail and focuses the
  select (adds an extra activation, contradicts the operator's "compact in
  the rail" choice); an Ant `Select` (rejected by D051-03's native adapters).

## Decision: sticky panel, not a fixed column or a viewport-height grid

- Decision: pin `.nav` with `position: sticky; top: 0; max-height: 100vh;
  overflow-y: auto` in the desktop media range; the grid, the drawer and the
  chat page's `100dvh` layout are unchanged.
- Rationale: the shell is a CSS grid whose `nav` area already spans the
  content row; sticky keeps document order, focus order and the drawer code
  intact, and the chat page already scrolls the panel internally
  (`.app--chat .nav { overflow-y: auto }`), so the two rules compose.
- Alternatives considered: `position: fixed` (would need a content margin
  and break the phone drawer's fixed positioning); making every page a
  viewport-height grid like chat (changes every page's scroll container and
  `window.scrollTo` in `useRouteFocus`).

## Decision: nest projects on the Organisations list, reusing project styles

- Decision: `OrgsPage` loads the projects list once and renders each
  organisation's projects beneath its row with the existing
  `project-list__link` markup and stylesheet; the organisation detail page is
  unchanged.
- Rationale: the projects endpoint already returns `org.id` per project, so
  nesting is a client-side group-by; reusing `project-list.css` keeps US2
  small and lets US3 delete only `Projects.tsx`.
- Alternatives considered: per-organisation project requests (no such
  endpoint; more requests); moving projects to the organisation detail page
  (the operator asked for the list screen).

## Decision: redirect the retired list address instead of a 404

- Decision: `/projects` navigates to `/orgs` with `replace: true`; other
  unknown addresses keep the not-found page.
- Rationale: bookmarks and the Overview "Create a project" step still use
  `/projects/new`, and history replacement avoids a Back bounce, mirroring
  the existing `/setup` redirect.
- Alternatives considered: keeping `/projects` as an alias page (keeps the
  duplicate list the operator wants gone).

## Decision: compute configured projects from the report, not the policy

- Decision: match `runner.capabilities.repos` (full names) to each project's
  repository ids through the organisation repository lists, as the runner
  edit form already does with `projectRepos`.
- Rationale: the operator chose "projects with ready repositories" over the
  policy's allowed projects; the policy row stays so both facts remain
  visible, and no plane change is needed.
- Alternatives considered: a new plane field listing project ids per runner
  (API change, out of scope); matching by project name (no such data).
