# Research: the console shell today (icons, storage and loading states included)

Read-only findings on 2026-10-07 from `autop-dev/web` `main` (`git show origin/main:<path>`).

## Shell markup (`src/App.tsx`, 177 lines)

- `NAV` (53–59): Overview `/`, Organisations `/orgs`, Projects `/projects`, Runners `/runners`, Jobs `/jobs`. `isCurrent` (61–63): exact match for `/`, else equal or prefix with `/`.
- `Shell` (78–120): `div.app` → `a.skip-link[href="#main"]` → `header.topbar` [ `Link.brand` "Autop", `nav[aria-label="Main"].nav` with `Link.nav__link` and `aria-current="page"`, `div.account` (`span.account__login`, `button.btn.btn--small.btn--ghost` "Sign out") ] → `Banner` → `main#main.main`.
- `Routes` (122–168): `useRouteFocus(location.pathname)`; `Shell` wraps every matched route and the Not-found page; `/signin` renders without the shell. Loading and error states (134–146) render `div.app.app--center` without the shell, so shell-only grid rules must be scoped to a shell root class.
- `src/lib/router.ts` `useRouteFocus` (68–75): on key change, `window.scrollTo(0, 0)` and focus `main h1` with `preventScroll`.
- `src/components/Link.tsx`: left-click without modifiers → `preventDefault` + `navigate(to)`; `navigate` pushes history and notifies `useLocation` subscribers; spreads any other anchor attribute (`title`, `aria-current`).
- `public/icons.svg`: a sprite of six social `<symbol>`s (bluesky, discord, documentation, github, social, x) with hard-coded fills `#08060d`/`#aa3bff` and clip paths. `git grep icons.svg -- src tests` finds no reference: it is unused by the console. `public/favicon.svg` is the only SVG the console serves (`tests/favicon.spec.ts`).
- `package.json`: dependencies `react`, `react-dom` only; no icon library.

## Styles

- `src/App.css` (944 lines): `.app` 2–6 (`min-height: 100vh; display: flex; flex-direction: column`), `.app--center` 7–11, `.visually-hidden` 156–165 (absolute, 1 px, clipped, `white-space: nowrap`), `.topbar` 25–32 (`display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 1.25rem; background: var(--surface); border-bottom: 1px solid var(--border)`), `.brand` 33–40, `.nav` 41–46 (`display: flex; flex-wrap: wrap; gap: 0.25rem; flex: 1 1 auto`), `.nav__link` 47–53 (`padding: 0.35rem 0.6rem; border-radius; color: var(--muted); text-decoration: none; font-weight: 500`), `.nav__link:hover` 54–57 (`color: var(--fg); background: var(--neutral-bg)`), `.nav__link[aria-current='page']` 58–64 (`color: var(--fg); background: var(--neutral-bg); text-decoration: underline; thickness 2px; offset 0.35em`), `.account` 65–70 (`margin-left: auto`), `.account__login` 71–74 (`overflow-wrap: anywhere`). `:focus-visible` ring `3px solid var(--focus)`; `@media (forced-colors: active)` block; `@media (max-width: 40rem)` block for tables, facts, board.
- `src/styles/shell.css` (36 lines): `.app { --gutter: clamp(1rem, 2.5vw, 2.5rem) }`, `.topbar { padding: 0.75rem var(--gutter) }`, `.nav, .account { min-width: 0 }`, `.banner` padding and wrapping, `.main { padding: 1.5rem var(--gutter) 4rem }`; narrow media reduces block padding. Header comment: "The top bar wraps rather than hiding the navigation behind a menu."
- `src/index.css`: one dark palette (`--bg #121415`, `--surface #1a1c1d`, `--fg #e2e2e3`, `--muted #939b95`, `--border #393f42`, `--neutral-bg #292e2d`, `--focus #ebc077`); global reduced-motion rule disables animations and transitions.
- Gutter arithmetic: at 1280 px `--gutter` = 32 px; at 1920 px = 40 px (clamped); at 390 px = 16 px.

