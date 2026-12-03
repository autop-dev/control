# Implementation Plan: Homepage demo plays autonomously from the moment it is seen

**Feature**: `030-landing-demo-autoplay` | **Date**: 2026-10-09 | **Spec**: [spec.md](spec.md)
**Input**: `spec.md`, `research.md`

## Summary

One landing story, one PR to `main` in `autop-dev/landing`. Three small
changes to the homepage demo: the shared autonomy model and both pickers
default to Autonomous; the animation timer stays idle until the journey
scene is first 60 % visible (or the visitor uses a demo control) and then
plays from step 01; the GitHub station gains a static two-item "queued
issues" list beside the dock under the "To do" tab, stacking beneath the
dock on screens narrower than 380 px. No copy, duration or flow change; no
new file, origin, script source or CSP change. Tests are extended in the
model suite and the Playwright suite, and the existing pause/resume check is
made independent of scroll position.

## Technical Context

**Language/Version**: HTML5, CSS, vanilla ES2022 (no build step); Node 24 for
tests (`node --test` for the model, `@playwright/test` 1.63.0 for the site).
**Primary Dependencies**: none at runtime. Browser APIs already in use:
`IntersectionObserver`, `ResizeObserver`, `matchMedia`, Web Animations.
**Storage**: none.
**Testing**: `npm ci && npm run test:site` (runs `tests/*.test.cjs` then
`tests/site.spec.mjs`, which calls `tests/verify-design.mjs`); local static
server mimics `firebase.json` headers and clean URLs.
**Target Platform**: evergreen browsers; proof viewports 1280×900 and
390×844; overflow checks at 320 and 768.
**Project Type**: static site.
**Performance Goals**: no extra network request, no layout work before first
paint beyond today's, one extra observer.
**Constraints**: CSP `default-src 'self'; img-src 'self' data:`; no form, no
external origin; the deploy job byte-compares `public/index.html` with the
live page after release; claims policy of feature 013; 300 production lines
per story (HTML, CSS, JS count; tests and comments do not).
**Scale/Scope**: four production files touched, three test files.

## Constitution Check

| Principle | Status |
|---|---|
| I Tenancy / organisation boundaries | Not touched: no plane, store or API change. |
| II Credential and execution separation | Not touched: no secrets, no runtime calls. |
| III Durable state and fenced mutations | Not touched. |
| IV Trusted intake and bounded execution | Not touched; the landing's own guards (no form, no external request, CSP) are preserved and asserted by the existing tests. |
| V Versioned contracts and core semantics | No protocol change. The demo's flow semantics (gates, step order, copy) are preserved by FR-003; the only semantic change, the default level, is recorded in `DECISIONS.md`. |
| VI Self-development and release boundaries | A story PR to `main`; merging deploys the homepage under D84. The PR body states this. |
| Quality and workflow | One PR; every scenario has a named test; gates run once after implementation and self-review; desktop and mobile captures inspected locally, CI artifact `screenshots-<head sha>` is the proof of record. |

No violations; Complexity Tracking is empty.

## Verified Source and Integration Points

Landing `main` at `d004ef0` (verified 2026-10-09 by reading
`origin/main`):

- `public/index.html` (130 lines): line 48 `<section class="demo wrap
  journey" id="how-it-works" … data-phase="0">`; line 49 heading and
  `.motion-toggle`; line 51 `.autonomy-picker` with the three `data-mode`
  buttons (`guarded` has `aria-pressed="true"`); line 52 `<p
  data-mode-description>` with the Guarded text; line 55 `.journey-scene`;
  lines 57–64 `.journey-station.github-home` with `.board-tabs` (line 59),
  `.task-dock[data-dock="board"]` with `.dock-hint` "Task in flight" (line
  60), `.journey-task` "Ship search #127" (line 61) and `[data-board-caption]`
  (line 63); lines 120–122 the three `.autonomy-row[data-mode]` buttons in
  the "Let go. On your terms." card (`guarded` pressed, all `disabled` until
  script enables them); line 123 `[data-autonomy-selection]` "Guarded
  selected. Automated review and checks; you step in on escalation."
- `public/autonomy-state.js` (68 lines): `modes` with the three labels,
  descriptions and review texts; `create()` line 10 `let mode = 'guarded';`;
  `select()` sets phase 4; `advance()` wraps 5 → 0; gates only for hands-on
  and guarded. Exported for `node --test` and as `window.AutopAutonomy`.
