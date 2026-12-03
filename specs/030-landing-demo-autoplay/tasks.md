---
description: "Story-scoped AUTOP tasks with acceptance tests and exact repo paths"
---
# Tasks: Homepage demo plays autonomously from the moment it is seen

**Input**: `spec.md`, `plan.md`, `research.md`, `quickstart.md`.
**Prerequisites**: clarified spec (five labelled author defaults A1–A5), constitution check passed, target repository `autop-dev/landing`.

Every task has a unique ID, the owning `[US1]` and exact paths in
`autop-dev/landing` (prefixed `landing/`). Every acceptance scenario has a
named test task; write coverage alongside the code and run the gates once
the story and its self-review fixes are complete, before PR creation. Sizing
gate: at most 300 changed production-code lines (added + deleted; comments,
blank lines, docs and tests excluded) and at most 12 tasks.

One story, one PR from `feat/030-landing-demo-autoplay` to `main`; no epic,
no integration branch. Merging to `main` deploys the homepage under D84.

## Story size budgets

| Story | Repo/file | Estimated code lines (low–high) | Evidence / assumptions |
|---|---|---|---|
| US1 | landing/public/autonomy-state.js | 2–2 | line 10 `let mode = 'guarded'` replaced (both sides counted) |
| US1 | landing/public/index.html | 13–18 | line 51 picker (1 line replaced = 2), line 52 description (2), lines 121–122 card rows (4), line 123 footnote (2); new `.board-body` wrapper open/close (2) and `ul.board-queue` with two `li` (1–3 lines, the file writes one element per line); the dock lines move unchanged inside the wrapper only if re-indented (0–3) |
| US1 | landing/public/journey.css | 10–18 | `.board-body`, `.board-queue`, `.board-queue li`, `li span`, `li strong` (5–7 one-rule lines); additions to the 800-px and 600-px blocks (2–4 declarations on existing lines count as replaced lines: 2–4); two new stacking media rules, `(max-width: 379px)` and `(min-width: 601px) and (max-width: 899px)` (2–5 lines); optional dock alignment tweak (0–2) |
| US1 | landing/public/design.js | 10–14 | line 27 `visible` replaced (2), `started` declaration (1), scene observer (4–6), section click latch (1), line 136 timer guard replaced (2); comments excluded |
| **US1** | **combined** | **35–52** | upper bound 52 ≤ 300 |

Excluded test work (required): `landing/tests/autonomy-state.test.cjs`
(two edits, one new test), `landing/tests/verify-design.mjs` (hold → scroll
→ existing pause/play sequence; queue geometry in the step loop;
reduced-motion step check), `landing/tests/site.spec.mjs` (four new tests,
≈ 90–130 lines), screenshot captures. Gates: `npm ci && npm run test:site`;
local inspection of the 1280×900 and 390×844 captures; CI `site` and
`installer` jobs. Observed runtime: the `CI` workflow on `main` took
1 m 32 s, 1 m 41 s and 3 m 19 s on 2026-10-08/09 (the last including the
deploy job); the new tests add about one minute of fixed waiting; local
runtime unknown. No gate skipped; no timeout raised.

## Phase 1: User Story 1 — A visitor watches an idea become a merged PR without touching anything (P1)

**Goal**: Autonomous default in the model and both pickers; the demo holds
on step 01 until 60 % of the scene is visible or a demo control is used,
then plays from 01 to merged; two static queued issues under "To do".
**Independent test**: S1.1–S1.9 pass with `npm run test:site`; every
existing test keeps passing; captures inspected at 1280 and 390.
**Depends on**: nothing; there is no foundational phase.

