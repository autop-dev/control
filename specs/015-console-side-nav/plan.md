# Implementation Plan: Console side navigation with icons, collapse and a phone drawer

**Branch**: `015-console-side-nav` | **Date**: 2026-10-07 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/015-console-side-nav/spec.md`; code read from `autop-dev/web` `main` on 2026-10-07 (`research.md`).

## Summary

Move the console's five main navigation links out of the header into a left column beside the content on desktop, show the current page by underline only (no background fill in any link state), keep the conventional keyboard order (brand, links, Sign out) while the account sits visually at the top right, and at 40 rem and narrower turn the column into a drawer opened from a "Menu" button (story 1). Then give every link a bundled inline icon and let the desktop sidebar collapse to an icon-only rail from a toggle inside it, without persisting the state (story 2). Two stories on an epic integration branch in `autop-dev/web`; no plane, runner, API, dependency or CSP change.

## Technical Context

**Language/Version**: TypeScript 6.0, React 19.2, Vite 8.3; plain global CSS.
**Primary Dependencies**: none new. Icons are inline SVG React components in the console's own source; no icon package, no sprite fetch. The console has no router or UI library (`src/lib/router.ts`, ~80 lines, stays as is).
**Storage**: none. Drawer and collapse state are component state; nothing is persisted (`tests/security.spec.ts` 39 asserts the built source never mentions `localStorage`/`sessionStorage`).
**Testing**: `@playwright/test` 1.63 against the production build served by `vite preview` under the production CSP (`playwright.config.ts`); the stateful API stub in `tests/support/mockApi.ts`.
**Target Platform**: Firebase Hosting site `app` at `app.autop.dev`; Chromium in CI.
**Project Type**: Static single-page web application.
**Performance Goals**: no new requests, scripts, fonts or image files; no layout change outside the shell.
**Constraints**: CSP `style-src 'self'`/`script-src 'self'` (no inline styles or scripts; inline SVG markup in JSX is fine); the 40 rem breakpoint; the existing contrast (4.5:1 text, 3:1 focus ring), reduced-motion and forced-colours gates; at most 300 changed production lines per story; screenshots at 1280×900 and 390×844 attached to each PR.
**Scale/Scope**: one component (`Shell` in `src/App.tsx`), one new icon module, two stylesheets, two test files.

## Constitution Check

PASS before and after design. No tenancy, credential, state, protocol, intake or release-boundary surface is touched: the change is shell markup, component state, inline SVG and CSS in `web`. Mutating routes, CSRF and the single API origin are untouched (`src/api/client.ts` is not changed). Story PRs target the epic branch; the epic's release PR to `main` deploys through the existing `web` CI exception (D90). Decisions are recorded in this feature's `DECISIONS.md`.

## Verified Source and Integration Points

Read from `autop-dev/web` `main` (see `research.md` for the line-level record).

- `web/src/App.tsx` (177 lines): `NAV` 53–59 and `isCurrent` 61–63 stay (story 2 adds an `icon` key per entry). `Shell` 78–120 renders `header.topbar` (87–113) containing `Link.brand`, `nav[aria-label="Main"].nav` with `.nav__link` and `aria-current`, and `.account` (login span, Sign out ghost button), then `Banner` and `main#main.main`. `Routes` 122–168 calls `useRouteFocus(location.pathname)`, which focuses `main h1` and resets scroll after every route change (`src/lib/router.ts` 68–75); it is the mechanism FR-004 relies on after a drawer link is followed. Loading and error states render `div.app.app--center` without the shell (134–146), so the shell grid must be scoped to the shell's own root class.
- `web/src/App.css` (944 lines): `.app` 2–6 (flex column), `.app--center` 7–11, `.topbar` 25–32 (`flex-wrap: wrap`), `.brand` 33–40, `.nav` 41–46 (row, wrap, `flex: 1 1 auto`), `.nav__link` 47–53, `.nav__link:hover` 54–57 (`background: var(--neutral-bg)`), `.nav__link[aria-current='page']` 58–64 (background plus 2 px underline at 0.35 em), `.account` 65–70 (`margin-left: auto`), `.account__login` 71–74, `.visually-hidden` 156–165. `:focus-visible` ring and the `forced-colors` block stay.
- `web/src/styles/shell.css` (36 lines): gutters (`--gutter`), `.topbar`/`.banner`/`.main` padding, the comment "The top bar wraps rather than hiding the navigation behind a menu", and the 40 rem media block. Imported by `App.tsx` after `App.css`, so its rules win at equal specificity.
- `web/src/index.css`: tokens `--surface`, `--border`, `--muted`, `--fg`, `--neutral-bg`, `--focus`; global reduced-motion rule. Unchanged.
- `web/src/components/Link.tsx`: same-tab left-click navigation through `navigate()`; forwards arbitrary anchor attributes (`title` included). Unchanged.
- `web/public/icons.svg`: an unused sprite of social icons with hard-coded fills (`#08060d`, `#aa3bff`) and clip paths; nothing in `src/` references it, so there is no `<use href>` precedent under the CSP. Not reused.
- Tests that encode the old shell: `tests/console-design.spec.ts` S1.1 (line 114, `.nav__link` ink), the current-page underline check (337–340), S3.1 `desktop-width-readable-sections` (833–858: content ≥ 90% of 1280/1920), S3.2 `mobile-zoom-long-text` (905–955: `linkRows ≥ 2` at 390 px, links and account inside the viewport), S3.3 `shell-keyboard-navigation` (959–1003: Shift+Tab from content reaches the links; "Sign out follows the navigation"), `measureTextContrast` KINDS (1381–1382, `.nav__link` selectors); `tests/auth.spec.ts` 86 (storage empty after sign-in) and 96 (clicks the Runners link at the default 1280 px viewport, unchanged); `tests/security.spec.ts` 39 (no storage API in the built source); `tests/screenshots.spec.ts` (`SCREENS` list, opt-in).
- `web/.oxlintrc.json`: react, typescript and oxc plugins only; no jsx-a11y rules, so a pointer-only backdrop element passes lint (accessibility is covered by Escape and the focus rules).
- `web/AGENTS.md` layout table describes `shell.css` as "gutters, wrapping top bar, full-width main" and lists `src/components/` (documentation, updated with the change).

