# Tasks: Console brand accent, gold instead of lime

**Input**: spec.md, plan.md and the constitution.
**Prerequisites**: zero unresolved clarifications; one story in `autop-dev/web`, filed as one plain issue; the PR branches from and targets `main`.

## Story size budgets

Added + deleted production code; comments, blank lines, docs and tests excluded. A replaced line counts both sides.

### US1 — web: the console's gold brand accent

| File | Low–high | Evidence / assumptions |
|---|---:|---|
| src/index.css | 4–4 | Two one-line declarations replaced (`--lime` token on line 43, `::selection` on line 94 on `main` `3673e9c`); the line-20 comment edit is excluded. |
| src/App.css | 4–4 | Two one-line rules replaced (`.brand-mark` line 46, `.design-preview-notice` line 1077). |
| src/styles/shell.css | 2–2 | One declaration replaced (`--focus` on line 55 inside `.nav`). |
| **Combined US1** | **10–10** | Upper bound 10 ≤ 300; 6 tasks ≤ 12. A reformat that splits a long rule over lines would add at most 4; the bound stays far below the limit. |

Excluded required tests: the new brand-accent test in `tests/console-design.spec.ts` (T004); `tests/favicon.spec.ts` and the S1.1/S2.2 tests stay unchanged and must pass. Gates and observed runtime are in plan.md §Verification and Runtime (web `main` CI 8–14 minutes). Do not run baseline tests, skip the suite, raise timeouts or use live services.

## Phase 1: Setup

No project initialisation: the checkout and `node_modules` exist (`npm ci`). The story branches from `main` and targets `main`.

## Phase 2: Foundational

None: a single story.

## Phase 3: User Story 1 — The console's brand accent is the gold its icon already wears (P1, web)

**Goal**: The sidebar brand mark, the sidebar focus ring and text selection use `#ebc077`; the `--lime` token is gone; semantic tones, the light focus ring and the favicon are unchanged.
**Independent test**: `npm test`: computed colours of `.brand-mark`, a focused main-navigation link and `::selection`; no `ccff5f` or `--lime` in any served stylesheet; favicon and design suites green.

- [ ] T001 [US1] In src/index.css replace line 43 `--lime: #ccff5f;` with `--brand: #ebc077;` and line 94 with `::selection { background: var(--brand); color: #20241f; }`; reword the line-20 palette comment to name gold instead of lime and say the accent is the favicon's and the App avatars' `#ebc077` (why: the lime is a competitor's colour, control spec 041). (FR-003, FR-004)
- [ ] T002 [US1] In src/App.css replace line 46 so `.brand-mark` keeps every other declaration and ends with `color: var(--brand);`, and line 1077 so `.design-preview-notice` has `background: var(--brand);` with the rest unchanged. (FR-001, FR-004)
- [ ] T003 [US1] In src/styles/shell.css replace line 55 `--focus: #ccff5f;` inside `.nav` with `--focus: var(--brand);`, leaving the other local tokens (`--surface`, `--fg`, `--muted`, `--border`, `--control-line`, `--neutral-bg`) as they are. (FR-002, FR-005)
- [ ] T004 [US1] In tests/console-design.spec.ts add `const GOLD = 'rgb(235, 192, 119)'` and `const GRAPHITE = 'rgb(32, 36, 31)'` beside the token constants, and one test `S1.5 brand-accent-gold` in the US1 describe: `mockApi(page)`, `page.goto('/')`, wait for `main h1`; assert `style(page, '.brand-mark', 'color') === GOLD` and `background-color === GRAPHITE` (S1); focus the first link in `nav[aria-label="Main"]` via keyboard (`page.keyboard.press('Tab')` from `body` until the active element is inside that nav, bounded to 12 presses) and assert the active element's `outline-color === GOLD` and `outline-style === 'solid'` (S2); assert `getComputedStyle(document.querySelector('main')!, '::selection')` has `backgroundColor === GOLD` and `color === GRAPHITE` (S3); collect `document.querySelectorAll('link[rel="stylesheet"]')` hrefs, fetch each with `request`, assert status 200 and that the text matches neither `/ccff5f/i` nor `/--lime\b/` (S4). Default colour scheme only (forced colours stay with S2.2). (S1–S4, FR-001–FR-004, FR-006)
- [ ] T005 [US1] Self-review the complete diff for plan.md's hazards: `grep -rn -i 'ccff5f\|--lime' src/` returns nothing; no semantic token, `:root` `--focus`, paper/surface/line token or `public/favicon.svg` changed; gold is used only on `#20241f` fields and as the selection background with graphite text; the test reads the default scheme; remeasure added + deleted code lines against the 10-line estimate. (FR-005, FR-006)
- [ ] T006 [US1] After implementation, the test and the self-review fixes are complete, run the web gates with visible output, each command separately: `npm run lint`, `npm run typecheck`, `npm test`; note in the PR that CI's `screenshots-<head sha>` artifact (`signin` and `overview` at 1280×900 and 390×844) is the visual proof of record and that a merge to `main` deploys the console through the CI exception; publish one PR from a branch off `main` targeting `main`; stop before merging. (S5, SC-003)

## Dependencies and delivery

A single story; T001–T003 are production code (any order), T004 the test, T005 review, T006 gates and publication. One PR in `autop-dev/web`.