- `public/design.js` (144 lines): `stages` (lines 6–13, durations 2500,
  2500, 3500, 2500, 3500, 4500 ms; "PR #128" in stages 5 and 6); line 27
  `let visible = true;`; `placeTask()` lines 32–43 sizes the card to the
  target dock's width and translates it inside `.journey-scene`; `render()`
  lines 44–78; playback toggle line 88; step buttons 89–95 (pause on manual
  navigation); `syncAutonomy()` 96–104 drives both pickers from
  `querySelectorAll('[data-mode]')` and writes `[data-mode-description]` and
  `[data-autonomy-selection]`; mode click 105–112; `ResizeObserver` line
  130; `IntersectionObserver` line 131 (`threshold: 0.1` on the section,
  `visible = entries[0].isIntersecting`); the 100-ms timer lines 132–142
  returns early on `paused || awaitingApproval || awaitingResolution ||
  document.hidden || !visible` before accumulating `elapsed`.
- `public/journey.css` (149 lines): `.board-tabs` line 10–12
  (`justify-content: space-between`, "To do" leftmost); `.task-dock` line 13
  (174×87, `margin-inline: auto`); `.dock-hint` line 14; `.journey-task` line
  15; `.journey-station` line 5 (`height: 270px`, padding 17); `@media
  (max-width: 1100px)` line 89 (station padding 14px 10px); `@media
  (max-width: 800px)` line 90 (`.task-dock { width: 144px }`); `@media
  (max-width: 600px)` lines 91–94 (single column, `.journey-station { height:
  auto; min-height: 214px; padding: 14px }`, `.task-dock { width: 174px }`);
  reduced-motion rule line 95.
- `public/design.css`: `.wrap { width: min(1320px, calc(100% - 96px)) }`
  (line 15), `calc(100% - 56px)` under 1100 px (line 207), `calc(100% -
  36px)` under 600 px (line 213); `.demo` padding 25px 28px (line 52), 22px
  under 1100, 16px under 600.
- `tests/autonomy-state.test.cjs` (120 lines): line 66 asserts
  `model.mode === 'guarded'` after invalid selections; lines 70–94 test the
  guarded gate on a fresh model without selecting it.
- `tests/verify-design.mjs` (164 lines): lines 38–47 load a fresh page,
  click "Pause animation" (which scrolls only the button into view), wait
  3.2 s, expect no step change, click "Play animation", wait 3.2 s, expect a
  step change; lines 51–61 the guarded flow after `.journey`
  `scrollIntoViewIfNeeded`; lines 62–94 the per-width step loop asserting one
  `.journey-task` inside the scene; lines 155–162 the no-JavaScript checks.
- `tests/site.spec.mjs` (359 lines): local server and headers; homepage
  tests; the width loop `for (const width of [320, 390, 768, 1280])`.
- `.github/workflows/ci.yml`: job `site` (timeout 10 min) runs `npm ci`,
  `npx playwright install --with-deps chromium`, `npm run test:site` with
  `UPDATE_SCREENSHOTS=1`, uploads `screenshots/` as `screenshots-<sha>`;
  `deploy landing` runs only on `main` pushes after `site` and `installer`.

Geometry measured on `d004ef0` in Chromium (2026-10-09; `.journey-scene`
and `.github-home` rects at load, no scroll):

| Viewport | Section top | Scene top–bottom (height) | Scene visible at load | Station width / content | Dock |
|---|---|---|---|---|---|
| 1280×900 | 497 | 715–1089 (374) | 49 % | 430 / 394 | 174 |
| 1280×720 | 497 | 715–1089 (374) | 1 % | 430 / 394 | 174 |
| 768×844 | 454 | 667–1041 (374) | 47 % | 237 / 215 | 144 |
| 390×844 | 413 | 664–1428 (764) | 24 % | 322 / 292 | 174 |
| 390×664 | 413 | 664–1428 (764) | 0 % | 322 / 292 | 174 |
| 320×844 | 427 | 694–1458 (764) | 20 % | 252 / 222 | 174 |
| 320×568 | 427 | 694–1458 (764) | 0 % | 252 / 222 | 174 |

