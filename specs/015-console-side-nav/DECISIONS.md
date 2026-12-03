# Decisions: Console side navigation with icons, collapse and a phone drawer

## 2026-10-07 — Supersede spec 006's "no menu system" rule and its desktop width target

Spec 006 (console design, US3) decided that the top bar "wraps without adding a menu system" (plan.md 36, tasks.md 14) and that the content between the gutters takes at least 90% of the viewport at 1280 and 1920 px (S3.1). The operator asked for the main navigation to move into a side menu and to adapt to phones. This feature replaces both outcomes: the navigation is a left column on desktop and a drawer behind a "Menu" button at 40 rem and narrower; the desktop target becomes content ≥ 75% of the viewport with column plus content ≥ 90% (≥ 85% content when the rail is collapsed), so no width is wasted beside the column. Spec 006's S3.2 "links wrap onto ≥ 2 rows at 390 px" is replaced by the drawer, and the affected tests are rewritten, not deleted. Spec 006's keyboard order brand → links → Sign out is kept (see below).

Rejected alternative: keep the wrapping bar and only restyle the links (does not meet the request); keep the 90% content target by overlaying the sidebar on the content (hides content on every page and breaks the spec 006 reading widths).

## 2026-10-07 — Keep a slim top row; move only the links

The top row keeps the brand link at the left and the account block (login, Sign out) at the right, and on phones the "Menu" toggle. Only the five navigation links move into the side column. The banner keeps its place between the top row and the navigation/content row.

Rejected alternatives: move brand and account into the sidebar as well (on phones the account would live inside the drawer, making Sign out two taps away and hiding who is signed in); a header-less layout (the console loses its one constant landmark on every page).

## 2026-10-07 — Conventional keyboard order kept by grid placement, not by DOM reordering

The operator asked for the "normal order": brand, then the navigation, then the account. With the navigation outside the header, a header that still contained the account would put Sign out before the links in document order. The account block is therefore a sibling placed after the navigation in the document (skip link → Menu → brand → links → collapse toggle → Sign out → content) and positioned at the right end of the top row by the shell grid: `.topbar` and `.account` share the `head` grid area, the account at the area's end, painted above the topbar because it comes later in the document. On narrow viewports the account gets its own row directly beneath the brand row, so a long login wraps without touching the brand or the Menu button. The visual position (top right) and the focus position (after the links) are therefore not one-to-one on desktop; the deviation is deliberate and limited to one block, and the order within each region stays visual.

Rejected alternatives: keep the account inside the header before the links (Sign out before the navigation, the order the operator rejected); CSS `order` or `flex-direction: row-reverse` (changes the painted order without changing the focus order, which is the mismatch the grid overlay avoids in every region but one); moving the account into the sidebar's foot (hides who is signed in on phones and makes the drawer the only way to sign out).

## 2026-10-07 — Underline only, no fill, in every link state; a rule under the icon in the rail

The current page's link is underlined (2 px, 0.35 em offset) in the foreground colour; hover and focus change the colour only; no link state paints a background, in the sidebar, the rail or the drawer. The 006 fill (`--neutral-bg`) behind current and hovered links is removed, and tests assert a transparent background. In the collapsed rail there is no visible text to underline, so the current link shows a 2 px bottom border in the foreground colour beneath its icon: the same "line under the item" idea, drawn as a border so it survives forced colours (a `box-shadow` would not).

Rejected alternatives: keep the fill on hover and underline only the current page (the operator asked for no highlight at all); an accent bar at the column's edge (a new indicator vocabulary the console does not use elsewhere, and weaker under forced colours than text decoration or a border).

## 2026-10-07 — A drawer on phones, closed by link, Escape, backdrop and toggle; non-modal with Tab cycling (accepted)

At 40 rem and narrower (390 px phones and a 1280 px window at 200% zoom) the navigation is hidden until "Menu" opens it as a fixed left overlay over a dimmed backdrop, at most 85% of the viewport wide. It closes on any route change, Escape, a backdrop tap and the toggle; opening focuses the first link, Escape and the toggle return focus to "Menu", and Tab cycles within the open drawer. It is not a modal dialog (`role="dialog"`, `aria-modal`): the cycle keeps keyboard users out from behind the backdrop, Escape and the toggle give them a way out, and the page stays in the accessibility tree. The operator accepted this on 2026-10-07.

Rejected alternatives: keep the wrapping bar on phones only (two different navigation models for one element); a `<details>`/disclosure list pushing the content down (reflows every page on open and cannot be dismissed by tapping outside); a full focus trap with a dialog role and inert content (more code for a five-link list, and `inert` on the content would also hide the banner from assistive technology); closing the drawer when focus leaves it via `focusout` (in browsers that do not focus anchors on click, the blur fires before the click and the link would never navigate).

## 2026-10-07 — Icons as inline SVG components bundled with the console

Every navigation item gets an icon, drawn as a small inline SVG React component in `web/src/components/NavIcons.tsx` (outline glyphs in `currentColor`, `aria-hidden`), shown in the expanded sidebar, the collapsed rail and the drawer. Inline JSX markup is bundled application code: no request, no new origin, no CSP change, and the icons follow hover, current and forced-colour states through `currentColor`.