## Design

### Story 1 — side menu, drawer, underline, order

1. **Document order and placement** (`src/App.tsx`, `Shell`): the shell root is `div.app.app--shell`. Children in order: `a.skip-link`; `header.topbar` holding `button.menu-toggle` ("Menu", `type="button"`, `aria-expanded`, `aria-controls="side-nav"`, `btn btn--small btn--ghost` look) and `Link.brand`; `nav#side-nav[aria-label="Main"].nav` with the five links; `div.nav-backdrop` (`aria-hidden="true"`, pointer-only, closes the drawer on click); `div.account` (login span, Sign out); `Banner`; `main#main.main`. Tab order is therefore skip link → Menu → brand → links → Sign out → content (FR-005); the account is placed visually at the top right by the grid below, not by reordering.
2. **Grid** (`src/styles/shell.css`): `.app--shell { display: grid; grid-template-columns: 13rem minmax(0, 1fr); grid-template-rows: auto auto 1fr; grid-template-areas: "head head" "banner banner" "nav main"; min-height: 100vh }`. `.topbar { grid-area: head }` keeps the surface background and bottom border and spans the full row; `.account { grid-area: head; justify-self: end; align-self: center; padding-inline: var(--gutter) }` overlays the right end of the same row (later in document order, so it paints on top; the topbar reserves room with its own padding and the brand is at the far left, so they never overlap at desktop widths). `.banner { grid-area: banner }`, `.nav { grid-area: nav }`, `.main { grid-area: main }`. `.app--center` keeps the flex rules from `App.css`.
3. **Sidebar** (`shell.css`): `.nav` is a column (`display: flex; flex-direction: column; gap: 0.25rem; padding: 1.25rem 0.75rem 1.25rem var(--gutter); background: var(--surface); border-right: 1px solid var(--border); min-width: 0`, optionally `position: sticky; top: 0; align-self: start; max-height: 100vh; overflow-y: auto`); `.nav__link { display: block }`; `.menu-toggle, .nav-backdrop { display: none }`. At 1280 px the content area is about 1,008 px (79%) and column plus content about 1,216 px (95%); at 1920 px about 85% and 96%.
4. **Indication** (`src/App.css`): delete the `background` declarations from `.nav__link:hover` and `.nav__link[aria-current='page']`; add `:focus-visible` to the hover colour rule; drop the row layout from `.nav` (41–46), the `border-radius` that only served the fill, and `margin-left: auto` from `.account` (the grid places it). Underline thickness and offset stay.
5. **State** (`Shell`): `const [open, setOpen] = useState(false)` with refs for the toggle and the navigation. Effects: close on `pathname` change (covers links, Back/Forward); while open, a `keydown` listener on `document` closes on Escape and focuses the toggle; on open, focus the navigation's first link; a `keydown` handler on the navigation cycles Tab/Shift+Tab between the first and last link while open. Toggle click flips `open`. No storage, no animation.
6. **Narrow styles** (`shell.css`, `@media (max-width: 40rem)`): `.app--shell { grid-template-columns: minmax(0, 1fr); grid-template-areas: "head" "account" "banner" "main" }`; `.account { grid-area: account; justify-self: end; padding: 0.4rem var(--gutter); background: var(--surface); border-bottom: 1px solid var(--border) }` (its own row under the brand row, so a long login wraps without touching the brand or Menu); `.menu-toggle { display: inline-flex }`; `.nav { display: none; position: fixed; top: 0; bottom: 0; left: 0; width: min(18rem, 85vw); overflow-y: auto; z-index: 20 }` (a fixed grid item is out of flow; the `nav` area collapses); `.nav--open { display: flex }`; `.nav-backdrop--open { display: block; position: fixed; inset: 0; background: rgb(0 0 0 / 0.5); z-index: 19 }`. The skip link keeps `z-index: 10`; it is only visible when focused and focus is inside the drawer while open.
7. **Tests** (`tests/console-design.spec.ts`): rewrite S3.1, S3.2, S3.3 and the current-page check for the new geometry and order (keeping every check they made that still holds: forms 48 rem, prose 75 ch, tables scroll in their wrapper, account inside the viewport, sign-out request), and add `S1.2 underline-only-indication`, `S1.4 drawer-pointer` and `S1.5 drawer-keyboard`; add the `nav-drawer` screen to `tests/screenshots.spec.ts`. `auth.spec.ts` needs no change (default viewport is 1280 px).