## Tests touching the shell (`tests/console-design.spec.ts`, 1,656 lines)

- S1.1 (114): `.nav__link` first has ink (bounding box > 8 px).
- Current-page check (337–340): `.nav__link[aria-current="page"]` has text "Projects" on `/projects/p-alpha/board` and `textDecorationLine === 'underline'`.
- S2.1/S2.3 contrast and focus-ring sweeps run at the default 1280×720 viewport; `measureTextContrast` KINDS (1381–1382) class `.nav__link` as primary/muted; hidden elements (zero rect) are skipped.
- `SHELL_ROUTES` (816–829): twelve routes.
- S3.1 `desktop-width-readable-sections` (833–858) at 1280 and 1920: `mainContentWidth()` (main `clientWidth` minus padding) ≥ 0.9 × width on `/`, `/jobs`, `/orgs`; `.table-wrap` max width ≥ 0.9 × width; forms ≤ 48 rem, prose ≤ 75 ch, boxed paragraphs span their container.
- S3.2 `mobile-zoom-long-text` (905–955) at 390 px and 640 CSS px @2x with `addLongLabels`: overflow 0; all `.nav__link` inside the viewport; at 390 px `linkRows ≥ 2`; `.account__login` and `.account .btn` inside; tables wrapped/scrolling; `LONG_LOGIN` rendered.
- S3.3 `shell-keyboard-navigation` (959–1003) at 1280 and 390: Tab → skip link focused, Enter, Tab → inside main; Shift+Tab (≤ 8 stops) reaches Jobs, Runners, Organisations links in the navigation, each with `outlineStyle === 'solid'`; Enter → URL, `main h1` text and focus, `[aria-current="page"]`; from the Jobs link, Tab → "Sign out" focused, Enter → `/signin?signed_out=1`, exactly `POST /api/v1/session/logout` recorded.
- `tests/auth.spec.ts` 86: asserts `JSON.stringify({ ...localStorage, ...sessionStorage })` holds no session data after sign-in; 96: clicks the Runners link in `navigation[name="Main"]` at the default viewport.
- `tests/security.spec.ts` 39: the built source must not match `/dangerouslySetInnerHTML|innerHTML|localStorage|sessionStorage|eval\(/` — any persistence of UI state in browser storage would fail it. `tests/console-design.spec.ts` 1142 and `tests/runners-jobs.spec.ts` 44 also read storage to prove tokens never land there.
- `tests/security.spec.ts` 88–97: skip link first and focus ring visible.
- `tests/screenshots.spec.ts`: opt-in; `SCREENS` entries with `name`, `path`, optional `seed`/`before`; sizes 1280×900 and 390×844; `fullPage` captures after blurring focus.
- Playwright config: Chromium, `Desktop Chrome` device (1280×720), production build on 127.0.0.1:4173 under the CSP from `vite.config.ts`.

## Lint and CI

- `.oxlintrc.json`: plugins react, typescript, oxc; rules `react/rules-of-hooks` error, `react/only-export-components` warn. No jsx-a11y plugin.
- `.github/workflows/ci.yml` `web` job (10-minute timeout): `npm ci`, `npm run lint`, `npm run typecheck`, `npx playwright install --with-deps chromium`, `npm test`, `npm run test:hosting`; `deploy` job on `main` pushes only (D90).

## Spec 006 statements this feature supersedes

- `control/specs/006-console-design/plan.md` 36: "Navigation wraps without adding a menu system." and "Shell main content width after gutters is at least 90% of viewport at 1280/1920px".
- `control/specs/006-console-design/tasks.md` 14: "New navigation/reflow/layout rules; no new menu component."
- `control/specs/006-console-design/spec.md` S3.2 ("navigation wraps"). S3.3's order brand → links → Sign out is kept by this feature (the test's "Sign out follows the navigation" assertion stays true at 1280 px).