At every one of these the current demo was on step 02 3.2 s after load.
Space beside the dock (content − dock − 10-px gap): 1280 → 210; 1100 → 186
(`.wrap` 1044, station 390, padding 10); 1000 → 136; 900 → 86; 801 → 58;
800–601 → 61–85 (dock 144); 390 → 108; 320 → 38. A tile needs ≈ 85 px for
"Rate limits" at 11 px with 8-px padding, hence A4: beside the dock at
≥ 900 px and at 380–600 px; a two-tile row beneath the dock at < 380 px and
at 601–899 px.

## Design

### Default level (FR-001)

- `public/autonomy-state.js`: `let mode = 'autonomous';`.
- `public/index.html`: move `aria-pressed="true"` from the Guarded to the
  Autonomous button in the picker (line 51) and in the card rows (lines
  121–122); set line 52 to "The same checks and review. Human help for
  critical cases."; set line 123 to "Autonomous selected. The same checks
  and review. Human help for critical cases." (the exact string
  `syncAutonomy()` writes, so the scripted and static pages agree).
- `syncAutonomy()` is unchanged; it already reads the model's mode.

### Start gate (FR-002, FR-003) — `public/design.js`

- `let visible = false;` so no tick runs before the section observer's first
  report (today's `true` lets up to a few ticks accumulate while the section
  is off-screen).
- `let started = false;` latched by a second `IntersectionObserver` on
  `scene` with `threshold: 0.6`, testing `entries[0].intersectionRatio >=
  0.6` (not `isIntersecting`, whose meaning differs between engines; see
  research R1) and disconnecting itself once latched; also latched by one
  `click` listener on `demo` (any control inside the section: toggle, level,
  step, approve, resolve). 0.6 rather than 0.5 because at 1280×900 the scene
  is 49 % visible at load (table above): 0.5 would start the demo on a
  one-pixel scroll and make the hold test fragile, while 0.6 needs a 39-px
  scroll there and still fits a 320×568 viewport (0.6 × 764 = 458 px).
- Timer early return becomes `!started || paused || …` — nothing else in the
  tick changes, so `elapsed` never accumulates before the start and the first
  visible transition is 01 → 02.
- The existing section observer (`threshold: 0.1`) and `document.hidden`
  check stay as the running gate; the model, `render()`, `placeTask()`, the
  playback toggle, step, level, approve and resolve handlers, the
  reduced-motion listener and the `ResizeObserver` are untouched.

### Board queue (FR-004, FR-005, FR-006) — `public/index.html`, `public/journey.css`

- Markup inside `.github-home`, between `.board-tabs` and the caption: a
  `div.board-body` wrapping a `ul.board-queue[aria-label="Queued issues
  (illustrative)"]` with two `li` (`<span>#131</span><strong>Rate
  limits</strong>`, `<span>#134</span><strong>Audit log</strong>`) followed
  by the existing `.task-dock[data-dock="board"]` (unchanged, still holding
  the hint and the card at load so the no-script page is the same as today).
- Styles: `.board-body { display: grid; grid-template-columns: minmax(0,1fr)
  174px; gap: 10px; align-items: start; }`; `.board-queue` a gap-7px grid
  list without markers; `.board-queue li` a compact tile (padding 8px 10px,
  1-px border `#526047`, radius 6px, background `#333a2e`, text `#c4d3b0`
  at 11px, number in `9px var(--mono)` `#a5b297`, title ellipsised); the
  dock keeps `margin-inline: auto` so its rect, and therefore the card's
  width in `placeTask()`, is unchanged. Two media rules stack the queue
  where the station is too narrow for a tile beside the dock: `@media
  (max-width: 379px)` and `@media (min-width: 601px) and (max-width: 899px)`
  both set `.board-body { grid-template-columns: 1fr }` and `.board-queue {
  order: 2; grid-template-columns: 1fr 1fr }` (one row of two tiles beneath
  the dock); the 601–899 rule also sets `.github-home { height: auto;
  min-height: 270px }` because the fixed 270-px station cannot hold the
  extra row (dock bottom + 10 + 36 + caption exceeds the content box by
  ≈ 18 px at 768); the grid's `align-items: center` keeps the hub and runner
  centred beside a slightly taller board. Under 600 px the station is
  already `height: auto`. No animation on the queue; the reduced-motion rule
  already covers `.journey *`.