### Story 2 — icons and desktop collapse

8. **Icons** (`src/components/NavIcons.tsx`, new): five small function components (`OverviewIcon`, `OrgsIcon`, `ProjectsIcon`, `RunnersIcon`, `JobsIcon`), each an inline `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false" className="nav__icon">` with one or two `<path>`/`<rect>`/`<circle>` elements, exported as a map keyed by `NAV` entry (`icon: 'overview' | 'orgs' | …`). Inline JSX markup is same-origin bundled code, so the CSP (`script-src 'self'`, `style-src 'self'`, `img-src 'self'`) needs no change and no request is made. Rejected alternatives in `DECISIONS.md` (npm icon package; the unused `public/icons.svg` sprite via `<use>`).
9. **Link markup** (`Shell`): each link renders `<Icon /><span className="nav__label">{label}</span>` and `title={collapsed ? label : undefined}`; `.nav__link { display: flex; align-items: center; gap: 0.6rem }`; `.nav__icon { flex: none; width: 1.25rem; height: 1.25rem }`. The accessible name stays the label text (the icon is `aria-hidden`).
10. **Collapse** (`Shell`): `const [collapsed, setCollapsed] = useState(false)`; the root gets `app--nav-collapsed` when collapsed; after the links, `button.nav__collapse` (`type="button"`, `aria-expanded={!collapsed}`, `aria-controls="side-nav"`, text "Collapse menu"/"Expand menu", `btn btn--small btn--ghost` look, `margin-top: auto`). Not persisted; `useState` resets on reload. The toggle sits between the links and the account in document order (FR-005/FR-010).
11. **Rail styles** (`shell.css`, in a `@media (min-width: 40.0625rem)` block so nothing applies to the drawer): `.app--nav-collapsed { grid-template-columns: 3.5rem minmax(0, 1fr) }`; `.app--nav-collapsed .nav { padding-inline: 0.5rem; align-items: center }`; `.app--nav-collapsed .nav__label` gets the visually-hidden pattern (absolute, 1 px, clipped); `.app--nav-collapsed .nav__link { border-bottom: 2px solid transparent; text-decoration: none; padding-inline: 0.4rem }`; `.app--nav-collapsed .nav__link[aria-current='page'] { border-bottom-color: currentColor }`; `.app--nav-collapsed .nav__collapse` shows a short glyph or text that fits the rail while its accessible name stays "Expand menu" (for example the visible text "»" with a visually hidden label). In the 40 rem block: `.nav__collapse { display: none }`. At 1280 px collapsed, the content area is about 1,160 px (91%).
12. **Tests**: add `S2.1 nav-icons`, `S2.2 sidebar-collapse`, `S2.3 rail-indication`, `S2.4 keyboard-order-with-toggle`, `S2.5 collapse-not-persisted-and-narrow` to `tests/console-design.spec.ts`; extend the S3.3 rewrite's 1280 px sequence with "Collapse menu"; add the `nav-collapsed` screen to `tests/screenshots.spec.ts`.