Rejected alternatives: an npm icon package (a new runtime dependency and bundle for five glyphs, plus a review surface the console has avoided so far); the existing `web/public/icons.svg` sprite via `<svg><use href>` (an unused leftover of social icons with hard-coded brand fills and clip paths, no `<use>` precedent under the console's CSP, and it would need rewriting to `currentColor` anyway); icon fonts or image files (extra requests and a CSP `font-src`/`img-src` surface).

## 2026-10-07 — Collapsible desktop sidebar from a toggle inside it; state not persisted

On viewports wider than 40 rem a toggle after the links ("Collapse menu" / "Expand menu", `aria-expanded`, `aria-controls` naming the navigation) collapses the sidebar to a 3.5 rem icon-only rail and expands it again. Labels stay each link's accessible name (visually hidden) and appear as a `title` tooltip while collapsed. Collapse applies to desktop only: phones always get the drawer with icons and labels, and the toggle is hidden there. The state is component state and is not persisted: a reload restores the expanded sidebar. This keeps the console's "writes nothing to `localStorage`/`sessionStorage`" guarantee and the source-level assertion in `tests/security.spec.ts` (line 39) intact. The operator may veto this in favour of remembering the state.

Rejected alternatives: persist the collapsed state in `localStorage` (breaks the storage-free guarantee and its security test; would need a reviewed exception for a cosmetic preference); persist it server-side as a tenant preference (an API change outside this feature's scope); a hover-to-expand rail (no keyboard equivalent, and it moves content while the pointer passes).

## 2026-10-07 — An epic with two sequential web stories

With icons (path data counts as production code) and the collapse added, the honest per-file estimate is 240–390 added + deleted lines, above the 300-line story budget, so the feature is an epic in `autop-dev/web` with two bounded stories on `epic/015-console-side-nav`: story 1 (side menu, phone drawer, underline-only indication, conventional order; upper bound 240) and story 2 (icons and desktop collapse; upper bound 155), the second blocked by the first because both edit `App.tsx` and `shell.css` and the rail sits on the column. The epic's release PR to `main` deploys the finished shell; no intermediate state reaches production.

Rejected alternative: one story under 300 lines by dropping the rail's hidden-label and border rules or the icon set (the operator asked for both); two independent stories (the rail and the icons have nothing to attach to before the column exists, and parallel edits to the same `Shell` would conflict).

## Verification record

Authoring checks: spec with two stories and 14 scenarios, 13 FRs each mapped to a scenario, six success criteria, 18 tasks (10 and 8), per-file size ranges with upper bounds 240 and 155, both checklists complete. Evidence: `web` `main` on 2026-10-07 (`src/App.tsx` 53–146, `src/App.css` 2–74 and 156–165, `src/styles/shell.css`, `public/icons.svg`, `tests/console-design.spec.ts` 114, 337–340, 816–1003, 1381–1382, `tests/auth.spec.ts` 86 and 96, `tests/security.spec.ts` 39, `tests/screenshots.spec.ts`, `.oxlintrc.json`, `.github/workflows/ci.yml`), control `specs/006-console-design` plan.md 36 and tasks.md 14. Implementation, gates and screenshots are future assigned work; gate runtime is unknown.

## 2026-10-22 — Full-height sidebar with workspace selection at its foot

In interactive review the operator requested a full-height left panel, the
workspace picker above its collapse control, and a small toggle without a
visible label. The desktop shell occupies the available viewport; its content
and navigation scroll independently so the footer stays in reach on long
pages. The native workspace selector moves from the account menu into that
footer, including the phone drawer. The collapsed rail shows the workspace
initial over the same keyboard-operable native select; the compact toggle
retains an accessible name and tooltip. Workspace selection closes the phone
drawer and preserves the existing workspace change/focus boundaries.

Rejected alternatives: retain the picker behind the avatar (contrary to the
requested placement), stretch the sidebar with document content (moves its
footer offscreen on long pages), or replace the native select with a custom
menu (unnecessary interaction and accessibility complexity).

## 2026-10-22 — Rounded selected-item border in expanded and collapsed navigation

The operator replaced the underline indication with an outline around the
selected item, including the collapsed rail. Every link reserves a 1px border
so selection does not shift its geometry; only the current link paints that
border, with rounded corners and no fill. The existing separate keyboard-focus
ring remains visible. Forced colours retain the current border and suppress
inactive borders. This supersedes the 2026-10-07 underline-only decision.

Rejected alternative: keep an underline on expanded links and a bottom rule
on collapsed icons (the operator requested one surrounding outline for both).

The same review placed the role in each workspace option, for example
`maria (owner)`, and removed the separate role line. The collapsed picker
tooltip also includes that name and role; unknown roles stay explicitly named.

## 2026-10-22 — Flat sidebar navigation

The operator requested one list of sidebar items. Organisations follows Runners
with the same spacing; the Setup heading, separator and group wrapper are
removed on desktop, collapsed rail and phone drawer. The workspace footer stays
at the bottom. Rejected alternative: hide only the Setup label while retaining
the divider and extra spacing, which would still create a separate section.

## 2026-10-22 — Footer profile and New Task action

The operator moved the profile from the top bar to the sidebar footer, above
the workspace picker. Expanded navigation shows the avatar and login; the
collapsed rail keeps the avatar with an accessible name and opens its panel
beside the rail. Expanded and phone menus open upward. Escape closes the
account panel first, leaving the mobile drawer open until the next Escape.
The top-right action now reads New Task at every width and preserves the
existing fresh-chat and project-context behavior.

Rejected alternatives: keep a duplicate profile in the top bar (contrary to
the requested move), hide New Task behind a plus on phones (unnecessary with
the profile moved), or create a new task workflow (this request renames the
existing action).