- The station height at 1280 px stays 270 px: measured content ends at
  y = 951 of a 968-px content box (tabs 794–817, dock 832–919, caption
  937–951); the queue column (2 × 36 + 7 = 79 px) is shorter than the
  87-px dock beside it.

### Tests (FR-007)

- `tests/autonomy-state.test.cjs`: default expectation `'autonomous'` (line
  66); the guarded test selects `guarded` then `seek(0)` before advancing; a
  new test asserts a fresh model is autonomous and advances 0→1→2→3→4→5→0
  with no gate.
- `tests/verify-design.mjs` lines 38–47: after `goto`, assert `data-phase`
  stays `"0"` for 3 s (hold at 1280×720), scroll `.journey-scene` into view,
  wait for `data-phase === "1"` (≤ 3.5 s), then run the existing pause and
  play assertions; the per-width step loop additionally asserts two
  `.board-queue li` and that the queue is left of the dock at 390 and 1280
  px and below it at 320 and 768 px; the reduced-motion step-button check
  runs after the captures and returns to step 01 so the baseline captures
  do not change.
- `tests/site.spec.mjs`: `test_demo_holds_until_seen` (390×844 and
  1280×900: five seconds idle → step 01 with the card inside the dock;
  scroll the scene to the centre → first change is 01→02; merged on 06
  within 25 s; wraps to 01), `test_autonomous_default` (JS on and off:
  pressed states, description, footnote), `test_board_queue_layout` (four
  widths × six steps: two items with the exact texts and label, queue/dock
  geometry, untruncated titles, dock free of the card during steps 02–05,
  one travelling card inside the scene, no overflow, station height 270 at
  1280) and `test_scroll_away_keeps_step` (scroll to the page bottom, where
  the section is fully out of view at both proof viewports — at the top it
  is still 54 % / 35 % visible — for 5 s, step unchanged, resumes).

## Contract Changes

None: no API, schema, protocol, label, board field, config key, file name
or URL changes. Public surface change: the homepage markup gains one list
and two attributes move; `public/index.html` changes, so the release's
byte-compare against the live page passes only after deploy, as for every
homepage change.

## Verification and Runtime

Gates: `npm ci && npm run test:site` in `autop-dev/landing`; local
inspection of the 1280×900 and 390×844 captures (`screenshots/journey-*.png`,
`design-*.png`); CI jobs `site` and `installer` on the PR. Observed runtime:
the `CI` workflow on `main` took 1 m 32 s (`827c6de`, 2026-10-08), 1 m 41 s
(`43c3727`, 2026-10-08) and 3 m 19 s (`d004ef0`, 2026-10-09, including the
deploy job) end to end; the `site` job has a 10-minute timeout. The new
tests add roughly 60–75 s of waiting (hold 5 s + run ≤ 25 s + scroll-away
5 s + 3 s hold in `verify-design`, plus 24 step clicks); local runtime is
unknown. Headroom: implementation of a ≤ 60-line change, one gate run,
self-review and PR publication fit the configured job deadline; no timeout
is raised and no gate is skipped.

## Project Structure

### Documentation (this feature)

```text
specs/030-landing-demo-autoplay/
├── spec.md
├── plan.md
├── research.md
├── quickstart.md
├── checklists/requirements.md
├── checklists/autop-readiness.md
├── tasks.md
├── analysis.md
└── DECISIONS.md
```

No `contracts/` or `data-model.md`: the feature has no interface and the
four entities in `spec.md` §Key Entities are presentation state only. No
`inputs.json`: tasks bind to no file beyond the four documents.

### Source Code (autop-dev/landing)

```text
public/
├── autonomy-state.js   # default mode
├── design.js           # start gate (visible=false, started latch, timer guard)
├── index.html          # picker/card defaults, description, footnote, board queue markup
└── journey.css         # .board-body grid, .board-queue tiles, 800/600/380 px rules
tests/
├── autonomy-state.test.cjs   # default + full autonomous run
├── verify-design.mjs         # hold, scroll-to-start, queue geometry in the step loop
└── site.spec.mjs             # hold-until-seen, defaults with/without JS, queue layout, scroll-away
```

**Structure Decision**: the existing static site; no new file.