13. **Documentation**: update the `shell.css` header comment, the `web/AGENTS.md` layout lines for `shell.css` and `src/components/` (story 2 adds `NavIcons`); excluded from the line count.

## Contract Changes and Compatibility

No schema, API, protocol, configuration key, label, board field, dependency or hosting change. Markup contract for tests and styles: new element ids/classes `#side-nav`, `.app--shell`, `.menu-toggle`, `.nav--open`, `.nav-backdrop`, `.nav-backdrop--open` (story 1), `.app--nav-collapsed`, `.nav__icon`, `.nav__label`, `.nav__collapse` (story 2); `nav[aria-label="Main"]`, `.nav`, `.nav__link`, `aria-current="page"`, `.account`, `.brand`, `.skip-link`, `#main`, `.topbar` are kept. Consumers: the console's own tests. Backwards compatible for users and for the API; display-only.

Superseded spec 006 outcomes (recorded in `DECISIONS.md`): "Navigation wraps without adding a menu system" (006 plan.md 36, tasks.md 14), content ≥ 90% of the viewport on desktop (006 S3.1), links wrapping onto ≥ 2 rows at 390 px (006 S3.2). Kept from 006: the keyboard order brand → links → Sign out (006 S3.3), now achieved by grid placement.

## Size Budget

Added + deleted production code (TSX, CSS, inline SVG path data); comments, blank lines, docs and tests excluded. A replacement counts both sides.