- [ ] T001 [US1] In landing/tests/autonomy-state.test.cjs change the line-66 expectation to `'autonomous'`, make the guarded test (lines 70–94) call `model.select('guarded'); model.seek(0);` before its loop, and add `test('the default level is autonomous and a fresh model runs to merged without a gate')` asserting `create().mode === 'autonomous'`, `awaitingApproval`/`awaitingResolution` false at every phase, `advance()` true six times visiting `[0,1,2,3,4,5,0]` (S1.2 model half, S1.3 model half).
- [ ] T002 [US1] Add `test_demo_holds_until_seen` (S1.1, S1.2) and `test_scroll_away_keeps_step` (S1.6) in landing/tests/site.spec.mjs: at 390×844 and 1280×900 load `/` with no scroll, wait 5 s, assert `.journey[data-phase="0"]`, `[data-story-number]` text `01 / 06`, `[data-board-tab="todo"]` has class `selected`, the `.journey-task` rect lies inside the `[data-dock="board"]` rect; scroll `.journey-scene` into view (`scrollIntoView({block:'center'})`, which makes it fully visible at both viewports), `waitForFunction` phase ≠ `"0"` (timeout 3500) and assert it is `"1"`, then `waitForFunction` phase `"5"` (timeout 25000) with `[data-task-state]` matching `/merged/` and the `done` tab selected, then phase `"0"` again (timeout 10000); in the second test, once phase is ≥ `"1"`, scroll to the page bottom (`window.scrollTo(0, document.body.scrollHeight)` — at the top the section is still 54 % / 35 % visible), assert `.journey` is fully outside the viewport, record the phase, wait 5 s, assert unchanged, scroll the scene back to the centre and assert it advances from that phase (never resets to `"0"` first).
- [ ] T003 [P] [US1] Add `test_autonomous_default` (S1.3) and `test_demo_controls_start` (S1.7) in landing/tests/site.spec.mjs: with JavaScript disabled and enabled, assert `.autonomy-picker [data-mode="autonomous"]` has `aria-pressed="true"` and the other two `"false"`, `[data-mode-description]` text equals "The same checks and review. Human help for critical cases.", `.autonomy-row[data-mode="autonomous"]` is the only pressed row, `[data-autonomy-selection]` text equals "Autonomous selected. The same checks and review. Human help for critical cases."; then, on a fresh 1280×900 page scrolled so the picker is visible but the scene is below 60 % visibility (scroll `.autonomy-demo-controls` to `block:'end'`; assert the scene's visible fraction < 0.6 from its rect), click `[data-step="2"]` and assert phase `"2"` immediately, click `[data-mode="guarded"]` in the picker and assert `data-awaiting-resolution="true"`.
- [ ] T004 [P] [US1] Add `test_board_queue_layout` (S1.8) in landing/tests/site.spec.mjs with `reducedMotion: 'reduce'`: for widths 320, 390, 768, 1280 and each `[data-step]` 0–5, assert `.board-queue` has `aria-label` "Queued issues (illustrative)" and exactly two `li` whose texts contain `#131`/`Rate limits` and `#134`/`Audit log` and whose `strong` has `scrollWidth <= clientWidth` (no truncation); compare rects — at 390 and 1280 px the queue's right edge ≤ the `[data-dock="board"]` left edge and their vertical ranges overlap, at 320 and 768 px the queue's top ≥ the dock's bottom and the two `li` share one row; for steps 1–4 the `.journey-task` rect does not intersect the dock rect and `.dock-hint` is visible; `.journey-task` count 1 and inside `.journey-scene`; `document.documentElement.scrollWidth <= innerWidth`; at 1280 px `.github-home` height is 270; capture `.github-home` at 390 and 1280 on step 0 and step 2 to `screenshots/board-queue-<width>-<step>.png` when `UPDATE_SCREENSHOTS=1`.
- [ ] T005 [US1] Update landing/tests/verify-design.mjs: at lines 38–47 assert `data-phase` is `"0"` after a 3 s wait on the fresh page, then `scrollIntoViewIfNeeded` on `.journey-scene`, `waitForFunction` phase `"1"` (timeout 3500), then keep the existing pause / play assertions unchanged (S1.4, S1.9 regression); at line 52 scroll `.journey-scene` instead of `.journey` before the guarded flow (S1.4); in the reduced-motion width loop (lines 8–37), after the captures, assert `.journey[data-phase="0"]`, click `[data-step="1"]`, assert phase `"1"` while `body.paused` stays true, then click `[data-step="0"]` so the baseline captures are unaffected (S1.5); in the per-width step loop (lines 63–94) assert two `.board-queue li` and the queue-left-of-dock (390, 1280) or queue-below-dock (320, 768) geometry (S1.8).
- [ ] T006 [P] [US1] In landing/public/autonomy-state.js change line 10 to `let mode = 'autonomous';` (FR-001).
- [ ] T007 [P] [US1] In landing/public/index.html: line 51 move `aria-pressed="true"` from the Guarded to the Autonomous picker button; line 52 set the description to "The same checks and review. Human help for critical cases."; lines 121–122 move `aria-pressed="true"` from the Guarded to the Autonomous `.autonomy-row`; line 123 set the footnote to "Autonomous selected. The same checks and review. Human help for critical cases."; wrap lines 60–62 (`.task-dock[data-dock="board"]` and its card) in `<div class="board-body">` preceded by `<ul class="board-queue" aria-label="Queued issues (illustrative)"><li><span>#131</span><strong>Rate limits</strong></li><li><span>#134</span><strong>Audit log</strong></li></ul>`; leave the dock, hint, card and caption markup unchanged (FR-001, FR-004, FR-006).
- [ ] T008 [P] [US1] In landing/public/journey.css add after line 14: `.board-body { display: grid; grid-template-columns: minmax(0,1fr) 174px; gap: 10px; align-items: start; }`, `.board-queue { list-style: none; display: grid; gap: 7px; min-width: 0; }`, `.board-queue li { padding: 8px 10px; border: 1px solid #526047; border-radius: 6px; background: #333a2e; color: #c4d3b0; font-size: 11px; min-width: 0; }`, `.board-queue li span { display: block; font: 9px var(--mono); color: #a5b297; }`, `.board-queue li strong { display: block; font-weight: 500; margin-top: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }`; in the 800-px block set `.board-body { grid-template-columns: minmax(0,1fr) 144px; }`; in the 600-px block set `.board-body { grid-template-columns: minmax(0,1fr) 174px; }`; add `@media(max-width:379px) { .board-body { grid-template-columns: 1fr; } .board-queue { order: 2; grid-template-columns: 1fr 1fr; } }` and `@media(min-width:601px) and (max-width:899px) { .board-body { grid-template-columns: 1fr; } .board-queue { order: 2; grid-template-columns: 1fr 1fr; } .github-home { height: auto; min-height: 270px; } }` (FR-005, FR-006; plan §Design explains the ranges from the measured station widths).
- [ ] T009 [P] [US1] In landing/public/design.js: line 27 `let visible = false;`, add `let started = false;`; after the section observer (line 131) add `const starter = new IntersectionObserver(entries => { if (entries[0].intersectionRatio < 0.6) return; started = true; starter.disconnect(); }, {threshold:0.6}); starter.observe(scene);` and `demo.addEventListener('click', () => { started = true; });` with a one-line why comment ("hold on step 01 until 60 % of the scene is seen or a control is used; ratio, not isIntersecting, is engine-independent"); change the line-136 guard to `if (!started || paused || journey.awaitingApproval || journey.awaitingResolution || document.hidden || !visible) return;`; touch nothing else (FR-002, FR-003).
- [ ] T010 [US1] Self-review the diff: model and markup agree on Autonomous (script on and off), the footnote string equals what `syncAutonomy()` writes, no gate or handler changed, the dock rect is unchanged so `placeTask()` sizes the card as before, the queue has no animation, no new origin/form/script, `firebase.json` untouched, no forbidden word in new text; recount added + deleted production lines against the 52 upper bound.
- [ ] T011 [US1] After implementation and self-review, run `npm ci && npm run test:site` with `UPDATE_SCREENSHOTS=1` and observable output, inspect `screenshots/journey-1280-*.png`, `journey-390-*.png`, `board-queue-*.png`, `design-1280.png` and `design-390.png`, then open the PR from `feat/030-landing-demo-autoplay` to `main` with `Closes #<issue>` and the note that merging deploys the homepage under D84.

## Dependencies and delivery

- **Issue**: one story issue in `autop-dev/landing`, labels `autop`, `P2`;
  no epic, no `Integration branch:` line, no blockers.
- **PR**: one, head `feat/030-landing-demo-autoplay`, base `main`; merging
  deploys `autop.dev` (D84) — stated in the PR body.
- **Order within the story**: T001–T005 (coverage) and T006–T009 (code) touch
  different files and can be written in any order; T010 after all of them;
  T011 last. `[P]` marks file independence only.
- **Contracts**: none (plan §Contract Changes). Backwards compatible.
- **MVP**: the whole story; its three parts are small and share the same
  tests and captures, so splitting would only add PR overhead.