| Story | Repo/file | Low–high | Evidence / assumptions |
|---|---|---:|---|
| US1 | web/src/App.tsx | 90–130 | `Shell` 78–120 is restructured whole: 36 code lines deleted; new `Shell` ≈ 85–115 (JSX: skip 3, header with toggle 12, nav 17, backdrop 5, account 9, banner 1, main 3, wrapper 2; logic: state/refs 4, three effects 15–20, Tab-cycle handler 10–14, function frame 4); imports 2–3. |
| US1 | web/src/App.css | 6–18 | Delete the two `background` lines (54–64), `.nav` row rules 41–46, `border-radius` in `.nav__link`, `margin-left: auto` in `.account`; add `:focus-visible` to the hover rule; `.app` flex rules stay for `.app--center`. |
| US1 | web/src/styles/shell.css | 55–90 | Grid with areas (6–8), area assignments and account overlay (8–12), `.nav` column (8–14), `.nav__link` block (2–3), hidden toggle/backdrop (3–4); narrow block: single-column areas (4–5), account row (6–8), toggle shown (3), fixed drawer (8–12), open state (3), backdrop (6–8); existing `.nav, .account` rule adjusted (2–4). |
| **US1** | **combined** | **151–238** | Upper bound 240 ≤ 300; 10 tasks. |
| US2 | web/src/App.tsx | 30–45 | `NAV` entries gain `icon` keys (5 replaced = 10), `collapsed` state (1), root class (2), link JSX gains icon + label span + `title` (≈6 replaced by ≈10 = 16), collapse button (8), import (1–2). |
| US2 | web/src/components/NavIcons.tsx | 30–50 | Five components of 4–8 lines each (svg element with attributes, one or two path elements), the icon map and export (5–8). Path data counts. |
| US2 | web/src/styles/shell.css | 36–55 | `.nav__link` flex and `.nav__icon` (8–10); min-width block: collapsed column (3), rail padding/alignment (4), hidden label pattern (8–10), rail link border rules (6–8), collapse button (5–7); narrow: hide the toggle (3). |
| US2 | web/src/App.css | 0–4 | Only if the hover/focus colour rule needs the icon stroke included (it inherits `currentColor`; likely 0). |
| **US2** | **combined** | **96–154** | Upper bound 155 ≤ 300; 8 tasks. |

Excluded required test work: story 1 — rewriting S3.1/S3.2/S3.3 and the current-page check and adding S1.2/S1.4/S1.5 in `web/tests/console-design.spec.ts` (roughly 150–250 test lines), the `nav-drawer` screen in `web/tests/screenshots.spec.ts`; story 2 — five new named tests and the S3.3 sequence extension (roughly 100–160 test lines), the `nav-collapsed` screen; regenerated screenshots (ignored output, attached to each PR).

## Verification and Runtime

Gates per story: `npm ci`, `npm run lint`, `npm run typecheck`, `npm test` (builds, serves, runs Playwright including `console-design.spec.ts` at four geometries), `npm run test:hosting` (CI runs it too), `SCREENSHOTS=1 npx playwright test tests/screenshots.spec.ts`; attach `overview-1280x900.png`, `overview-390x844.png` and `nav-drawer-390x844.png` (story 1) and additionally `nav-collapsed-1280x900.png` (story 2) to the PR. Observed runtime: unknown in this session; CI's `web` job has a 10-minute timeout covering install, lint, typecheck, Chromium install, `npm test` and `npm run test:hosting` and currently passes within it. The suite grows by three tests and one screen in story 1 and five tests and one screen in story 2; no gate is skipped and no timeout is raised.

## Project Structure

Documentation: `spec.md`, `plan.md`, `research.md`, `quickstart.md`, `tasks.md`, `analysis.md`, `DECISIONS.md`, `checklists/requirements.md`, `checklists/autop-readiness.md`.
Production: `web/src/App.tsx`, `web/src/App.css`, `web/src/styles/shell.css` (both stories); `web/src/components/NavIcons.tsx` (story 2, new).
Tests: `web/tests/console-design.spec.ts`, `web/tests/screenshots.spec.ts`.
Docs: `web/AGENTS.md` (layout lines for `shell.css` and `src/components/`), `web/src/styles/shell.css` header comment.
Delivery: epic in `autop-dev/web` with `Integration branch: epic/015-console-side-nav`; story PRs target it in order (US1, then US2); the epic's release PR to `main` deploys the finished shell.
